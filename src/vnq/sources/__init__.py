"""vnq.sources: external data behind a pure plan/parse seam over HTTP.

`plan(since, now)` and `parse(raw)` are pure; all network I/O sits in
`vnq.sources._http` (live_fetch + RecordedFetcher adapters). Sources never
import vnq.store: the archive moves their output into the store.
"""

from datetime import date, datetime
from typing import Protocol, runtime_checkable

import pandas as pd

from vnq.sources._http import RecordedFetcher, live_fetch
from vnq.sources._types import NotFound, Raw, Request, TableName
from vnq.sources.cafef import CafefSource
from vnq.sources.cafef_delisted import CafefDelistedSource
from vnq.sources.dragon import DragonSource
from vnq.sources.fmarket import FmarketSource
from vnq.sources.ssc_filings import SscFilingsSource
from vnq.sources.vietstock import VietstockSource
from vnq.sources.vinacapital import VinacapitalSource
from vnq.sources.vndirect import VndirectSource
from vnq.sources.vndirect_filings import VndirectFilingsSource
from vnq.sources.vnexpress_rss import VnexpressRssSource

__all__ = [
    "ARCHIVE_SOURCES",
    "SOURCES",
    "NotFound",
    "Raw",
    "RecordedFetcher",
    "Request",
    "Source",
    "TableName",
    "get_source",
    "live_fetch",
]


@runtime_checkable
class Source(Protocol):
    name: str

    def plan(self, since: date, now: datetime) -> list[Request]:
        """Pure: which requests to make for [since, now]."""
        ...

    def parse(self, raw: Raw) -> dict[TableName, pd.DataFrame]:
        """Pure: raw payload -> normalized tables (sets known_at per design section 4)."""
        ...


SOURCES: tuple[Source, ...] = (
    FmarketSource(),
    VinacapitalSource(),
    VnexpressRssSource(),
    VndirectFilingsSource(),
    DragonSource(),
    VietstockSource(),
    CafefSource(),
    CafefDelistedSource(),
    VndirectSource(),
    SscFilingsSource(),
)


# What the weekly `vnq archive` fetches by default. Share prices come only from
# `scripts/backfill_universe.py --refresh`: Vietstock and CafeF outrank VNDirect on read
# and have gaps, and VNDirect's day sweep cannot see splits.
# Left out because a job that always fails hides real failures: the SSC portal (no DNS record)
# and Dragon (its feed froze on 25 March 2026; Fmarket covers its main funds).
ARCHIVE_SOURCES: tuple[Source, ...] = SOURCES[:4]


def get_source(name: str) -> Source:
    for source in SOURCES:
        if source.name == name:
            return source
    raise KeyError(f"unknown source {name!r}: expected one of {[s.name for s in SOURCES]}")
