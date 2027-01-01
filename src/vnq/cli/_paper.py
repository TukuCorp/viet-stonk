"""Commands for money on paper: `paper`, `arena`, `approve`."""

import argparse
import json
from datetime import datetime, time
from pathlib import Path

from vnq.cli._args import DEFAULT_ROOT, ICT, _date_arg, _params_arg
from vnq.climb import arena, forward
from vnq.market import Market
from vnq.paper import (
    ApproveStore,
    PaperLedger,
    check_g1_health,
    create_approve_server,
    propose_orders,
    render_approve_html,
)
from vnq.report.paper import refuse_codes as _refuse_codes
from vnq.report.paper import render as _render_paper_page
from vnq.store import Store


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


def register(sub) -> None:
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
