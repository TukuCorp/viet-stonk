"""vnq.paper.ledger: the G1 paper-trading ledger (JSON + JSONL, no DuckDB).

State lives under one directory: ``state.json`` (current snapshot) plus
append-only ``fills.jsonl`` / ``nav.jsonl`` / ``incidents.jsonl`` logs
(serialisation in ``_state``). Reconstructing a ``PaperLedger`` on the
same directory reloads it.

VN rules enforced here: 100-share board lots, long-only, T+2 business-day
settlement (bought on T, cannot sell before T+2; sell proceeds land in
cash on T+2), locked-limit and out-of-band fills refused and logged as
unfillable incidents, 0.1% sale tax and 5% dividend tax via
``vnq.costs.COSTS``. Business days are Mon-Fri; no holiday calendar is
available to this package (documented assumption).
"""

import json
from collections.abc import Mapping
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from vnq.costs import COSTS
from vnq.paper import _reports, _state
from vnq.paper._types import (
    FillRecord,
    NavSnapshot,
    PendingSettlement,
    Position,
    ProposedOrder,
)

LOT_SIZE = 100


def add_business_days(day: date, n: int) -> date:
    """``day`` plus ``n`` Mon-Fri business days (n=0 returns ``day``)."""
    if n < 0:
        raise ValueError(f"n must be >= 0, got {n}")
    result, remaining = day, n
    while remaining > 0:
        result += timedelta(days=1)
        if result.weekday() < 5:
            remaining -= 1
    return result


def settlement_date(trade_date: date) -> date:
    """T+2 business-day settlement date for a fill on ``trade_date``."""
    return add_business_days(trade_date, 2)


