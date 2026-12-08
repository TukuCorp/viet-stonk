"""vnq.paper: P6 paper trading — ledger, proposals, approval gate, G1 monitor.

Clean-room paper book over JSON/JSONL state (no DuckDB in this package):
T+2 settlement and 100-share lots in the ledger, strategy target weights
turned into board-lot orders, the Circular 121 human approval list
(HTML + stdlib localhost server), and the G1 kill/demote health check.
"""

from vnq.paper._types import (
    ApprovalRecord,
    FillRecord,
    G1HealthReport,
    NavSnapshot,
    PendingSettlement,
    Position,
    ProposedOrder,
    order_payload_sha256,
)
from vnq.paper.approve import (
    ApproveStore,
    create_approve_server,
    render_approve_html,
    serve_approve_ui,
)
from vnq.paper.ledger import PaperLedger
from vnq.paper.monitor import check_g1_health
from vnq.paper.proposals import propose_orders

__all__ = [
    "ApprovalRecord",
    "ApproveStore",
    "FillRecord",
    "G1HealthReport",
    "NavSnapshot",
    "PaperLedger",
    "PendingSettlement",
    "Position",
    "ProposedOrder",
    "check_g1_health",
    "create_approve_server",
    "order_payload_sha256",
    "propose_orders",
    "render_approve_html",
    "serve_approve_ui",
]
