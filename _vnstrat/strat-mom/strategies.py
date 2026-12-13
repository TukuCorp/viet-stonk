"""Stage-2 momentum/breakout/hysteresis strategies (strat-mom lane).

Three Strategy-protocol classes implementing the strongest SCREENED families
from `_vnstrat/strat-mom/screen.py` (see screen_results.tsv), expressed with
only `market.universe` / `market.bars` / `market.series` (a Market is handed
in by the simulator; no `vnq.store` / `vnq.sim` imports here, zero lookahead:
every series ends at the signal date `on`).

Shared engine (`_MomentumBase.target_weights`):
- Universe: `market.universe(on, top_n)` (60d ADTV HOSE/HNX ranking, PIT),
  minus VNINDEX/E1VFVN30 (80% history eligibility below keeps IPOs out early).
- One `market.bars` read covering all lookbacks; per-ticker adjusted series
  adj_close = close * adj_factor, adj_high = high * adj_factor (dropna'd, so
  steps are the ticker's own trading days).
- Modes: "mom" (cumret over lookback ending `skip` own-days ago), "riskadj"
  (mom / vol), "sortino" (mom / downside dev), "ir" (excess mom over
  VNINDEX / tracking vol), "blend" (mean pct-rank of mom over blend_windows),
  "maratio" (close / MA), "high"/"donchian" (close / max adj_high over
  high_window; donchian excludes today), "highmom" (mean pct-rank of
  high-proximity-252 and mom).
- Eligibility: own-history count >= min_hist (default max(40, 0.8*lookback)).
- Filters (absolute/trend, brief tactic e): "mom_pos" (filter-window cumret
  > 0), "ma" (close > MA(ma_window)), "both"; optional dd_min (close >=
  dd_min * max adj_high 252d), vol_excl_pct (drop top-vol tail), ir_pos
  (filter-window excess mom over VNINDEX > 0), excl_limitup (drop names whose
  raw close return today is at the exchange band — buys there cannot fill).
- Hysteresis buffer: if buffer > 0, previous holdings whose current rank is
  <= buffer are kept and remaining slots filled in rank order (state kept on
  the instance, reset when the signal date stops increasing or params change,
  so sequential trials on one instance never leak holdings across runs).
- Weighting: equal / inverse_vol / score-proportional, iterative cap at
  max_weight; fixed_slot=True leaves slots failing filters in cash (equal:
  1/n_hold each; others: relative weights scaled by passers/n_hold) instead
  of renormalizing to fully invested.
"""

from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import numpy as np
import pandas as pd

_EXCLUDE = {"VNINDEX", "E1VFVN30"}


