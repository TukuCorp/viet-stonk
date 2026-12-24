"""Retail investors place attention-driven orders at the open while better-informed accumulation happens within the session, so among stocks pressing toward a fresh 52-week high those whose advance came during trading hours keep drifting while overnight-gap advances give back. Builds on the champion's fresh 52-week-high anchoring, traded-value confirmation, cost-basis overhang, low-volatility tilt, inverse-volatility sizing, retention buffer and index-trend gate by adding an intraday-minus-overnight return tilt, because a tug of war between uninformed opening demand and informed intraday buying should show up even when total momentum looks the same."""

from datetime import timedelta
import math

import numpy as np
import pandas as pd


class Candidate:
    rebalance = "M"
    DEFAULTS = {
        "top_n": 60, "n_hold": 12, "keep_rank": 24, "high_days": 250,
        "vol_days": 60, "vol_weight": 0.3, "flow_weight": 0.2,
        "overhang_weight": 0.2, "intraday_weight": 0.2,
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
        intraday = pd.Series(float("nan"), index=tickers, dtype=float)
        overnight = pd.Series(float("nan"), index=tickers, dtype=float)
        if len(bars) > 0:
            values = bars.pivot_table(index="date", columns="ticker", values="value_vnd", aggfunc="sum")
            values = values.sort_index().reindex(columns=tickers)
            recent = values.tail(int(p["vol_days"])).mean()
            baseline = values.tail(int(p["high_days"])).mean()
            flow = recent / baseline.where(baseline > 0)
            flow = flow.replace([float("inf"), float("-inf")], float("nan"))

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

            # Intraday versus overnight decomposition: gains earned within the
            # session are separated from moves that happened through the open.
            oc = bars[["date", "ticker", "open", "close", "adj_factor"]].dropna().copy()
            oc = oc[(oc["open"] > 0) & (oc["close"] > 0) & (oc["adj_factor"] > 0)]
            oc = oc.sort_values(["ticker", "date"])
            oc["open_adj"] = oc["open"] * oc["adj_factor"]
            oc["close_adj"] = oc["close"] * oc["adj_factor"]
            oc["prev_close_adj"] = oc.groupby("ticker")["close_adj"].shift(1)
            oc["intraday_ret"] = np.log(oc["close_adj"] / oc["open_adj"])
            oc["overnight_ret"] = np.log(oc["open_adj"] / oc["prev_close_adj"])
            recent_oc = oc.groupby("ticker", group_keys=False).tail(int(p["vol_days"]))
            counts = recent_oc.groupby("ticker")["intraday_ret"].count()
            sums = recent_oc.groupby("ticker")[["intraday_ret", "overnight_ret"]].sum(min_count=1)
            valid_oc = counts >= 0.8 * int(p["vol_days"])
            sums = sums.where(valid_oc, other=float("nan"))
            intraday = sums["intraday_ret"].reindex(tickers)
            overnight = sums["overnight_ret"].reindex(tickers)
        else:
            flow = pd.Series(float("nan"), index=tickers, dtype=float)
            overhang = pd.Series(float("nan"), index=tickers, dtype=float)
        flow_confirmation = flow.rank(pct=True).fillna(0.5)
        overhang_rank = overhang.rank(pct=True).fillna(0.5)
        tug = (intraday - overnight).replace([float("inf"), float("-inf")], float("nan"))
        tug_rank = tug.rank(pct=True).fillna(0.5)

        score = (
            (1 - p["vol_weight"]) * anchor
            + p["vol_weight"] * (-vol).rank(pct=True)
            + p["flow_weight"] * flow_confirmation
            + p["overhang_weight"] * overhang_rank
            + p["intraday_weight"] * tug_rank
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
