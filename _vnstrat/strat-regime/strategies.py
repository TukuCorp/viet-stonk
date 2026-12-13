"""Stage 2 exact-engine strategies for strat-regime (Market-only, no store/sim imports).

Three distinct regime mechanisms sharing a leader-selection helper:
- RegimeGateMom ("regime_gate_mom", monthly): VNINDEX MA/tier/drawdown gate +
  top momentum leaders (each stock must also pass its own MA filter when req_ma>0).
- BreadthMom ("breadth_mom", monthly): % of universe above own MA scales exposure
  (3-state or linear) x momentum leaders.
- VolTargetMom ("vol_target_mom", monthly): Moreira-Muir style exposure
  min(1, target_vol / VN realized vol) (optionally ANDed with an MA gate) x leaders.
- HybridWeeklyRegimeMom ("regime_hybrid_wk", weekly): monthly leader selection
  (recomputed deterministically as of the month's first trading day) with a
  weekly regime gate scaling exposure between monthly selections.

Selection uses only market.universe / market.returns / market.series as of the
signal date (zero lookahead). Stock MA/momentum are computed on each ticker's
own observation series (dropna tail), matching the screening definition.
"""

from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import numpy as np
import pandas as pd


def _params_json(params):
    import json

    return json.dumps(dict(params or {}), sort_keys=True, separators=(",", ":"), default=str)


