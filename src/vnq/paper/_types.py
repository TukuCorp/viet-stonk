"""vnq.paper._types: typed records for the P6 paper-trading ledger.

Pure dataclasses plus the canonical order-payload hashing used by both
proposals (deterministic ``order_id``/``payload_sha256``) and approvals
(Circular 121 immutable audit record). No I/O lives here.
"""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

Side = Literal["BUY", "SELL"]
ApprovalStatus = Literal["pending", "approved", "rejected", "edited"]
DecisionStatus = Literal["approved", "rejected", "edited"]


@dataclass
class Position:
    """One holding: total shares owned and the settled (sellable) subset."""

    ticker: str
    total_shares: int = 0
    settled_shares: int = 0
    avg_cost_vnd: float = 0.0


@dataclass
class PendingSettlement:
    """A T+2 settlement obligation from a filled order.

    ``cash_vnd`` is the amount maturing into cash on ``settle_date`` for a
    SELL (zero for a BUY, whose cash already left the account); it defaults
    to 0.0 so the spec's four fields construct standalone.
    """

    ticker: str
    shares: int
    settle_date: date
    side: Side
    cash_vnd: float = 0.0


@dataclass
class ProposedOrder:
    """One board-lot order line awaiting human approval (Circular 121)."""

    order_id: str
    trade_date: date
    ticker: str
    side: Side
    shares: int
    limit_price_vnd: float
    est_notional_vnd: float
    est_fee_vnd: float
    reason: str = ""
    band_low: float = 0.0
    band_high: float = 0.0
    adtv_pct: float = 0.0
    payload_sha256: str = ""


@dataclass
class ApprovalRecord:
    """Immutable audit line for one approver decision on one order."""

    order_id: str
    status: ApprovalStatus
    approver: str
    timestamp_utc: datetime
    approved_shares: int = 0
    approved_price_vnd: float = 0.0
    payload_sha256: str = ""
    note: str = ""


@dataclass
class FillRecord:
    """One executed paper fill, with its friction split."""

    order_id: str
    fill_date: date
    ticker: str
    side: Side
    shares: int
    fill_price_vnd: float
    fee_vnd: float = 0.0
    tax_vnd: float = 0.0
    slippage_vnd: float = 0.0


@dataclass
class NavSnapshot:
    """End-of-day account snapshot; ``drawdown`` is <= 0 vs the running peak."""

    as_of_date: date
    cash_vnd: float
    equity_vnd: float
    total_nav_vnd: float
    drawdown: float = 0.0
    benchmark_nav_vnd: float | None = None


@dataclass
class G1HealthReport:
    """G1 kill/demote verdict (brief rules: MDD, unfillable, data incidents)."""

    healthy: bool
    alerts: tuple[str, ...] = ()
    max_drawdown: float = 0.0
    unfillable_count: int = 0
    data_incidents: int = 0


def canonical_order_payload(order: ProposedOrder, *, shares: int | None = None,
                            limit_price_vnd: float | None = None) -> dict:
    """Canonical JSON-able payload of an order (optionally as edited).

    Money/percent fields are rounded to 2dp so the hash is stable across
    float repr noise; keys are sorted by the dumps call in the hash helper.
    """
    return {
        "order_id": order.order_id,
        "trade_date": order.trade_date.isoformat(),
        "ticker": order.ticker,
        "side": order.side,
        "shares": order.shares if shares is None else int(shares),
        "limit_price_vnd": round(
            order.limit_price_vnd if limit_price_vnd is None else float(limit_price_vnd), 2
        ),
        "est_notional_vnd": round(float(order.est_notional_vnd), 2),
        "est_fee_vnd": round(float(order.est_fee_vnd), 2),
        "reason": order.reason,
        "band_low": round(float(order.band_low), 2),
        "band_high": round(float(order.band_high), 2),
        "adtv_pct": round(float(order.adtv_pct), 4),
    }


def payload_sha256(payload: Mapping) -> str:
    """SHA-256 of the canonical JSON encoding of ``payload``."""
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def order_payload_sha256(order: ProposedOrder, *, shares: int | None = None,
                         limit_price_vnd: float | None = None) -> str:
    """Deterministic SHA-256 over an order's canonical payload."""
    return payload_sha256(
        canonical_order_payload(order, shares=shares, limit_price_vnd=limit_price_vnd)
    )


def order_to_dict(order: ProposedOrder) -> dict:
    """JSON-serializable dict for a ProposedOrder (dates as ISO strings)."""
    data = canonical_order_payload(order)
    data["payload_sha256"] = order.payload_sha256 or order_payload_sha256(order)
    return data


def order_from_dict(data: Mapping) -> ProposedOrder:
    """Inverse of :func:`order_to_dict`."""
    raw_date = data["trade_date"]
    trade_date = raw_date if isinstance(raw_date, date) else date.fromisoformat(str(raw_date))
    return ProposedOrder(
        order_id=str(data["order_id"]),
        trade_date=trade_date,
        ticker=str(data["ticker"]),
        side=str(data["side"]),  # type: ignore[arg-type]
        shares=int(data["shares"]),
        limit_price_vnd=float(data["limit_price_vnd"]),
        est_notional_vnd=float(data["est_notional_vnd"]),
        est_fee_vnd=float(data["est_fee_vnd"]),
        reason=str(data.get("reason", "")),
        band_low=float(data.get("band_low", 0.0)),
        band_high=float(data.get("band_high", 0.0)),
        adtv_pct=float(data.get("adtv_pct", 0.0)),
        payload_sha256=str(data.get("payload_sha256", "")),
    )


__all__ = [
    "ApprovalRecord",
    "ApprovalStatus",
    "DecisionStatus",
    "FillRecord",
    "G1HealthReport",
    "NavSnapshot",
    "PendingSettlement",
    "Position",
    "ProposedOrder",
    "Side",
    "canonical_order_payload",
    "order_from_dict",
    "order_payload_sha256",
    "order_to_dict",
    "payload_sha256",
]
