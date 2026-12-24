"""Retail-dominated trading sustains the disposition effect, and shares change hands across a distribution of prices rather than at one average: the volume-weighted median price marks where half of recently traded shares changed hands, so a stock trading above that cost basis faces little profit-taking supply while one nearer it meets overhead selling. Builds on the champion's volume-weighted-average cost-basis tilt by replacing the mean reference price with the volume-weighted median, which is less pulled upward by heavy trading late in a run-up, so the overhang signal should persist across markets and decades."""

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

    @staticmethod
    def _weighted_median(prices, weights):
        p = prices.to_numpy(dtype=float)
        w = weights.to_numpy(dtype=float)
        ok = np.isfinite(p) & np.isfinite(w) & (p > 0) & (w > 0)
        if not ok.any():
            return float("nan")
        p = p[ok]
        w = w[ok]
        order = np.argsort(p, kind="mergesort")
        p = p[order]
        w = w[order]
        cumulative = np.cumsum(w)
        cut = 0.5 * cumulative[-1]
        return float(p[np.searchsorted(cumulative, cut, side="left")])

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
        # Age (in sessions) of the most recent high; 0 when today is the high.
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

            # Cost-basis overhang: adjusted close relative to the volume-weighted
            # median traded price over the trailing window, so each session is
            # weighted by the number of shares that actually changed hands there.
            cols = ["date", "ticker", "close", "volume", "value_vnd", "adj_factor"]
            b = bars[cols].dropna().copy()
            b = b.sort_values(["ticker", "date"], kind="mergesort")
            b["trade_price"] = (
                b["value_vnd"] / b["volume"].where(b["volume"] > 0)
            ) * b["adj_factor"]
            window = b.groupby("ticker", group_keys=False).tail(int(p["high_days"]))
            reference = pd.Series(
                {
                    t: self._weighted_median(g["trade_price"], g["volume"])
                    for t, g in window.groupby("ticker", sort=False)
                },
                dtype=float,
            ).reindex(tickers)
            latest = window.groupby("ticker").tail(1).set_index("ticker")
            adj_close = latest["close"] * latest["adj_factor"]
            overhang = (adj_close.reindex(tickers) / reference).replace(
                [float("inf"), float("-inf")], float("nan")
            )
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = flow.rank(pct=True).fillna(0.5)
        overhang_rank = overhang.rank(pct=True).fillna(0.5)

        score = (
            (1 - p["vol_weight"]) * anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
            + p["overhang_weight"] * overhang_rank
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
