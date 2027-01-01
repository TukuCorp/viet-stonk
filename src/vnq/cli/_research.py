"""Commands that test strategies and report on them: `trial`, `g0`, `report`, `agents`."""

import argparse
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path

from vnq import g0 as _g0
from vnq import trials as _trials
from vnq.agents import build_macro_brief, run_multi_seed
from vnq.cli._args import DEFAULT_ROOT, ICT, _date_arg, _grid_arg, _params_arg
from vnq.market import Market
from vnq.report.collect import collect as _collect_report
from vnq.store import Store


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
                strategy=args.strategy,
                params=args.params,
                start=args.is_start,
                end=args.is_end,
                cost=args.cost,
            ),
            store,
            trials_path=trials_path,
        )
        oos_result = _trials.run(
            _trials.TrialConfig(
                strategy=args.strategy,
                params=args.params,
                start=args.oos_start,
                end=args.oos_end,
                cost=args.cost,
            ),
            store,
            trials_path=trials_path,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    history = _trials.history(trials_path)
    eval_as_of = datetime.combine(args.oos_end + timedelta(days=5), time(15, 0), tzinfo=ICT)
    market = Market(store.as_of(eval_as_of))
    verdict = _g0.verdict(
        oos_result,
        is_result,
        history,
        market,
        random_n=args.random_n,
        random_seed=args.seed,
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


def _cmd_agents_macro(args: argparse.Namespace) -> int:
    store = Store(Path(args.root))
    as_of = datetime.combine(args.date, time(15, 0), tzinfo=ICT)
    view = store.as_of(as_of)
    market = Market(view)
    brief = build_macro_brief(view, market, args.date, lookback_days=args.lookback)
    print(f"as_of: {brief.as_of.isoformat()}")
    print(f"regime: {brief.regime}")
    print(f"trailing_return: {brief.trailing_return:.6f}")
    print(f"realized_vol: {brief.realized_vol:.6f}")
    print(f"news_count: {brief.news_count} filings_count: {brief.filings_count}")
    for hl in brief.headlines:
        print(f"  - {hl}")
    return 0


def _cmd_agents_research(args: argparse.Namespace) -> int:
    store = Store(Path(args.root))
    try:
        summaries = run_multi_seed(
            args.strategy,
            args.grid,
            args.start,
            args.end,
            store,
            Path(args.trials_path),
            cost=args.cost,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    for rank, s in enumerate(summaries, start=1):
        print(
            f"#{rank} {s.strategy} params={json.dumps(dict(s.params), sort_keys=True)} "
            f"cagr={s.cagr:.4f} sharpe={s.sharpe:.3f} mdd={s.mdd:.4f} "
            f"spread=[{s.cagr_min:.4f},{s.cagr_median:.4f},{s.cagr_max:.4f}]"
        )
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    if args.from_json:
        json_path = Path(args.from_json)
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: cannot read --from-json {json_path}: {exc}")
            return 2
        if not isinstance(data, dict):
            print(f"error: --from-json {json_path} must contain a JSON object")
            return 2
    else:
        store = Store(Path(args.root))
        try:
            data = _collect_report(
                store,
                trials_path=Path(args.trials_path),
                reports_dir=Path(args.reports_dir),
                start=args.start,
                end=args.end,
                cost=args.cost,
            )
        except ValueError as exc:
            print(f"error: {exc}")
            return 2
        json_out = Path(args.json)
        json_out.parent.mkdir(parents=True, exist_ok=True)
        json_out.write_text(
            json.dumps(data, indent=2, allow_nan=False), encoding="utf-8"
        )
        print(f"json written: {json_out}")
    # Imported inside the command: vnq.report.html is built by the btviz lane.
    try:
        from vnq.report.html import render
    except ImportError as exc:
        print(f"error: vnq.report.html.render unavailable: {exc}")
        return 2

    html_text = render(data)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_text, encoding="utf-8")
    print(f"report written: {out_path}")
    return 0


def register(sub) -> None:
    p_trial = sub.add_parser("trial", help="run one backtest trial and log it (I3)")
    p_trial.add_argument("--strategy", required=True, help="registered strategy name")
    p_trial.add_argument("--start", required=True, type=_date_arg, help="window start YYYY-MM-DD")
    p_trial.add_argument("--end", required=True, type=_date_arg, help="window end YYYY-MM-DD")
    p_trial.add_argument("--cost", default="ssi", help="cost preset (default: ssi)")
    p_trial.add_argument("--params", default="{}", type=_params_arg, help="strategy params JSON")
    p_trial.add_argument("--root", default=DEFAULT_ROOT, help=f"store root directory (default: {DEFAULT_ROOT})")
    p_trial.add_argument("--trials-path", default="trials.tsv", help="append-only trial log")
    p_trial.set_defaults(func=_cmd_trial)

    p_g0 = sub.add_parser("g0", help="run IS + OOS trials and evaluate the G0 gate")
    p_g0.add_argument("--strategy", required=True, help="registered strategy name")
    p_g0.add_argument("--is-start", required=True, type=_date_arg)
    p_g0.add_argument("--is-end", required=True, type=_date_arg)
    p_g0.add_argument("--oos-start", required=True, type=_date_arg)
    p_g0.add_argument("--oos-end", required=True, type=_date_arg)
    p_g0.add_argument("--cost", default="ssi")
    p_g0.add_argument("--params", default="{}", type=_params_arg)
    p_g0.add_argument("--root", default=DEFAULT_ROOT)
    p_g0.add_argument("--trials-path", default="trials.tsv")
    p_g0.add_argument("--report", default=None)
    p_g0.add_argument("--random-n", type=int, default=1000)
    p_g0.add_argument("--seed", type=int, default=0)
    p_g0.set_defaults(func=_cmd_g0)

    p_report = sub.add_parser(
        "report", help="backtest strategies vs market/funds and write an HTML report"
    )
    p_report.add_argument("--out", default="reports/backtest.html", help="HTML output path")
    p_report.add_argument("--json", default="reports/backtest.json", help="JSON output path")
    p_report.add_argument(
        "--from-json",
        default=None,
        help="re-render from a saved report JSON instead of running trials",
    )
    p_report.add_argument("--root", default=DEFAULT_ROOT, help=f"store root directory (default: {DEFAULT_ROOT})")
    p_report.add_argument("--trials-path", default="trials.tsv", help="append-only trial log")
    p_report.add_argument("--reports-dir", default="reports", help="directory holding g0-*.md")
    p_report.add_argument("--start", type=_date_arg, default=date(2016, 1, 1))
    p_report.add_argument("--end", type=_date_arg, default=date(2024, 12, 31))
    p_report.add_argument("--cost", default="ssi")
    p_report.set_defaults(func=_cmd_report)

    p_agents = sub.add_parser("agents", help="P5 agent layer (macro brief, IS multi-seed research)")
    sub_a = p_agents.add_subparsers(dest="agents_cmd", required=True)
    p_am = sub_a.add_parser("macro", help="build PIT macro brief for a date")
    p_am.add_argument("--root", default=DEFAULT_ROOT)
    p_am.add_argument("--date", required=True, type=_date_arg)
    p_am.add_argument("--lookback", type=int, default=30)
    p_am.set_defaults(func=_cmd_agents_macro)

    p_ar = sub_a.add_parser("research", help="run IS-only multi-seed research (DEC-007 enforced)")
    p_ar.add_argument("--strategy", required=True)
    p_ar.add_argument("--start", required=True, type=_date_arg)
    p_ar.add_argument("--end", required=True, type=_date_arg)
    p_ar.add_argument("--grid", required=True, type=_grid_arg)
    p_ar.add_argument("--cost", default="ssi")
    p_ar.add_argument("--root", default=DEFAULT_ROOT)
    p_ar.add_argument("--trials-path", default="trials.tsv")
    p_ar.set_defaults(func=_cmd_agents_research)
