"""Retail-dominated trading and limited attention make investors underreact to gradual good news near a fresh 52-week high, with traded-value confirmation, cost-basis overhang and low volatility identifying stocks still pressing upward; where each session closes within its high-low range reveals whether late-session demand is absorbing supply, so stocks that repeatedly close near the top of their range keep drifting while stocks closing near the bottom meet resistance. Builds on the champion's fresh-high anchoring, flow confirmation, two-sided cost basis, low-volatility tilt, inverse-volatility sizing and graduated trend gate by adding this close-location demand-pressure measure, whose persistence follows from slow information diffusion and retail attention chasing recent strength."""

from datetime import timedelta
import math

import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "overhang_weight": 0.2, "close_weight": 0.15, "gate_days": 100,
        "gate_cash": 0.5, "max_weight": 0.12, "mom_weight": 0.2,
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
            recent = values.tail(int(p["vol_days"])).mean()
            baseline = values.tail(int(p["high_days"])).mean()
            flow = recent / baseline.where(baseline > 0)
            flow = flow.replace([float("inf"), float("-inf")], float("nan"))

            # Capital-gains overhang: adjusted close relative to adjusted
            # volume-weighted average price over the trailing high_days window.
            cols = ["date", "ticker", "high", "low", "close", "volume", "value_vnd", "adj_factor"]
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

            # Close location within the daily high-low range over the recent
            # window: repeatedly closing near the high signals late-session demand.
            recent_bars = window.groupby("ticker", group_keys=False).tail(int(p["vol_days"])).copy()
            span = recent_bars["high"] - recent_bars["low"]
            close_loc = pd.Series(0.5, index=recent_bars.index, dtype=float)
            valid = span > 0
            close_loc.loc[valid] = (
                (recent_bars.loc[valid, "close"] - recent_bars.loc[valid, "low"]) / span.loc[valid]
            ).clip(0.0, 1.0)
            recent_bars["close_loc"] = close_loc
            closing = recent_bars.groupby("ticker")["close_loc"].mean().reindex(tickers)
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)
            trapped = pd.Series(float("nan"), index=tickers, dtype=float)
            closing = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = flow.rank(pct=True).fillna(0.5)
        overhang_rank = overhang.rank(pct=True).fillna(0.5)
        trapped_rank = (-trapped).rank(pct=True).fillna(0.5)
        cost_basis_rank = 0.5 * overhang_rank + 0.5 * trapped_rank
        closing_rank = closing.rank(pct=True).fillna(0.5)

        score = (
            (1 - p["vol_weight"]) * core_anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
            + p["overhang_weight"] * cost_basis_rank
            + p["close_weight"] * closing_rank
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
        window_index = index.tail(int(p["gate_days"]))
        average = window_index.mean()
        level = float(index.iloc[-1])
        if level >= average:
            exposure = 1.0
        else:
            rets = window_index.pct_change().dropna()
            scale = float(rets.std()) * math.sqrt(len(window_index))
            if math.isfinite(scale) and scale > 0:
                depth = (average - level) / (average * scale)
                cut = min(1.0, max(0.0, depth))
            else:
                cut = 1.0
            exposure = 1.0 - p["gate_cash"] * cut
        weights = sized * exposure
        return pd.Series(weights.reindex(picks).to_numpy(), index=picks)
