"""vnq.bench: benchmark panel and Monte Carlo random control (P4).

- ``blend`` builds the window-dependent equal-weight fund blend (brief
  section 6): VEOF+DCDS in 2016-01..2017-04, +VESAF from 2017-05-01, +VMEEF
  from 2023-05-01, with DCDE added in every window when ``include_dcde``.
  On each date the active set is the set for *that date*, so a query that
  spans a launch date joins the new fund from its launch date. Daily blend
  returns are the simple mean of the active funds' valid returns that date,
  compounded to a NAV normalised to 1.0 at the start date. Fund NAVs are
  already net of fees, so nothing is subtracted here.
- ``fund_series`` returns NAV normalised to 1.0 at its first observation
  for each available fund plus E1VFVN30.
- ``random_control`` simulates ``n`` deterministic (``default_rng(seed)``)
  random long-only equal-weight portfolios over the strategy window.
  Holdings are periodically partially resampled (every 20 trading days)
  at a rate targeted to the strategy's annual one-way turnover, so the
  realised turnover reported (excluding the initial establishment buy,
  which every portfolio including the strategy pays once) approximates
  ``strategy_result.turnover``. Returns are net of the chosen cost preset:
  the buy commission on establishment plus the full round-trip friction
  (buy commission + sell commission + sale tax) on each replacement.
  If sector metadata is available (a ``sectors``/``sector_map`` mapping on
  the market object, or a ``sector``/``industry`` column on the listings
  table behind the market view) replacements are sector-matched and the
  initial picks are sector-proportional; otherwise sampling is
  universe-matched (uniform over the universe) and that fallback is what
  the docstring above states for the common case.

This module may import vnq.market and vnq.costs only (plus stdlib, numpy
and pandas): never vnq.store._internal, duckdb, httpx or vnq.sim.
"""

import math
from collections.abc import Mapping
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

from vnq.costs import COSTS

if TYPE_CHECKING:
    from vnq.market import Market

FUNDS: tuple[str, ...] = ("VEOF", "VESAF", "VMEEF", "DCDS", "DCDE")
ETF_TICKER = "E1VFVN30"
_VESAF_FROM = date(2017, 5, 1)
_VMEEF_FROM = date(2023, 5, 1)
_REBALANCE_EVERY = 20
MAX_SILENCE = timedelta(days=21)  # the longest gap between two prices of a fund since 2015 is 20 days


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _drop_reverting_misprints(series: pd.Series) -> pd.Series:
    """Drop NAV prints that jump > 15% and revert to within 5% of the
    pre-jump level within 3 observations; all prints in between go too."""
    if len(series) < 3:
        return series
    values = series.to_numpy(dtype=float)
    keep = np.ones(len(values), dtype=bool)
    last_kept = 0
    i = 1
    while i < len(values):
        pre = values[last_kept]
        if pre > 0 and abs(values[i] / pre - 1.0) > 0.15:
            revert = None
            for j in range(i + 1, min(len(values), i + 4)):
                if abs(values[j] / pre - 1.0) <= 0.05:
                    revert = j
                    break
            if revert is not None:
                keep[i:revert] = False
                last_kept = revert
                i = revert + 1
                continue
        last_kept = i
        i += 1
    return series.iloc[keep]


def _clean_series(series) -> pd.Series:
    if series is None or len(series) == 0:
        return pd.Series(dtype=float, index=pd.Index([], name="date"))
    values = pd.to_numeric(series, errors="coerce")
    dates = [_as_date(d) for d in series.index]
    out = pd.Series(values.to_numpy(dtype=float), index=pd.Index(dates, name="date"))
    out = out[~out.index.duplicated(keep="last")].sort_index()
    return _drop_reverting_misprints(out.dropna())


def _active_funds(day: date, include_dcde: bool) -> list[str]:
    if day < _VESAF_FROM:
        funds = ["VEOF", "DCDS"]
    elif day < _VMEEF_FROM:
        funds = ["VEOF", "DCDS", "VESAF"]
    else:
        funds = ["VEOF", "DCDS", "VESAF", "VMEEF"]
    if include_dcde:
        funds.append("DCDE")
    return funds


