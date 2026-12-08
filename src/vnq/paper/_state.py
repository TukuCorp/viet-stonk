"""vnq.paper._state: JSON/JSONL persistence helpers for the paper ledger.

Pure (de)serialisation between the typed records in ``_types`` and the
on-disk shapes: ``state.json`` snapshot plus append-only JSONL logs.
No ledger logic lives here, so ``ledger.py`` stays focused on trading.
"""

import json
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from vnq.paper._types import (
    FillRecord,
    NavSnapshot,
    PendingSettlement,
    Position,
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """All rows of a JSONL file ([] when missing/blank)."""
    if not Path(path).is_file():
        return []
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def append_jsonl(path: Path, row: Mapping[str, Any]) -> None:
    """Append one JSON object line (the only way logs are ever written)."""
    with Path(path).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")


def build_state_payload(
    *,
    initial_cash_vnd: float,
    cash_vnd: float,
    cost_name: str,
    positions: Mapping[str, Position],
    pending: Sequence[PendingSettlement],
    peak_nav_vnd: float,
    max_drawdown: float,
    benchmark_nav_vnd: float | None,
    realized_pnl_vnd: float,
) -> dict[str, Any]:
    """The ``state.json`` snapshot dict for the current ledger."""
    return {
        "version": 1,
        "initial_cash_vnd": initial_cash_vnd,
        "cash_vnd": cash_vnd,
        "cost_name": cost_name,
        "peak_nav_vnd": peak_nav_vnd,
        "max_drawdown": max_drawdown,
        "benchmark_nav_vnd": benchmark_nav_vnd,
        "realized_pnl_vnd": realized_pnl_vnd,
        "positions": {
            t: {
                "ticker": p.ticker,
                "total_shares": p.total_shares,
                "settled_shares": p.settled_shares,
                "avg_cost_vnd": p.avg_cost_vnd,
            }
            for t, p in sorted(positions.items())
        },
        "pending_settlements": [
            {
                "ticker": p.ticker,
                "shares": p.shares,
                "settle_date": p.settle_date.isoformat(),
                "side": p.side,
                "cash_vnd": p.cash_vnd,
            }
            for p in pending
        ],
    }


def write_state(path: Path, payload: Mapping[str, Any]) -> None:
    Path(path).write_text(
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def positions_from_state(state: Mapping[str, Any]) -> dict[str, Position]:
    out = {}
    for ticker, p in (state.get("positions") or {}).items():
        out[str(ticker)] = Position(
            ticker=str(p.get("ticker", ticker)),
            total_shares=int(p.get("total_shares", 0)),
            settled_shares=int(p.get("settled_shares", 0)),
            avg_cost_vnd=float(p.get("avg_cost_vnd", 0.0)),
        )
    return out


def pending_from_state(state: Mapping[str, Any]) -> list[PendingSettlement]:
    return [
        PendingSettlement(
            ticker=str(p["ticker"]),
            shares=int(p["shares"]),
            settle_date=date.fromisoformat(str(p["settle_date"])),
            side=str(p["side"]),  # type: ignore[arg-type]
            cash_vnd=float(p.get("cash_vnd", 0.0)),
        )
        for p in state.get("pending_settlements") or []
    ]


def fills_from_rows(rows: Sequence[Mapping[str, Any]]) -> list[FillRecord]:
    return [
        FillRecord(
            order_id=str(r["order_id"]),
            fill_date=date.fromisoformat(str(r["fill_date"])),
            ticker=str(r["ticker"]),
            side=str(r["side"]),  # type: ignore[arg-type]
            shares=int(r["shares"]),
            fill_price_vnd=float(r["fill_price_vnd"]),
            fee_vnd=float(r.get("fee_vnd", 0.0)),
            tax_vnd=float(r.get("tax_vnd", 0.0)),
            slippage_vnd=float(r.get("slippage_vnd", 0.0)),
        )
        for r in rows
    ]


def navs_from_rows(rows: Sequence[Mapping[str, Any]]) -> list[NavSnapshot]:
    out = []
    for r in rows:
        bench = r.get("benchmark_nav_vnd")
        out.append(
            NavSnapshot(
                as_of_date=date.fromisoformat(str(r["as_of_date"])),
                cash_vnd=float(r["cash_vnd"]),
                equity_vnd=float(r["equity_vnd"]),
                total_nav_vnd=float(r["total_nav_vnd"]),
                drawdown=float(r.get("drawdown", 0.0)),
                benchmark_nav_vnd=None if bench is None else float(bench),
            )
        )
    return out
