"""Weekly archiver (P0): plan -> fetch -> put_raw -> parse -> ingest per source.

One source (or request) failing is recorded in ArchiveReport.failures and never
stops the others. A source that stores no rows at all has failed too, even if every
request "succeeded", and so has one whose newest row is over two weeks old (a frozen
feed). An optional request the server does not have is not a failure. The clock (`now`)
and the fetch function are injected, so the full job runs in tests against RecordedFetcher. `fetched_at` stamped on stored
rows is the injected `now`.
"""

import calendar
import dataclasses
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING

import pandas as pd

from vnq.sources._http import live_fetch
from vnq.sources._helpers import ICT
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


_SAME_FILING = ["url", "known_at", "ticker", "title"]


def load_filings(store: "Store", source: "Source", since: date, until: date, now: datetime, fetch=live_fetch) -> tuple[int, list[str]]:
    """Store every filing printed from `since` to `until` that the store lacks; returns rows added and failed days.

    Safe to repeat: a second run adds nothing, and fills the days that failed in the first.
    """
    held = store.as_of(now).read_all("filings")
    seen = set(held[_SAME_FILING].itertuples(index=False, name=None)) if len(held) else set()
    added, failures = 0, []
    requests = source.plan(since, datetime.combine(until, datetime.max.time(), tzinfo=ICT))
    for month in sorted({req.fixture[:7] for req in requests}):  # one file per month, not one per day
        days = []
        for req in (r for r in requests if r.fixture[:7] == month):
            try:
                raw = dataclasses.replace(fetch(req), fetched_at=now)
                rows = source.parse(raw)["filings"]
                ref = store.put_raw(raw)
                days.append(rows.assign(src_sha256=ref.sha256, src_source=ref.source))
            except Exception as exc:  # one bad day must not lose the others
                failures.append(f"{req.fixture[:10]}: {type(exc).__name__}: {exc}")
        rows = pd.concat([d for d in days if len(d)], ignore_index=True) if any(len(d) for d in days) else pd.DataFrame()
        if len(rows):
            utc = rows.assign(known_at=rows["known_at"].dt.tz_convert("UTC"))
            keys = list(utc[_SAME_FILING].itertuples(index=False, name=None))
            fresh = rows[[key not in seen for key in keys]].drop_duplicates(_SAME_FILING)
            added += store.ingest("filings", fresh) if len(fresh) else 0
            seen.update(keys)
    return added, failures


def describe_filings(store: "Store", since: date, until: date, now: datetime) -> list[str]:
    """Counts per month and exchange, missing weekdays, duplicates and odd times, as lines to print."""
    rows = store.as_of(now).read("filings")
    if rows.empty:
        return ["no filings in the store"]
    at = pd.to_datetime(rows["published_at"], utc=True).dt.tz_convert(ICT)  # the store hands it back in UTC
    rows = rows.assign(at=at, day=at.dt.date)[(at.dt.date >= since) & (at.dt.date <= until)]
    out = pd.crosstab(rows["at"].dt.strftime("%Y-%m"), rows["exchange"], margins=True, margins_name="total")
    lines = [*out.rename_axis(index="month", columns=None).to_string().splitlines()]
    weekdays = [d.date() for d in pd.bdate_range(since, until)]
    for exchange in ("HOSE", "HNX", "UPCOM"):
        quiet = sorted(set(weekdays) - set(rows.loc[rows["exchange"] == exchange, "day"]))
        lines.append(f"{exchange}: {len(quiet)} weekdays without a filing: {', '.join(map(str, quiet)) or 'none'}")
    twice = rows.duplicated(["ticker", "title", "at"], keep=False) & (rows["ticker"] != "")
    clock = rows["at"].dt.strftime("%H:%M:%S")
    lines.append(f"same ticker, title and minute under two links: {int(twice.sum())} rows")
    lines.append(f"no ticker: {int((rows['ticker'] == '').sum())}; no time given (known at the end of the day): {int((clock == '00:00:00').sum())}")
    lines.append(f"printed before 06:00 or after 22:00: {int(((clock < '06:00:00') & (clock != '00:00:00') | (clock >= '22:00:00')).sum())}; "
                 f"at a weekend: {int((rows['at'].dt.weekday >= calendar.SATURDAY).sum())}")
    return lines
