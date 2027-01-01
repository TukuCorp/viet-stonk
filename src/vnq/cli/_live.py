"""Commands that can reach a broker: `live`."""

import argparse
import os
from pathlib import Path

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
from vnq.cli._args import DEFAULT_ROOT, _date_arg
from vnq.climb import forward
from vnq.paper import ApproveStore
from vnq.paper import order_payload_sha256 as paper_order_sha256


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


def register(sub) -> None:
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
