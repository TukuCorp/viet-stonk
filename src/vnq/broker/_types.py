"""Typed wire/domain values for the P7 live broker package.

Self-contained by design: P6 (`vnq.paper`) is a parallel lane, so P7 carries
its own `OrderRequest` / `ApprovalProof` frozen dataclasses and `vnq.cli`
bridges P6 -> P7. Nothing here imports duckdb/httpx/requests or vnq.sim.
"""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Literal, Mapping

Side = Literal["BUY", "SELL"]

# G2 Small Live defaults (decided: ETF-only, VND 20m cap, 1% daily loss cap).
G2_ALLOWED_TICKERS: tuple[str, ...] = ("E1VFVN30", "FUEVFVND")
G2_MAX_ORDER_NOTIONAL_VND = 20_000_000
G2_MAX_POSITION_WEIGHT = 0.25
G2_DAILY_LOSS_CAP_PCT = 1.0
G2_LOT_SIZE = 100


@dataclass(frozen=True)
class OrderRequest:
    """One client order intent. Bound to its approval via the canonical hash."""

    order_id: str
    ticker: str
    side: Side
    shares: int
    limit_price_vnd: int
    exchange: str = "HOSE"


@dataclass(frozen=True)
class ApprovalProof:
    """Human approval (Circular 121 Art. 16(3)(b)-(c)) bound to one order."""

    order_id: str
    approver: str
    timestamp_utc: datetime
    payload_sha256: str


@dataclass(frozen=True)
class BrokerOrderAck:
    """Broker acknowledgement for a submitted (or dry-run) order."""

    broker: str
    broker_order_id: str
    order_id: str
    status: str
    submitted_at_utc: datetime
    raw_response: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class BrokerFill:
    """One executed fill reported by the broker."""

    broker_order_id: str
    order_id: str
    ticker: str
    side: Side
    filled_shares: int
    avg_price_vnd: int
    fee_vnd: int
    tax_vnd: int
    filled_at_utc: datetime


@dataclass(frozen=True)
class AccountSnapshot:
    """Point-in-time account state used by the risk guard."""

    cash_vnd: int
    equity_vnd: int
    daily_pnl_pct: float
    positions: Mapping[str, int] = field(default_factory=dict)
    open_order_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class RiskLimits:
    """Pre-trade limits. Percent fields are in percent units (1.0 == 1%)."""

    allowed_tickers: tuple[str, ...] = G2_ALLOWED_TICKERS
    max_order_notional_vnd: int = G2_MAX_ORDER_NOTIONAL_VND
    max_position_weight: float = G2_MAX_POSITION_WEIGHT
    daily_loss_cap_pct: float = G2_DAILY_LOSS_CAP_PCT
    lot_size: int = G2_LOT_SIZE

    @classmethod
    def g2_defaults(cls) -> "RiskLimits":
        """G2 Small Live defaults: ETF-only, VND 20m, 1% daily loss, 100 lots."""
        return cls(
            allowed_tickers=G2_ALLOWED_TICKERS,
            max_order_notional_vnd=G2_MAX_ORDER_NOTIONAL_VND,
            max_position_weight=G2_MAX_POSITION_WEIGHT,
            daily_loss_cap_pct=G2_DAILY_LOSS_CAP_PCT,
            lot_size=G2_LOT_SIZE,
        )

    # Short alias for the G2 Small Live preset.
    g2 = g2_defaults


@dataclass(frozen=True)
class ReconcileReport:
    """Daily audit-vs-broker reconciliation outcome.

    `matched` / `unmatched_approvals` hold client order_ids;
    `unexpected_broker_orders` holds broker_order_ids unknown to the audit log.
    """

    reconcile_date: date
    matched: tuple[str, ...] = ()
    unmatched_approvals: tuple[str, ...] = ()
    unexpected_broker_orders: tuple[str, ...] = ()
    ok: bool = True


@dataclass(frozen=True)
class G2ReadinessReport:
    """Pre-live gate outcome: (check_name, passed, detail) triples."""

    ready: bool
    checks: tuple[tuple[str, bool, str], ...] = ()


def order_payload_canonical(order: OrderRequest) -> str:
    """Canonical string over exactly the approval-bound order fields."""
    payload = {
        "order_id": order.order_id,
        "ticker": order.ticker,
        "side": order.side,
        "shares": order.shares,
        "limit_price_vnd": order.limit_price_vnd,
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def order_payload_sha256(order: OrderRequest) -> str:
    """SHA-256 binding an approval proof to (order_id, ticker, side, shares, price)."""
    return hashlib.sha256(order_payload_canonical(order).encode("utf-8")).hexdigest()


def approval_for(
    order: OrderRequest, approver: str, timestamp_utc: datetime | None = None
) -> ApprovalProof:
    """Build the ApprovalProof a human approver signs for `order`."""
    return ApprovalProof(
        order_id=order.order_id,
        approver=approver,
        timestamp_utc=timestamp_utc or datetime.now(timezone.utc),
        payload_sha256=order_payload_sha256(order),
    )
