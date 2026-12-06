"""VNDirect finfo stock prices (api-finfo.vndirect.com.vn/v4/stock_prices) -> bars_daily.

Adapted from _vnalpha/liquidity_pull.py (spot-check/fallback source, DEC-005):
plan() mirrors that probe's per-date/per-floor sweep (weekdays x HOSE/HNX/UPCOM,
size=3000 covers a whole session). finfo quotes prices in 1000 VND (verified
live 2026-12-06: VNM close 54.5 == 54,500 VND) while nmValue is already VND, so
parse() scales open/high/low/close by 1000 and keeps nmVolume/nmValue as-is.
Raw (non-adjusted) fields are used; ad* adjusted fields are ignored (D-1).
known_at = trade date 15:00 ICT.
"""

import json
from datetime import date, datetime, timedelta

import pandas as pd

from vnq.sources._helpers import bars_frame, normalize_exchange
from vnq.sources._types import Raw, Request

URL = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
FLOORS: tuple[str, ...] = ("HOSE", "HNX", "UPCOM")
PRICE_SCALE = 1000.0  # finfo prices are in 1000 VND


def _first(rec: dict, *keys):
    for key in keys:
        if key in rec and rec[key] not in (None, ""):
            return rec[key]
    return None


class VndirectSource:
    name = "vndirect"

    def plan(self, since: date, now: datetime) -> list[Request]:
        reqs: list[Request] = []
        day = since
        while day <= now.date():
            if day.weekday() < 5:  # Mon-Fri trading days only
                for floor in FLOORS:
                    reqs.append(
                        Request(
                            source=self.name,
                            url=URL,
                            params={
                                "sort": "date:desc",
                                "size": "3000",
                                "q": f"date:{day.isoformat()}~floor:{floor}",
                            },
                            fixture=f"{day.isoformat()}_{floor.lower()}.json",
                            meta={"date": day.isoformat(), "floor": floor, "exchange": floor},
                        )
                    )
            day += timedelta(days=1)
        return reqs

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        rows = payload.get("data", []) if isinstance(payload, dict) else payload
        records = []
        for rec in rows if isinstance(rows, list) else []:
            if not isinstance(rec, dict):
                continue
            ticker = str(_first(rec, "code", "Code", "ticker") or "").upper()
            if not ticker:
                continue
            try:
                trade_date = pd.to_datetime(_first(rec, "date", "Date")).date()
                close = float(_first(rec, "close", "ClosePrice", "closePrice")) * PRICE_SCALE
                volume = float(_first(rec, "nmVolume", "Volume", "volume") or 0.0)
            except (TypeError, ValueError):
                continue
            open_ = _first(rec, "open", "OpenPrice", "openPrice")
            high = _first(rec, "high", "HighPrice", "highPrice")
            low = _first(rec, "low", "LowPrice", "lowPrice")
            value = _first(rec, "nmValue", "Value", "value_vnd", "nmVal")
            records.append(
                {
                    "date": trade_date,
                    "ticker": ticker,
                    "open": float(open_) * PRICE_SCALE if open_ is not None else close,
                    "high": float(high) * PRICE_SCALE if high is not None else close,
                    "low": float(low) * PRICE_SCALE if low is not None else close,
                    "close": close,
                    "volume": volume,
                    "value_vnd": float(value) if value is not None else close * volume,
                    "exchange": normalize_exchange(_first(rec, "floor", "Floor", "exchange"))
                    or normalize_exchange(raw.meta.get("floor", "")),
                    "source": self.name,
                }
            )
        return {"bars_daily": bars_frame(records, raw.fetched_at)}
