"""VNDirect finfo stock prices (api-finfo.vndirect.com.vn/v4/stock_prices) -> bars_daily + adj_factors.

Adapted from _vnalpha/liquidity_pull.py (spot-check/fallback source, DEC-005):
plan() mirrors that probe's per-date/per-floor sweep (weekdays x HOSE/HNX/UPCOM,
size=3000 covers a whole session). finfo quotes prices in 1000 VND (verified
live 2026-12-06: VNM close 54.5 == 54,500 VND) while nmValue is already VND, so
parse() scales open/high/low/close by 1000 and keeps nmVolume/nmValue as-is.
Raw (non-adjusted) fields are used for bars; the adjusted adClose is used only
to derive adj_factors events from its step against raw close between consecutive
rows of the same ticker in one payload (ratio_before / ratio_after, dated on the
later row). Steps under 0.3% or under four times the adClose rounding error
(adClose has 3 decimals in 1000 VND) are rounding noise and ignored.
known_at = trade date 15:00 ICT for bars, ex-date 09:00 ICT for adj events.
"""

import json
from datetime import date, datetime, timedelta

import pandas as pd

from vnq.sources._helpers import adj_frame, bars_frame, normalize_exchange
from vnq.sources._types import Raw, Request

URL = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
FLOORS: tuple[str, ...] = ("HOSE", "HNX", "UPCOM")
PRICE_SCALE = 1000.0  # finfo prices are in 1000 VND
ADCLOSE_ROUNDING = 0.0005  # adClose has 3 decimals in 1000 VND: +/- half a unit


def _first(rec: dict, *keys):
    for key in keys:
        if key in rec and rec[key] not in (None, ""):
            return rec[key]
    return None


def _float_or_none(value) -> float | None:
    if value in (None, ""):
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if out > 0 else None


def _adj_events(rows_by_ticker: dict[str, list[tuple[date, float, float | None]]]) -> list[dict]:
    """Steps in adClose/close between consecutive rows of one ticker in one payload."""
    events: list[dict] = []
    for ticker, rows in rows_by_ticker.items():
        ordered = sorted(rows, key=lambda r: r[0])
        prev: tuple[date, float, float] | None = None
        for trade_date, close, ad_close in ordered:
            if ad_close is None or close <= 0:
                prev = None  # rows without adClose give no events and break the chain
                continue
            if prev is not None and trade_date > prev[0]:
                ratio_before = prev[2] / prev[1]
                ratio_after = ad_close / close
                factor = ratio_before / ratio_after
                # Relative rounding error of adClose/close is ~0.0005/adClose.
                rounding = ADCLOSE_ROUNDING / ad_close + ADCLOSE_ROUNDING / prev[2]
                threshold = max(0.003, 4.0 * rounding)
                if abs(1.0 - factor) >= threshold:
                    events.append(
                        {
                            "ticker": ticker,
                            "ex_date": trade_date,
                            "adj_factor": factor,
                            "source": "vndirect",
                        }
                    )
            prev = (trade_date, close, ad_close)
    return events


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
        event_rows: dict[str, list[tuple[date, float, float | None]]] = {}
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
            raw_close = close / PRICE_SCALE
            ad_close = _float_or_none(_first(rec, "adClose", "AdClose"))
            event_rows.setdefault(ticker, []).append((trade_date, raw_close, ad_close))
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
        events = _adj_events(event_rows)
        return {
            "bars_daily": bars_frame(records, raw.fetched_at),
            "adj_factors": adj_frame(events, raw.fetched_at),
        }
