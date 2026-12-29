"""vnq.climb.exposure: how much of a run's return came from plain, well-known bets.

The run's daily returns are fitted (least squares) on four daily returns built from the
same universe the strategy picks from: the market (every stock, equal weight) and three
spreads between the top and bottom third: past-year winners, thinly traded stocks and calm
stocks. The store holds no share counts, so traded value stands in for company size.
Whatever the four do not explain is `other`: skill, luck, costs and timing.
"""

from datetime import timedelta
from typing import Any

import numpy as np
import pandas as pd

from vnq.market import ETF_TICKER, INDEX_TICKER

FACTORS = ("market", "momentum", "small", "calm")
MIN_DAYS = 60  # about three months; five numbers fitted on less mean nothing
YEAR, MONTH, QUARTER = 252, 21, 60  # sessions


def _spread(rets: pd.DataFrame, score: pd.Series) -> pd.Series:
    ranked = score.dropna().sort_values(kind="stable").index
    third = max(1, len(ranked) // 3)
    return rets[ranked[-third:]].mean(axis=1) - rets[ranked[:third]].mean(axis=1)


def factor_returns(market, sessions: list, top_n: int) -> pd.DataFrame:
    """Daily factor returns after sessions[0]. Each month is ranked on the session before it starts."""
    cuts = [i for i in range(len(sessions) - 1) if i == 0 or sessions[i].month != sessions[i + 1].month]
    months = []
    for i, j in zip(cuts, [*cuts[1:], len(sessions) - 1], strict=True):
        ranked_on, last = sessions[i], sessions[j]
        names = [t for t in market.universe(ranked_on, top_n) if t not in (INDEX_TICKER, ETF_TICKER)]
        past = market.returns(names, ranked_on - timedelta(days=400), ranked_on)
        past = past.loc[:, past.notna().sum() >= QUARTER]
        names = list(past.columns)
        if len(names) < 3:
            continue
        year = (1 + past.tail(YEAR).iloc[:-MONTH].fillna(0.0)).prod()
        bars = market.bars(names, ranked_on - timedelta(days=QUARTER), ranked_on)
        rets = market.returns(names, ranked_on, last).iloc[1:]
        months.append(pd.DataFrame({
            "market": rets.mean(axis=1), "momentum": _spread(rets, year),
            "small": _spread(rets, -bars.groupby("ticker")["value_vnd"].mean()),
            "calm": _spread(rets, -past.tail(QUARTER).std()),
        }))
    return pd.concat(months) if months else pd.DataFrame(columns=list(FACTORS), dtype=float)


def split(nav: pd.Series, market, top_n: int) -> dict[str, Any] | None:
    """Return points by source (daily returns added up), betas and fit; None while the run is too short."""
    ours = nav.pct_change().iloc[1:].rename("ours")
    if len(ours) < MIN_DAYS:
        return None
    both = pd.concat([ours, factor_returns(market, list(nav.index), top_n)], axis=1, join="inner").dropna()
    if len(both) < MIN_DAYS:
        return None
    y, x = both["ours"].to_numpy(), both[list(FACTORS)].to_numpy()
    fitted = np.column_stack([np.ones(len(x)), x])
    coef = np.linalg.lstsq(fitted, y, rcond=None)[0]
    spread = float(((y - y.mean()) ** 2).sum())
    points = dict(zip(FACTORS, 100 * coef[1:] * x.sum(axis=0), strict=True))
    points["other"] = 100 * float(ours.sum()) - sum(points.values())
    return {
        "days": len(both),
        "points": {name: round(float(value), 2) for name, value in points.items()},
        "betas": {name: round(float(value), 2) for name, value in zip(FACTORS, coef[1:], strict=True)},
        "fit": round(1 - float(((y - fitted @ coef) ** 2).sum()) / spread, 3) if spread > 0 else 0.0,
    }
