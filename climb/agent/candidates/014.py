"""Investors anchor on a fresh yearly high, and demand confirmed by expanding traded value draws follow-through buying, but a daily upper price limit can lock excess demand in place; retail-dominated trading, no short selling and two-day settlement keep that imbalance spilling into later sessions. Builds on the champion's fresh-high anchoring and traded-value confirmation by scaling recent demand with recency-weighted upper-limit closures, keeping its low-volatility tilt, inverse-volatility sizing, retention buffer and index-trend gate.""" 

from datetime import timedelta
import math

import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "gate_days": 100, "gate_cash": 0.5, "max_weight": 0.12,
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

            # Upper-limit closures: a close locked at the daily ceiling leaves
            # unfilled demand that tends to spill into following sessions.
            close_px = bars.pivot_table(index="date", columns="ticker", values="close", aggfunc="last")
            close_px = close_px.sort_index().reindex(columns=tickers)
            high_px = bars.pivot_table(index="date", columns="ticker", values="high", aggfunc="max")
            high_px = high_px.sort_index().reindex(columns=tickers)
            band = bars.pivot_table(index="date", columns="ticker", values="band_limit", aggfunc="mean")
            band = band.sort_index().reindex(columns=tickers)
            band = band.where(band <= 1.0, band / 100.0)
            prev_close = close_px.shift(1)
            raw_ret = close_px / prev_close.where(prev_close > 0) - 1.0
            locked = (
                (band > 0)
                & (raw_ret >= 0.98 * band)
                & (close_px >= high_px * (1.0 - 1e-6))
            ).fillna(False)
            recent_locked = locked.tail(int(p["vol_days"]))
            if len(recent_locked) > 0:
                n_recent = len(recent_locked)
                recency = pd.Series(
                    [(i + 1) / float(n_recent) for i in range(n_recent)],
                    index=recent_locked.index,
                    dtype=float,
                )
                limit_pressure = recent_locked.astype(float).mul(recency, axis=0).sum()
            else:
                limit_pressure = pd.Series(0.0, index=tickers, dtype=float)
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            limit_pressure = pd.Series(0.0, index=tickers, dtype=float)
        effective_flow = flow * (1.0 + limit_pressure.reindex(tickers).fillna(0.0))
        effective_flow = effective_flow.replace([float("inf"), float("-inf")], float("nan"))
        flow_confirmation = effective_flow.rank(pct=True).fillna(0.5)

        score = (
            (1 - p["vol_weight"]) * anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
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
