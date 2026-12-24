"""Retail attention produces episodic traded-value spikes that fade, whereas institutional accumulation shows up as persistently elevated activity, so among stocks near a fresh 52-week high traded-value confirmation is stronger when recent activity stays above its longer-run norm on many sessions rather than only on average. Builds on the champion's fresh-high anchoring, recent pressing, cost-basis overhang and low-volatility tilt by qualifying its kept traded-value confirmation with the breadth of elevated-value sessions, a refinement of that earlier flow result that should persist while retail trading dominates and information diffuses slowly."""

from datetime import timedelta
import math

import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "overhang_weight": 0.2, "gate_days": 100, "gate_cash": 0.5,
        "max_weight": 0.12, "mom_weight": 0.2,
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
        vol = past.tail(int(p["vol_days"])).std()
        proximity = high_ratio.rank(pct=True)
        freshness = (-high_age).rank(pct=True)
        anchor = 0.5 * proximity + 0.5 * freshness

        # Recent total return over the volatility window: is the stock still
        # pressing higher into its anchored high, or stalled below it?
        recent_return = (1.0 + past.tail(int(p["vol_days"])).fillna(0.0)).prod() - 1.0
        pressing = recent_return.rank(pct=True)
        core_anchor = (1.0 - p["mom_weight"]) * anchor + p["mom_weight"] * pressing

        # Traded-value confirmation: recent activity relative to the longer baseline.
        bars = market.bars(tickers, start, on)
        if len(bars) > 0:
            values = bars.pivot_table(index="date", columns="ticker", values="value_vnd", aggfunc="sum")
            values = values.sort_index().reindex(columns=tickers)
            recent_window = values.tail(int(p["vol_days"]))
            baseline_window = values.tail(int(p["high_days"]))
            recent = recent_window.mean()
            baseline = baseline_window.mean()
            flow = recent / baseline.where(baseline > 0)
            flow = flow.replace([float("inf"), float("-inf")], float("nan"))

            # Persistence of participation: share of recent sessions whose traded
            # value exceeded the longer-run median session, so one-day attention
            # spikes do not masquerade as sustained accumulation.
            baseline_median = baseline_window.median()
            above_normal = recent_window.fillna(0.0).gt(baseline_median, axis=1)
            active_breadth = above_normal.mean()
            active_breadth = active_breadth.where(baseline_median > 0)
            active_breadth = active_breadth.where(recent_window.notna().any())

            # Capital-gains overhang: adjusted close relative to adjusted
            # volume-weighted average price over the trailing high_days window.
            cols = ["date", "ticker", "close", "volume", "value_vnd", "adj_factor"]
            b = bars[cols].dropna().copy()
            b = b.sort_values("date")
            b["adj_value"] = b["value_vnd"] * b["adj_factor"]
            window = b.groupby("ticker", group_keys=False).tail(int(p["high_days"]))
            totals = window.groupby("ticker")[["adj_value", "volume"]].sum()
            vwap = totals["adj_value"] / totals["volume"].where(totals["volume"] > 0)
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
            active_breadth = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)
            trapped = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = (
            0.5 * flow.rank(pct=True).fillna(0.5)
            + 0.5 * active_breadth.rank(pct=True).fillna(0.5)
        )
        overhang_rank = overhang.rank(pct=True).fillna(0.5)
        trapped_rank = (-trapped).rank(pct=True).fillna(0.5)
        cost_basis_rank = 0.5 * overhang_rank + 0.5 * trapped_rank

        score = (
            (1 - p["vol_weight"]) * core_anchor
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
