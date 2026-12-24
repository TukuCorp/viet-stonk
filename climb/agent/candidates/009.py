"""Investors anchor on salient peak prices they have actually seen traded, including intraday highs, and underreact to good news that leaves a stock near that peak, so nearness to the past year's highest traded price continues to earn a drift that should persist while anchoring and gradual information diffusion shape markets. Builds on the champion and an earlier rejected attempt by measuring the reference peak from intraday highs instead of closing prices and guarding against short histories, while keeping its low-volatility tilt, inverse-volatility sizing, retention buffer and index-trend gate."""

from datetime import timedelta
import math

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
        high_days = int(p["high_days"])
        vol_days = int(p["vol_days"])
        need = int(max(high_days, vol_days))
        start = on - timedelta(days=int(need * 1.6) + 40)

        past = market.returns(names, start, on)
        past = past.loc[:, past.notna().sum() >= 0.8 * need]
        if past.shape[1] == 0:
            return pd.Series(dtype=float)
        names = list(past.columns)

        # Closing-price ratio from total returns, used as a fallback for names
        # whose intraday bar history is too short or unavailable.
        prices = (1.0 + past.fillna(0.0)).cumprod().tail(need)
        high_ratio = prices.iloc[-1] / prices.max()
        high_ratio = high_ratio.reindex(names).astype(float)

        bars = market.bars(names, start, on)
        if bars is not None and len(bars) > 0 and {"date", "ticker", "high", "close", "adj_factor"}.issubset(bars.columns):
            frame = bars[["date", "ticker", "high", "close", "adj_factor"]].copy()
            frame["adj_high"] = pd.to_numeric(frame["high"], errors="coerce") * pd.to_numeric(frame["adj_factor"], errors="coerce")
            frame["adj_close"] = pd.to_numeric(frame["close"], errors="coerce") * pd.to_numeric(frame["adj_factor"], errors="coerce")
            frame = frame.dropna(subset=["adj_high", "adj_close"])
            frame = frame[(frame["adj_high"] > 0) & (frame["adj_close"] > 0)]
            min_obs = int(math.ceil(0.8 * high_days))
            if len(frame) > 0:
                latest = frame["date"].max()
                for ticker, group in frame.groupby("ticker", sort=False):
                    if ticker not in high_ratio.index:
                        continue
                    group = group.sort_values("date")
                    # Ignore stale histories that stopped well before the latest bar.
                    if group["date"].iloc[-1] < latest - timedelta(days=15):
                        continue
                    window = group.tail(high_days)
                    if len(window) < min_obs:
                        continue
                    peak = float(window["adj_high"].max())
                    last = float(window["adj_close"].iloc[-1])
                    if math.isfinite(peak) and peak > 0 and math.isfinite(last) and last > 0:
                        high_ratio.loc[ticker] = min(1.0, last / peak)

        high_ratio = high_ratio.replace([float("inf"), float("-inf")], float("nan")).dropna()
        if high_ratio.shape[0] == 0:
            return pd.Series(dtype=float)

        vol = past.tail(vol_days).std().reindex(high_ratio.index)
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
