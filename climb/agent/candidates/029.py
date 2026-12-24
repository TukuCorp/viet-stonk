"""Retail-dominated trading sustains the disposition effect, and a stock's cost basis has two sides: shares still available to sell were bought mostly by recent holders, so a stock trading above a recency-weighted average of the prices paid for recently traded shares faces little profit-taking supply and keeps drifting, while shares traded above today's price sit trapped and become breakeven sellers on a rally. Builds on the champion's two-sided cost-basis measure and an earlier near-miss recency result by replacing the flat trailing-window average cost with an exponentially recency-weighted one, with its half-life tied to the existing volatility lookback; this should persist while retail investors dominate trading, short selling is unavailable and information diffuses slowly."""

from datetime import timedelta
import math

import numpy as np
import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "overhang_weight": 0.2, "gate_days": 100, "gate_cash": 0.5,
        "max_weight": 0.12,
    }

    def __init__(self):
        self._held = []

    def target_weights(self, market, on, params):
        p = params
        names = [t for t in market.universe(on, int(p["top_n"])) if t not in ("E1VFVN30", "VNINDEX")]
        need = int(max(p["high_days"], p["vol_days"]))
        start = on - timedelta(days=int(need * 1.6) + 20)
        past = market.returns(names, start, on)
        past = past.loc[:, past.notna().sum() >= 0.8 * need]
        if past.shape[1] == 0:
            return pd.Series(dtype=float)
        tickers = list(past.columns)

        prices = (1.0 + past.fillna(0.0)).cumprod().tail(need)
        high_ratio = prices.iloc[-1] / prices.max()
        # Age (in sessions) of the most recent trailing-year high; 0 when today is the high.
        high_age = pd.Series(
            prices.iloc[::-1].to_numpy().argmax(axis=0),
            index=prices.columns,
            dtype=float,
        )
        vol = past.tail(int(p["vol_days"])).std()
        proximity = high_ratio.rank(pct=True)
        freshness = (-high_age).rank(pct=True)
        anchor = 0.5 * proximity + 0.5 * freshness

        # Traded-value confirmation: recent activity relative to the longer baseline.
        bars = market.bars(tickers, start, on)
        if len(bars) > 0:
            values = bars.pivot_table(index="date", columns="ticker", values="value_vnd", aggfunc="sum")
            values = values.sort_index().reindex(columns=tickers)
            recent = values.tail(int(p["vol_days"])).mean()
            baseline = values.tail(int(p["high_days"])).mean()
            flow = recent / baseline.where(baseline > 0)
            flow = flow.replace([float("inf"), float("-inf")], float("nan"))

            # Capital-gains overhang: adjusted close relative to a recency-weighted
            # volume-weighted average price over the trailing high_days window.
            # Recent buyers dominate the supply still available to sell, so their
            # cost basis is weighted exponentially toward the latest sessions.
            cols = ["date", "ticker", "close", "volume", "value_vnd", "adj_factor"]
            b = bars[cols].dropna().copy()
            b = b.sort_values("date")
            window = b.groupby("ticker", group_keys=False).tail(int(p["high_days"])).copy()
            half_life = max(float(p["vol_days"]), 1.0)
            ages = window.groupby("ticker").cumcount(ascending=False).to_numpy(dtype=float)
            decay = np.exp(-math.log(2.0) * ages / half_life)
            window["w_value"] = window["value_vnd"].to_numpy(dtype=float) * decay * window["adj_factor"].to_numpy(dtype=float)
            window["w_volume"] = window["volume"].to_numpy(dtype=float) * decay
            totals = window.groupby("ticker")[["w_value", "w_volume"]].sum()
            vwap = totals["w_value"] / totals["w_volume"].where(totals["w_volume"] > 0)
            latest = window.groupby("ticker").tail(1).set_index("ticker")
            adj_close = latest["close"] * latest["adj_factor"]
            overhang = (adj_close.reindex(tickers) / vwap.reindex(tickers)).replace(
                [float("inf"), float("-inf")], float("nan")
            )

            # Overhead supply: share of trailing traded value that changed hands
            # at an adjusted price above the latest adjusted close.
            adjusted_price = window["close"] * window["adj_factor"]
            current_price = window["ticker"].map(adj_close)
            above_value = window.loc[adjusted_price > current_price].groupby("ticker")["value_vnd"].sum()
            total_value = window.groupby("ticker")["value_vnd"].sum()
            trapped = (above_value / total_value.where(total_value > 0)).reindex(tickers)
            trapped = trapped.replace([float("inf"), float("-inf")], float("nan"))
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)
            trapped = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = flow.rank(pct=True).fillna(0.5)
        overhang_rank = overhang.rank(pct=True).fillna(0.5)
        trapped_rank = (-trapped).rank(pct=True).fillna(0.5)
        cost_basis_rank = 0.5 * overhang_rank + 0.5 * trapped_rank

        score = (
            (1 - p["vol_weight"]) * anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
            + p["overhang_weight"] * cost_basis_rank
        )
        order = list(score.sort_values(ascending=False, kind="stable").index)
        kept = [t for t in self._held if t in order[: int(p["keep_rank"])]]
        picks = (kept + [t for t in order if t not in kept])[: int(p["n_hold"])]
        self._held = picks
        if not picks:
            return pd.Series(dtype=float)

        # Inverse-volatility sizing, capped at max_weight with the excess redistributed.
        pick_vol = vol.reindex(picks).astype(float)
        valid = pick_vol.where((pick_vol > 0) & pick_vol.map(math.isfinite))
        fallback = valid.median()
        if not math.isfinite(fallback) or fallback <= 0:
            fallback = 1.0
        pick_vol = pick_vol.where(valid.notna(), fallback)
        raw = 1.0 / pick_vol
        raw = raw / raw.sum()
        cap = float(p["max_weight"])
        sized = raw.copy()
        for _ in range(len(picks)):
            over = sized > cap
            if not over.any():
                break
            excess = float((sized[over] - cap).sum())
            sized[over] = cap
            free = ~over
            free_raw = raw[free]
            total_free = float(free_raw.sum())
            if total_free <= 0:
                break
            sized[free] = sized[free] + excess * free_raw / total_free

        index = market.series("VNINDEX", on - timedelta(days=int(p["gate_days"] * 1.6) + 20), on)
        average = index.tail(int(p["gate_days"])).mean()
        exposure = 1.0 if index.iloc[-1] >= average else 1.0 - p["gate_cash"]
        weights = sized * exposure
        return pd.Series(weights.reindex(picks).to_numpy(), index=picks)
