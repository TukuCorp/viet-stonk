"""Backfill a universe of VNDirect tickers into the vnq store.

For each requested code plus E1VFVN30, fetch VNDirect finfo stock_prices in
ranges of at most 6 calendar years overlapping by 20 days with
`q=code:X~date:gte:A~date:lte:B` and size 3000. The API silently caps replies
at 3000 rows, so a reply with 3000 rows is a hard failure (never ingest a
truncated history). Raw payloads are archived via Store.put_raw, parsed with
VndirectSource.parse (bars_daily + adj_factors), combined per ticker before
ingest, and deduplicated (bars on ticker/date/source, events on ticker/ex_date).

Adj events are skipped for tickers that already have Vietstock events in the
store (different sources can date the same action one day apart and would
double count). Delistings are derived for tickers whose last bar is more than
30 calendar days before the newest bar in the whole fetch: effective_date is
the next calendar day after the last bar, known_at that day 09:00 ICT. Rows
with known_at > fetched_at are dropped before ingest.

`--refresh` is the weekly update of a store built this way (see run_refresh).
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from vnq.sources import get_source, live_fetch
from vnq.sources.vndirect import URL, VndirectSource
from vnq.sources._types import Raw, Request
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
ETFS = ("E1VFVN30",)
MAX_RANGE_YEARS = 6
OVERLAP_DAYS = 20
DELIST_GAP_DAYS = 30
DEDUP_KEYS = {
    "bars_daily": ["ticker", "date", "source"],
    "adj_factors": ["ticker", "ex_date"],
    "delistings": ["ticker", "effective_date"],
}
DELISTING_COLUMNS = [
    "ticker", "effective_date", "exchange", "source", "known_at", "fetched_at",
]


class CappedReplyError(RuntimeError):
    """VNDirect returned the size=3000 cap, so the reply is silently truncated."""


def _add_years(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # Feb 29 -> Feb 28
        return day.replace(year=day.year + years, day=28)


def date_ranges(since: date, end: date) -> list[tuple[date, date]]:
    """Inclusive [start, end] ranges of at most 6 years overlapping by 20 days."""
    ranges: list[tuple[date, date]] = []
    start = since
    while start <= end:
        stop = min(_add_years(start, MAX_RANGE_YEARS), end)
        ranges.append((start, stop))
        if stop >= end:
            break
        next_start = stop - timedelta(days=OVERLAP_DAYS)
        if next_start <= start:
            break
        start = next_start
    return ranges


def build_request(code: str, start: date, stop: date) -> Request:
    q = f"code:{code}~date:gte:{start.isoformat()}~date:lte:{stop.isoformat()}"
    return Request(
        source="vndirect",
        url=URL,
        params={"sort": "date:asc", "size": "3000", "q": q},
        meta={"ticker": code, "since": start.isoformat(), "until": stop.isoformat()},
    )


def _payload_rows(raw: Raw) -> list:
    payload = json.loads(raw.content.decode("utf-8"))
    rows = payload.get("data", []) if isinstance(payload, dict) else payload
    return rows if isinstance(rows, list) else []


def _pit_ok(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or len(df) == 0:
        return df
    if not {"known_at", "fetched_at"} <= set(df.columns):
        return df
    return df[pd.to_datetime(df["known_at"]) <= pd.to_datetime(df["fetched_at"])]


def _dedup(df: pd.DataFrame, table: str) -> pd.DataFrame:
    if df is None or len(df) == 0:
        return df
    keys = [k for k in DEDUP_KEYS.get(table, []) if k in df.columns]
    if keys:
        df = df.drop_duplicates(subset=keys, keep="first")
    return df.reset_index(drop=True)


def _existing_vietstock_tickers(store: Store, now: datetime) -> set[str]:
    df = store.as_of(now).read("adj_factors")
    if df is None or len(df) == 0 or "ticker" not in df.columns:
        return set()
    if "source" in df.columns:
        df = df[df["source"].astype(str).str.lower() == "vietstock"]
    return {str(t).upper() for t in df["ticker"]}


def _derive_delistings(
    bars_by_ticker: dict[str, pd.DataFrame], now: datetime
) -> pd.DataFrame:
    newest: date | None = None
    for df in bars_by_ticker.values():
        if df is not None and len(df):
            last = max(pd.to_datetime(df["date"]).dt.date)
            newest = last if newest is None or last > newest else newest
    rows: list[dict] = []
    if newest is not None:
        for ticker, df in bars_by_ticker.items():
            if df is None or len(df) == 0:
                continue
            dates = pd.to_datetime(df["date"]).dt.date
            last_date = max(dates)
            if (newest - last_date).days <= DELIST_GAP_DAYS:
                continue
            effective_date = last_date + timedelta(days=1)
            last_rows = df[dates == last_date]
            exchange = ""
            if "exchange" in last_rows.columns and len(last_rows):
                exchange = str(last_rows.iloc[-1]["exchange"] or "")
            rows.append(
                {
                    "ticker": ticker,
                    "effective_date": effective_date,
                    "exchange": exchange,
                    "source": "vndirect",
                    "known_at": datetime.combine(effective_date, time(9, 0), tzinfo=ICT),
                    "fetched_at": now,
                }
            )
    return pd.DataFrame(rows, columns=DELISTING_COLUMNS)


def run_backfill(
    root: Path,
    codes: list[str],
    since: date,
    workers: int = 3,
    now: datetime | None = None,
    end: date | None = None,
) -> dict:
    """Fetch, parse and ingest `codes` + E1VFVN30. Returns summary counts + failures."""
    now = now or datetime.now(timezone.utc)
    end = end or now.astimezone(ICT).date()
    tickers = list(dict.fromkeys([*codes, *ETFS]))
    store = Store(Path(root))
    source = VndirectSource()
    ranges = date_ranges(since, end)
    requests: list[tuple[str, int, date, date, Request]] = []
    for ticker in tickers:
        for idx, (start, stop) in enumerate(ranges):
            requests.append((ticker, idx, start, stop, build_request(ticker, start, stop)))

    fetched: dict[tuple[str, int], Raw] = {}
    failures: list[str] = []
    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        futures = {
            pool.submit(live_fetch, req): (ticker, idx, start, stop)
            for ticker, idx, start, stop, req in requests
        }
        for fut in as_completed(futures):
            ticker, idx, start, stop = futures[fut]
            try:
                raw = fut.result()
                fetched[(ticker, idx)] = replace(raw, fetched_at=now)
            except Exception as exc:  # isolate per-request failures
                failures.append(
                    f"{ticker} {start}..{stop}: {type(exc).__name__}: {exc}"
                )

    bars_by_ticker: dict[str, pd.DataFrame] = {}
    adj_by_ticker: dict[str, pd.DataFrame] = {}
    capped: list[str] = []
    failed_tickers: set[str] = set()
    # A ticker with any missing range is failed: never ingest partial history.
    for ticker in tickers:
        if any((ticker, idx) not in fetched for idx in range(len(ranges))):
            failed_tickers.add(ticker)
    for ticker in tickers:
        if ticker in failed_tickers:
            continue
        raw_list = [fetched[(ticker, idx)] for idx in range(len(ranges))]
        for raw in raw_list:
            store.put_raw(raw)
        chunks_bars: list[pd.DataFrame] = []
        chunks_adj: list[pd.DataFrame] = []
        ticker_ok = True
        for idx, raw in enumerate(raw_list):
            try:
                rows = _payload_rows(raw)
            except Exception as exc:
                failures.append(
                    f"{ticker} {ranges[idx][0]}..{ranges[idx][1]}: bad payload "
                    f"{type(exc).__name__}: {exc}"
                )
                ticker_ok = False
                break
            if len(rows) >= 3000:
                msg = (
                    f"{ticker} range {ranges[idx][0]}..{ranges[idx][1]} returned "
                    f"{len(rows)} rows (VNDirect size=3000 cap; reply truncated)"
                )
                capped.append(msg)
                failures.append(f"CAP {msg}")
                ticker_ok = False
                break
            try:
                parsed = source.parse(raw)
            except Exception as exc:
                failures.append(
                    f"{ticker} {ranges[idx][0]}..{ranges[idx][1]}: parse "
                    f"{type(exc).__name__}: {exc}"
                )
                ticker_ok = False
                break
            bars = parsed.get("bars_daily")
            if bars is not None and len(bars):
                if "ticker" in bars.columns:
                    bars = bars[bars["ticker"].astype(str).str.upper() == ticker]
                if len(bars):
                    chunks_bars.append(bars)
            adj = parsed.get("adj_factors")
            if adj is not None and len(adj):
                if "ticker" in adj.columns:
                    adj = adj[adj["ticker"].astype(str).str.upper() == ticker]
                if len(adj):
                    chunks_adj.append(adj)
        if not ticker_ok:
            continue
        if chunks_bars:
            bars_df = _dedup(pd.concat(chunks_bars, ignore_index=True), "bars_daily")
            bars_df = bars_df.sort_values(
                by=["ticker", "date"], kind="stable"
            ).reset_index(drop=True)
            bars_by_ticker[ticker] = bars_df
        if chunks_adj:
            adj_by_ticker[ticker] = _dedup(
                pd.concat(chunks_adj, ignore_index=True), "adj_factors"
            )

    newest = None
    for df in bars_by_ticker.values():
        if len(df):
            last = max(pd.to_datetime(df["date"]).dt.date)
            newest = last if newest is None or last > newest else newest
    delistings = _derive_delistings(bars_by_ticker, now)

    # One ingest per table: per-ticker parts would leave thousands of parquet files.
    existing_vietstock = _existing_vietstock_tickers(store, now)
    tables = {
        "bars_daily": list(bars_by_ticker.values()),
        "adj_factors": [df for t, df in adj_by_ticker.items() if t not in existing_vietstock],
        "delistings": [delistings],
    }
    counts = {}
    for table, parts in tables.items():
        parts = [p for p in parts if p is not None and len(p)]
        rows = _pit_ok(pd.concat(parts, ignore_index=True)) if parts else None
        counts[table] = store.ingest(table, rows) if rows is not None and len(rows) else 0

    print(
        f"totals: bars_daily={counts['bars_daily']} adj_factors={counts['adj_factors']} "
        f"delistings={counts['delistings']} failures={len(failures)} newest_bar={newest}"
    )
    for failure in failures:
        print(f"FAIL {failure}")
    if capped:
        raise CappedReplyError("; ".join(capped))
    return {"counts": counts, "failures": failures, "newest": newest}


def _latest_session(now: datetime, fetch) -> list[dict]:
    """Every HOSE/HNX row of the newest session with data (looks back at most 15 days)."""
    today = now.astimezone(ICT).date()
    for back in range(15):
        day = today - timedelta(days=back)
        rows: list[dict] = []
        for floor in ("HOSE", "HNX"):
            query = f"date:{day.isoformat()}~floor:{floor}"
            rows += _payload_rows(fetch(Request(
                source="vndirect", url=URL, params={"sort": "code:asc", "size": "3000", "q": query}, meta={"floor": floor}
            )))
        if rows:
            return rows
    raise RuntimeError(f"VNDirect has no HOSE/HNX session in the 15 days to {today}")


def _changed(new: pd.DataFrame, stored: pd.DataFrame, keys: list[str], values: list[str], tol: float) -> pd.DataFrame:
    """Rows of `new` that are not stored yet, or whose values moved by more than `tol` (relative)."""
    if not len(new) or not len(stored):
        return new
    old = new[keys].merge(stored[keys + values].drop_duplicates(keys), on=keys, how="left")
    same = np.isclose(new[values].to_numpy(float), old[values].to_numpy(float), rtol=tol, atol=0.0).all(axis=1)
    return new[~same]


def run_refresh(root: Path, workers: int = 3, now: datetime | None = None) -> dict:
    """Bring a backfilled store up to date: new sessions, splits, new names, delistings, VN-Index.

    Listed names are fetched together from 60 days back, or from before the newest stored
    session if that is older, so missed weeks leave no hole. Names the store has never seen
    get their full history. A name silent for more than 30 days is recorded as delisted from
    the day we see it, never back-dated, so weeks already replayed do not change.
    """
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(ICT).date()
    store = Store(Path(root))
    view = store.as_of(now)
    bars, gone = view.read("bars_daily"), set()
    if not len(bars):
        raise ValueError(f"{root} has no bars yet: run the full backfill first")
    if len(delisted := view.read("delistings")):
        gone = set(delisted["ticker"])
    shares = bars[bars["source"] == "vndirect"]
    start = min(today - timedelta(days=60), max(shares["date"]) - timedelta(days=OVERLAP_DAYS))

    listed = {str(r["code"]).upper() for r in _latest_session(now, live_fetch) if r.get("type", "STOCK") == "STOCK"}
    known = sorted(set(shares["ticker"]) - (gone - listed))
    size = max(1, min(30, 2500 // len(pd.bdate_range(start, today))))
    vndirect = VndirectSource()
    # One job is all or nothing: a new name with half its history would never be completed.
    jobs = [(vndirect, known[i:i + size], [build_request(",".join(known[i:i + size]), start, today)])
            for i in range(0, len(known), size)]
    jobs += [(vndirect, [code], [build_request(code, *span) for span in date_ranges(date(2015, 1, 1), today)])
             for code in sorted(listed - set(shares["ticker"]))]
    index = [r for r in get_source("cafef").plan(start, now) if r.meta["ticker"] == "VNINDEX"]
    jobs.append((get_source("cafef"), [], index))

    def run_job(job):
        source, _, requests = job
        raws = [replace(live_fetch(r), fetched_at=now) for r in requests]
        if source is vndirect and any(len(_payload_rows(raw)) >= 3000 for raw in raws):
            raise CappedReplyError("reply hit the 3000-row cap, so it is truncated")
        return raws, [source.parse(raw) for raw in raws]

    parts: dict[str, list[pd.DataFrame]] = {"bars_daily": [], "adj_factors": []}
    failures: list[str] = []
    fetched: set[str] = set()
    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        futures = {pool.submit(run_job, job): job for job in jobs}
        for future in as_completed(futures):
            source, codes, _ = futures[future]
            try:
                raws, tables = future.result()
            except Exception as exc:  # one failed job must not stop the others
                failures.append(f"{source.name} {','.join(codes[:3])}: {type(exc).__name__}: {exc}")
                continue
            fetched |= set(codes)
            for raw in raws:
                store.put_raw(raw)
            for table in tables:
                for name, rows in table.items():
                    parts[name].append(rows)

    counts = {}
    values = {"bars_daily": ["open", "high", "low", "close", "volume", "value_vnd"], "adj_factors": ["adj_factor"]}
    for table, tol in (("bars_daily", 1e-9), ("adj_factors", 0.005)):  # a factor wobbles with adClose rounding
        rows = [p for p in parts[table] if len(p)]
        fresh = _dedup(_pit_ok(pd.concat(rows, ignore_index=True)), table) if rows else pd.DataFrame()
        fresh = _changed(fresh, bars if table == "bars_daily" else view.read(table), DEDUP_KEYS[table], values[table], tol)
        counts[table] = store.ingest(table, fresh) if len(fresh) else 0

    shares = view.read("bars_daily")
    shares = shares[shares["source"] == "vndirect"].sort_values("date", kind="stable")
    last = shares.drop_duplicates("ticker", keep="last").set_index("ticker")
    newest = max(last["date"])
    quiet = [t for t in sorted(fetched - gone) if t in last.index and (newest - last.at[t, "date"]).days > DELIST_GAP_DAYS]
    counts["delistings"] = store.ingest("delistings", pd.DataFrame([
        {"ticker": t, "effective_date": newest, "exchange": last.at[t, "exchange"], "source": "vndirect",
         "known_at": now, "fetched_at": now} for t in quiet
    ])) if quiet else 0

    print(f"refresh: {counts} newest_session={newest} failures={len(failures)}")
    for failure in failures:
        print(f"FAIL {failure}")
    return {"counts": counts, "failures": failures, "newest": newest}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Backfill universe bars/events from VNDirect")
    parser.add_argument("--root", default="data/honest", help="store root (default: data/honest)")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--refresh", action="store_true", help="weekly update of an existing store")
    what.add_argument("--codes", help="JSON list of ticker codes, or a .json file holding one")
    parser.add_argument("--since", default="2015-01-01", help="first date (default: 2015-01-01)")
    parser.add_argument("--workers", type=int, default=3, help="fetch workers (default: 3)")
    args = parser.parse_args(argv)
    if args.refresh:
        return args
    try:
        codes = json.loads(Path(args.codes).read_text("utf-8") if args.codes.endswith(".json") else args.codes)
    except json.JSONDecodeError as exc:
        parser.error(f"--codes must be a JSON list: {exc}")
    if not isinstance(codes, list) or not all(isinstance(c, str) and c.strip() for c in codes):
        parser.error("--codes must be a JSON list of non-empty ticker strings")
    args.codes = [c.strip().upper() for c in codes]
    try:
        args.since = date.fromisoformat(args.since)
    except ValueError:
        parser.error("--since must be YYYY-MM-DD")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.refresh:
        return 1 if run_refresh(Path(args.root), args.workers)["failures"] else 0
    result = run_backfill(
        root=Path(args.root),
        codes=args.codes,
        since=args.since,
        workers=args.workers,
    )
    return 0 if not result["failures"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