def covers(series: pd.Series, start: date, end: date) -> bool:
    """Whether a benchmark has prices from the start to the end of a window, without a long hole."""
    days = list(_clean_series(series).index)
    return len(days) > 1 and all(b - a <= MAX_SILENCE for a, b in zip([start, *days], [*days, end], strict=True))


def part_covered(market: "Market", start: date, end: date, *, include_dcde: bool) -> list[str]:
    """Funds of the blend whose prices miss a part of the window in which they existed.

    Such a fund adds 0% a day to ``blend``, which makes the blend easier to beat.
    """
    launched = {"VESAF": _VESAF_FROM, "VMEEF": _VMEEF_FROM}
    missing = []
    for name in _active_funds(end, include_dcde):
        begin = max(start, launched.get(name, start))
        if begin > start and end - begin <= MAX_SILENCE:
            continue  # launched in the last days of the window
        if not covers(market.series(name, begin, end), begin, end):
            missing.append(name)
    return missing


def blend(market: "Market", start: date, end: date, *, include_dcde: bool) -> pd.Series:
    """Window-dependent equal-weight fund blend NAV, normalised to 1.0 at start.

    Each fund's NAV is forward-filled onto the union date grid from its first
    observation onward before computing daily returns. That way a weekly-published
    fund (0% return on non-publication days, full multi-day return on its
    publication day) is averaged across all active funds on every date without
    double-counting its return against daily-published funds.
    """
    wanted = ["VEOF", "DCDS", "VESAF", "VMEEF"] + (["DCDE"] if include_dcde else [])
    raw_series: dict[str, pd.Series] = {}
    all_dates: set[date] = set()
    for name in wanted:
        series = _clean_series(market.series(name, start, end))
        if len(series) == 0:
            continue
        raw_series[name] = series
        all_dates.update(series.index.tolist())
    if not all_dates:
        return pd.Series(dtype=float, index=pd.Index([], name="date"), name="blend")
    dates = sorted(all_dates)
    grid = pd.Index(dates, name="date")
    returns: dict[str, dict[date, float]] = {}
    for name, series in raw_series.items():
        # Forward-fill only after the fund's first available date (never back-fill pre-launch).
        aligned = series.reindex(grid).ffill()
        daily = aligned.pct_change()
        returns[name] = {
            d: float(v) for d, v in daily.items() if v is not None and np.isfinite(v)
        }
    nav_values = [1.0]
    for day in dates[1:]:
        active = _active_funds(day, include_dcde)
        vals = [returns[name][day] for name in active if day in returns.get(name, {})]
        daily_return = float(np.mean(vals)) if vals else 0.0
        nav_values.append(nav_values[-1] * (1.0 + daily_return))
    return pd.Series(
        nav_values, index=grid, name="blend", dtype=float
    )


def fund_series(market: "Market", start: date, end: date) -> dict[str, pd.Series]:
    """Normalised NAV (first observation = 1.0) per available fund plus E1VFVN30."""
    out: dict[str, pd.Series] = {}
    for name in (*FUNDS, ETF_TICKER):
        series = _clean_series(market.series(name, start, end))
        if len(series) == 0:
            continue
        first = float(series.iloc[0])
        if not np.isfinite(first) or first == 0.0:
            continue
        normalized = series / first
        normalized.name = name
        out[name] = normalized
    return out


# --------------------------------------------------------------------------
# random_control helpers
# --------------------------------------------------------------------------


def _result_window(strategy_result) -> tuple[date, date]:
    config = getattr(strategy_result, "config", None)
    start = getattr(config, "start", None)
    end = getattr(config, "end", None)
    if start is None or end is None:
        nav = getattr(strategy_result, "nav", None)
        if nav is not None and len(nav):
            if start is None:
                start = nav.index[0]
            if end is None:
                end = nav.index[-1]
    if start is None or end is None:
        raise ValueError("random_control needs a strategy window (config.start/end or nav)")
    return _as_date(start), _as_date(end)