def _int_param(params, name, default):
    try:
        return int(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer, got {params.get(name)!r}") from exc


def _float_param(params, name, default):
    try:
        return float(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {params.get(name)!r}") from exc


def _bool_param(params, name, default):
    v = params.get(name, default)
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes")
    return bool(v)


def _capped_weights(tickers, raw, cap):
    weights = {}
    active = [i for i, r in enumerate(raw) if r > 0]
    remaining = 1.0
    while active and remaining > 1e-12:
        total_raw = sum(raw[i] for i in active)
        if total_raw <= 0:
            break
        shares = {i: remaining * raw[i] / total_raw for i in active}
        over = [i for i in active if shares[i] > cap + 1e-12]
        if not over:
            for i in active:
                weights[tickers[i]] = shares[i]
            break
        for i in over:
            weights[tickers[i]] = cap
            remaining -= cap
            active.remove(i)
    return weights


class _MomentumBase:
    name: str = "mom_base"
    rebalance: Literal["W", "M"] = "M"
    defaults: dict[str, Any] = {}

    def __init__(self, rebalance: Literal["W", "M"] | None = None):
        if rebalance is not None:
            if rebalance not in ("W", "M"):
                raise ValueError(f"rebalance must be 'W' or 'M', got {rebalance!r}")
            self.rebalance = rebalance
        self._held: list[str] = []
        self._held_on: date | None = None
        self._held_key: str | None = None

    # -- per-ticker helpers on dropna'd own-day series --
    @staticmethod
    def _mom(adj: pd.Series, lookback: int, skip: int) -> float:
        if len(adj) < lookback + skip + 1:
            return float("nan")
        end = adj.iloc[-1 - skip] if skip else adj.iloc[-1]
        start = adj.iloc[-1 - skip - lookback]
        if start <= 0 or not np.isfinite(start) or not np.isfinite(end):
            return float("nan")
        return float(end / start - 1.0)

    @staticmethod
    def _vol(rets: pd.Series, window: int, skip: int) -> float:
        seg = rets.iloc[:-skip] if skip and len(rets) > skip else rets
        tail = seg.tail(window)
        return float(tail.std(ddof=1)) if len(tail) >= 2 else float("nan")

    @staticmethod
    def _dvol(rets: pd.Series, window: int, skip: int) -> float:
        seg = rets.iloc[:-skip] if skip and len(rets) > skip else rets
        tail = np.minimum(seg.tail(window).to_numpy(dtype=float), 0.0)
        return float(np.sqrt(np.mean(tail**2))) if len(tail) >= 2 else float("nan")

    @staticmethod
    def _ma(adj: pd.Series, window: int) -> float:
        return float(adj.tail(window).mean()) if len(adj) >= window else float("nan")

    @staticmethod
    def _prox(adj: pd.Series, adj_high: pd.Series, window: int, prior: bool) -> float:
        need = max(20, int(np.ceil(0.8 * window)))
        if len(adj) < need or len(adj_high) < need:
            return float("nan")
        if prior:
            mx = float(adj_high.iloc[-(window + 1):-1].max()) if len(adj_high) > window else float(adj_high.iloc[:-1].max())
        else:
            mx = float(adj_high.tail(window).max())
        if not np.isfinite(mx) or mx <= 0:
            return float("nan")
        return float(adj.iloc[-1]) / mx

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        import json as _json

        p: dict[str, Any] = dict(self.defaults)
        p.update(dict(params or {}))
        mode = str(p.get("mode", "mom"))
        lookback = _int_param(p, "lookback", 120)
        skip = _int_param(p, "skip", 0)
        vol_window = _int_param(p, "vol_window", 60)
        high_window = _int_param(p, "high_window", 252)
        top_n = _int_param(p, "top_n", 50)
        n_hold = _int_param(p, "n_hold", 20)
        max_weight = _float_param(p, "max_weight", 0.20)
        ma_window = _int_param(p, "ma_window", 200)
        filt = str(p.get("filter", "none"))
        weighting = str(p.get("weighting", "equal")).strip().lower()
        buffer = _int_param(p, "buffer", 0)
        fixed_slot = _bool_param(p, "fixed_slot", False)
        excl_limitup = _bool_param(p, "excl_limitup", False)
        ir_pos = _bool_param(p, "ir_pos", False)
        dd_min = _float_param(p, "dd_min", 0.0)
        vol_excl_pct = _float_param(p, "vol_excl_pct", 0.0)
        filter_L = _int_param(p, "filter_mom_lookback", lookback)
        filter_skip = _int_param(p, "filter_mom_skip", skip)
        blend_windows = [tuple(map(int, w)) for w in p.get("blend_windows", [[60, 10], [120, 10], [252, 10]])]
        if filt not in ("none", "mom_pos", "ma", "both"):
            raise ValueError(f"filter must be none/mom_pos/ma/both, got {filt!r}")
        if weighting not in ("equal", "inv_vol", "score"):
            raise ValueError(f"weighting must be equal/inv_vol/score, got {weighting!r}")
        if n_hold < 1 or top_n < 1 or lookback < 1 or vol_window < 1 or high_window < 1 or ma_window < 1:
            raise ValueError("lookback/vol_window/high_window/ma_window/top_n/n_hold must be >= 1")
        if skip < 0 or buffer < 0 or not 0.0 < max_weight <= 1.0:
            raise ValueError("skip/buffer must be >= 0 and max_weight in (0, 1]")

        # hysteresis state reset: new trial (date not increasing) or new params
        key = _json.dumps(p, sort_keys=True, default=str)
        if self._held_on is not None and (on <= self._held_on or key != self._held_key):
            self._held = []
        self._held_on = on
        self._held_key = key

        tickers = [str(t).upper() for t in market.universe(on, top_n) if str(t).upper() not in _EXCLUDE]
        if not tickers:
            self._held = []
            return pd.Series(dtype=float)

        needed_parts = [lookback + skip]
        if filt in ("mom_pos", "both") or ir_pos:
            needed_parts.append(filter_L + filter_skip)
        if mode in ("riskadj", "sortino", "ir", "blend_risk") or weighting == "inv_vol" or vol_excl_pct > 0:
            needed_parts.append(vol_window + skip)
        if mode in ("high", "donchian", "highmom") or dd_min > 0:
            needed_parts.append(high_window + 10)
        if filt in ("ma", "both") or mode == "maratio":
            needed_parts.append(ma_window)
        if mode in ("blend", "blend_risk") and blend_windows:
            needed_parts.append(max(w + s for w, s in blend_windows))
        needed = max(needed_parts)
        start = on - timedelta(days=needed * 2 + 90)
        bars = market.bars(tickers, start, on)
        if bars is None or len(bars) == 0:
            self._held = []
            return pd.Series(dtype=float)
        bars = bars.copy()
        bars["ticker"] = bars["ticker"].astype(str).str.upper()
        bars["date"] = pd.to_datetime(bars["date"]).dt.date

        series: dict[str, dict[str, Any]] = {}
        for tkr, g in bars.groupby("ticker", sort=False):
            g = g.sort_values("date").drop_duplicates("date", keep="last")
            adjf = pd.to_numeric(g["adj_factor"], errors="coerce").fillna(1.0)
            adj = (pd.to_numeric(g["close"], errors="coerce") * adjf)
            adj_high = (pd.to_numeric(g["high"], errors="coerce") * adjf)
            raw_close = pd.to_numeric(g["close"], errors="coerce")
            m = adj.notna() & (adj > 0)
            exc = str(g["exchange"].iloc[-1]) if "exchange" in g.columns and len(g) else ""
            series[str(tkr)] = {
                "adj": adj[m].reset_index(drop=True),
                "adj_high": adj_high[m].reset_index(drop=True),
                "raw": raw_close[m].reset_index(drop=True),
                "exchange": exc.strip().upper(),
                "count": int(m.sum()),
            }

        eff_L = max(lookback, max((w for w, _ in blend_windows), default=0)) if mode == "blend" else lookback
        # screen eligibility uses the configured lookback (120 base for blends)
        need_hist = _int_param(p, "min_hist", max(40, int(0.8 * lookback)))

        def mom_of(tkr, L, sk):
            return self._mom(series[tkr]["adj"], L, sk)

        scores: dict[str, float] = {}
        for tkr, s in series.items():
            if s["count"] < need_hist:
                continue
            adj, rets = s["adj"], s["adj"].pct_change(fill_method=None).dropna()
            sc = float("nan")
            if mode == "mom":
                sc = self._mom(adj, lookback, skip)
            elif mode == "riskadj":
                v = self._vol(rets, vol_window, skip)
                sc = self._mom(adj, lookback, skip) / v if v and np.isfinite(v) and v > 0 else float("nan")
            elif mode == "sortino":
                v = self._dvol(rets, vol_window, skip)
                sc = self._mom(adj, lookback, skip) / v if v and np.isfinite(v) and v > 0 else float("nan")
            elif mode == "maratio":
                mv = self._ma(adj, ma_window)
                sc = float(adj.iloc[-1]) / mv if np.isfinite(mv) and mv > 0 else float("nan")
            elif mode in ("high", "donchian"):
                sc = self._prox(adj, s["adj_high"], high_window, prior=(mode == "donchian"))
            elif mode in ("blend", "blend_risk", "highmom"):
                sc = float("nan")  # filled below (cross-sectional ranks)
            elif mode == "ir":
                sc = float("nan")  # filled below (needs index)
            if np.isfinite(sc):
                scores[tkr] = sc

        if mode in ("blend", "blend_risk"):
            cols = []
            for (bw, bs) in blend_windows:
                col = {}
                for tkr, s in series.items():
                    if s["count"] < need_hist:
                        continue
                    if mode == "blend_risk":
                        r = s["adj"].pct_change(fill_method=None).dropna()
                        v = self._vol(r, vol_window, bs)
                        val = self._mom(s["adj"], bw, bs) / v if v and np.isfinite(v) and v > 0 else float("nan")
                    else:
                        val = self._mom(s["adj"], bw, bs)
                    if np.isfinite(val):
                        col[tkr] = val
                if col:
                    cols.append(pd.Series(col).rank(pct=True))
            if cols:
                blend_sc = pd.concat(cols, axis=1).mean(axis=1)
                if mode == "blend_risk" and cols:
                    lv = {}
                    for tkr, s in series.items():
                        r = s["adj"].pct_change(fill_method=None).dropna()
                        v = self._vol(r, vol_window, 0)
                        if np.isfinite(v):
                            lv[tkr] = -v
                    if lv:
                        blend_sc = 0.85 * blend_sc.add(pd.Series(lv).rank(pct=True), fill_value=0.0) + 0.15 * pd.Series(lv).rank(pct=True)
                scores = {t: float(v) for t, v in blend_sc.items() if np.isfinite(v)}
        elif mode == "highmom":
            hp, mm = {}, {}
            for tkr, s in series.items():
                if s["count"] < need_hist:
                    continue
                v1 = self._prox(s["adj"], s["adj_high"], 252, prior=False)
                v2 = self._mom(s["adj"], lookback, skip)
                if np.isfinite(v1):
                    hp[tkr] = v1
                if np.isfinite(v2):
                    mm[tkr] = v2
            if hp and mm:
                both = pd.Index(hp).intersection(mm.index)
                sc = 0.5 * pd.Series(hp).reindex(both).rank(pct=True) + 0.5 * pd.Series(mm).reindex(both).rank(pct=True)
                scores = {t: float(v) for t, v in sc.items() if np.isfinite(v)}
        elif mode == "ir":
            vi = market.series("VNINDEX", start, on)
            vi = pd.to_numeric(pd.Series(vi), errors="coerce").dropna().sort_index() if vi is not None else pd.Series(dtype=float)
            if len(vi) >= lookback + skip + 1:
                vi_mom = float(vi.iloc[-1 - skip] / vi.iloc[-1 - skip - lookback] - 1.0) if skip else float(vi.iloc[-1] / vi.iloc[-1 - lookback] - 1.0)
                vi_rets = vi.pct_change(fill_method=None).dropna()
                out = {}
                for tkr, s in series.items():
                    if s["count"] < need_hist:
                        continue
                    r = s["adj"].pct_change(fill_method=None).dropna()
                    # align on own-day positions from the end (both series end at `on`)
                    n = min(len(r), len(vi_rets))
                    if n < vol_window + skip + 1:
                        continue
                    excess = r.iloc[-n:].to_numpy(dtype=float) - vi_rets.iloc[-n:].to_numpy(dtype=float)
                    seg = excess[:-skip] if skip else excess
                    tv = float(np.std(seg[-vol_window:], ddof=1)) if len(seg) >= 2 else float("nan")
                    mval = self._mom(s["adj"], lookback, skip)
                    if np.isfinite(mval) and np.isfinite(tv) and tv > 0:
                        out[tkr] = (mval - vi_mom) / tv
                scores = out

        # filters
        kept: dict[str, float] = {}
        for tkr, sc in scores.items():
            s = series[tkr]
            adj = s["adj"]
            if filt in ("mom_pos", "both"):
                fm = self._mom(adj, filter_L, filter_skip)
                if not (np.isfinite(fm) and fm > 0):
                    continue
            if filt in ("ma", "both"):
                mv = self._ma(adj, ma_window)
                if not (np.isfinite(mv) and float(adj.iloc[-1]) > mv):
                    continue
            if dd_min > 0:
                px = self._prox(adj, s["adj_high"], 252, prior=False)
                if not (np.isfinite(px) and px >= dd_min):
                    continue
            if excl_limitup and len(s["raw"]) >= 2:
                prev = float(s["raw"].iloc[-2]); last = float(s["raw"].iloc[-1])
                lim = 0.099 if s["exchange"] == "HNX" else 0.069
                if prev > 0 and (last / prev - 1.0) >= lim:
                    continue
            if ir_pos:
                vi = market.series("VNINDEX", start, on)
                vi = pd.to_numeric(pd.Series(vi), errors="coerce").dropna().sort_index() if vi is not None else pd.Series(dtype=float)
                if len(vi) < filter_L + filter_skip + 1:
                    continue
                vi_mom = float(vi.iloc[-1 - filter_skip] / vi.iloc[-1 - filter_skip - filter_L] - 1.0)
                fm = self._mom(adj, filter_L, filter_skip)
                if not (np.isfinite(fm) and fm - vi_mom > 0):
                    continue
            kept[tkr] = sc
        if vol_excl_pct > 0 and kept:
            vols = {}
            for tkr in kept:
                r = series[tkr]["adj"].pct_change(fill_method=None).dropna()
                v = self._vol(r, vol_window, 0)
                if np.isfinite(v):
                    vols[tkr] = v
            if vols:
                thr = float(pd.Series(vols).quantile(vol_excl_pct))
                kept = {t: v for t, v in kept.items() if vols.get(t, np.inf) <= thr}
        if not kept:
            self._held = []
            return pd.Series(dtype=float)

        ranked = sorted(kept, key=lambda t: (-kept[t], t))
        if buffer and self._held:
            rank = {t: i + 1 for i, t in enumerate(ranked)}
            selected = [t for t in self._held if rank.get(t, 10**9) <= buffer][:n_hold]
        else:
            selected = []
        for t in ranked:
            if len(selected) >= n_hold:
                break
            if t not in selected:
                selected.append(t)
        selected = selected[:n_hold]

        vols_sel = {}
        for t in selected:
            r = series[t]["adj"].pct_change(fill_method=None).dropna()
            vols_sel[t] = self._vol(r, vol_window, 0)
        pos_vols = [v for v in vols_sel.values() if np.isfinite(v) and v > 0]
        medv = float(np.median(pos_vols)) if pos_vols else 1.0
        if not np.isfinite(medv) or medv <= 0:
            medv = 1.0
        raw = []
        for t in selected:
            if weighting == "inv_vol":
                v = vols_sel.get(t, float("nan"))
                raw.append(1.0 / v if np.isfinite(v) and v > 0 else 1.0 / medv)
            elif weighting == "score":
                raw.append(max(float(kept.get(t, 0.0)), 0.0) + 0.02)
            else:
                raw.append(1.0)
        weights = _capped_weights(selected, raw, max_weight)
        if fixed_slot and selected:
            if weighting == "equal":
                w_each = min(max_weight, 1.0 / max(n_hold, 1))
                weights = {t: w_each for t in selected}
            else:
                scale = len(selected) / max(n_hold, 1)
                weights = {t: w * scale for t, w in weights.items()}
        out = pd.Series(weights, dtype=float)
        out = out[out > 0].sort_index().clip(lower=0.0, upper=max_weight)
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        self._held = [str(t) for t in out.index]
        return out.astype(float)


class MomBlendAbsFixed(_MomentumBase):
    """Multi-horizon (60/120/252, skip-10) momentum-rank blend; absolute
    filters (mom120s10 > 0 and close > 200d MA) with slots left in cash."""

    name: str = "mom_blend_both_fixed"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "blend", "blend_windows": [[60, 10], [120, 10], [252, 10]],
        "lookback": 120, "skip": 10, "filter": "both",
        "filter_mom_lookback": 120, "filter_mom_skip": 10, "ma_window": 200,
        "top_n": 50, "n_hold": 20, "weighting": "equal", "max_weight": 0.20,
        "fixed_slot": True,
    }


class MomSkipAbsFixed(_MomentumBase):
    """120d momentum (5d skip), absolute filters (mom > 0, close > 200d MA),
    slots left in cash, equal weight."""

    name: str = "mom120_skip5_both_fixed"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "mom", "lookback": 120, "skip": 5, "filter": "both", "ma_window": 200,
        "top_n": 50, "n_hold": 20, "weighting": "equal", "max_weight": 0.20,
        "fixed_slot": True,
    }


