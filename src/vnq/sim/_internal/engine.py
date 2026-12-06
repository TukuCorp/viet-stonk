"""The VN friction simulation engine (internal; owns invariant I2).

Only `vnq.trials.run` may call `simulate`. The engine:

- builds a weekly/monthly rebalance calendar over trading days,
- asks the strategy for target weights at the close of T using a Market
  built on `store.as_of(T 15:00 ICT)` (I1: nothing knowable later leaks in),
- sizes orders in 100-share lots from raw prices, fills them at the close
  of T+2 (the daily-bar stand-in for the T+2 afternoon session), skipping
  fills locked at the price band, capping each order at 10% of ADTV, and
  charging commission, half-spread slippage, the 0.10% sale tax and — when
  bars carry a per-share cash-dividend column — 5% tax on cash dividends,
- marks a daily NAV and reports CAGR, annualized Sharpe (0% risk-free),
  max drawdown (signed: the worst peak-to-trough fraction, <= 0) and
  one-way annualized turnover (half of buys+sells notional over mean NAV,
  per year).

Orders that cannot fill (no bar on the fill day, locked limit, zero
participation allowance, unaffordable lots) are dropped, not queued; the
next rebalance recomputes targets from the then-current book. Split-like
`adj_factor` jumps scale held shares so marked value stays continuous.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Sequence

import pandas as pd

from vnq.costs import COSTS, CostModel
from vnq.sim._internal.frictions import (
    cap_participation,
    half_spread_bps,
    is_locked_limit,
    net_cash_dividend,
    round_lot,
    settlement_date,
    trade_cost,
)

ICT = timezone(timedelta(hours=7), "ICT")
_DIVIDEND_COLUMNS = ("cash_dividend", "dividend_per_share", "div_vnd", "dividend")
_WEEK_TOL = 1e-9


@dataclass(frozen=True)
class SimResult:
    nav: pd.Series
    trades: pd.DataFrame
    turnover: float
    cagr: float
    sharpe: float
    mdd: float


def _ict_close(day: date) -> datetime:
    return datetime.combine(day, time(15, 0), tzinfo=ICT)


def _as_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _resolve_cost(cost: CostModel | str) -> CostModel:
    if isinstance(cost, CostModel):
        return cost
    try:
        return COSTS[str(cost)]
    except KeyError as exc:
        raise ValueError(f"unknown cost preset {cost!r}: expected one of {sorted(COSTS)}") from exc


def _trading_days(store, start: date, end: date) -> list[date]:
    """Trading calendar in [start, end]: distinct bars_daily dates visible
    at the end close. Falls back to business days when the store carries no
    bars (documented assumption; real stores always take the first path)."""
    try:
        view = store.as_of(_ict_close(end))
        df = view.read("bars_daily", start=start, end=end)
        if df is not None and len(df) and "date" in df.columns:
            days = sorted({_as_date(d) for d in df["date"]})
            if days:
                return days
    except Exception:
        pass
    return [d.date() for d in pd.bdate_range(start, end)]


def _rebalance_dates(days: Sequence[date], rebalance: str) -> set[date]:
    if rebalance not in ("W", "M"):
        raise ValueError(f"rebalance must be 'W' or 'M', got {rebalance!r}")
    firsts: set[date] = set()
    seen: set[tuple[int, int]] = set()
    for day in days:
        key = day.isocalendar()[:2] if rebalance == "W" else (day.year, day.month)
        key_t = (int(key[0]), int(key[1]))
        if key_t not in seen:
            seen.add(key_t)
            firsts.add(day)
    return firsts


def _validate_weights(raw: Any) -> dict[str, float]:
    if not isinstance(raw, pd.Series):
        raise ValueError(
            f"strategy must return target weights as pd.Series, got {type(raw).__name__}"
        )
    try:
        values = pd.to_numeric(raw, errors="raise").astype(float)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"strategy weights must be numeric: {exc}") from exc
    if values.isna().any():
        raise ValueError("strategy weights contain missing values")
    weights = {str(t): float(w) for t, w in values.items()}
    for ticker, w in weights.items():
        if w < -1e-12:
            raise ValueError(f"negative weight for {ticker}: {w} (long-only, no shorting)")
    weights = {t: max(w, 0.0) for t, w in weights.items()}
    total = sum(weights.values())
    if total > 1.0 + _WEEK_TOL:
        raise ValueError(f"strategy weights sum to {total} > 1.0 (remainder must be cash)")
    return weights


def _bars_by_ticker(market, tickers: Sequence[str], day: date) -> dict[str, dict[str, Any]]:
    if not tickers:
        return {}
    bars = market.bars(list(tickers), day, day)
    out: dict[str, dict[str, Any]] = {}
    if bars is None or len(bars) == 0:
        return out
    for _, row in bars.iterrows():
        out[str(row["ticker"])] = row.to_dict()
    return out


def _history(market, ticker: str, start: date, end: date) -> pd.DataFrame:
    if end < start:
        return pd.DataFrame()
    bars = market.bars([ticker], start, end)
    if bars is None or len(bars) == 0:
        return pd.DataFrame()
    bars = bars.copy()
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    return bars.sort_values("date").reset_index(drop=True)


def _adtv(market, ticker: str, calendar: Sequence[date], idx: int) -> tuple[float, float]:
    """(ADTV in VND, ADTV in shares) over the 20 trading days before idx."""
    if idx <= 0:
        return 0.0, 0.0
    hist = _history(market, ticker, calendar[max(0, idx - 25)], calendar[idx - 1]).tail(20)
    if hist.empty or "volume" not in hist.columns:
        return 0.0, 0.0
    volumes = pd.to_numeric(hist["volume"], errors="coerce")
    adtv_shares = float(volumes.mean()) if volumes.notna().any() else 0.0
    if "value_vnd" in hist.columns:
        values = pd.to_numeric(hist["value_vnd"], errors="coerce")
        if values.notna().any() and float(values.sum()) > 0:
            return float(values.mean()), adtv_shares
    closes = pd.to_numeric(hist.get("close"), errors="coerce")
    return float((volumes * closes).mean()), adtv_shares


def _prev_close(market, ticker: str, calendar: Sequence[date], idx: int) -> float | None:
    if idx <= 0:
        return None
    hist = _history(market, ticker, calendar[max(0, idx - 25)], calendar[idx - 1])
    if hist.empty or "close" not in hist.columns:
        return None
    close = float(hist["close"].iloc[-1])
    return close if close > 0 else None


def _metrics(nav: pd.Series, trades: pd.DataFrame, initial_cash: float) -> tuple[float, float, float, float]:
    if len(nav) < 2:
        return 0.0, 0.0, 0.0, 0.0
    years = max((_as_date(nav.index[-1]) - _as_date(nav.index[0])).days, 0) / 365.25
    start_value = float(nav.iloc[0]) or initial_cash
    end_value = float(nav.iloc[-1])
    cagr = 0.0
    if years > 0 and start_value > 0 and end_value > 0:
        cagr = (end_value / start_value) ** (1.0 / years) - 1.0
    returns = nav.pct_change().dropna()
    sharpe = 0.0
    if len(returns) >= 2:
        std = float(returns.std(ddof=1))
        if std > 0:
            sharpe = float(returns.mean()) / std * (252.0**0.5)
    running_max = nav.cummax()
    drawdown = nav / running_max - 1.0
    mdd = float(drawdown.min()) if len(drawdown) else 0.0
    turnover = 0.0
    if years > 0 and len(trades) and "notional" in trades.columns:
        mean_nav = float(nav.mean())
        if mean_nav > 0:
            turnover = 0.5 * float(trades["notional"].sum()) / mean_nav / years
    return cagr, sharpe, mdd, turnover


def simulate(
    strategy,
    params: Mapping[str, Any],
    start: date,
    end: date,
    cost: CostModel | str,
    store,
    *,
    initial_cash: float = 1_000_000_000.0,
    market_factory=None,
) -> SimResult:
    """Run `strategy` over [start, end] under the VN friction rules.

    `cost` is a `CostModel` (presets in `vnq.costs.COSTS`) or a preset name.
    `market_factory(view) -> Market` defaults to a lazy
    `from vnq.market import Market`, so tests can inject a minimal adapter.
    """
    if end < start:
        raise ValueError(f"end {end} is before start {start}")
    if initial_cash <= 0:
        raise ValueError(f"initial_cash must be positive, got {initial_cash}")
    cost_model = _resolve_cost(cost)
    if market_factory is None:
        from vnq.market import Market

        market_factory = Market

    calendar = _trading_days(store, start, end)
    if not calendar:
        raise ValueError(f"no trading days between {start} and {end}")
    rebalance_days = _rebalance_dates(calendar, str(getattr(strategy, "rebalance", "")))
    params = dict(params or {})

    cash = float(initial_cash)
    positions: dict[str, int] = {}
    last_adj: dict[str, float] = {}
    last_close: dict[str, float] = {}
    pending: dict[date, list[dict[str, Any]]] = {}
    trade_rows: list[dict[str, Any]] = []
    nav_values: list[float] = []
    nav_index: list[date] = []

    for idx, day in enumerate(calendar):
        market_today = market_factory(store.as_of(_ict_close(day)))
        orders_today = pending.pop(day, [])
        tickers_today = sorted({*positions, *(o["ticker"] for o in orders_today)})
        bars_today = _bars_by_ticker(market_today, tickers_today, day)
        for ticker, row in bars_today.items():
            if row.get("close") is not None and float(row["close"]) > 0:
                last_close[ticker] = float(row["close"])

        # Split-like adj_factor jumps scale shares held before today's fills.
        for ticker in list(positions):
            if positions[ticker] == 0 or ticker not in bars_today:
                continue
            adj = bars_today[ticker].get("adj_factor")
            if adj is None or pd.isna(adj):
                continue
            adj = float(adj)
            if adj <= 0:
                continue
            prev = last_adj.get(ticker)
            if prev is not None and prev > 0 and abs(adj / prev - 1.0) > 1e-12:
                positions[ticker] = int(round(positions[ticker] * adj / prev))
            last_adj[ticker] = adj
        dividend_basis = dict(positions)

        # Fills: sells before buys, tickers alphabetical for determinism.
        for order in sorted(
            orders_today, key=lambda o: (o["side"] != "sell", o["ticker"])
        ):
            ticker, side = order["ticker"], order["side"]
            bar = bars_today.get(ticker)
            if bar is None or bar.get("close") is None:
                continue
            close = float(bar["close"])
            if close <= 0:
                continue
            ref = _prev_close(market_today, ticker, calendar, idx)
            if ref is not None:
                locked = is_locked_limit(
                    float(bar.get("open", close)), float(bar.get("high", close)),
                    float(bar.get("low", close)), close, ref,
                    str(bar.get("exchange", "HOSE") or "HOSE"), side,
                )
                if locked:
                    continue
            adtv_vnd, adtv_shares = _adtv(market_today, ticker, calendar, idx)
            hs_bps = half_spread_bps(adtv_vnd)
            desired = order["shares"]
            if adtv_shares > 0:
                signed = desired if side == "buy" else -desired
                desired = abs(cap_participation(signed, adtv_shares))
            hs_frac = hs_bps / 10_000.0
            if side == "sell":
                filled = min(desired, positions.get(ticker, 0))
                if filled <= 0:
                    continue
                notional = filled * close
                cost_vnd = trade_cost(notional, "sell", cost_model, hs_bps)
                cash += notional - cost_vnd
                positions[ticker] -= filled
                exec_price = close * (1.0 - hs_frac)
            else:
                unit_cash = close + trade_cost(float(close), "buy", cost_model, hs_bps)
                affordable = round_lot(cash / unit_cash) if unit_cash > 0 else 0
                filled = min(desired, affordable)
                if filled <= 0:
                    continue
                notional = filled * close
                cost_vnd = trade_cost(notional, "buy", cost_model, hs_bps)
                cash -= notional + cost_vnd
                positions[ticker] = positions.get(ticker, 0) + filled
                exec_price = close * (1.0 + hs_frac)
            if positions.get(ticker, 0) == 0:
                positions.pop(ticker, None)
            trade_rows.append(
                {
                    "date": day,
                    "signal_date": order["signal_date"],
                    "ticker": ticker,
                    "side": side,
                    "shares": filled,
                    "price": close,
                    "exec_price": exec_price,
                    "notional": filled * exec_price,
                    "cost": cost_vnd,
                }
            )

        # Cash dividends on shares held into today (pre-fill basis).
        for ticker, shares in dividend_basis.items():
            if shares <= 0 or ticker not in bars_today:
                continue
            row = bars_today[ticker]
            div_col = next((c for c in _DIVIDEND_COLUMNS if c in row), None)
            if div_col is None or row.get(div_col) is None:
                continue
            per_share = float(row[div_col])
            if per_share > 0:
                cash += net_cash_dividend(shares * per_share, cost_model)

        nav_value = cash + sum(
            shares * last_close.get(ticker, 0.0) for ticker, shares in positions.items()
        )
        nav_values.append(float(nav_value))
        nav_index.append(day)

        # Signal at today's close (I1 via as_of), fill at T+2. Reuse today's
        # Market instance: it is built on the identical as_of(_ict_close(day))
        # view, so signals see exactly the same PIT data.
        if day in rebalance_days:
            market_at_t = market_today
            weights = _validate_weights(
                strategy.target_weights(market_at_t, day, params)
            )
            signal_bars = _bars_by_ticker(
                market_at_t, sorted({*positions, *weights}), day
            )
            fill_day = settlement_date(day, calendar)
            if fill_day is None or fill_day > end:
                continue
            orders: list[dict[str, Any]] = []
            for ticker in sorted({*positions, *weights}):
                target = weights.get(ticker, 0.0)
                price = None
                if ticker in signal_bars and signal_bars[ticker].get("close") is not None:
                    price = float(signal_bars[ticker]["close"])
                elif ticker in last_close:
                    price = last_close[ticker]
                if target > 0 and (price is None or price <= 0):
                    continue
                desired = round_lot(nav_values[-1] * target / price) if price else 0
                delta = desired - positions.get(ticker, 0)
                if delta == 0:
                    continue
                orders.append(
                    {
                        "ticker": ticker,
                        "side": "buy" if delta > 0 else "sell",
                        "shares": abs(int(delta)),
                        "signal_date": day,
                    }
                )
            if orders:
                pending.setdefault(fill_day, []).extend(orders)

    nav = pd.Series(nav_values, index=pd.Index(nav_index, name="date"))
    trades = pd.DataFrame(
        trade_rows,
        columns=[
            "date", "signal_date", "ticker", "side", "shares",
            "price", "exec_price", "notional", "cost",
        ],
    )
    cagr, sharpe, mdd, turnover = _metrics(nav, trades, initial_cash)
    return SimResult(nav=nav, trades=trades, turnover=turnover, cagr=cagr, sharpe=sharpe, mdd=mdd)
