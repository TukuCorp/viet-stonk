"""Commands that fill, restore and count the store: `filings`, `filing-types`, `archive`, `restore`."""

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

from vnq import archive, filing_types
from vnq.backup import backup as _backup
from vnq.backup import restore as _restore
from vnq.cli._args import DEFAULT_ROOT, ICT, _date_arg
from vnq.sources import ARCHIVE_SOURCES, get_source
from vnq.store import Store


def _cmd_archive(args: argparse.Namespace) -> int:
    now = datetime.now(timezone.utc)
    if args.sources:
        names = [n.strip() for n in args.sources.split(",") if n.strip()]
        try:
            sources = [get_source(n) for n in names]
        except KeyError as exc:
            print(f"error: {exc}")
            return 2
    else:
        sources = list(ARCHIVE_SOURCES)

    if args.dry_run:
        since_date = now.date() - timedelta(days=archive.DEFAULT_SINCE_DAYS)
        for source in sources:
            reqs = source.plan(since_date, now)
            print(f"{source.name}: {len(reqs)} request(s) since {since_date.isoformat()}")
            for req in reqs[:3]:
                print(f"  {req.method} {req.url}")
        return 0

    store = Store(Path(args.root))
    report = archive.run(store, sources, now)
    for name, rows in report.rows_per_source.items():
        print(f"{name}: {rows} row(s) ingested")
    for name, message in report.failures.items():
        print(f"{name}: FAILED {message}")
    print(f"total: {report.total_rows} row(s), {len(report.failures)} failure(s)")

    if args.backup_drive:
        backup_path = _backup(store.root, Path(args.backup_drive), datetime.now(timezone.utc))
        print(f"backup written: {backup_path}" if backup_path else "backup: no new files")

    return 1 if report.failures else 0


def _cmd_filing_types(args: argparse.Namespace) -> int:
    held = Store(Path(args.root)).as_of(datetime.now(timezone.utc)).read("filings")
    rows = filing_types.sort_filings(held, args.since, args.until) if len(held) else held
    if rows.empty:
        print(f"error: no filings from {args.since} to {args.until} in {args.root}")
        return 2
    print("\n".join(filing_types.describe(rows)))
    return 0


def _cmd_filings_load(args: argparse.Namespace) -> int:
    now, store = datetime.now(timezone.utc), Store(Path(args.root))
    if args.until < args.since or args.until >= now.astimezone(ICT).date():
        print(f"error: --until must be a past day, on or after {args.since}")
        return 2
    added, failures = archive.load_filings(store, get_source("vndirect_filings"), args.since, args.until, now)
    print("\n".join(archive.describe_filings(store, args.since, args.until, now)))
    for failure in failures:
        print(f"FAILED {failure}")
    print(f"added {added} filing(s), {len(failures)} day(s) failed{': run the same command again' if failures else ''}")
    return 1 if failures else 0


def _cmd_restore(args: argparse.Namespace) -> int:
    try:
        rows = _restore(args.source, args.to)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    for table, count in rows.items():
        print(f"{table}: {count} row(s)")
    print(f"restored: {args.to.resolve()}")
    return 0


def register(sub) -> None:
    p_filings = sub.add_parser("filings", help="load past company filings; safe to repeat")
    p_filings.add_argument("--since", required=True, type=_date_arg, help="first day, YYYY-MM-DD; the feed starts in January 2024")
    p_filings.add_argument("--until", required=True, type=_date_arg, help="last day, YYYY-MM-DD")
    p_filings.add_argument("--root", default=DEFAULT_ROOT, help="store to load into")
    p_filings.set_defaults(func=_cmd_filings_load)

    p_types = sub.add_parser("filing-types", help="count the filings in the store by type, from their titles alone")
    p_types.add_argument("--since", required=True, type=_date_arg, help="first day, YYYY-MM-DD")
    p_types.add_argument("--until", required=True, type=_date_arg, help="last day, YYYY-MM-DD")
    p_types.add_argument("--root", default=DEFAULT_ROOT, help="store to read")
    p_types.set_defaults(func=_cmd_filing_types)

    p_archive = sub.add_parser("archive", help="fetch fund NAVs, news and filings into the store (weekly job)")
    p_archive.add_argument("--root", default=DEFAULT_ROOT, help=f"store root directory (default: {DEFAULT_ROOT})")
    p_archive.add_argument("--sources", default=None, help="comma-separated source names")
    p_archive.add_argument("--dry-run", action="store_true", help="print planned requests only")
    p_archive.add_argument("--backup-drive", default=None, help="optional folder for the weekly backup zip")
    p_archive.set_defaults(func=_cmd_archive)

    p_restore = sub.add_parser("restore", help="rebuild a store from the weekly backup zips")
    p_restore.add_argument("--from", dest="source", required=True, type=Path, help="folder holding every vnq-raw-*.zip")
    p_restore.add_argument("--to", required=True, type=Path, help="new folder for the restored store")
    p_restore.set_defaults(func=_cmd_restore)
