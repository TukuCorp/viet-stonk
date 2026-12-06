"""CafeF daily OHLCV + VN-Index (cafef.vn PriceHistory.ashx) -> bars_daily.

Live-verified 2026-12-06: the working endpoint is
``https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx`` with
parameters ``Symbol``, ``StartDate``, ``EndDate``, ``PageIndex``, ``PageSize``.
The old ``s.cafef.vn`` host now answers
``{"Success": false, "Message": "symbol is null or empty"}`` for every variant.
``StartDate``/``EndDate`` must be US ``MM/DD/YYYY`` — ISO ``YYYY-MM-DD`` dates
are silently ignored (the endpoint then returns its trailing-window default).
The server caps ``PageSize`` at 30, so plan() emits one page per monthly slice
(a month has at most ~23 trading rows). Responses are nested dict rows
(``Data.Data[]``) with ``Ngay`` as DD/MM/YYYY, ``Gia*`` prices in 1000 VND
("Don vi gia: 1000 VND"), ``KhoiLuongKhopLenh`` matched volume and
``GiaTriKhopLenh`` matched value in BILLION VND. parse() also still accepts
the legacy flat-array shape ``[epoch_ms, open, high, low, close, volume,
value_vnd]`` returned by the old endpoint. known_at = trade date 15:00 ICT.
VNINDEX levels are index points and are NOT scaled.
"""

import json
from datetime import date, datetime

import pandas as pd

from vnq.sources._helpers import bars_frame, month_slices, normalize_exchange
from vnq.sources._types import Raw, Request

URL = "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx"
PAGE_SIZE = 30  # server-side cap (verified live: PageSize=1000 still returns 30 rows)
SYMBOL_EXCHANGE: dict[str, str] = {
    "VNINDEX": "HOSE",
    "VNM": "HOSE",
    "HPG": "HOSE",
    "E1VFVN30": "HOSE",
}
SYMBOLS: tuple[str, ...] = tuple(SYMBOL_EXCHANGE)


def extract_rows(payload) -> list:
    """Return the row list from a PriceHistory payload (array or dict rows)."""
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        data = payload.get("Data", payload.get("data"))
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("Data"), list):
            return data["Data"]
    return []


def _row_date(value) -> date:
    if isinstance(value, (int, float)) and value > 0:
        unit = "ms" if value > 1e11 else "s"
        ts = pd.to_datetime(value, unit=unit, utc=True).tz_convert("Asia/Ho_Chi_Minh")
        return ts.date()
    text = str(value).strip()
    # Live dict rows carry Ngay as DD/MM/YYYY; parse day-first explicitly
    # (pd.to_datetime would read 04/01/2016 as April 1).
    for fmt in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return pd.to_datetime(text, dayfirst=True).date()


def _first(rec: dict, *keys):
    for key in keys:
        if key in rec and rec[key] not in (None, ""):
            return rec[key]
    return None


def rows_to_bars(rows: list, *, ticker: str, exchange: str, source_name: str, fetched_at) -> pd.DataFrame:
    """Convert PriceHistory rows (arrays or dicts) to bars_daily; prices x1000 except VNINDEX."""
    scale = 1.0 if str(ticker).upper() == "VNINDEX" else 1000.0
    records = []
    for row in rows:
        try:
            if isinstance(row, (list, tuple)):
                if len(row) < 6:
                    continue
                trade_date = _row_date(row[0])
                open_, high, low, close = (float(row[i]) * scale for i in (1, 2, 3, 4))
                volume = float(row[5])
                value = float(row[6]) if len(row) > 6 and row[6] not in (None, "") else close * volume
            elif isinstance(row, dict):
                trade_date = _row_date(
                    _first(row, "date", "Date", "Ngay", "TradingDate", "time", "timestamp")
                )
                open_ = float(_first(row, "open", "Open", "GiaMoCua")) * scale
                high = float(_first(row, "high", "High", "GiaCaoNhat")) * scale
                low = float(_first(row, "low", "Low", "GiaThapNhat")) * scale
                close = float(_first(row, "close", "Close", "GiaDongCua", "LastPrice")) * scale
                volume = float(
                    _first(row, "volume", "Volume", "KhoiLuong", "KhoiLuongKhopLenh") or 0.0
                )
                if row.get("GiaTriKhopLenh") not in (None, ""):
                    # Live payload: matched value in BILLION VND (e.g. VNM 04/12/2026
                    # 107.67 with ~1.97m shares at ~54.5k VND).
                    value = float(row["GiaTriKhopLenh"]) * 1e9
                else:
                    raw_value = _first(row, "value_vnd", "Value", "GiaTri", "TotalVal")
                    value = float(raw_value) if raw_value is not None else close * volume
            else:
                continue
        except (TypeError, ValueError, IndexError):
            continue
        records.append(
            {
                "date": trade_date,
                "ticker": str(ticker).upper(),
                "open": open_,
                "high": high,
                "low": low,
                "close": close,
                "volume": volume,
                "value_vnd": value,
                "exchange": exchange,
                "source": source_name,
            }
        )
    return bars_frame(records, fetched_at)


class CafefSource:
    name = "cafef"

    def plan(self, since: date, now: datetime) -> list[Request]:
        reqs: list[Request] = []
        for slice_from, slice_to in month_slices(since, now):
            for ticker in SYMBOLS:
                reqs.append(
                    Request(
                        source=self.name,
                        url=URL,
                        params={
                            "Symbol": ticker,
                            # Endpoint requires US MM/DD/YYYY; ISO dates are ignored.
                            "StartDate": slice_from.strftime("%m/%d/%Y"),
                            "EndDate": slice_to.strftime("%m/%d/%Y"),
                            "PageIndex": "1",
                            "PageSize": str(PAGE_SIZE),
                        },
                        fixture=f"{ticker.lower()}_{slice_from.isoformat()}_{slice_to.isoformat()}.json",
                        meta={
                            "ticker": ticker,
                            "exchange": SYMBOL_EXCHANGE[ticker],
                            "fromDate": slice_from.isoformat(),
                            "toDate": slice_to.isoformat(),
                        },
                    )
                )
        return reqs

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        ticker = str(raw.meta.get("ticker") or _first(payload if isinstance(payload, dict) else {}, "Symbol", "symbol") or "").upper()
        rows = extract_rows(payload)
        exchange = (
            normalize_exchange(raw.meta.get("exchange", ""))
            or SYMBOL_EXCHANGE.get(ticker, "")
        )
        bars = (
            rows_to_bars(rows, ticker=ticker, exchange=exchange, source_name=self.name, fetched_at=raw.fetched_at)
            if ticker
            else bars_frame([], raw.fetched_at)
        )
        return {"bars_daily": bars}