class PaperLedger:
    """Append-only paper account persisted under ``state_dir``."""

    def __init__(self, state_dir: Path, initial_cash_vnd: float = 20_000_000.0,
                 cost_name: str = "ssi") -> None:
        if cost_name not in COSTS:
            raise ValueError(f"unknown cost preset {cost_name!r}: expected one of {sorted(COSTS)}")
        if initial_cash_vnd < 0:
            raise ValueError(f"initial_cash_vnd must be >= 0, got {initial_cash_vnd}")
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.initial_cash_vnd = float(initial_cash_vnd)
        self.cost_name = cost_name
        self._cash_vnd = float(initial_cash_vnd)
        self.positions: dict[str, Position] = {}
        self._pending: list[PendingSettlement] = []
        self._fills: list[FillRecord] = []
        self._nav_history: list[NavSnapshot] = []
        self._incidents: list[dict[str, Any]] = []
        self._peak_nav_vnd = float(initial_cash_vnd)
        self._max_drawdown = 0.0
        self._benchmark_nav_vnd: float | None = None
        self.realized_pnl_vnd = 0.0
        self._load()

    # -- persistence ---------------------------------------------------------

    def _append_jsonl(self, name: str, row: Mapping[str, Any]) -> None:
        _state.append_jsonl(self.state_dir / name, row)

    def _save_state(self) -> None:
        _state.write_state(self.state_dir / "state.json", _state.build_state_payload(
            initial_cash_vnd=self.initial_cash_vnd, cash_vnd=self._cash_vnd,
            cost_name=self.cost_name, positions=self.positions, pending=self._pending,
            peak_nav_vnd=self._peak_nav_vnd, max_drawdown=self._max_drawdown,
            benchmark_nav_vnd=self._benchmark_nav_vnd, realized_pnl_vnd=self.realized_pnl_vnd,
        ))

    def _load(self) -> None:
        path = self.state_dir / "state.json"
        if path.is_file():
            state = json.loads(path.read_text(encoding="utf-8"))
            self.initial_cash_vnd = float(state.get("initial_cash_vnd", self.initial_cash_vnd))
            self._cash_vnd = float(state.get("cash_vnd", self.initial_cash_vnd))
            self.cost_name = str(state.get("cost_name", self.cost_name))
            self._peak_nav_vnd = float(state.get("peak_nav_vnd", self.initial_cash_vnd))
            self._max_drawdown = float(state.get("max_drawdown", 0.0))
            bench = state.get("benchmark_nav_vnd")
            self._benchmark_nav_vnd = None if bench is None else float(bench)
            self.realized_pnl_vnd = float(state.get("realized_pnl_vnd", 0.0))
            self.positions = _state.positions_from_state(state)
            self._pending = _state.pending_from_state(state)
        self._fills = _state.fills_from_rows(_state.read_jsonl(self.state_dir / "fills.jsonl"))
        self._nav_history = _state.navs_from_rows(_state.read_jsonl(self.state_dir / "nav.jsonl"))
        self._incidents = _state.read_jsonl(self.state_dir / "incidents.jsonl")

    # -- public views ----------------------------------------------------------

    @property
    def cash_vnd(self) -> float:
        return self._cash_vnd

    @property
    def cash(self) -> float:
        """Alias for :attr:`cash_vnd`."""
        return self._cash_vnd

    @property
    def pending_settlements(self) -> list[PendingSettlement]:
        return self._pending

    @property
    def pending(self) -> list[PendingSettlement]:
        """Alias for :attr:`pending_settlements`."""
        return self._pending

    @property
    def fills(self) -> list[FillRecord]:
        return self._fills

    @property
    def nav_history(self) -> list[NavSnapshot]:
        return self._nav_history

    @property
    def incidents(self) -> list[dict[str, Any]]:
        return self._incidents

    @property
    def peak_nav_vnd(self) -> float:
        return self._peak_nav_vnd

    @property
    def max_drawdown(self) -> float:
        """Worst (most negative) drawdown ever marked, signed fraction."""
        return self._max_drawdown

    @property
    def unfillable_count(self) -> int:
        return sum(1 for i in self._incidents if str(i.get("kind", "")).startswith("unfillable"))

    @property
    def data_incident_count(self) -> int:
        return sum(1 for i in self._incidents
                   if str(i.get("kind", "")).startswith("data") and not i.get("resolved", False))

    # -- incidents ---------------------------------------------------------------

    def record_incident(self, kind: str, detail: str = "", *, ticker: str = "",
                        order_id: str = "", resolved: bool = False) -> dict[str, Any]:
        """Append one incident row to ``incidents.jsonl`` (append-only)."""
        row: dict[str, Any] = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(), "kind": kind,
            "detail": detail, "ticker": ticker, "order_id": order_id, "resolved": bool(resolved),
        }
        self._incidents.append(row)
        self._append_jsonl("incidents.jsonl", row)
        return row

    def log_incident(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """Alias for :meth:`record_incident`."""
        return self.record_incident(*args, **kwargs)

    def add_data_incident(self, detail: str = "") -> dict[str, Any]:
        """Record an unresolved data incident (e.g. missing bars)."""
        return self.record_incident("data_incident", detail)

    def _refuse(self, kind: str, message: str, order: ProposedOrder) -> None:
        self.record_incident(kind, message, ticker=order.ticker, order_id=order.order_id)
        raise ValueError(message)

    # -- settlement ----------------------------------------------------------------

    def settle(self, as_of: date) -> list[PendingSettlement]:
        """Mature pending settlements dated on/before ``as_of`` (BUY shares
        become settled; SELL proceeds land in cash). Returns matured rows."""
        matured, remaining = [], []
        for pend in self._pending:
            if pend.settle_date > as_of:
                remaining.append(pend)
            elif pend.side == "BUY":
                matured.append(pend)
                pos = self.positions.setdefault(pend.ticker, Position(ticker=pend.ticker))
                pos.settled_shares += pend.shares
            else:
                matured.append(pend)
                self._cash_vnd += pend.cash_vnd
        if matured:
            self._pending = remaining
            self._save_state()
        return matured

    # -- fills -----------------------------------------------------------------------

    def apply_fill(self, order: ProposedOrder, fill_price: float, fill_date: date, *,
                   prev_close: float | None = None, band_limit: float = 0.07,
                   locked_limit: bool = False) -> FillRecord:
        """Apply one fill, enforcing lots, settled-share and band rules.

        Refusals (board lot, locked limit, out-of-band vs ``prev_close``,
        sell above settled shares, buy above cash) raise ``ValueError``
        and append an unfillable incident. Commission comes from
        ``COSTS[self.cost_name]``; sells also pay the 0.1% sale tax. BUY
        cash leaves now; SELL cash matures at T+2 via :meth:`settle`.
        ``slippage_vnd`` is the adverse move vs the limit price
        (informational: the fill price is what changed hands).
        """
        if order.side not in ("BUY", "SELL"):
            self._refuse("unfillable_invalid_side", f"side must be BUY/SELL, got {order.side!r}", order)
        if order.shares <= 0 or order.shares % LOT_SIZE != 0:
            self._refuse("unfillable_board_lot",
                         f"shares must be a positive 100-share board lot, got {order.shares}", order)
        if fill_price <= 0:
            self._refuse("unfillable_invalid_price", f"fill_price must be > 0, got {fill_price}", order)
        if locked_limit:
            self._refuse("unfillable_locked_limit",
                         f"locked limit: order {order.order_id} could not have filled", order)
        if prev_close is not None:
            if prev_close <= 0:
                self._refuse("unfillable_invalid_price", f"prev_close must be > 0, got {prev_close}", order)
            low, high = prev_close * (1.0 - band_limit), prev_close * (1.0 + band_limit)
            if fill_price < low - 1e-9 or fill_price > high + 1e-9:
                self._refuse("unfillable_out_of_band",
                             f"fill price {fill_price} outside band [{low:.2f}, {high:.2f}]", order)

        cost = COSTS[self.cost_name]
        notional = order.shares * float(fill_price)
        fee = notional * (cost.buy_comm if order.side == "BUY" else cost.sell_comm)
        tax = notional * cost.sale_tax if order.side == "SELL" else 0.0
        limit = order.limit_price_vnd
        adverse = ((fill_price - limit) if order.side == "BUY" else (limit - fill_price)) if limit > 0 else 0.0
        slippage = max(0.0, adverse) * order.shares
        settle_on = settlement_date(fill_date)

        if order.side == "BUY":
            if notional + fee > self._cash_vnd + 1e-9:
                self._refuse("unfillable_insufficient_cash",
                             f"buy notional+fee {notional + fee:.2f} exceeds cash {self._cash_vnd:.2f}", order)
            pos = self.positions.setdefault(order.ticker, Position(ticker=order.ticker))
            new_total = pos.total_shares + order.shares
            pos.avg_cost_vnd = (pos.total_shares * pos.avg_cost_vnd + notional + fee) / new_total
            pos.total_shares = new_total
            self._cash_vnd -= notional + fee
            self._pending.append(PendingSettlement(order.ticker, order.shares, settle_on, "BUY"))
        else:
            pos = self.positions.get(order.ticker) or Position(ticker=order.ticker)
            if order.shares > pos.settled_shares:
                self._refuse("unfillable_insufficient_settled",
                             f"sell {order.shares} exceeds settled shares {pos.settled_shares} "
                             "(T+2 settlement): insufficient settled shares", order)
            self.realized_pnl_vnd += (notional - fee - tax) - order.shares * pos.avg_cost_vnd
            pos.total_shares -= order.shares
            pos.settled_shares -= order.shares
            self._pending.append(PendingSettlement(order.ticker, order.shares, settle_on, "SELL",
                                                   cash_vnd=notional - fee - tax))
        fill = FillRecord(order_id=order.order_id, fill_date=fill_date, ticker=order.ticker,
                          side=order.side, shares=order.shares, fill_price_vnd=float(fill_price),
                          fee_vnd=fee, tax_vnd=tax, slippage_vnd=slippage)
        self._fills.append(fill)
        self._append_jsonl("fills.jsonl", {
            "order_id": fill.order_id, "fill_date": fill.fill_date.isoformat(),
            "ticker": fill.ticker, "side": fill.side, "shares": fill.shares,
            "fill_price_vnd": fill.fill_price_vnd, "fee_vnd": fill.fee_vnd,
            "tax_vnd": fill.tax_vnd, "slippage_vnd": fill.slippage_vnd,
        })
        self._save_state()
        return fill

    # -- dividends, marking, reporting --------------------------------------------

    def apply_cash_dividend(self, ticker: str, gross_per_share_vnd: float, ex_date: date) -> float:
        """Credit the after-tax (5%) cash dividend on shares currently held.
        Returns net VND credited (0.0 when not held). ``ex_date`` is audit
        context; crediting is immediate."""
        if gross_per_share_vnd < 0:
            raise ValueError(f"gross_per_share_vnd must be >= 0, got {gross_per_share_vnd}")
        pos = self.positions.get(str(ticker).upper())
        gross = (pos.total_shares if pos is not None else 0) * float(gross_per_share_vnd)
        net = gross * (1.0 - COSTS[self.cost_name].div_tax)
        if net:
            self._cash_vnd += net
            self._save_state()
        return net

    def holdings_value_vnd(self, prices: Mapping[str, float]) -> float:
        """Holdings value at ``prices``; missing prices use avg cost."""
        upper = {str(k).upper(): float(v) for k, v in prices.items()}
        return sum(pos.total_shares * upper.get(t, pos.avg_cost_vnd)
                   for t, pos in self.positions.items() if pos.total_shares > 0)

    def mark_to_market(self, as_of: date, prices: Mapping[str, float],
                       benchmark_nav: float | None = None) -> NavSnapshot:
        """Snapshot NAV at ``as_of`` prices, update peak/drawdown, append log."""
        if benchmark_nav is not None:
            self._benchmark_nav_vnd = float(benchmark_nav)
        equity = self.holdings_value_vnd(prices)
        total_nav = self._cash_vnd + equity
        self._peak_nav_vnd = max(self._peak_nav_vnd, total_nav)
        drawdown = total_nav / self._peak_nav_vnd - 1.0 if self._peak_nav_vnd > 0 else 0.0
        self._max_drawdown = min(self._max_drawdown, drawdown)
        snap = NavSnapshot(as_of_date=as_of, cash_vnd=self._cash_vnd, equity_vnd=equity,
                           total_nav_vnd=total_nav, drawdown=drawdown,
                           benchmark_nav_vnd=self._benchmark_nav_vnd)
        self._nav_history.append(snap)
        self._append_jsonl("nav.jsonl", {
            "as_of_date": as_of.isoformat(), "cash_vnd": snap.cash_vnd,
            "equity_vnd": snap.equity_vnd, "total_nav_vnd": snap.total_nav_vnd,
            "drawdown": snap.drawdown, "benchmark_nav_vnd": snap.benchmark_nav_vnd,
        })
        self._save_state()
        return snap

    def monthly_report(self, market: object | None = None) -> pd.DataFrame:
        """Month-end NAV table vs benchmark/funds when a market is given."""
        return _reports.monthly_frame(self._nav_history, market)


__all__ = ["LOT_SIZE", "PaperLedger", "add_business_days", "settlement_date"]
