"""Console entry point: `vnq archive`, `trial`, `g0`, `agents`, `paper`, `approve`, `live`."""

import argparse
import json
import os
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from vnq import archive, filing_types
from vnq import g0 as _g0
from vnq import trials as _trials
from vnq.agents import build_macro_brief, run_multi_seed
from vnq.backup import backup as _backup
from vnq.backup import restore as _restore
from vnq.broker import (
    G2Gate,
    KillSwitch,
    LiveNotArmedError,
    MockBroker,
    OrderRequest,
    RiskGuard,
    RiskLimits,
    RiskViolationError,
    SafeExecutor,
    SsiBroker,
    TcbsBroker,
    approval_for,
)
from vnq.climb import arena, forward
from vnq.market import Market
from vnq.paper import (
    ApproveStore,
    PaperLedger,
    check_g1_health,
    create_approve_server,
    order_payload_sha256 as paper_order_sha256,
    propose_orders,
    render_approve_html,
)
from vnq.report.collect import collect as _collect_report
from vnq.report.paper import refuse_codes as _refuse_codes
from vnq.report.paper import render as _render_paper_page
from vnq.sources import ARCHIVE_SOURCES, get_source
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")


DEFAULT_ROOT = "data/honest"  # the clean store: names as listed at the time, delisted ones kept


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


def _grid_arg(value: str):
    try:
        parsed = json.loads(value)
    except (json.JSONDecodeError, TypeError) as exc:
        raise argparse.ArgumentTypeError(f"--grid must be valid JSON: {exc}") from exc
    if not isinstance(parsed, (list, dict)):
        raise argparse.ArgumentTypeError("--grid must be a JSON list or object")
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


# -- P5: agents ---------------------------------------------------------------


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


# -- P6: paper & approve ------------------------------------------------------


