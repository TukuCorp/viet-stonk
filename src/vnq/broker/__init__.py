"""vnq.broker: P7 live broker adapters, risk guard, executor & reconciliation.

Public surface only; implementation lives in `_types`, `_transport`,
`adapters`, `risk` and `executor`. Safe by default: live submission fails
closed unless `LIVE_TRADING_ARMED=1` and every human-approval/risk check pass.
"""

from vnq.broker._transport import (
    RecordedRequest,
    RecordedTransport,
    Transport,
    TransportError,
    UrllibTransport,
)
from vnq.broker._types import (
    G2_ALLOWED_TICKERS,
    AccountSnapshot,
    ApprovalProof,
    BrokerFill,
    BrokerOrderAck,
    G2ReadinessReport,
    OrderRequest,
    ReconcileReport,
    RiskLimits,
    Side,
    approval_for,
    order_payload_sha256,
)
from vnq.broker.adapters import (
    BrokerAdapter,
    BrokerError,
    MockBroker,
    SsiBroker,
    TcbsBroker,
)
from vnq.broker.executor import (
    G2Gate,
    LiveNotArmedError,
    SafeExecutor,
    reconcile_daily,
)
from vnq.broker.risk import KillSwitch, RiskGuard, RiskViolationError

__all__ = [
    "G2_ALLOWED_TICKERS",
    "AccountSnapshot",
    "ApprovalProof",
    "BrokerAdapter",
    "BrokerError",
    "BrokerFill",
    "BrokerOrderAck",
    "G2Gate",
    "G2ReadinessReport",
    "KillSwitch",
    "LiveNotArmedError",
    "MockBroker",
    "OrderRequest",
    "ReconcileReport",
    "RecordedRequest",
    "RecordedTransport",
    "RiskGuard",
    "RiskLimits",
    "RiskViolationError",
    "SafeExecutor",
    "Side",
    "SsiBroker",
    "TcbsBroker",
    "Transport",
    "TransportError",
    "UrllibTransport",
    "approval_for",
    "order_payload_sha256",
    "reconcile_daily",
]