class MomHigh52AbsFixed(_MomentumBase):
    """52-week-high proximity; absolute filters (mom126s10 > 0, close > 200d
    MA), slots left in cash, equal weight."""

    name: str = "mom_high52_both_fixed"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "high", "high_window": 252, "lookback": 126, "skip": 10,
        "filter": "both", "filter_mom_lookback": 126, "filter_mom_skip": 10,
        "ma_window": 200, "top_n": 50, "n_hold": 20, "weighting": "equal",
        "max_weight": 0.20, "fixed_slot": True,
    }


class MomExclLimit(_MomentumBase):
    """120d momentum (no skip), names closing at the daily price band on the
    signal day excluded (buys locked at the ceiling cannot fill)."""

    name: str = "mom120_excllimit"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "mom", "lookback": 120, "skip": 0,
        "top_n": 50, "n_hold": 20, "weighting": "equal", "max_weight": 0.20,
        "filter": "none", "excl_limitup": True,
    }


class MomRiskAdj180(_MomentumBase):
    """Risk-adjusted momentum: 180d cumret / 60d realized vol (no skip)."""

    name: str = "mom_riskadj180_n20"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "riskadj", "lookback": 180, "skip": 0, "vol_window": 60,
        "top_n": 50, "n_hold": 20, "weighting": "equal", "max_weight": 0.20,
        "filter": "none",
    }


__all__ = ["MomBlendAbsFixed", "MomSkipAbsFixed", "MomHigh52AbsFixed",
           "MomExclLimit", "MomRiskAdj180"]
