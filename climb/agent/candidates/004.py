"""Size and rank the champion's momentum picks by downside deviation rather than total volatility: margin lending makes losses cluster while lottery-seeking retail overpays for upside swings, so only downside risk should be penalised, and this asymmetry persists while forced deleveraging amplifies falls. Builds on the champion by changing only the risk measure used for its low-volatility tilt and inverse-volatility sizing."""

from datetime import timedelta
import math

import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "mom_days": 120, "skip_days": 5,
        "vol_days": 60, "vol_weight": 0.3, "gate_days": 100, "gate_cash": 0.5, "max_weight": 0.12,
    }

    def __init__(self):
        self._held = []

    def target_weights(self, market, on, params):
        p = params
        names = [t for t in market.universe(on, int(p["top_n"])) if t not in ("E1VFVN30", "VNINDEX")]
        need = int(max(p["mom_days"] + p["skip_days"], p["vol_days"]))
        past = market.returns(names, on - timedelta(days=int(need * 1.6) + 20), on)
        past = past.loc[:, past.notna().sum() >= 0.8 * need]
        if past.shape[1] == 0:
            return pd.Series(dtype=float)
        end = len(past) - int(p["skip_days"])
        mom = (1 + past.iloc[max(0, end - int(p["mom_days"])):end].fillna(0)).prod() - 1
        # Downside deviation: root mean squared negative daily return, with up days counted as zero.
        tail = past.tail(int(p["vol_days"]))
        neg = tail.clip(upper=0.0).fillna(0.0)
        vol = (neg ** 2).mean(axis=0) ** 0.5
        positive = vol[vol > 0]
        if len(positive):
            vol = vol.mask(vol <= 0, positive.median())
        score = (1 - p["vol_weight"]) * mom.rank(pct=True) + p["vol_weight"] * (-vol).rank(pct=True)
        order = list(score[mom > 0].sort_values(ascending=False, kind="stable").index)
        kept = [t for t in self._held if t in order[: int(p["keep_rank"])]]
        picks = (kept + [t for t in order if t not in kept])[: int(p["n_hold"])]
        self._held = picks
        if not picks:
            return pd.Series(dtype=float)

        # Inverse-downside-deviation sizing, capped at max_weight with the excess redistributed.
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
