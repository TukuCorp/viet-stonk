"""Margin lending makes forced selling cluster and retail lottery demand shows up as wide intraday swings, so a stock's recent full trading range (including overnight gaps) measures speculative fragility more efficiently than close-to-close noise, strengthening the low-volatility tilt and inverse-volatility sizing. Builds on the champion's fresh 52-week-high anchoring, traded-value confirmation, capital-gains-overhang tilt, inverse-volatility sizing, retention buffer and index-trend gate by replacing the close-to-close volatility estimate with this range-based one, a refinement that should persist while leverage is constrained and retail trading dominates."""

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
        # Age (in sessions) of the most recent 52-week high; 0 when today is the high.
        high_age = pd.Series(
            prices.iloc[::-1].to_numpy().argmax(axis=0),
            index=prices.columns,
            dtype=float,
        )

        # Close-to-close volatility is the fallback when intraday ranges are unavailable.
        base_vol = past.tail(int(p["vol_days"])).std()
        vol = base_vol.copy()

        bars = market.bars(tickers, start, on)
        if len(bars) > 0:
            values = bars.pivot_table(index="date", columns="ticker", values="value_vnd", aggfunc="sum")
            values = values.sort_index().reindex(columns=tickers)
            recent = values.tail(int(p["vol_days"])).mean()
            baseline = values.tail(int(p["high_days"])).mean()
            flow = recent / baseline.where(baseline > 0)
            flow = flow.replace([float("inf"), float("-inf")], float("nan"))

            cols = ["date", "ticker", "high", "low", "close", "volume", "value_vnd", "adj_factor"]
            b = bars[cols].copy()
            b = b.replace([float("inf"), float("-inf")], float("nan")).dropna(subset=cols)
            b = b.sort_values(["ticker", "date"])
            b["adj_high"] = b["high"] * b["adj_factor"]
            b["adj_low"] = b["low"] * b["adj_factor"]
            b["adj_close"] = b["close"] * b["adj_factor"]
            b = b[
                (b["adj_high"] > 0) & (b["adj_low"] > 0) & (b["adj_close"] > 0)
            ].copy()

            # Range-based volatility: daily true range (including the overnight gap),
            # scaled to a variance and averaged over the volatility window.
            prev_close = b.groupby("ticker")["adj_close"].shift(1)
            hi = np.maximum(b["adj_high"].to_numpy(), prev_close.to_numpy())
            lo = np.minimum(b["adj_low"].to_numpy(), prev_close.to_numpy())
            valid_range = np.isfinite(prev_close.to_numpy()) & (hi > lo) & (lo > 0)
            with np.errstate(divide="ignore", invalid="ignore"):
                range_var = np.where(
                    valid_range,
                    np.log(hi / lo) ** 2 / (4.0 * math.log(2.0)),
                    np.nan,
                )
            b["range_var"] = range_var
            range_window = b.groupby("ticker", group_keys=False).tail(int(p["vol_days"]))
            range_vol = np.sqrt(
                range_window.groupby("ticker")["range_var"].mean()
            ).reindex(tickers)
            usable = range_vol.notna() & np.isfinite(range_vol) & (range_vol > 0)
            vol = range_vol.where(usable, base_vol.reindex(tickers)).astype(float)

            # Capital-gains overhang: adjusted close relative to adjusted
            # volume-weighted average price over the trailing high_days window.
            b["adj_value"] = b["value_vnd"] * b["adj_factor"]
            window = b.groupby("ticker", group_keys=False).tail(int(p["high_days"]))
            totals = window.groupby("ticker")[["adj_value", "volume"]].sum()
            vwap = totals["adj_value"] / totals["volume"].where(totals["volume"] > 0)
            latest = window.groupby("ticker").tail(1).set_index("ticker")
            adj_close = latest["close"] * latest["adj_factor"]
            overhang = (adj_close.reindex(tickers) / vwap.reindex(tickers)).replace(
                [float("inf"), float("-inf")], float("nan")
            )
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)

        proximity = high_ratio.rank(pct=True)
        freshness = (-high_age).rank(pct=True)
        anchor = 0.5 * proximity + 0.5 * freshness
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
