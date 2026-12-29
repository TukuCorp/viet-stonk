"""Weekly archiver (P0): plan -> fetch -> put_raw -> parse -> ingest per source.

One source (or request) failing is recorded in ArchiveReport.failures and never
stops the others. A source that stores no rows at all has failed too, even if every
request "succeeded", and so has one whose newest row is over two weeks old (a frozen
feed). An optional request the server does not have is not a failure. The clock (`now`)
and the fetch function are injected, so the full job runs in tests against RecordedFetcher. `fetched_at` stamped on stored
rows is the injected `now`.
"""

import dataclasses
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING

from vnq.sources._http import live_fetch
from vnq.sources._types import NotFound, Raw, Request

if TYPE_CHECKING:  # typing only; keeps the runtime import graph downward-only
    from vnq.sources import Source
    from vnq.store import Store

DEFAULT_SINCE_DAYS = 35  # covers the previous month-end NAV slice on a weekly run
MAX_AGE_DAYS = 14  # Tet closes the market for up to nine days
MOVES_WEEKLY = {"fund_nav", "news", "filings"}


@dataclass
class ArchiveReport:
    now: datetime
    since: date
    rows_per_source: dict[str, int] = field(default_factory=dict)
    failures: dict[str, str] = field(default_factory=dict)
    requests_per_source: dict[str, int] = field(default_factory=dict)

    @property
    def total_rows(self) -> int:
        return sum(self.rows_per_source.values())

    @property
    def ok(self) -> bool:
        return not self.failures


def run(
    store: "Store",
    sources: Sequence["Source"],
    now: datetime,
    fetch: Callable[[Request], Raw] = live_fetch,
    since: date | None = None,
) -> ArchiveReport:
    since_date = since if since is not None else now.date() - timedelta(days=DEFAULT_SINCE_DAYS)
    report = ArchiveReport(now=now, since=since_date)
    for source in sources:
        name = getattr(source, "name", "<unnamed>")
        report.rows_per_source[name] = 0
        try:
            requests = source.plan(since_date, now)
        except Exception as exc:  # plan failure: isolate this source, keep going
            report.failures[name] = f"plan: {type(exc).__name__}: {exc}"
            continue
        report.requests_per_source[name] = len(requests)
        errors: list[str] = []
        newest: list[datetime] = []
        for req in requests:
            try:
                fetched = fetch(req)
                raw = dataclasses.replace(fetched, fetched_at=now)
                ref = store.put_raw(raw)
                tables = source.parse(raw)
                for table, df in tables.items():
                    if df is None:
                        continue
                    frame = df.copy()
                    if "fetched_at" not in frame.columns:
                        frame["fetched_at"] = now
                    report.rows_per_source[name] += store.ingest(table, frame, ref)
                    if table in MOVES_WEEKLY and len(frame):
                        newest.append(frame["known_at"].max())
            except Exception as exc:  # per-request isolation within the source
                if not (req.optional and isinstance(exc, NotFound)):
                    errors.append(f"{req.url}: {type(exc).__name__}: {exc}")
        if not errors and report.rows_per_source[name] == 0:
            errors.append(f"no rows from {len(requests)} request(s)")
        if newest and now - max(newest) > timedelta(days=MAX_AGE_DAYS):
            errors.append(f"newest row is from {max(newest):%Y-%m-%d}: the feed has stopped")
        if errors:
            report.failures[name] = "; ".join(errors)
    return report
