"""Investors anchor on salient nominal peak prices and underreact to good news near them, so stocks trading close to their highest traded price of the past year keep outperforming; the anchoring heuristic and slow information diffusion persist across markets and decades. Builds on the champion by measuring closeness to the 52-week high against the highest traded (intraday) price over the window rather than the highest closing price, keeping its low-volatility tilt, inverse-volatility sizing, retention buffer and index-trend gate."""

from datetime import timedelta
import math

import numpy as np
import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "gate_days": 100, "gate_cash": 0.5, "max_weight": 0.12,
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
        names = list(past.columns)

        # Anchor on the highest traded price over the lookback window, using
        # adjusted intraday highs and the latest adjusted close from bars.
        window_start = past.index[-int(p["high_days"])] if len(past.index) else start
        bars = market.bars(names, start, on)
        bars = bars[bars["ticker"].isin(names)].copy()
        adj = pd.to_numeric(bars["adj_factor"], errors="coerce").fillna(1.0)
        bars["px_high"] = pd.to_numeric(bars["high"], errors="coerce") * adj
        bars["px_close"] = pd.to_numeric(bars["close"], errors="coerce") * adj
        bars.loc[bars["px_high"] <= 0, "px_high"] = np.nan
        bars.loc[bars["px_close"] <= 0, "px_close"] = np.nan
        recent = bars[bars["date"] >= window_start].sort_values("date")
        peak = recent.groupby("ticker")["px_high"].max().reindex(names)
        last_close = recent.groupby("ticker")["px_close"].last().reindex(names)
        high_ratio = (last_close / peak).replace([np.inf, -np.inf], np.nan)
        valid_ratio = high_ratio.dropna()
        fallback_ratio = float(valid_ratio.median()) if len(valid_ratio) else 0.0
        if not math.isfinite(fallback_ratio):
            fallback_ratio = 0.0
        high_ratio = high_ratio.fillna(fallback_ratio).astype(float)

        vol = past.tail(int(p["vol_days"])).std()
        score = (1 - p["vol_weight"]) * high_ratio.rank(pct=True) + p["vol_weight"] * (-vol).rank(pct=True)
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
