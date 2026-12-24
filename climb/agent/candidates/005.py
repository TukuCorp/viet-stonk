"""Builds on the champion's inverse-volatility sizing by weighting its momentum/low-volatility picks with equal risk contributions from the covariance of their returns instead of standalone volatility: margin lending makes forced selling cluster in correlated stocks, so standalone inverse volatility understates shared crash risk, and accounting for co-movement reduces drawdowns and variance drag as long as leverage-constrained selling and lottery-seeking retail dominate trading."""

from datetime import timedelta
import math

import numpy as np
import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "mom_days": 120, "skip_days": 5,
        "vol_days": 60, "vol_weight": 0.3, "gate_days": 100, "gate_cash": 0.5, "max_weight": 0.12,
    }

    def __init__(self):
        self._held = []

    @staticmethod
    def _risk_parity(past, picks, days):
        """Long-only equal-risk-contribution weights; returns None to fall back to inverse volatility."""
        try:
            data = past.loc[:, list(picks)].tail(int(days)).astype(float).fillna(0.0)
        except Exception:
            return None
        if data.shape[1] == 0 or len(data) < 2:
            return None
        if data.shape[1] == 1:
            return np.array([1.0])
        cov = np.cov(data.to_numpy(), rowvar=False)
        if cov.ndim != 2 or not np.isfinite(cov).all():
            return None
        diag = np.diag(cov).astype(float)
        if (diag <= 0).any():
            return None
        n = len(diag)
        w = 1.0 / np.sqrt(diag)
        if not np.isfinite(w).all() or float(w.sum()) <= 0:
            return None
        w = w / w.sum()
        budgets = np.ones(n) / n
        for _ in range(200):
            w0 = w.copy()
            for i in range(n):
                c = float(cov[i] @ w - diag[i] * w[i])
                disc = c * c + 4.0 * diag[i] * budgets[i]
                w[i] = (-c + math.sqrt(max(disc, 0.0))) / (2.0 * diag[i])
            if not np.isfinite(w).all():
                return None
            denom = float(np.abs(w).sum())
            if denom <= 0:
                return None
            if float(np.abs(w - w0).sum()) <= 1e-10 * denom:
                break
        if not np.isfinite(w).all() or (w <= 0).any():
            return None
        total = float(w.sum())
        if total <= 0:
            return None
        return w / total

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
        vol = past.tail(int(p["vol_days"])).std()
        score = (1 - p["vol_weight"]) * mom.rank(pct=True) + p["vol_weight"] * (-vol).rank(pct=True)
        order = list(score[mom > 0].sort_values(ascending=False, kind="stable").index)
        kept = [t for t in self._held if t in order[: int(p["keep_rank"])]]
        picks = (kept + [t for t in order if t not in kept])[: int(p["n_hold"])]
        self._held = picks
        if not picks:
            return pd.Series(dtype=float)

        # Inverse-volatility weights serve as the fallback and starting point for risk parity.
        pick_vol = vol.reindex(picks).astype(float)
        valid = pick_vol.where((pick_vol > 0) & pick_vol.map(math.isfinite))
        fallback = valid.median()
        if not math.isfinite(fallback) or fallback <= 0:
            fallback = 1.0
        pick_vol = pick_vol.where(valid.notna(), fallback)
        raw = 1.0 / pick_vol
        raw = raw / raw.sum()

        # Equal risk contribution across the picks using their return covariance.
        rp = self._risk_parity(past, picks, int(p["vol_days"]))
        if rp is not None:
            raw = pd.Series(rp, index=picks, dtype=float)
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
