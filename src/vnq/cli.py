"""Console entry point: `vnq archive` (P0), `vnq trial` and `vnq g0` (P4)."""

import argparse
import json
import shutil
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from vnq import archive
from vnq import g0 as _g0
from vnq import trials as _trials
from vnq.market import Market
from vnq.sources import SOURCES, get_source
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")


def _backup_raw(root: Path, dest: Path, now: datetime) -> Path:
    raw_dir = root / "raw"
    dest.mkdir(parents=True, exist_ok=True)
    archive_base = dest / f"vnq-raw-{now:%Y%m%d-%H%M%S}"
    if not raw_dir.is_dir():
        raise FileNotFoundError(f"nothing to back up: {raw_dir} does not exist")
    return Path(shutil.make_archive(str(archive_base), "zip", root_dir=raw_dir))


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
        sources = list(SOURCES)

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
        backup_path = _backup_raw(store.root, Path(args.backup_drive), now)
        print(f"backup written: {backup_path}")

    return 1 if report.failures else 0


def _date_arg(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected YYYY-MM-DD, got {value!r}") from exc


def _params_arg(value: str) -> dict:
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError) as exc:
        raise argparse.ArgumentTypeError(f"--params must be a JSON object: {exc}") from exc
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError("--params must be a JSON object")
    return parsed


def _print_trial(result) -> None:
    config = result.config
    print(f"strategy: {config.strategy}")
    print(f"window: {config.start.isoformat()} to {config.end.isoformat()} cost={config.cost}")
    print(f"cagr: {result.cagr:.6f}")
    print(f"sharpe: {result.sharpe:.6f}")
    print(f"mdd: {result.mdd:.6f}")
    print(f"turnover: {result.turnover:.6f}")
    print(f"touches_oos: {result.touches_oos}")
    if result.touches_oos:
        print(
            "WARNING: touches_oos=True — this window touches 2025-01-01 or later "
            "(DEC-007); the row is recorded in the trial log."
        )


def _cmd_trial(args: argparse.Namespace) -> int:
    store = Store(Path(args.root))
    config = _trials.TrialConfig(
        strategy=args.strategy,
        params=args.params,
        start=args.start,
        end=args.end,
        cost=args.cost,
    )
    try:
        result = _trials.run(config, store, trials_path=Path(args.trials_path))
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    _print_trial(result)
    return 0


def _cmd_g0(args: argparse.Namespace) -> int:
    if args.cost != "ssi":
        print(
            f"warning: G0 requires SSI costs (DEC-013); got --cost {args.cost!r} "
            f"and continuing with {args.cost!r}"
        )
    store = Store(Path(args.root))
    trials_path = Path(args.trials_path)
    try:
        is_result = _trials.run(
            _trials.TrialConfig(
                strategy=args.strategy, params=args.params,
                start=args.is_start, end=args.is_end, cost=args.cost,
            ),
            store,
            trials_path=trials_path,
        )
        oos_result = _trials.run(
            _trials.TrialConfig(
                strategy=args.strategy, params=args.params,
                start=args.oos_start, end=args.oos_end, cost=args.cost,
            ),
            store,
            trials_path=trials_path,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    history = _trials.history(trials_path)
    # Post-hoc G0 evaluation: fund_nav carries known_at = nav_date + 1bd 09:00 ICT,
    # so advance as_of past weekend/holiday lag; blend/series still slice strictly to [start, end].
    eval_as_of = datetime.combine(args.oos_end + timedelta(days=5), time(15, 0), tzinfo=ICT)
    market = Market(store.as_of(eval_as_of))
    verdict = _g0.verdict(
        oos_result, is_result, history, market,
        random_n=args.random_n, random_seed=args.seed,
    )
    report = _g0.format_report(verdict)
    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(report, encoding="utf-8")
        print(f"report written: {report_path}")
    print(f"G0 verdict: {'PASS' if verdict.passed else 'FAIL'}")
    for criterion in verdict.criteria:
        status = "pass" if criterion.passed else "FAIL"
        print(
            f"  {criterion.name}: {status} "
            f"value={criterion.value:.6g} threshold={criterion.threshold:.6g}"
        )
    print(f"n_trials: {verdict.n_trials} dsr: {verdict.dsr:.6g} pbo: {verdict.pbo:.6g}")
    return 0 if verdict.passed else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vnq", description="vnq point-in-time VN quant system")
    sub = parser.add_subparsers(dest="command", required=True)

    p_archive = sub.add_parser("archive", help="fetch all sources into the store (weekly job)")
    p_archive.add_argument("--root", default="data", help="store root directory (default: data)")
    p_archive.add_argument(
        "--sources",
        default=None,
        help="comma-separated source names to run (default: all registered sources)",
    )
    p_archive.add_argument(
        "--dry-run", action="store_true", help="print planned requests without fetching or writing"
    )
    p_archive.add_argument(
        "--backup-drive",
        default=None,
        help="optional directory: after a successful run, zip data/raw there",
    )
    p_archive.set_defaults(func=_cmd_archive)

    p_trial = sub.add_parser("trial", help="run one backtest trial and log it (I3)")
    p_trial.add_argument("--strategy", required=True, help="registered strategy name")
    p_trial.add_argument("--start", required=True, type=_date_arg, help="window start YYYY-MM-DD")
    p_trial.add_argument("--end", required=True, type=_date_arg, help="window end YYYY-MM-DD")
    p_trial.add_argument("--cost", default="ssi", help="cost preset (default: ssi)")
    p_trial.add_argument("--params", default="{}", type=_params_arg, help="strategy params JSON")
    p_trial.add_argument("--root", default="data", help="store root directory (default: data)")
    p_trial.add_argument(
        "--trials-path", default="trials.tsv", help="append-only trial log (default: trials.tsv)"
    )
    p_trial.set_defaults(func=_cmd_trial)

    p_g0 = sub.add_parser("g0", help="run IS + OOS trials and evaluate the G0 gate")
    p_g0.add_argument("--strategy", required=True, help="registered strategy name")
    p_g0.add_argument("--is-start", required=True, type=_date_arg, help="IS window start YYYY-MM-DD")
    p_g0.add_argument("--is-end", required=True, type=_date_arg, help="IS window end YYYY-MM-DD")
    p_g0.add_argument("--oos-start", required=True, type=_date_arg, help="OOS window start YYYY-MM-DD")
    p_g0.add_argument("--oos-end", required=True, type=_date_arg, help="OOS window end YYYY-MM-DD")
    p_g0.add_argument(
        "--cost", default="ssi", help="cost preset (default: ssi; DEC-013 requires ssi for G0)"
    )
    p_g0.add_argument("--params", default="{}", type=_params_arg, help="strategy params JSON")
    p_g0.add_argument("--root", default="data", help="store root directory (default: data)")
    p_g0.add_argument(
        "--trials-path", default="trials.tsv", help="append-only trial log (default: trials.tsv)"
    )
    p_g0.add_argument("--report", default=None, help="optional markdown report output path")
    p_g0.add_argument("--random-n", type=int, default=1000, help="random portfolios (default: 1000)")
    p_g0.add_argument("--seed", type=int, default=0, help="random-control seed (default: 0)")
    p_g0.set_defaults(func=_cmd_g0)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