def _latest_ledger_nav(state_dir: Path, ledger: PaperLedger) -> float:
    nav_path = state_dir / "nav.jsonl"
    if nav_path.is_file():
        lines = [ln.strip() for ln in nav_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if lines:
            try:
                return float(json.loads(lines[-1]).get("total_nav_vnd", ledger.cash_vnd))
            except (json.JSONDecodeError, TypeError, ValueError):
                pass
    return float(ledger.cash_vnd)


def _cmd_paper_propose(args: argparse.Namespace) -> int:
    state_dir = Path(args.state_dir)
    if not (state_dir / "state.json").is_file():
        print(
            f"error: no recorded paper book in {state_dir}, so there are no holdings to propose orders from. "
            "No vnq command records fills yet, and the 12-month paper run keeps index numbers only."
        )
        return 2
    store = Store(Path(args.root))
    as_of = datetime.combine(args.date, time(15, 0), tzinfo=ICT)
    market = Market(store.as_of(as_of))
    ledger = PaperLedger(state_dir, cost_name=args.cost)
    try:
        orders = propose_orders(
            args.strategy,
            market,
            ledger,
            args.date,
            params=args.params,
            cost_name=args.cost,
        )
    except (KeyError, ValueError) as exc:
        print(f"error: {exc}")
        return 2
    approve = ApproveStore(state_dir)
    approve.save_batch(args.date, orders)
    html = render_approve_html(
        orders,
        approve.latest_decisions(args.date),
        batch_date=args.date,
        ledger_nav_vnd=_latest_ledger_nav(state_dir, ledger),
    )
    html_path = state_dir / f"approve_list_{args.date:%Y%m%d}.html"
    html_path.write_text(html, encoding="utf-8")
    for order in orders:
        print(
            f"{order.order_id} {order.side} {order.ticker} {order.shares} @ "
            f"{order.limit_price_vnd:.0f} VND (adtv={order.adtv_pct:.2f}%)"
        )
    print(f"proposed: {len(orders)} order(s); approve_html={html_path}")
    return 0


def _cmd_paper_start(args: argparse.Namespace) -> int:
    try:
        if args.check:
            run, prices = forward.preview(Path(args.state_dir), Store(Path(args.root)), args.on)
            print(f"would freeze: {run['champion']} (sha256 {run['sha256'][:12]}), {run['start']} to {run['end']}, costs {run['cost']}")
            print(f"settings: {json.dumps(run['params'])}")
            print(f"prices now: {prices}")
            return 0
        run = forward.start(Path(args.state_dir), Store(Path(args.root)), args.on, dry_run=args.dry_run)
    except ValueError as exc:  # climb.Rejected and forward.Refused
        print(f"error: {exc}")
        return 1
    print(f"paper run {'(dry) ' if args.dry_run else ''}frozen: {run['champion']}, {run['start']} to {run['end']}, "
          f"label={run['label']}. No order reaches a broker.")
    return 0


def _cmd_paper_step(args: argparse.Namespace) -> int:
    on = args.on or datetime.now(ICT).date()
    try:
        row = forward.step(Path(args.state_dir), Store(Path(args.root)), on)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    if row is None:
        print(f"paper step {on}: no new session to record")
        return 0
    print(f"paper step {row['as_of']}: strategy={row['strategy']:.2f} etf={row['etf']:.2f} "
          f"worst drawdown={row['drawdown']:.2%} (both start at 100)")
    if row["missed_weeks"]:
        print(f"note: {row['missed_weeks']} earlier week(s) have no row of their own; this row covers them")
    if row["no_prices"]:
        print(f"note: no prices on {', '.join(row['no_prices'])}: fine for a holiday, otherwise the source missed a day")
    for hole in row["accepted"]:
        print(f"note: the hole in prices on {hole['day']} was accepted ({hole['missing']}). Reason: {hole['reason']}")
    for change in row["changes"]:
        print(f"note: changed since the start: {change}")
    if row["restated"] >= 0.01:
        print(f"note: restated prices moved an earlier recorded week by up to {row['restated']:.2f} points")
    if row["exposure"] is None:
        print("return by source: the run is still too short to tell")
    else:
        parts = " ".join(f"{name}={points:+.2f}" for name, points in row["exposure"]["points"].items())
        print(f"return by source, daily returns added up without compounding: {parts} (these bets explain {row['exposure']['fit']:.0%} of daily moves)")
    return 0


def _cmd_paper_accept(args: argparse.Namespace) -> int:
    try:
        _refuse_codes(args.reason)  # the reason goes into the record the public page is made from
        hole = forward.accept(Path(args.state_dir), Store(Path(args.root)), args.day, args.reason)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    print(f"accepted {hole['day']}: {hole['missing']}. The weekly row that covers it will say so.")
    return 0


def _cmd_paper_page(args: argparse.Namespace) -> int:
    state_dir = Path(args.state_dir)
    try:
        page = _render_paper_page(forward.recorded_run(state_dir), forward.weekly_rows(state_dir))
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(page, encoding="utf-8", newline="\n")
    print(f"paper page: {args.out.resolve()}")
    return 0


def _cmd_paper_health(args: argparse.Namespace) -> int:
    state_dir = Path(args.state_dir)
    stale = forward.filing_alert(Store(Path(args.root)))
    alerts = forward.health(state_dir, args.backtest_worst_mdd)
    if alerts is not None:
        if stale:
            alerts.append(stale)
        print(f"paper run health: {'ALERT' if alerts else 'OK'} weeks={len(forward.weekly_rows(state_dir))}")
        for alert in alerts:
            print(f"  ALERT: {alert}")
        return 1 if alerts else 0
    if not (state_dir / "nav.jsonl").is_file():
        print(f"error: nothing to check in {state_dir}: no paper run and no ledger")
        if stale:
            print(f"  ALERT: {stale}")
        return 1
    ledger = PaperLedger(state_dir)
    report = check_g1_health(ledger, backtest_worst_mdd=args.backtest_worst_mdd)
    all_alerts = list(report.alerts) + ([stale] if stale else [])
    healthy = not all_alerts
    print(
        f"G1 health: {'OK' if healthy else 'ALERT'} "
        f"mdd={report.max_drawdown:.4f} unfillable={report.unfillable_count} "
        f"data_incidents={report.data_incidents}"
    )
    for alert in all_alerts:
        print(f"  ALERT: {alert}")
    return 0 if healthy else 1


def _cmd_arena_start(args: argparse.Namespace) -> int:
    try:
        run = arena.start(Path(args.state_dir), Store(Path(args.root)), args.on)
    except ValueError as exc:  # climb.Rejected and forward.Refused
        print(f"error: {exc}")
        return 1
    print(f"arena frozen: {len(run['models'])} model entries, agent #37, ETF and equal weight from {run['start']}. "
          "No order reaches a broker.")
    return 0


def _cmd_arena_step(args: argparse.Namespace) -> int:
    try:
        row = arena.step(Path(args.state_dir), Store(Path(args.root)))
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    if row is None:
        print("arena step: the contest has not started yet")
        return 0
    print(f"arena {row['as_of']}, week {row['weeks']}. Everyone started at 100.")
    print(f"{'entrant':<18}{'index':>8}{'worst fall':>12}{'weeks without a usable answer':>32}")
    for name, value in sorted(row["index"].items(), key=lambda item: -item[1]):
        print(f"{name:<18}{value:>8.2f}{row['worst'][name]:>12.1%}{row['missed'].get(name, '-'):>32}")
    print("The order means little for years: an edge of 20 points a year takes about 330 weeks to show.")
    return 0


def _cmd_approve_list(args: argparse.Namespace) -> int:
    approve = ApproveStore(Path(args.state_dir))
    orders = approve.load_batch(args.date)
    decisions = approve.latest_decisions(args.date)
    for order in orders:
        dec = decisions.get(order.order_id)
        status = dec.status if dec else "pending"
        approver = dec.approver if dec else "-"
        print(
            f"{order.order_id} {order.side} {order.ticker} {order.shares} @ "
            f"{order.limit_price_vnd:.0f} status={status} approver={approver}"
        )
    print(f"total: {len(orders)} order(s)")
    return 0


def _cmd_approve_serve(args: argparse.Namespace) -> int:
    server = create_approve_server(
        Path(args.state_dir), args.date, host=args.host, port=args.port
    )
    host, port = server.server_address[:2]
    print(f"Approve-list UI serving at http://{host}:{port}/ (Ctrl-C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


# -- P7: live -----------------------------------------------------------------


def _build_broker(name: str, env: dict[str, str]):
    key = name.strip().lower()
    if key == "mock":
        return MockBroker()
    if key == "tcbs":
        return TcbsBroker(
            api_key=env.get("TCBS_API_KEY", ""),
            account_no=env.get("TCBS_ACCOUNT_NO", ""),
        )
    if key == "ssi":
        return SsiBroker(
            consumer_id=env.get("SSI_CONSUMER_ID", ""),
            consumer_secret=env.get("SSI_CONSUMER_SECRET", ""),
            account_no=env.get("SSI_ACCOUNT_NO", ""),
            uat=env.get("SSI_UAT", "1") != "0",
        )
    raise ValueError(f"unsupported broker {name!r}; expected mock, tcbs, or ssi")


def _live_ready(args: argparse.Namespace) -> bool:
    lawyer_path = Path(args.lawyer_signoff) if args.lawyer_signoff else None
    report = G2Gate.check_readiness(
        broker_name=args.broker,
        env=os.environ,
        state_dir=Path(args.state_dir),
        g1_paper_months=forward.paper_months(Path(args.state_dir)),
        lawyer_signoff_path=lawyer_path,
    )
    print(f"G2 readiness ({args.broker}): {'READY' if report.ready else 'BLOCKED'}")
    for name, ok, detail in report.checks:
        print(f"  {name}: {'PASS' if ok else 'FAIL'} ({detail})")
    return report.ready


def _cmd_live_readiness(args: argparse.Namespace) -> int:
    return 0 if _live_ready(args) else 1


def _cmd_live_submit(args: argparse.Namespace) -> int:
    if args.live and not _live_ready(args):
        print("error: live submission refused: readiness check is BLOCKED")
        return 1
    state_dir = Path(args.state_dir)
    audit_dir = Path(args.audit_dir)
    approve = ApproveStore(state_dir)
    orders = approve.load_batch(args.date)
    decisions = approve.latest_decisions(args.date)
    try:
        broker = _build_broker(args.broker, dict(os.environ))
    except ValueError as exc:
        print(f"error: {exc}")
        return 2
    guard = RiskGuard(RiskLimits.g2_defaults(), KillSwitch(state_dir / "kill_switch.flag"))
    executor = SafeExecutor(broker, guard, audit_dir, dry_run=not args.live)

    submitted = 0
    errors = 0
    for proposed in orders:
        rec = decisions.get(proposed.order_id)
        if rec is None or rec.status not in ("approved", "edited"):
            continue
        expected_p6 = paper_order_sha256(
            proposed, shares=rec.approved_shares, limit_price_vnd=rec.approved_price_vnd
        )
        if rec.payload_sha256 != expected_p6:
            print(f"REJECT {proposed.order_id}: P6 approval hash mismatch (tampered)")
            errors += 1
            continue
        req = OrderRequest(
            order_id=proposed.order_id,
            ticker=proposed.ticker,
            side=proposed.side,
            shares=int(rec.approved_shares),
            limit_price_vnd=int(round(rec.approved_price_vnd)),
        )
        proof = approval_for(req, rec.approver, rec.timestamp_utc)
        try:
            ack = executor.submit(req, proof, env=os.environ)
        except (RiskViolationError, LiveNotArmedError) as exc:
            print(f"REJECT {req.order_id}: {exc}")
            errors += 1
            continue
        print(f"{ack.status} {ack.order_id} -> broker_order_id={ack.broker_order_id}")
        submitted += 1
    print(f"submitted: {submitted} rejected: {errors} dry_run={not args.live}")
    return 1 if errors else 0


def _cmd_live_halt(args: argparse.Namespace) -> int:
    ks = KillSwitch(Path(args.state_dir) / "kill_switch.flag")
    ks.engage(args.reason)
    print(f"KILL SWITCH ENGAGED: {ks.flag_path} ({args.reason})")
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


def _register_p57_parsers(sub) -> None:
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

    p_paper = sub.add_parser("paper", help="P6 paper ledger & proposal generator")
    sub_p = p_paper.add_subparsers(dest="paper_cmd", required=True)
    p_pp = sub_p.add_parser("propose", help="board-lot proposals from a recorded paper book, for human approval")
    p_pp.add_argument("--root", default=DEFAULT_ROOT)
    p_pp.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_pp.add_argument("--strategy", default="c1_etf_trend")
    p_pp.add_argument("--cost", default="ssi")
    p_pp.add_argument("--params", default="{}", type=_params_arg)
    p_pp.add_argument("--date", required=True, type=_date_arg)
    p_pp.set_defaults(func=_cmd_paper_propose)

    p_ps = sub_p.add_parser("start", help="freeze the champion for a 12-month paper run against the ETF")
    p_ps.add_argument("--on", required=True, type=_date_arg, help="first day, YYYY-MM-DD, today or later")
    how = p_ps.add_mutually_exclusive_group()
    how.add_argument("--dry-run", action="store_true", help="rehearse on dates up to 2024-12-31")
    how.add_argument("--check", action="store_true", help="say what would be frozen; write nothing")
    p_ps.set_defaults(func=_cmd_paper_start)

    p_pt = sub_p.add_parser("step", help="record the paper run up to the newest session (weekly job)")
    p_pt.add_argument("--on", type=_date_arg, default=None, help="as-of date (default: today)")
    p_pt.set_defaults(func=_cmd_paper_step)

    p_pa = sub_p.add_parser("accept", help="let the paper run pass one day whose prices the source never filled")
    p_pa.add_argument("--day", required=True, type=_date_arg, help="the day the weekly step refuses, YYYY-MM-DD")
    p_pa.add_argument("--reason", required=True, help="why; kept in the weekly record")
    p_pa.set_defaults(func=_cmd_paper_accept)
    for p in (p_ps, p_pt, p_pa):
        p.add_argument("--root", default=DEFAULT_ROOT)
        p.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")

    p_pg = sub_p.add_parser("page", help="write the public results page: index numbers only, never holdings")
    p_pg.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_pg.add_argument("--out", type=Path, default=Path("reports/paper.html"))
    p_pg.set_defaults(func=_cmd_paper_page)

    p_ph = sub_p.add_parser("health", help="check G1 paper kill/demote health rules")
    p_ph.add_argument("--root", default=DEFAULT_ROOT)
    p_ph.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_ph.add_argument("--backtest-worst-mdd", type=float, default=-0.25)
    p_ph.set_defaults(func=_cmd_paper_health)

    p_arena = sub.add_parser("arena", help="weekly paper contest between language models, agent #37 and the ETF")
    sub_ar = p_arena.add_subparsers(dest="arena_cmd", required=True)
    p_as = sub_ar.add_parser("start", help="freeze the entrants and the rules")
    p_as.add_argument("--on", required=True, type=_date_arg, help="first Monday, YYYY-MM-DD, today or later")
    p_as.set_defaults(func=_cmd_arena_start)
    p_at = sub_ar.add_parser("step", help="ask for this week's weights if due, then score everyone")
    p_at.set_defaults(func=_cmd_arena_step)
    for p in (p_as, p_at):
        p.add_argument("--root", default=DEFAULT_ROOT)
        p.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/arena")

    p_app = sub.add_parser("approve", help="P6 Circular 121 human approve-list")
    sub_ap = p_app.add_subparsers(dest="approve_cmd", required=True)
    p_apl = sub_ap.add_parser("list", help="list proposed orders and approval statuses")
    p_apl.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_apl.add_argument("--date", required=True, type=_date_arg)
    p_apl.set_defaults(func=_cmd_approve_list)

    p_aps = sub_ap.add_parser("serve", help="serve local 127.0.0.1 approve-list HTML UI")
    p_aps.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_aps.add_argument("--date", required=True, type=_date_arg)
    p_aps.add_argument("--host", default="127.0.0.1")
    p_aps.add_argument("--port", type=int, default=8765)
    p_aps.set_defaults(func=_cmd_approve_serve)

    p_live = sub.add_parser("live", help="P7 G2 broker readiness, dry-run/live submit & kill switch")
    sub_l = p_live.add_subparsers(dest="live_cmd", required=True)
    p_lr = sub_l.add_parser("readiness", help="evaluate G2 pre-live readiness gate")
    p_lr.add_argument("--broker", default="tcbs")
    p_lr.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_lr.add_argument("--lawyer-signoff", default=None)
    p_lr.set_defaults(func=_cmd_live_readiness)

    p_ls = sub_l.add_parser("submit", help="submit Circular-121 approved batch (dry-run default)")
    p_ls.add_argument("--broker", default="mock")
    p_ls.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_ls.add_argument("--audit-dir", default=f"{DEFAULT_ROOT}/live")
    p_ls.add_argument("--date", required=True, type=_date_arg)
    p_ls.add_argument("--lawyer-signoff", default=None)
    p_ls.add_argument("--live", action="store_true", help="disable dry-run (needs every readiness check)")
    p_ls.set_defaults(func=_cmd_live_submit)

    p_lh = sub_l.add_parser("halt", help="engage file-backed kill switch immediately")
    p_lh.add_argument("--state-dir", default=f"{DEFAULT_ROOT}/paper")
    p_lh.add_argument("--reason", required=True)
    p_lh.set_defaults(func=_cmd_live_halt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vnq", description="vnq point-in-time VN quant system")
    sub = parser.add_subparsers(dest="command", required=True)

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

    _register_p57_parsers(sub)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