def _int(params, name, default):
    try:
        return int(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer, got {params.get(name)!r}") from exc


def _float(params, name, default):
    try:
        return float(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {params.get(name)!r}") from exc


def _lookback_start(on: date, needed_obs: int) -> date:
    # 252 trading days span ~365 calendar days; x1.6 + buffer keeps >=needed obs
    # through Tet/holiday stretches while trimming query volume vs x2.
    return on - timedelta(days=int(needed_obs * 1.6) + 45)


def _vn_series(market, on: date, needed_obs: int) -> pd.Series:
    s = market.series("VNINDEX", _lookback_start(on, needed_obs), on)
    if s is None or len(s) == 0:
        return pd.Series(dtype=float)
    s = pd.to_numeric(pd.Series(s), errors="coerce").dropna().sort_index()
    # keep only obs <= on (series may be indexed by date objects)
    return s


def _above_ma(series: pd.Series, w: int) -> bool:
    if len(series) < w:
        return False
    return float(series.iloc[-1]) > float(series.tail(w).mean())


def _gate_scalar(market, on, params, mode: str) -> tuple[float, bool]:
    """(scalar, is_off) for gate_mode in {ma, tier, dd, ma_dd, fastre}."""
    if mode == "ma":
        w = _int(params, "gate_ma", 150)
        s = _vn_series(market, on, w)
        val = 1.0 if _above_ma(s, w) else _float(params, "off_exp", 0.0)
        return val, val < 0.99
    if mode == "tier":
        whi = _int(params, "gate_ma", 150)
        wlo = _int(params, "gate_ma_lo", 50)
        s = _vn_series(market, on, max(whi, wlo))
        if _above_ma(s, whi):
            return 1.0, False
        if _above_ma(s, wlo):
            return _float(params, "tier_mid_exp", 0.5), True
        return _float(params, "off_exp", 0.0), True
    if mode == "dd":
        win = _int(params, "dd_window", 126)
        thr = _float(params, "dd_thr_pct", 10.0) / 100.0
        s = _vn_series(market, on, win)
        if len(s) < win:
            return 0.0, True
        dd = float(s.iloc[-1]) / float(s.tail(win).max()) - 1.0
        val = 1.0 if dd > -thr else _float(params, "off_exp", 0.0)
        return val, val < 0.99
    if mode == "ma_dd":
        w = _int(params, "gate_ma", 150)
        s_ma = _vn_series(market, on, w)
        if not _above_ma(s_ma, w):
            return _float(params, "off_exp", 0.0), True
        win = _int(params, "dd_window", 252)
        thr = _float(params, "dd_thr_pct", 20.0) / 100.0
        s = _vn_series(market, on, win)
        if len(s) < win:
            return 0.0, True
        dd = float(s.iloc[-1]) / float(s.tail(win).max()) - 1.0
        val = 1.0 if dd > -thr else _float(params, "off_exp", 0.0)
        return val, val < 0.99
    if mode == "fastre":
        w = _int(params, "gate_ma", 150)
        s = _vn_series(market, on, w)
        if _above_ma(s, w):
            return 1.0, False
        # fast re-entry handled by caller for breadth (needs universe); here MA50 fallback=off
        return _float(params, "off_exp", 0.0), True
    if mode in ("calmhalf", "calmre"):
        whi = _int(params, "gate_ma", 150)
        wlo = _int(params, "gate_ma_lo", 50)
        s = _vn_series(market, on, max(whi, wlo, 70))
        if _above_ma(s, whi):
            return 1.0, False
        if not _above_ma(s, wlo):
            return _float(params, "off_exp", 0.0), True
        r = s.pct_change().dropna().tail(60)
        vol = float(r.std(ddof=1) * (252.0**0.5)) if len(r) >= 20 else 0.0
        tgt = _float(params, "calm_vol_pct", 15.0) / 100.0
        if mode == "calmre":
            val = 1.0 if (pd.notna(vol) and vol > 0 and vol < tgt) else _float(params, "off_exp", 0.0)
            return val, val < 0.99
        # calmhalf: partial exposure scaled by calm vol
        if not pd.notna(vol) or vol <= 0:
            return 1.0, False
        val = float(min(1.0, tgt / vol))
        return val, val < 0.99
    raise ValueError(f"unknown gate_mode {mode!r}")


def _stock_features(rets: pd.DataFrame, tickers, mom_window, req_ma, vol_window=60):
    """Per-ticker mom / above-MA / vol60 from a returns matrix (obs-basis)."""
    out = {}
    for t in tickers:
        if t not in rets.columns:
            continue
        r = pd.to_numeric(rets[t], errors="coerce").dropna()
        if len(r) < 10:
            continue
        mom = float((1.0 + r.tail(mom_window)).prod() - 1.0) if len(r) >= mom_window else float("nan")
        above = None
        if req_ma and req_ma > 0:
            if len(r) >= req_ma:
                idx = (1.0 + r).cumprod()
                above = float(idx.iloc[-1]) > float(idx.tail(req_ma).mean())
            else:
                above = False
        vol = float(r.tail(vol_window).std(ddof=1)) if len(r) >= 20 else float("nan")
        out[t] = {"mom": mom, "above_req": above, "vol": vol, "n": len(r), "r": r}
    return out


def _leaders_weights(market, on, params, *, rets=None, tickers=None, feats=None):
    top_n = _int(params, "top_n", 50)
    n_hold = _int(params, "n_hold", 12)
    mom_window = _int(params, "mom_window", 126)
    sel = str(params.get("sel", "mom"))
    req_ma = _int(params, "req_ma", 0)
    weight_mode = str(params.get("weight_mode", "equal"))
    if tickers is None:
        tickers = [str(t).upper() for t in market.universe(on, top_n)]
    if not tickers:
        return pd.Series(dtype=float)
    if feats is None:
        need = max(mom_window, req_ma, 60)
        if sel == "momblend":
            need = max(need, 252)
        start = _lookback_start(on, need + 5)
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0:
            return pd.Series(dtype=float)
        rets = rets.sort_index()
        feats = _stock_features(rets, tickers, mom_window, req_ma)
    rows = []
    for t in tickers:
        f = feats.get(t)
        if f is None:
            continue
        if req_ma > 0 and not f["above_req"]:
            continue
        if sel == "broad":
            rows.append({"t": t, "score": 0.0, "mom": f["mom"] if pd.notna(f["mom"]) else 0.0, "vol": f["vol"]})
            continue
        if sel == "momblend":
            r = f["r"]
            def _m(w):
                return float((1.0 + r.tail(w)).prod() - 1.0) if len(r) >= w else float("nan")
            rows.append({"t": t, "m63": _m(63), "m126": _m(126), "m252": _m(252), "mom": f["mom"], "vol": f["vol"]})
            continue
        # default mom
        if not pd.notna(f["mom"]) or f["mom"] <= 0:
            continue
        rows.append({"t": t, "score": float(f["mom"]), "mom": float(f["mom"]), "vol": f["vol"]})
    if not rows:
        return pd.Series(dtype=float)
    df = pd.DataFrame(rows)
    if sel == "broad":
        # universe order preserved (ADTV rank) -- tickers list order is that rank
        order = {t: k for k, t in enumerate(tickers)}
        df["ord"] = df["t"].map(order)
        df = df.sort_values(["ord", "t"]).head(n_hold)
    elif sel == "momblend":
        df = df[df["m126"] > 0].copy()
        if len(df) == 0:
            return pd.Series(dtype=float)
        for c in ("m63", "m126", "m252"):
            df[c + "_rank"] = df[c].rank(pct=True)
        df["score"] = (df["m63_rank"] + df["m126_rank"] + df["m252_rank"]) / 3.0
        df = df.sort_values(["score", "m126", "t"], ascending=[False, False, True]).head(n_hold)
    else:
        df = df.sort_values(["score", "t"], ascending=[False, True]).head(n_hold)
    if weight_mode == "invvol":
        vols = df["vol"].to_numpy(dtype=float)
        med = float(pd.Series(vols).median()) if len(vols) else 0.3
        if not pd.notna(med) or med <= 0:
            med = 0.3
        raw = np.array([1.0 / (float(v) if pd.notna(v) and float(v) > 0.01 else med) for v in vols], dtype=float)
        raw = raw / raw.sum() if raw.sum() > 0 else np.ones(len(df)) / len(df)
        w = {str(t): float(raw[k]) for k, t in enumerate(df["t"])}
    elif weight_mode == "momprop":
        moms = np.array([max(float(v), 0.01) for v in df["mom"].to_numpy(dtype=float)], dtype=float)
        raw = moms / moms.sum() if moms.sum() > 0 else np.ones(len(df)) / len(df)
        w = {str(t): float(raw[k]) for k, t in enumerate(df["t"])}
    else:
        w = {str(t): 1.0 / len(df) for t in df["t"]}
    out = pd.Series(w, dtype=float)
    out = out[out > 0].sort_index()
    if float(out.sum()) > 1.0:
        out = out / float(out.sum())
    return out


class RegimeGateMom:
    name: str = "regime_gate_mom"
    rebalance: Literal["W", "M"] = "M"

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        scalar, _off = _gate_scalar(market, on, params, str(params.get("gate_mode", "ma")))
        if scalar <= 0:
            return pd.Series(dtype=float)
        w = _leaders_weights(market, on, params)
        return (w * scalar).astype(float) if len(w) else w


class BreadthMom:
    name: str = "breadth_mom"
    rebalance: Literal["W", "M"] = "M"

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        top_n = _int(params, "top_n", 50)
        bw = _int(params, "breadth_ma", 100)
        tickers = [str(t).upper() for t in market.universe(on, top_n)]
        if not tickers:
            return pd.Series(dtype=float)
        need = max(_int(params, "mom_window", 126), _int(params, "req_ma", 0), bw, 60)
        if str(params.get("sel", "mom")) == "momblend":
            need = max(need, 252)
        start = _lookback_start(on, need + 5)
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0:
            return pd.Series(dtype=float)
        rets = rets.sort_index()
        feats = {}
        above_count = 0
        valid = 0
        for t in tickers:
            if t not in rets.columns:
                continue
            r = pd.to_numeric(rets[t], errors="coerce").dropna()
            if len(r) < 10:
                continue
            mom = float((1.0 + r.tail(_int(params, "mom_window", 126))).prod() - 1.0) if len(r) >= _int(params, "mom_window", 126) else float("nan")
            req_ma = _int(params, "req_ma", 0)
            above_req = None
            if req_ma > 0:
                if len(r) >= req_ma:
                    idx = (1.0 + r).cumprod()
                    above_req = float(idx.iloc[-1]) > float(idx.tail(req_ma).mean())
                else:
                    above_req = False
            vol = float(r.tail(60).std(ddof=1)) if len(r) >= 20 else float("nan")
            feats[t] = {"mom": mom, "above_req": above_req, "vol": vol, "n": len(r), "r": r}
            if len(r) >= bw:
                idx = (1.0 + r).cumprod()
                valid += 1
                if float(idx.iloc[-1]) > float(idx.tail(bw).mean()):
                    above_count += 1
        if valid == 0:
            return pd.Series(dtype=float)
        breadth = above_count / valid
        mode = str(params.get("breadth_mode", "three_state"))
        if mode == "linear":
            lo = _float(params, "breadth_lo", 0.20)
            scalar = float(min(1.0, max(0.0, (breadth - lo) / max(1e-9, (1.0 - lo)))))
        else:
            b_hi = _float(params, "breadth_hi", 0.60)
            b_lo = _float(params, "breadth_mid_lo", 0.35)
            scalar = 1.0 if breadth >= b_hi else (_float(params, "breadth_mid_exp", 0.5) if breadth >= b_lo else _float(params, "off_exp", 0.10))
        if scalar <= 0:
            return pd.Series(dtype=float)
        w = _leaders_weights(market, on, params, tickers=tickers, feats=feats)
        return (w * scalar).astype(float) if len(w) else w


class VolTargetMom:
    name: str = "vol_target_mom"
    rebalance: Literal["W", "M"] = "M"

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        win = _int(params, "vol_window", 60)
        tgt = _float(params, "target_vol", 0.20)
        s = _vn_series(market, on, win + 5)
        if len(s) < win + 1:
            return pd.Series(dtype=float)
        r = s.pct_change().dropna().tail(win)
        vol = float(r.std(ddof=1) * (252.0**0.5)) if len(r) >= 20 else 0.0
        if not pd.notna(vol) or vol <= 0:
            scalar = 1.0
        else:
            scalar = float(min(1.0, tgt / vol))
        if str(params.get("with_ma_gate", "none")) == "ma150":
            gw = _int(params, "gate_ma", 150)
            s2 = _vn_series(market, on, gw)
            if not _above_ma(s2, gw):
                scalar = 0.0
        if scalar <= 0:
            return pd.Series(dtype=float)
        w = _leaders_weights(market, on, params)
        return (w * scalar).astype(float) if len(w) else w


class HybridWeeklyRegimeMom:
    """Monthly leader selection + weekly gate.

    Leader weights are recomputed deterministically as of the month's first
    trading day; results are cached per selection date on the instance
    (pure memoization: same sel_on + params -> same weights, no lookahead).
    """

    name: str = "regime_hybrid_wk"
    rebalance: Literal["W", "M"] = "W"

    def __init__(self):
        self._leader_cache: dict = {}

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        # selection date: first VNINDEX trading day of current month, <= on
        month_start = date(on.year, on.month, 1)
        vn_m = _vn_series(market, on, 5)
        if len(vn_m):
            vn_m = vn_m.copy()
            vn_m.index = pd.to_datetime(vn_m.index)
            vn_m = vn_m[vn_m.index >= pd.Timestamp(month_start)]
        sel_dates = []
        for d in vn_m.index:
            dd = pd.Timestamp(d).date()
            if dd.year == on.year and dd.month == on.month and dd <= on:
                sel_dates.append(dd)
        if not sel_dates:
            return pd.Series(dtype=float)
        sel_on = min(sel_dates)
        # weekly gate at on first (cheap exit when risk-off)
        scalar, _off = _gate_scalar(market, on, params, str(params.get("gate_mode", "ma")))
        if scalar <= 0:
            return pd.Series(dtype=float)
        cache_key = (sel_on, _params_json(params))
        if cache_key not in self._leader_cache:
            self._leader_cache[cache_key] = _leaders_weights(market, sel_on, params)
        base = self._leader_cache[cache_key]
        if len(base) == 0:
            return pd.Series(dtype=float)
        return (base * scalar).astype(float)
