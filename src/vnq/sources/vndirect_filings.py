"""Exchange disclosures (HOSE, HNX, UPCOM, VSD) from VNDirect's news API -> filings.

One request per calendar day: companies also file at weekends. Checked live 2026-12-29:
history starts in January 2024, a busy day has about 600 notices, and a request for 5,000
rows is answered in full. A day that comes back cut short raises instead of passing as whole.

known_at = the publish time, ICT. A few notices carry 00:00:00, which means no time was
given, so they count as known only at the end of that day. A notice not yet known when it
was fetched is left out; the next weekly run picks it up.
"""

import json
from datetime import date, datetime, timedelta

import pandas as pd

from vnq.sources._helpers import ICT
from vnq.sources._types import Raw, Request

URL = "https://api-finfo.vndirect.com.vn/v4/news"
PAGE_SIZE = 5000
COLUMNS = ["ticker", "exchange", "title", "org", "excerpt", "url", "published_at", "known_at", "fetched_at"]


class VndirectFilingsSource:
    name = "vndirect_filings"

    def plan(self, since: date, now: datetime) -> list[Request]:
        days = (now.astimezone(ICT).date() - since).days
        return [
            Request(
                source=self.name, url=URL, fixture=f"{day}.json",
                params={"q": f"newsGroup:disclosure~newsDate:{day}", "size": str(PAGE_SIZE)},
            )
            for day in (since + timedelta(days=n) for n in range(days + 1))
        ]

    def parse(self, raw: Raw) -> dict[str, pd.DataFrame]:
        payload = json.loads(raw.content.decode("utf-8"))
        notices, total = payload["data"], payload["totalElements"]
        if len(notices) < total:
            raise ValueError(f"got {len(notices)} of {total} notices")
        records = []
        for notice in notices:
            published = datetime.fromisoformat(f"{notice['newsDate']}T{notice['newsTime']}").replace(tzinfo=ICT)
            timed = notice["newsTime"] != "00:00:00"
            known = published if timed else published + timedelta(days=1, seconds=-1)
            if known > raw.fetched_at:
                continue
            records.append({
                "ticker": (notice["tagCodes"] or "").upper(), "exchange": notice["newsSource"],
                "title": notice["newsTitle"], "org": "", "excerpt": notice["newsType"],
                "url": notice["dstockUrl"],  # newsUrl is sometimes empty
                "published_at": published, "known_at": known, "fetched_at": raw.fetched_at,
            })
        df = pd.DataFrame(records, columns=COLUMNS)
        for col in ("published_at", "known_at", "fetched_at"):
            df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert(ICT)
        return {"filings": df.sort_values("published_at", kind="stable").reset_index(drop=True)}
