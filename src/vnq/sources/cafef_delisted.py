"""CafeF delisted HOSE/HNX tickers -> bars_daily + delistings (DEC-009 survivorship stitching).

Same PriceHistory.ashx endpoint and payload shape as vnq.sources.cafef
(cafef.vn host, US MM/DD/YYYY dates, PageSize cap 30; live-verified 2026-12-06).
Date-filtered queries return a delisted ticker's history for the requested
window (e.g. ROS Jan 2022: 19 rows) even when the no-date trailing query
returns 0 rows. DELISTED_EXCHANGE is a seed list of HOSE delistings to be
extended from CafeF's delisted pages in the bulk pull; parse() handles any
delisted symbol payload. A delistings row is emitted when the effective date
is known (raw.meta delisting_date/effective_date or a payload delistingDate
field). known_at: bars = trade date 15:00 ICT, delistings = effective date
(00:00 ICT).
"""

import json
from datetime import date, datetime

import pandas as pd

from vnq.sources._helpers import delistings_frame, month_slices
from vnq.sources._types import Raw, Request
from vnq.sources.cafef import PAGE_SIZE, URL, extract_rows, rows_to_bars

DELISTED_EXCHANGE: dict[str, str] = {"BCG": "HOSE", "TCD": "HOSE", "ROS": "HOSE"}
SYMBOLS: tuple[str, ...] = tuple(DELISTED_EXCHANGE)


class CafefDelistedSource:
    name = "cafef_delisted"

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
                            "exchange": DELISTED_EXCHANGE[ticker],
                            "fromDate": slice_from.isoformat(),
                            "toDate": slice_to.isoformat(),
                        },
                    )
                )
        return reqs

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        ticker = str(raw.meta.get("ticker") or "").upper()
        exchange = str(raw.meta.get("exchange") or DELISTED_EXCHANGE.get(ticker, ""))
        rows = extract_rows(payload)
        bars = (
            rows_to_bars(rows, ticker=ticker, exchange=exchange, source_name=self.name, fetched_at=raw.fetched_at)
            if ticker
            else rows_to_bars([], ticker=ticker, exchange=exchange, source_name=self.name, fetched_at=raw.fetched_at)
        )
        delisting_records = []
        raw_date = (
            raw.meta.get("delisting_date")
            or raw.meta.get("effective_date")
            or (payload.get("delistingDate") if isinstance(payload, dict) else None)
            or (payload.get("effectiveDate") if isinstance(payload, dict) else None)
        )
        if ticker and raw_date:
            effective = pd.to_datetime(str(raw_date)).date()
            delisting_records.append(
                {
                    "ticker": ticker,
                    "effective_date": effective,
                    "exchange": exchange,
                    "source": self.name,
                }
            )
        return {
            "bars_daily": bars,
            "delistings": delistings_frame(delisting_records, raw.fetched_at),
        }
