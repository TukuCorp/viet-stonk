"""Vietstock DataFeed demo history (api-demo.vietstock.vn/demo/stocktradinghistory) -> bars_daily + adj_factors.

Payload fields (DataFeed docs, selectedApiId=13): StockCode, TradingDate,
OpenPrice/HighestPrice/LowestPrice/ClosePrice (VND), TotalVol, TotalVal and
TotalAdjustRate where adjusted close = close * TotalAdjustRate and the rate is
< 1 when the stock has had dividend/issue events. TotalAdjustRate is therefore a
cumulative-to-latest multiplier that steps UP at each ex-date; parse() converts
each step into an adj_factors event with factor = TAR_before / TAR_after, i.e.
the multiplier that expresses pre-ex raw prices in post-ex terms (D-1: bars stay
raw, factors carry the adjustment). known_at: bars = trade date 15:00 ICT,
adj events = ex-date 09:00 ICT.

plan() covers a seed symbol list in monthly slices (the demo endpoint is
per-symbol); parse() handles any symbol payload the archive hands it.
"""

import json
from datetime import date, datetime

import pandas as pd

from vnq.sources._helpers import adj_frame, bars_frame, month_slices, normalize_exchange
from vnq.sources._types import Raw, Request

URL = "https://api-demo.vietstock.vn/demo/stocktradinghistory"
SYMBOL_EXCHANGE: dict[str, str] = {
    "VNM": "HOSE",
    "HPG": "HOSE",
    "VCB": "HOSE",
    "FPT": "HOSE",
    "E1VFVN30": "HOSE",
}
SYMBOLS: tuple[str, ...] = tuple(SYMBOL_EXCHANGE)


def _first(rec: dict, *keys):
    for key in keys:
        if key in rec and rec[key] not in (None, ""):
            return rec[key]
    return None


def _records(payload) -> list:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "Data", "result", "Result"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def _tar_events(records: list[dict], ticker: str, source: str) -> list[dict]:
    """Derive adj events from TotalAdjustRate steps between consecutive trade dates."""
    series = []
    for rec in records:
        tar = _first(rec, "TotalAdjustRate", "totalAdjustRate", "AdjustRate")
        if tar is None:
            continue
        try:
            series.append((pd.to_datetime(rec["TradingDate"]).date(), float(tar)))
        except (KeyError, TypeError, ValueError):
            continue
    series.sort(key=lambda x: x[0])
    events = []
    for (prev_date, prev_tar), (cur_date, cur_tar) in zip(series, series[1:], strict=False):
        if prev_tar > 0 and cur_tar > 0 and cur_tar != prev_tar and cur_date != prev_date:
            events.append(
                {
                    "ticker": ticker,
                    "ex_date": cur_date,
                    "adj_factor": prev_tar / cur_tar,
                    "source": source,
                }
            )
    return events


class VietstockSource:
    name = "vietstock"

    def plan(self, since: date, now: datetime) -> list[Request]:
        reqs: list[Request] = []
        for slice_from, slice_to in month_slices(since, now):
            for ticker in SYMBOLS:
                reqs.append(
                    Request(
                        source=self.name,
                        url=URL,
                        params={
                            "code": ticker,
                            "FromDate": slice_from.isoformat(),
                            "ToDate": slice_to.isoformat(),
                            "Page": "1",
                            "PageSize": "1000",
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
        records = _records(payload)
        meta_ticker = str(raw.meta.get("ticker") or "").upper()
        meta_exchange = normalize_exchange(raw.meta.get("exchange", ""))
        bar_records = []
        for rec in records:
            if not isinstance(rec, dict):
                continue
            ticker = str(_first(rec, "StockCode", "Symbol", "code", "ticker") or meta_ticker).upper()
            if not ticker:
                continue
            try:
                trade_date = pd.to_datetime(
                    _first(rec, "TradingDate", "Date", "date", "timestamp")
                ).date()
                close = float(_first(rec, "ClosePrice", "LastPrice", "close"))
                volume = float(_first(rec, "TotalVol", "Volume", "volume", "TotalVolume") or 0.0)
            except (TypeError, ValueError):
                continue
            open_ = _first(rec, "OpenPrice", "open")
            high = _first(rec, "HighestPrice", "high")
            low = _first(rec, "LowestPrice", "low")
            value = _first(rec, "TotalVal", "Value", "value_vnd", "TotalValue")
            bar_records.append(
                {
                    "date": trade_date,
                    "ticker": ticker,
                    "open": float(open_) if open_ is not None else close,
                    "high": float(high) if high is not None else close,
                    "low": float(low) if low is not None else close,
                    "close": close,
                    "volume": volume,
                    "value_vnd": float(value) if value is not None else close * volume,
                    "exchange": meta_exchange
                    or normalize_exchange(_first(rec, "Exchange", "Floor", "floor"))
                    or SYMBOL_EXCHANGE.get(ticker, ""),
                    "source": self.name,
                }
            )
        ticker_for_adj = meta_ticker or (bar_records[0]["ticker"] if bar_records else "")
        events = _tar_events(records, ticker_for_adj, self.name) if ticker_for_adj else []
        return {
            "bars_daily": bars_frame(bar_records, raw.fetched_at),
            "adj_factors": adj_frame(events, raw.fetched_at),
        }
