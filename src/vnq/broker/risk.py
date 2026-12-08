"""Pre-trade risk guard and code-enforced kill switch (G2 Small Live)."""

import json
from datetime import datetime, timezone
from pathlib import Path

from vnq.broker.adapters import BrokerAdapter
from vnq.broker._types import (
    AccountSnapshot,
    ApprovalProof,
    OrderRequest,
    RiskLimits,
    order_payload_sha256,
)

KILL_SWITCH_FLAG_FILENAME = "kill_switch.flag"
KILL_SWITCH_LOG_FILENAME = "kill_switch.jsonl"
# Filenames G2Gate probes inside a state dir (defaults to the first above).
KILL_SWITCH_FLAG_CANDIDATES: tuple[str, ...] = (
    KILL_SWITCH_FLAG_FILENAME,
    "KILL_SWITCH",
    "KILL_SWITCH.flag",
    "kill-switch.flag",
)


class RiskViolationError(ValueError):
    """An order failed a pre-trade risk/approval check and must not submit."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class KillSwitch:
    """File-flag kill switch with an append-only JSONL audit log.

    The flag file is `flag_path`; engage/reset events append to
    `kill_switch.jsonl` in the same directory and are never rewritten.
    """

    def __init__(self, flag_path: Path):
        self.flag_path = Path(flag_path)
        self.log_path = self.flag_path.parent / KILL_SWITCH_LOG_FILENAME

    def is_halted(self) -> bool:
        return self.flag_path.exists()

    def _append(self, record: dict[str, object]) -> None:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, sort_keys=True) + "\n")

    def engage(self, reason: str) -> None:
        self.flag_path.parent.mkdir(parents=True, exist_ok=True)
        self.flag_path.write_text(f"{_now_iso()} {reason}\n", encoding="utf-8")
        self._append({"event": "ENGAGED", "timestamp_utc": _now_iso(), "reason": reason})

    def reset(self, operator: str) -> None:
        if self.flag_path.exists():
            self.flag_path.unlink()
        self._append({"event": "RESET", "timestamp_utc": _now_iso(), "operator": operator})

    def emergency_halt(self, broker: BrokerAdapter, reason: str) -> list[str]:
        """Engage the switch, cancel every open broker order, return cancelled ids."""
        self.engage(reason)
        cancelled: list[str] = []
        for ack in broker.list_open_orders():
            if broker.cancel_order(ack.broker_order_id):
                cancelled.append(ack.broker_order_id)
        return cancelled

    def __repr__(self) -> str:
        return f"KillSwitch(flag_path={str(self.flag_path)!r}, halted={self.is_halted()})"


class RiskGuard:
    """Fail-closed pre-trade checks. `validate` raises on the first violation."""

    def __init__(self, limits: RiskLimits, kill_switch: KillSwitch):
        self.limits = limits
        self.kill_switch = kill_switch

    def validate(
        self,
        order: OrderRequest,
        approval: ApprovalProof | None,
        account: AccountSnapshot,
    ) -> None:
        limits = self.limits
        # 1. Kill switch.
        if self.kill_switch.is_halted():
            raise RiskViolationError("kill switch engaged: all live orders rejected")
        # 2. Human approval, cryptographically bound to this exact order.
        if approval is None:
            raise RiskViolationError("missing approval: human approval required (Circular 121)")
        if approval.order_id != order.order_id:
            raise RiskViolationError(
                f"approval order_id mismatch: {approval.order_id!r} != {order.order_id!r}"
            )
        if approval.payload_sha256 != order_payload_sha256(order):
            raise RiskViolationError(
                "approval payload_sha256 mismatch: order altered after approval (hash)"
            )
        # 3. Ticker allow-list (G2 ETF-only; empty list means unrestricted).
        if limits.allowed_tickers and order.ticker not in limits.allowed_tickers:
            raise RiskViolationError(f"ticker {order.ticker} not in allowed_tickers")
        # 4. Board-lot size.
        if order.shares <= 0:
            raise RiskViolationError(f"shares must be positive, got {order.shares}")
        if limits.lot_size > 0 and order.shares % limits.lot_size != 0:
            raise RiskViolationError(
                f"shares {order.shares} is not a multiple of lot_size {limits.lot_size}"
            )
        if order.limit_price_vnd <= 0:
            raise RiskViolationError(f"limit_price_vnd must be positive, got {order.limit_price_vnd}")
        # 5. Per-order notional cap.
        notional = order.shares * order.limit_price_vnd
        if notional > limits.max_order_notional_vnd:
            raise RiskViolationError(
                f"order notional {notional} exceeds max_order_notional_vnd "
                f"{limits.max_order_notional_vnd}"
            )
        # 6. Daily loss cap (percent units; -1.0 hits a 1.0 cap).
        if limits.daily_loss_cap_pct != 0 and account.daily_pnl_pct <= -abs(
            limits.daily_loss_cap_pct
        ):
            raise RiskViolationError(
                f"daily loss cap hit: daily_pnl_pct {account.daily_pnl_pct} "
                f"<= {-abs(limits.daily_loss_cap_pct)}"
            )
        # 7. Projected single-position weight for buys.
        if order.side == "BUY":
            if account.equity_vnd <= 0:
                raise RiskViolationError("account equity must be positive for BUY orders")
            existing = account.positions.get(order.ticker, 0)
            projected = (existing + order.shares) * order.limit_price_vnd
            weight = projected / account.equity_vnd
            if weight > limits.max_position_weight:
                raise RiskViolationError(
                    f"projected position weight {weight:.4f} exceeds "
                    f"max_position_weight {limits.max_position_weight}"
                )
