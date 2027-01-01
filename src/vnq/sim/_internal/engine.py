"""The VN friction simulation engine (internal; owns invariant I2).

Only `vnq.trials.run` may call `simulate`. The engine:

- builds a weekly/monthly rebalance calendar over trading days,
- asks the strategy for target weights at the close of T using a Market
  built on `store.as_of(T 15:00 ICT)` (I1: nothing knowable later leaks in),
- sizes orders in 100-share lots from raw prices, fills them at the close
  of T+2 (the daily-bar stand-in for the T+2 afternoon session), skipping
  fills locked at the price band or on a day without volume, capping each order at
  10% of ADTV and of the fill day's own volume, and charging commission, a fee on
  buys paid for with that day's sale money, half-spread slippage, the 0.10% sale tax and — when
  bars carry a per-share cash-dividend column — 5% tax on cash dividends,
- pays interest on idle cash only when the cost preset asks for it,
- marks a daily NAV and reports CAGR, annualized Sharpe (0% risk-free),
  max drawdown (signed: the worst peak-to-trough fraction, <= 0) and
  one-way annualized turnover (half of buys+sells notional over mean NAV,
  per year).

Orders that cannot fill (no bar on the fill day, locked limit, zero
participation allowance, unaffordable lots) are dropped, not queued; the
next rebalance recomputes targets from the then-current book. Corporate
actions are read from today's PIT market view as the event factor between a
ticker's previous bar and today's bar (`f = adj(prev) / adj(today)`): splits
and stock dividends (`f < 0.90` or `f > 1`) rescale held shares and pending
orders, cash dividends (`0.90 <= f < 1`) credit taxed cash. Known delistings
close held shares at last close less `DELISTING_HAIRCUT`.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Sequence

import pandas as pd

from vnq.costs import COSTS, CostModel, demand_rate
from vnq.market import INDEX_TICKER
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
# Assumption: a forced delisting exit recovers only half of the last close;
# there is no liquid market after delisting, so the rest is a real loss.
DELISTING_HAIRCUT = 0.5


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
        if w > 0 and ticker.upper() == INDEX_TICKER:  # its bars carry the whole market's volume, so it would fill
            raise ValueError(f"{INDEX_TICKER} is an index and cannot be bought")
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
    for row in bars.to_dict("records"):
        out[str(row["ticker"])] = row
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


def _window_bars(
    market, tickers: Sequence[str], start: date, day: date
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """(today's bars, previous bars) for `tickers` from one PIT market call."""
    if not tickers:
        return {}, {}
    frame = market.bars(list(tickers), start, day)
    if frame is None or len(frame) == 0:
        return {}, {}
    today: dict[str, dict[str, Any]] = {}
    previous: dict[str, dict[str, Any]] = {}
    # Market.bars is sorted by (date, ticker), so the last row < day per
    # ticker is its previous bar from today's PIT view.
    for row in frame.to_dict("records"):
        ticker = str(row["ticker"])
        row_date = _as_date(row["date"])
        if row_date == day:
            today[ticker] = row
        elif row_date < day:
            previous[ticker] = row
    return today, previous


def _event_factors(
    tickers: Sequence[str], bars_today: dict[str, dict[str, Any]],
    prev_rows: dict[str, dict[str, Any]], last_bar_date: dict[str, date], day: date,
) -> tuple[dict[str, float], dict[str, float]]:
    """PIT event factor f = adj(previous bar) / adj(today's bar) per ticker,
    plus the previous bar's close for dividend and band-reference math."""
    factors: dict[str, float] = {}
    prev_closes: dict[str, float] = {}
    for ticker in tickers:
        if ticker not in bars_today:
            continue
        adj_today = bars_today[ticker].get("adj_factor")
        if adj_today is None or pd.isna(adj_today):
            continue
        try:
            adj_today = float(adj_today)
        except (TypeError, ValueError):
            continue
        if adj_today <= 0:
            continue
        prev_date = last_bar_date.get(ticker)
        if prev_date is None or prev_date >= day:
            continue
        prow = prev_rows.get(ticker)
        if prow is None or _as_date(prow.get("date")) != prev_date:
            continue
        adj_prev = prow.get("adj_factor")
        if adj_prev is None or pd.isna(adj_prev):
            continue
        try:
            adj_prev = float(adj_prev)
        except (TypeError, ValueError):
            continue
        if adj_prev <= 0:
            continue
        factor = adj_prev / adj_today
        if factor > 0:
            factors[ticker] = factor
        close_prev = prow.get("close")
        if close_prev is not None and pd.notna(close_prev) and float(close_prev) > 0:
            prev_closes[ticker] = float(close_prev)
    return factors, prev_closes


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

    # A panel factory already holds every bar date; other markets re-read the store.
    panel_days = getattr(market_factory, "trading_days", None)
    calendar = panel_days(start, end) if panel_days else _trading_days(store, start, end)
    if not calendar:
        raise ValueError(f"no trading days between {start} and {end}")
    rebalance_days = _rebalance_dates(calendar, str(getattr(strategy, "rebalance", "")))
    params = dict(params or {})

    if cost_model.cash_interest:
        demand_rate(calendar[0]), demand_rate(calendar[-1])  # refuse years without a sourced rate

    cash = float(initial_cash)
    positions: dict[str, int] = {}
    last_bar_date: dict[str, date] = {}
    last_close: dict[str, float] = {}
    pending: dict[date, list[dict[str, Any]]] = {}
    trade_rows: list[dict[str, Any]] = []
    nav_values: list[float] = []
    nav_index: list[date] = []

    for idx, day in enumerate(calendar):
        if cost_model.cash_interest and idx:
            # Assumption: sale money still settling earns too; at these rates that is negligible.
            nights = [calendar[idx - 1] + timedelta(days=n) for n in range((day - calendar[idx - 1]).days)]
            cash *= 1.0 + sum(demand_rate(night) for night in nights) / 365
        market_today = market_factory(store.as_of(_ict_close(day)))
        orders_today = pending.pop(day, [])
        pending_tickers = {o["ticker"] for orders in pending.values() for o in orders}
        tickers_today = sorted(
            {*positions, *(o["ticker"] for o in orders_today), *pending_tickers}
        )
        prev_dates = [
            last_bar_date[ticker]
            for ticker in tickers_today
            if last_bar_date.get(ticker) is not None and last_bar_date[ticker] < day
        ]
        window_start = min(prev_dates) if prev_dates else day
        bars_today, prev_rows = _window_bars(market_today, tickers_today, window_start, day)
        for ticker, row in bars_today.items():
            if row.get("close") is not None and float(row["close"]) > 0:
                last_close[ticker] = float(row["close"])

        factors, prev_closes = _event_factors(
            tickers_today, bars_today, prev_rows, last_bar_date, day
        )
        for ticker in bars_today:
            last_bar_date[ticker] = day

        # Corporate actions: split-like steps rescale shares held before
        # today's fills; small steps are taxed cash dividends.
        event_dividend_cash = 0.0
        for ticker in list(positions):
            shares = positions.get(ticker, 0)
            if shares <= 0:
                continue
            factor = factors.get(ticker)
            if factor is None:
                continue
            if factor < 0.90 or factor > 1.0:
                positions[ticker] = int(round(shares / factor))
                if positions[ticker] <= 0:
                    positions.pop(ticker, None)
            elif 0.90 <= factor < 1.0:
                prev_close = prev_closes.get(ticker)
                if prev_close:
                    # Assumption: every 0.90 <= f < 1 step is a cash dividend;
                    # the source does not separate cash from stock dividends.
                    event_dividend_cash += net_cash_dividend(
                        shares * prev_close * (1.0 - factor), cost_model
                    )

        for ticker, factor in factors.items():
            if not (factor < 0.90 or factor > 1.0):
                continue
            for order in orders_today:
                if order["ticker"] == ticker:
                    order["shares"] = round_lot(order["shares"] / factor)
            for orders in pending.values():
                for order in orders:
                    if order["ticker"] == ticker:
                        order["shares"] = round_lot(order["shares"] / factor)

        # Delistings: close held names at last close less the haircut and
        # drop any orders for the delisted ticker.
        delisted: set[str] = set()
        delisted_fn = getattr(market_today, "delisted", None)
        if callable(delisted_fn):
            delisted = {str(t).upper() for t in delisted_fn(day)}
        if delisted:
            orders_today = [o for o in orders_today if o["ticker"] not in delisted]
            for fill_day in list(pending):
                kept = [o for o in pending[fill_day] if o["ticker"] not in delisted]
                if kept:
                    pending[fill_day] = kept
                else:
                    pending.pop(fill_day, None)
            for ticker in sorted(delisted):
                shares = positions.pop(ticker, 0)
                if shares <= 0:
                    continue
                last = last_close.get(ticker)
                if last is None or last <= 0:
                    continue
                # Assumption: the delisting exit recovers (1 - DELISTING_HAIRCUT)
                # of the last close; the haircut is booked as the trade cost.
                haircut = shares * last * DELISTING_HAIRCUT
                exec_price = last * (1.0 - DELISTING_HAIRCUT)
                cash += shares * last - haircut
                trade_rows.append(
                    {
                        "date": day,
                        "signal_date": day,
                        "ticker": ticker,
                        "side": "sell",
                        "shares": shares,
                        "price": last,
                        "exec_price": exec_price,
                        "notional": shares * exec_price,
                        "cost": haircut,
                    }
                )

        dividend_basis = dict(positions)
        settled = cash  # sale money from today arrives at T+2; using it earlier costs a fee

        # Fills: sells before buys, tickers alphabetical for determinism.
        for order in sorted(
            orders_today, key=lambda o: (o["side"] != "sell", o["ticker"])
        ):
            ticker, side = order["ticker"], order["side"]
            bar = bars_today.get(ticker)
            if bar is None or bar.get("close") is None:
                continue
            close = float(bar["close"])
            traded = float(bar.get("volume") or 0.0)
            if close <= 0 or not traded > 0:
                continue
            ref = prev_closes.get(ticker)
            if ref is None:
                ref = _prev_close(market_today, ticker, calendar, idx)
            if ref is not None:
                ref = ref * factors.get(ticker, 1.0)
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
            signed = desired if side == "buy" else -desired
            desired = abs(cap_participation(signed, min(adtv_shares, traded) if adtv_shares > 0 else traded))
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
                if cash > settled:
                    unit_cash *= 1.0 + cost_model.advance_fee
                affordable = round_lot(cash / unit_cash) if unit_cash > 0 else 0
                filled = min(desired, affordable)
                if filled <= 0:
                    continue
                notional = filled * close
                cost_vnd = trade_cost(notional, "buy", cost_model, hs_bps)
                advanced = max(notional + cost_vnd - settled, 0.0)
                settled = max(settled - notional - cost_vnd, 0.0)
                cost_vnd += advanced * cost_model.advance_fee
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
        cash += event_dividend_cash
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
            signal_tickers = sorted({*positions, *weights})
            signal_bars = _bars_by_ticker(market_at_t, signal_tickers, day)
            for ticker in signal_bars:
                last_bar_date[ticker] = day
            fill_day = settlement_date(day, calendar)
            if fill_day is None or fill_day > end:
                continue
            orders: list[dict[str, Any]] = []
            # Orders still waiting to fill count as done. In a week with one session, such as 27 January 2023,
            # the next signal comes first and would buy the same shares again.
            expected = dict(positions)
            for waiting in (o for day_orders in pending.values() for o in day_orders):
                signed = waiting["shares"] if waiting["side"] == "buy" else -waiting["shares"]
                expected[waiting["ticker"]] = expected.get(waiting["ticker"], 0) + signed
            for ticker in sorted({*expected, *weights}):
                target = weights.get(ticker, 0.0)
                price = None
                if ticker in signal_bars and signal_bars[ticker].get("close") is not None:
                    price = float(signal_bars[ticker]["close"])
                elif ticker in last_close:
                    price = last_close[ticker]
                if target > 0 and (price is None or price <= 0):
                    continue
                desired = round_lot(nav_values[-1] * target / price) if price else 0
                delta = desired - expected.get(ticker, 0)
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
