"""Fmarket fund NAV history (POST /res/product/get-nav-history).

Quirk (verified live 2026-12-06): narrow monthly windows return a single row shifted
far into the past, while a wide window returns the full history. Per the design,
plan() therefore emits monthly slices and the archive keeps *every* slice; parse()
must not window-filter rows, and the store's PIT dedup collapses restated copies.
known_at = NAV date + 1 business day, 09:00 ICT.
"""

import calendar
import json
from datetime import date, datetime

import pandas as pd

from vnq.sources._helpers import fund_nav_frame
from vnq.sources._types import Raw, Request

URL = "https://api.fmarket.vn/res/product/get-nav-history"
PRODUCTS: dict[str, int] = {"VEOF": 20, "VESAF": 23, "VMEEF": 68, "DCDS": 28, "DCDE": 25}


def _month_end(d: date) -> date:
    return date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


class FmarketSource:
    name = "fmarket"

    def plan(self, since: date, now: datetime) -> list[Request]:
        reqs: list[Request] = []
        cursor = date(since.year, since.month, 1)
        last_month = date(now.year, now.month, 1)
        while cursor <= last_month:
            slice_from = max(since, cursor)
            slice_to = min(now.date(), _month_end(cursor))
            for fund, pid in PRODUCTS.items():
                body = json.dumps(
                    {"productId": pid, "fromDate": slice_from.isoformat(), "toDate": slice_to.isoformat()}
                ).encode("utf-8")
                reqs.append(
                    Request(
                        source=self.name,
                        url=URL,
                        method="POST",
                        body=body,
                        headers={"Content-Type": "application/json"},
                        fixture=f"{fund.lower()}_{cursor:%Y-%m}.json",
                        meta={
                            "fund": fund,
                            "productId": pid,
                            "fromDate": slice_from.isoformat(),
                            "toDate": slice_to.isoformat(),
                        },
                    )
                )
            cursor = date(cursor.year + (cursor.month == 12), cursor.month % 12 + 1, 1)
        return reqs

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        fund = payload.get("fund") or raw.meta.get("fund")
        if not fund:
            raise ValueError("fmarket parse: fund code unknown (no payload fund, no raw.meta fund)")
        data = payload.get("data") or []
        rows: list[tuple[str, date, float]] = []
        for rec in data:
            nav_date = pd.to_datetime(rec["navDate"]).date()
            rows.append((str(fund), nav_date, float(rec["nav"])))
        return {"fund_nav": fund_nav_frame(rows, raw.fetched_at)}