def _universe_tickers(market, start: date, end: date, top_n: int, strategy_result) -> list[str]:
    candidates = [start, end, start + (end - start) // 2]
    seen: set[date] = set()
    for on in candidates:
        if on in seen:
            continue
        seen.add(on)
        try:
            raw = market.universe(on, top_n)
        except Exception:
            raw = None
        if raw:
            tickers = [str(t).upper() for t in raw if str(t).strip()]
            tickers = [t for t in dict.fromkeys(tickers) if t != "VNINDEX"]
            if tickers:
                return tickers
    trades = getattr(strategy_result, "trades", None)
    if trades is not None and len(trades) and "ticker" in getattr(trades, "columns", []):
        tickers = sorted({str(t).upper() for t in trades["ticker"].dropna()})
        if tickers:
            return tickers[:top_n] if top_n else tickers
    view = getattr(market, "view", None)
    if view is not None:
        try:
            bars = view.read("bars_daily", start=start, end=end)
        except Exception:
            bars = None
        if bars is not None and len(bars) and "ticker" in bars.columns:
            tickers = sorted({str(t).upper() for t in bars["ticker"].dropna()})
            tickers = [t for t in tickers if t != "VNINDEX"]
            if tickers:
                return tickers[:top_n] if top_n else tickers
    return []


def _sector_map(market, tickers: list[str]) -> dict[str, str]:
    wanted = set(tickers)
    for attr in ("sectors", "sector_map"):
        mapping = getattr(market, attr, None)
        if isinstance(mapping, Mapping) and mapping:
            out = {
                str(k).upper(): str(v)
                for k, v in mapping.items()
                if str(k).upper() in wanted and str(v).strip()
            }
            if len(out) >= 0.8 * len(wanted):
                return out
    view = getattr(market, "view", None)
    if view is not None:
        try:
            listings = view.read("listings")
        except Exception:
            listings = None
        if listings is not None and len(listings) and "ticker" in listings.columns:
            sector_col = next(
                (
                    c
                    for c in listings.columns
                    if str(c).lower() in ("sector", "industry", "gics_sector")
                ),
                None,
            )
            if sector_col is not None:
                out = {}
                for ticker, sector in zip(
                    listings["ticker"], listings[sector_col], strict=False
                ):
                    key = str(ticker).upper()
                    if key in wanted and pd.notna(sector) and str(sector).strip():
                        out[key] = str(sector)
                if len(out) >= 0.8 * len(wanted):
                    return out
    return {}


def _returns_matrix(market, tickers: list[str], start: date, end: date) -> pd.DataFrame:
    frame = None
    try:
        raw = market.returns(list(tickers), start, end)
    except Exception:
        raw = None
    if raw is not None and len(raw):
        if {"ticker", "date", "close"}.issubset(set(raw.columns)):
            frame = _pivot_bars(raw)
        else:
            frame = raw.copy()
            frame.columns = [str(c).upper() for c in frame.columns]
            frame.index = pd.Index([_as_date(d) for d in frame.index], name="date")
            frame = frame.sort_index()
    if frame is None or len(frame) == 0 or not any(c in frame.columns for c in tickers):
        try:
            bars = market.bars(list(tickers), start, end)
        except Exception:
            bars = None
        if bars is not None and len(bars) and "close" in getattr(bars, "columns", []):
            frame = _pivot_bars(bars)
    if frame is None or len(frame) == 0:
        return pd.DataFrame()
    frame = frame.reindex(columns=[t for t in tickers if t in frame.columns])
    frame = frame[(frame.index >= start) & (frame.index <= end)]
    return frame.apply(pd.to_numeric, errors="coerce").sort_index()


def _pivot_bars(bars: pd.DataFrame) -> pd.DataFrame:
    df = bars.copy()
    df["date"] = [_as_date(d) for d in df["date"]]
    df["ticker"] = df["ticker"].astype(str).str.upper()
    values = pd.to_numeric(df["close"], errors="coerce")
    if "adj_factor" in df.columns:
        values = values * pd.to_numeric(df["adj_factor"], errors="coerce").fillna(1.0)
    df["_value"] = values
    pivoted = df.pivot_table(index="date", columns="ticker", values="_value", aggfunc="last")
    pivoted.index.name = "date"
    return pivoted.sort_index().pct_change()


def _initial_holdings(rng, n: int, n_universe: int, k: int, groups) -> np.ndarray:
    if not groups:
        scores = rng.random((n, n_universe))
        return np.argsort(-scores, axis=1)[:, :k]
    # Sector-proportional allocation, largest-remainder rounding (stable order).
    sector_names = sorted(groups)
    raw_counts = {s: k * len(groups[s]) / n_universe for s in sector_names}
    counts = {s: int(math.floor(raw_counts[s])) for s in sector_names}
    remainder = k - sum(counts.values())
    by_fraction = sorted(sector_names, key=lambda s: (-(raw_counts[s] - counts[s]), s))
    for sector in by_fraction[:remainder]:
        counts[sector] += 1
    parts = []
    for sector in sector_names:
        count = min(counts[sector], len(groups[sector]))
        if count <= 0:
            continue
        members = np.asarray(groups[sector], dtype=int)
        scores = rng.random((n, len(members)))
        order = np.argsort(-scores, axis=1)[:, :count]
        parts.append(members[order])
    holdings = np.concatenate(parts, axis=1) if parts else np.empty((n, 0), dtype=int)
    if holdings.shape[1] < k:  # tiny sector groups rounded down: top up uniformly
        scores = rng.random((n, n_universe))
        for name in holdings.tolist():
            scores[np.arange(n), name] = -1.0
        extra = np.argsort(-scores, axis=1)[:, : k - holdings.shape[1]]
        holdings = np.concatenate([holdings, extra], axis=1)
    return holdings[:, :k]


def random_control(
    market: "Market",
    strategy_result,
    *,
    n: int = 1000,
    seed: int = 0,
    top_n: int = 50,
    n_hold: int = 20,
    cost: str = "ssi",
) -> pd.DataFrame:
    """Monte Carlo random long-only portfolios over the strategy window.

    Deterministic for a given ``seed``. Turnover is matched by replacing a
    whole-name fraction of holdings every 20 trading days (see module
    docstring); the ``turnover`` column is the annualised one-way turnover
    from those replacements, excluding the initial establishment buy.
    """
    if cost not in COSTS:
        raise ValueError(f"unknown cost preset {cost!r}: expected one of {sorted(COSTS)}")
    cost_model = COSTS[cost]
    round_trip = cost_model.buy_comm + cost_model.sell_comm + cost_model.sale_tax
    n = int(n)
    if n <= 0:
        return pd.DataFrame(columns=["seed", "cagr", "sharpe", "mdd", "turnover"])
    start, end = _result_window(strategy_result)
    tickers = _universe_tickers(market, start, end, int(top_n), strategy_result)
    if not tickers:
        raise ValueError("random_control: empty universe for the strategy window")
    returns_df = _returns_matrix(market, tickers, start, end)
    if len(returns_df) == 0 or len(returns_df.columns) == 0:
        raise ValueError("random_control: no return data for the universe in the window")
    tickers = list(returns_df.columns)
    dates = [_as_date(d) for d in returns_df.index]
    matrix = np.nan_to_num(returns_df.to_numpy(dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
    matrix = np.clip(matrix, -0.999999, None)
    t_days, n_universe = matrix.shape
    years = max((dates[-1] - dates[0]).days, 0) / 365.25 if t_days > 1 else 0.0
    if years <= 0:
        years = t_days / 252.0
    k = int(min(n_hold, n_universe))
    if k <= 0:
        raise ValueError(f"random_control: n_hold must be positive, got {n_hold!r}")
    target_turnover = float(getattr(strategy_result, "turnover", 0.0) or 0.0)
    if not np.isfinite(target_turnover) or target_turnover < 0:
        target_turnover = 0.0

    rebalance_days = set(range(_REBALANCE_EVERY, t_days - 1, _REBALANCE_EVERY))
    if target_turnover > 0 and rebalance_days and n_universe > k:
        per_year = len(rebalance_days) / years if years > 0 else 0.0
        fraction = target_turnover / per_year if per_year > 0 else 0.0
        m_replace = int(round(min(max(fraction, 0.0), 1.0) * k))
        m_replace = min(m_replace, k, n_universe - k)
    else:
        m_replace = 0

    sector_map = _sector_map(market, tickers)
    groups: dict[str, list[int]] = {}
    for idx, ticker in enumerate(tickers):
        if ticker in sector_map:
            groups.setdefault(sector_map[ticker], []).append(idx)
    if len(groups) < 2:
        groups = {}

    rng = np.random.default_rng(seed)
    holdings = _initial_holdings(rng, n, n_universe, k, groups or None)
    weights = np.zeros((n, n_universe), dtype=float)
    rows = np.arange(n)
    weights[rows[:, None], holdings] = 1.0 / k
    held = weights > 0

    nav = np.ones((n, t_days), dtype=float)
    nav[:, 0] = 1.0 - cost_model.buy_comm
    cumulative_turnover = np.zeros(n, dtype=float)
    sector_of = (
        np.array([sector_map.get(t, "") for t in tickers], dtype=object) if groups else None
    )

    for t in range(1, t_days):
        gains = weights * (1.0 + matrix[t])
        totals = gains.sum(axis=1)
        safe = np.where(totals > 0, totals, 1.0)
        weights = gains / safe[:, None]
        weights = np.where(totals[:, None] > 0, weights, 0.0)
        nav[:, t] = nav[:, t - 1] * np.where(totals > 0, totals, 0.0)
        if t not in rebalance_days or m_replace <= 0:
            continue
        scores = rng.random((n, n_universe))
        scores = np.where(held, scores, -1.0)
        dropped = np.argsort(-scores, axis=1)[:, :m_replace]
        dropped_weights = weights[rows[:, None], dropped].copy()
        if groups and sector_of is not None:
            fresh = _sector_matched_picks(rng, dropped, held, groups, sector_of)
        else:
            scores2 = rng.random((n, n_universe))
            # Held names score -1 here, so the top scores are fresh names.
            scores2 = np.where(held, -1.0, scores2)
            fresh = np.argsort(-scores2, axis=1)[:, :m_replace]
        weights[rows[:, None], dropped] = 0.0
        weights[rows[:, None], fresh] = dropped_weights
        held[rows[:, None], dropped] = False
        held[rows[:, None], fresh] = True
        sold = dropped_weights.sum(axis=1)
        cumulative_turnover += sold
        nav[:, t] *= np.clip(1.0 - round_trip * sold, 0.0, None)

    final = nav[:, -1]
    with np.errstate(divide="ignore", invalid="ignore"):
        cagr = np.where(final > 0, final ** (1.0 / years) - 1.0, -1.0) if years > 0 else np.zeros(n)
    if t_days >= 3:
        daily = np.divide(
            nav[:, 1:], nav[:, :-1], out=np.zeros_like(nav[:, 1:]), where=nav[:, :-1] > 0
        ) - 1.0
        std = daily.std(axis=1, ddof=1)
        sharpe = np.where(std > 0, daily.mean(axis=1) / np.where(std > 0, std, 1.0) * math.sqrt(252.0), 0.0)
    else:
        sharpe = np.zeros(n)
    running_max = np.maximum.accumulate(nav, axis=1)
    drawdown = np.divide(nav, running_max, out=np.ones_like(nav), where=running_max > 0) - 1.0
    mdd = drawdown.min(axis=1)
    turnover = cumulative_turnover / years if years > 0 else np.zeros(n)
    return pd.DataFrame(
        {
            "seed": np.full(n, int(seed)),
            "cagr": cagr.astype(float),
            "sharpe": sharpe.astype(float),
            "mdd": mdd.astype(float),
            "turnover": turnover.astype(float),
        }
    )


def _sector_matched_picks(rng, dropped, held, groups, sector_of) -> np.ndarray:
    """One fresh name per dropped name, from the dropped name's sector."""
    n, m_replace = dropped.shape
    fresh = np.empty_like(dropped)
    for i in range(n):
        chosen: set[int] = set()
        for j in range(m_replace):
            sector = sector_of[dropped[i, j]]
            members = groups.get(str(sector), [])
            candidates = [g for g in members if not held[i, g] and g not in chosen]
            if not candidates:
                candidates = [g for g in range(held.shape[1]) if not held[i, g] and g not in chosen]
            pick = int(candidates[int(rng.integers(len(candidates)))]) if candidates else int(dropped[i, j])
            chosen.add(pick)
            fresh[i, j] = pick
    return fresh
