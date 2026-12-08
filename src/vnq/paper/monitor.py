"""vnq.paper.monitor: G1 paper-trading health gate (kill/demote rules).

``check_g1_health`` flags the paper book unhealthy when any G1 rule
breaches: drawdown worse than the backtest worst max-drawdown over the
same horizon, any unfillable order incident (locked limit, insufficient
settled shares, >10% ADTV and friends — recorded by the ledger), or any
unresolved data incident.
"""

import json
from pathlib import Path

from vnq.paper._types import G1HealthReport
from vnq.paper.ledger import PaperLedger


def _incident_rows(ledger: PaperLedger) -> list[dict]:
    """Incident rows, re-read from disk when the log exists so incidents
    appended after this ledger instance loaded are still counted."""
    path = Path(ledger.state_dir) / "incidents.jsonl"
    if path.is_file():
        rows = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        return rows
    return list(ledger.incidents)


def _worst_drawdown(ledger: PaperLedger) -> float:
    """Most negative marked drawdown (signed fraction, <= 0)."""
    worst = ledger.max_drawdown
    peak = 0.0
    for snap in ledger.nav_history:
        peak = max(peak, snap.total_nav_vnd)
        if peak > 0:
            worst = min(worst, snap.total_nav_vnd / peak - 1.0)
    return worst


def check_g1_health(
    ledger: PaperLedger, *, backtest_worst_mdd: float = -0.25
) -> G1HealthReport:
    """Evaluate the G1 kill/demote rules against the ledger's history."""
    if backtest_worst_mdd > 0:
        raise ValueError(
            f"backtest_worst_mdd must be <= 0 (signed fraction), got {backtest_worst_mdd}"
        )
    incidents = _incident_rows(ledger)
    unfillable = [
        i for i in incidents if str(i.get("kind", "")).startswith("unfillable")
    ]
    data_open = [
        i
        for i in incidents
        if str(i.get("kind", "")).startswith("data") and not i.get("resolved", False)
    ]
    max_drawdown = _worst_drawdown(ledger)

    alerts = []
    if max_drawdown < backtest_worst_mdd:
        alerts.append(
            f"max drawdown {max_drawdown:.2%} worse than backtest worst "
            f"{backtest_worst_mdd:.2%}"
        )
    if unfillable:
        kinds = ", ".join(sorted({str(i.get("kind", "unfillable")) for i in unfillable}))
        alerts.append(
            f"{len(unfillable)} unfillable order incident(s) ({kinds}): orders that "
            "could not have filled (locked limit / insufficient settled shares / "
            ">10% ADTV participation)"
        )
    if data_open:
        alerts.append(
            f"{len(data_open)} unresolved data incident(s) open"
        )
    return G1HealthReport(
        healthy=not alerts,
        alerts=tuple(alerts),
        max_drawdown=max_drawdown,
        unfillable_count=len(unfillable),
        data_incidents=len(data_open),
    )


__all__ = ["check_g1_health"]
