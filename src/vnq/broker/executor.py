"""Safe executor, G2 readiness gate, and daily reconciliation.

Live submission fails closed: `SafeExecutor(dry_run=False)` refuses unless
`LIVE_TRADING_ARMED=1` is present in the supplied env (or `os.environ`), and
every submission — dry-run or live — passes `RiskGuard.validate` first and
appends a Circular 121 record to `live_audit.jsonl`.
"""

import functools
import json
import os
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from vnq.broker._types import (
    ApprovalProof,
    BrokerOrderAck,
    G2ReadinessReport,
    OrderRequest,
    ReconcileReport,
)
from vnq.broker.adapters import BrokerAdapter
from vnq.broker.risk import (
    KILL_SWITCH_FLAG_CANDIDATES,
    KillSwitch,
    RiskGuard,
)

# broker name -> groups of alternative env vars (any one per group; names only,
# values never logged). Fallback for unknown brokers: "<BROKER>_API_KEY".
_BROKER_CREDENTIAL_GROUPS: dict[str, tuple[tuple[str, ...], ...]] = {
    "tcbs": (("TCBS_API_KEY", "TCBS_KEY", "TCBS_APIKEY"),),
    "ssi": (
        ("SSI_CONSUMER_ID", "SSI_CLIENT_ID"),
        ("SSI_CONSUMER_SECRET", "SSI_CLIENT_SECRET"),
    ),
}
_SSI_OTP_ENVS = ("SSI_OTP_PROVIDER", "SSI_TOTP_PROVIDER", "SSI_OTP")


class _dualmethod:
    """Bind to the instance when called on one, else to the class.

    Lets `G2Gate.check_readiness(...)` work both as `G2Gate().check_readiness`
    and as a plain class-level call, as the brief's shorthand suggests.
    """

    def __init__(self, func):
        self.func = func
        functools.wraps(func)(self)

    def __get__(self, obj, objtype=None):
        target = obj if obj is not None else objtype

        @functools.wraps(self.func)
        def bound(*args, **kwargs):
            return self.func(target, *args, **kwargs)

        return bound


class LiveNotArmedError(RuntimeError):
    """Live submission attempted without LIVE_TRADING_ARMED=1. Fail closed."""


def _now() -> datetime:
    return datetime.now(timezone.utc)


class G2Gate:
    """Pre-live readiness gate. Every prerequisite must pass before G2 arms."""

    def __init__(self, kill_switch: KillSwitch | None = None):
        self.kill_switch = kill_switch

    @staticmethod
    def _kill_switch_engaged(self_or_cls: Any, state_dir: Path) -> bool:
        override = getattr(self_or_cls, "kill_switch", None)
        if override is not None and not isinstance(self_or_cls, type):
            return override.is_halted()
        return any((Path(state_dir) / name).exists() for name in KILL_SWITCH_FLAG_CANDIDATES)

    @staticmethod
    def _credential_detail(broker_name: str, env: Mapping[str, str]) -> tuple[bool, str]:
        groups = _BROKER_CREDENTIAL_GROUPS.get(
            broker_name, ((f"{broker_name.upper()}_API_KEY",),)
        )
        missing = ["|".join(group) for group in groups if not any(env.get(n, "").strip() for n in group)]
        if missing:
            return False, f"missing credentials: {', '.join(missing)}"
        present = ", ".join("|".join(group) for group in groups)
        return True, f"credentials present: {present}"

    @_dualmethod
    def check_readiness(
        self_or_cls,
        *,
        broker_name: str,
        env: Mapping[str, str],
        state_dir: Path,
        g1_paper_months: int = 0,
        lawyer_signoff_path: Path | None = None,
    ) -> G2ReadinessReport:
        broker = broker_name.strip().lower()
        checks: list[tuple[str, bool, str]] = []

        armed = env.get("LIVE_TRADING_ARMED") == "1"
        checks.append(
            (
                "live_trading_armed",
                armed,
                "LIVE_TRADING_ARMED=1 present" if armed else "LIVE_TRADING_ARMED is not '1'",
            )
        )

        cred_ok, cred_detail = G2Gate._credential_detail(broker, env)
        checks.append(("broker_credentials", cred_ok, cred_detail))

        if broker == "ssi":
            otp_ok = env.get("SSI_OTP_CONFIGURED") == "1" or any(
                env.get(name, "").strip() for name in _SSI_OTP_ENVS
            )
            checks.append(
                (
                    "otp_configured",
                    otp_ok,
                    "SSI_OTP_PROVIDER configured"
                    if otp_ok
                    else "SSI per-order PIN/OTP provider not configured",
                )
            )
        else:
            checks.append(("otp_configured", True, f"OTP not required for broker {broker!r}"))

        lawyer_ok = False
        lawyer_detail = "no lawyer_signoff_path supplied"
        if lawyer_signoff_path is not None:
            path = Path(lawyer_signoff_path)
            try:
                text = path.read_text(encoding="utf-8") if path.is_file() else ""
            except (OSError, UnicodeDecodeError):
                text = ""
                lawyer_detail = f"lawyer sign-off unreadable at {path}"
            else:
                if text.strip():
                    lawyer_ok, lawyer_detail = True, "lawyer sign-off present and non-empty"
                elif path.is_file():
                    lawyer_detail = "lawyer sign-off file is empty"
                else:
                    lawyer_detail = f"lawyer sign-off missing at {path}"
        checks.append(("lawyer_signoff", lawyer_ok, lawyer_detail))

        soak_ok = g1_paper_months >= 6
        checks.append(
            (
                "g1_paper_soak",
                soak_ok,
                f"g1_paper_months={g1_paper_months} (>= 6 required)"
                if soak_ok
                else f"g1_paper_months={g1_paper_months} < 6 required months",
            )
        )

        kill_ok = not G2Gate._kill_switch_engaged(self_or_cls, Path(state_dir))
        checks.append(
            (
                "kill_switch_not_engaged",
                kill_ok,
                "kill switch not engaged" if kill_ok else "kill switch is engaged",
            )
        )

        return G2ReadinessReport(ready=all(ok for _, ok, _ in checks), checks=tuple(checks))


