"""Builds on the champion's fresh 52-week-high anchoring, traded-value confirmation, low-volatility tilt, inverse-volatility sizing, retention buffer and index-trend gate by adding one idea: price-limit spillover. When a stock closes locked at its daily upper price limit, excess demand cannot clear that session and spills into following sessions, so stocks that recently closed at the ceiling near a fresh high keep being re-rated; this persists while retail investors dominate trading and daily price limits slow the release of news. Anchoring on fresh highs (earlier kept trials) and expanding traded value (the latest kept trial) are retained unchanged."""

from datetime import timedelta
import math

import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "limit_days": 20, "limit_weight": 0.2,
        "gate_days": 100, "gate_cash": 0.5, "max_weight": 0.12,
    }

    def __init__(self):
        self._held = []

    @staticmethod
    def _limit_signal(bars, tickers, params):
        """Rank-normalised count of recent upper-limit closes, in [0, 1]."""
        zeros = pd.Series(0.0, index=tickers, dtype=float)
        if bars is None or len(bars) == 0:
            return zeros
        b = bars.loc[bars["ticker"].isin(tickers)].copy()
        if len(b) == 0:
            return zeros

        close = pd.to_numeric(b["close"], errors="coerce")
        high = pd.to_numeric(b["high"], errors="coerce")
        factor = pd.to_numeric(b["adj_factor"], errors="coerce").fillna(1.0)
        b["adj_close"] = close * factor

        if "band_limit" in b.columns:
            band = pd.to_numeric(b["band_limit"], errors="coerce")
        else:
            band = pd.Series(float("nan"), index=b.index)
        band = band.where(band <= 1.0, band / 100.0)
        band = band.where(band > 0, float("nan"))
        if "exchange" in b.columns:
            is_hnx = b["exchange"].astype(str).str.upper().str.contains("HNX")
            fallback = is_hnx.map({True: 0.10, False: 0.07}).astype(float)
        else:
            fallback = pd.Series(0.07, index=b.index)
        b["band"] = band.fillna(fallback)
        b["at_high"] = (close >= high - 1e-9).astype(float)

        adj = b.pivot_table(index="date", columns="ticker", values="adj_close", aggfunc="last")
        adj = adj.sort_index().reindex(columns=tickers)
        bnd = b.pivot_table(index="date", columns="ticker", values="band", aggfunc="last")
        bnd = bnd.sort_index().reindex(columns=tickers)
        top = b.pivot_table(index="date", columns="ticker", values="at_high", aggfunc="last")
        top = top.sort_index().reindex(columns=tickers)

        ret = adj / adj.shift(1) - 1.0
        # Closed at the ceiling: a near-band up move (allowing tick rounding) ending at the day's high.
        ceiling_close = (ret >= 0.9 * bnd) & (ret <= bnd + 0.03) & (top > 0.5)
        counts = ceiling_close.fillna(False).tail(int(params["limit_days"])).sum(axis=0)
        hits = counts.reindex(tickers).astype(float).fillna(0.0)

        ranked = hits.rank(pct=True)
        lo = float(ranked.min())
        hi = float(ranked.max())
        if hi > lo:
            return (ranked - lo) / (hi - lo)
        return zeros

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
        # Age (in sessions) of the most recent 52-week high; 0 when today is the high.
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
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = flow.rank(pct=True).fillna(0.5)

        # Price-limit spillover: recent ceiling-locked closes mark demand still spilling over.
        limit_confirmation = self._limit_signal(bars, tickers, p)

        score = (
            (1 - p["vol_weight"]) * anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
            + p["limit_weight"] * limit_confirmation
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