class SafeExecutor:
    """Risk-guarded order submission with a Circular 121 audit log."""

    def __init__(
        self,
        broker: BrokerAdapter,
        risk_guard: RiskGuard,
        audit_dir: Path,
        *,
        dry_run: bool = True,
    ):
        self.broker = broker
        self.risk_guard = risk_guard
        self.audit_dir = Path(audit_dir)
        self.dry_run = dry_run

    @property
    def audit_path(self) -> Path:
        return self.audit_dir / "live_audit.jsonl"

    def _append_audit(self, record: Mapping[str, object]) -> None:
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        with self.audit_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, sort_keys=True) + "\n")

    def _audit_record(
        self, event: str, order: OrderRequest, approval: ApprovalProof, ack: BrokerOrderAck
    ) -> dict[str, object]:
        return {
            "event": event,
            "timestamp_utc": _now().isoformat(),
            "order_id": order.order_id,
            "ticker": order.ticker,
            "side": order.side,
            "shares": order.shares,
            "limit_price_vnd": order.limit_price_vnd,
            "exchange": order.exchange,
            "approver": approval.approver,
            "approval_timestamp_utc": approval.timestamp_utc.isoformat(),
            "approval_timestamp": approval.timestamp_utc.isoformat(),
            "payload_sha256": approval.payload_sha256,
            "broker": ack.broker,
            "broker_order_id": ack.broker_order_id,
            "status": ack.status,
        }

    def submit(
        self,
        order: OrderRequest,
        approval: ApprovalProof,
        *,
        env: Mapping[str, str] | None = None,
    ) -> BrokerOrderAck:
        # Always validate first, in both dry-run and live modes.
        self.risk_guard.validate(order, approval, self.broker.account_snapshot())

        if self.dry_run:
            ack = BrokerOrderAck(
                broker=self.broker.name,
                broker_order_id="DRY_RUN",
                order_id=order.order_id,
                status="DRY_RUN",
                submitted_at_utc=_now(),
                raw_response={"dry_run": True, "order_id": order.order_id},
            )
            self._append_audit(self._audit_record("DRY_RUN", order, approval, ack))
            return ack

        effective_env: Mapping[str, str] = env if env is not None else os.environ
        if effective_env.get("LIVE_TRADING_ARMED") != "1":
            raise LiveNotArmedError(
                "live submission refused: LIVE_TRADING_ARMED=1 is not set (fail closed)"
            )
        ack = self.broker.place_order(order)
        self._append_audit(self._audit_record("SUBMITTED", order, approval, ack))
        return ack


def _read_audit_records(audit_dir: Path) -> list[dict[str, object]]:
    path = Path(audit_dir) / "live_audit.jsonl"
    if not path.is_file():
        return []
    records: list[dict[str, object]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            records.append(json.loads(line))
    return records


def reconcile_daily(audit_dir: Path, broker: BrokerAdapter, on: date) -> ReconcileReport:
    """Match the audit log's submitted orders against fills/open orders at `broker`.

    Any broker order (fill or open) whose client order_id was never approved
    in the audit log is flagged unexpected; any audited submitted order the
    broker cannot show is flagged unmatched.
    """
    submitted = [
        rec for rec in _read_audit_records(audit_dir) if rec.get("event") == "SUBMITTED"
    ]
    approved_order_ids = {str(rec["order_id"]) for rec in submitted if rec.get("order_id")}
    audited_broker_ids = {
        str(rec["broker_order_id"]) for rec in submitted if rec.get("broker_order_id")
    }

    broker_rows: list[tuple[str, str]] = []  # (client_order_id, broker_order_id)
    for fill in broker.list_fills(on):
        broker_rows.append((fill.order_id, fill.broker_order_id))
    for ack in broker.list_open_orders():
        broker_rows.append((ack.order_id, ack.broker_order_id))

    broker_order_ids = {order_id for order_id, _ in broker_rows if order_id}
    matched = tuple(sorted(approved_order_ids & broker_order_ids))
    unmatched = tuple(sorted(approved_order_ids - broker_order_ids))
    unexpected = tuple(
        sorted(
            {
                broker_id
                for order_id, broker_id in broker_rows
                if broker_id
                and order_id not in approved_order_ids
                and broker_id not in audited_broker_ids
            }
        )
    )
    return ReconcileReport(
        reconcile_date=on,
        matched=matched,
        unmatched_approvals=unmatched,
        unexpected_broker_orders=unexpected,
        ok=not unmatched and not unexpected,
    )
