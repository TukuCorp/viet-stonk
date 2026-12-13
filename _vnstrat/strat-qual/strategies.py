"""strat-qual exact-verification strategies (Market-only, no lookahead).

 Implements the ``vnq.strategies.Strategy`` protocol using ONLY Market
 methods (``universe``, ``returns``, ``bars``, ``series``). No imports from
 ``vnq.store`` / ``vnq.sim`` / ``vnq.trials`` inside strategy classes.

Classes:
- ``QualBab``: Betting-Against-Beta (low rolling beta + high alpha vs
  VNINDEX, trend-filtered) with optional weighting/blending params.
- ``QualWeeklyFrog``: weekly Frog-in-the-Pan consistency (26w signed
  positive-week fraction) with daily cum-trend filter.
- ``QualCapture``: upside-minus-downside capture vs VNINDEX (252d) with
  optional SMA200 eligibility.
- ``QualClenow``: Clenow exponential-regression trend quality
  (slope * R^2 on log price) with optional SMA200 eligibility.

Rank-buffer retention is stateful across rebalance calls within one run;
state resets when params change or signal dates move backwards (new run).
"""

import json
from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import numpy as np
import pandas as pd

_VALID_WEIGHTING = ("equal", "inverse_vol", "score", "score2")


def _int_param(params: Mapping[str, Any], name: str, default: int) -> int:
    try:
        return int(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer, got {params.get(name)!r}") from exc


def _float_param(params: Mapping[str, Any], name: str, default: float) -> float:
    try:
        return float(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {params.get(name)!r}") from exc


def _capped_weights(tickers: list[str], raw: list[float], cap: float) -> dict[str, float]:
    weights: dict[str, float] = {}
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


def _cal_days(trading_days: int) -> int:
    return int(trading_days * 1.75) + 45


class _Buffered:
    """Rank-buffer retention state with per-run reset."""

    def _init_state(self) -> None:
        self._holdings: list[str] = []
        self._state_key: str | None = None
        self._last_on: date | None = None

    def _maybe_reset(self, params: Mapping[str, Any], on: date) -> None:
        key = json.dumps(dict(params or {}), sort_keys=True, default=str)
        if key != self._state_key or (self._last_on is not None and on < self._last_on):
            self._holdings = []
            self._state_key = key
        self._last_on = on

    def _select_buffered(
        self, order: list[str], n_hold: int, buffer_top: int
    ) -> list[str]:
        rank_pos = {t: i + 1 for i, t in enumerate(order)}
        retained = [
            t for t in self._holdings if t in rank_pos and rank_pos[t] <= buffer_top
        ]
        picked = list(retained)
        for t in order:
            if len(picked) >= n_hold:
                break
            if t not in picked:
                picked.append(t)
        self._holdings = list(picked)
        return picked


def _final_weights(
    selected: list[str],
    score_map: dict[str, float],
    vol_map: dict[str, float],
    weighting: str,
    max_weight: float,
) -> pd.Series:
    if not selected:
        return pd.Series(dtype=float)
    if weighting == "equal":
        raw = [1.0] * len(selected)
    elif weighting == "inverse_vol":
        med = float(np.median([v for v in vol_map.values() if v > 0])) if vol_map else 1.0
        if not med or med <= 0:
            med = 1.0
        raw = [1.0 / vol_map[t] if vol_map.get(t, 0) > 0 else 1.0 / med for t in selected]
    elif weighting == "score2":
        raw = [max(float(score_map.get(t, 0.5)), 0.0) ** 2 for t in selected]
    else:  # score
        raw = [max(float(score_map.get(t, 0.5)), 0.0) for t in selected]
    if not raw or sum(raw) <= 0:
        raw = [1.0] * len(selected)
    weights = _capped_weights(list(selected), list(raw), max_weight)
    out = pd.Series(weights, dtype=float)
    out = out[out > 0].sort_index()
    total = float(out.sum()) if len(out) else 0.0
    if total > 1.0:
        out = out * (1.0 / total)
    return out.astype(float)


def _validate_common(params: Mapping[str, Any], weighting: str, max_weight: float) -> None:
    if weighting not in _VALID_WEIGHTING:
        raise ValueError(f"weighting must be one of {_VALID_WEIGHTING}, got {weighting!r}")
    if not 0.0 < max_weight <= 1.0:
        raise ValueError(f"max_weight must be in (0, 1], got {max_weight}")


class QualBab(_Buffered):
    """Low-beta / BAB + alpha, trend-filtered (sub-tactic b; also CC weighting)."""

    name: str = "qual_bab"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in ("W", "M"):
            raise ValueError(f"rebalance must be one of ('W', 'M'), got {rebalance!r}")
        self.rebalance = rebalance
        self._init_state()

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        self._maybe_reset(params, on)
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 10)
        buffer_top = _int_param(params, "buffer_top", 25)
        beta_window = _int_param(params, "beta_window", 126)
        trend_window = _int_param(params, "trend_window", 126)
        vol_window = _int_param(params, "vol_window", 252)
        beta_weight = _float_param(params, "beta_weight", 0.5)
        min_history = _int_param(params, "min_history", 80)
        max_weight = _float_param(params, "max_weight", 0.25)
        weighting = str(params.get("weighting", "score")).strip().lower()
        use_sma200 = bool(params.get("use_sma200", False))
        sma_window = _int_param(params, "sma_window", 200)
        _validate_common(params, weighting, max_weight)
        if not 0.0 <= beta_weight <= 1.0:
            raise ValueError(f"beta_weight must be in [0, 1], got {beta_weight}")
        min_beta_obs = _int_param(
            params, "min_beta_obs", max(40, int(0.6 * beta_window))
        )

        tickers = [
            str(t).upper()
            for t in market.universe(on, top_n)
            if str(t).upper() not in ("VNINDEX", "E1VFVN30")
        ]
        if not tickers:
            self._holdings = []
            return pd.Series(dtype=float)
        needed = max(beta_window, trend_window, vol_window, sma_window if use_sma200 else 0)
        start = on - timedelta(days=_cal_days(needed))
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0 or len(rets.columns) == 0:
            self._holdings = []
            return pd.Series(dtype=float)
        rets = rets.sort_index().apply(pd.to_numeric, errors="coerce")
        idx = pd.to_datetime(rets.index).date
        rets.index = idx
        mvals = market.series("VNINDEX", start, on)
        if mvals is None or len(mvals) < 10:
            self._holdings = []
            return pd.Series(dtype=float)
        mret = mvals.sort_index().pct_change(fill_method=None)
        mret.index = pd.to_datetime(mret.index).date
        mret = mret[~mret.index.duplicated(keep="last")]

        sma_ok: dict[str, bool] = {}
        if use_sma200:
            bars = market.bars(tickers, start, on)
            if bars is not None and len(bars):
                bars = bars.assign(ac=pd.to_numeric(bars["close"], errors="coerce")
                                    * pd.to_numeric(bars["adj_factor"], errors="coerce"))
                for t, g in bars.groupby("ticker", sort=False):
                    g = g.sort_values("date")
                    ac = pd.to_numeric(g["ac"], errors="coerce").dropna()
                    if len(ac) >= max(30, int(0.6 * sma_window)):
                        sma_ok[str(t).upper()] = bool(ac.iloc[-1] > ac.tail(sma_window).mean())

        records = []
        for ticker in tickers:
            if ticker not in rets.columns:
                continue
            series = rets[ticker].dropna()
            if len(series) < min_history:
                continue
            if use_sma200 and not sma_ok.get(ticker, False):
                continue
            if trend_window > 0:
                tail_t = series.tail(trend_window)
                if len(tail_t) < min(40, trend_window):
                    continue
                cum = float((1.0 + tail_t).prod() - 1.0)
                if not pd.notna(cum) or cum <= 0:
                    continue
            common = series.index.intersection(mret.dropna().index)
            if len(common) < min_beta_obs:
                continue
            r = series.loc[common].tail(beta_window).to_numpy(dtype=float)
            m = mret.loc[common].tail(beta_window).to_numpy(dtype=float)
            if len(r) < min_beta_obs or np.std(m) == 0:
                continue
            beta = float(np.cov(r, m, ddof=1)[0, 1] / np.var(m, ddof=1))
            alpha = float(np.mean(r) - beta * np.mean(m))
            if not (np.isfinite(beta) and np.isfinite(alpha)):
                continue
            vol_series = series.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            records.append({"ticker": ticker, "beta": beta, "alpha": alpha, "vol": vol})
        if not records:
            self._holdings = []
            return pd.Series(dtype=float)
        scored = pd.DataFrame(records)
        scored["lowbeta_rank"] = (-scored["beta"]).rank(pct=True, method="average")
        scored["alpha_rank"] = scored["alpha"].rank(pct=True, method="average")
        scored["score"] = beta_weight * scored["lowbeta_rank"] + (1.0 - beta_weight) * scored["alpha_rank"]
        scored = scored.sort_values(
            by=["score", "alpha", "beta", "ticker"],
            ascending=[False, False, True, True], kind="stable",
        )
        order = [str(t) for t in scored["ticker"]]
        selected = self._select_buffered(order, n_hold, buffer_top)
        score_map = {str(t): float(s) for t, s in zip(scored["ticker"], scored["score"])}
        vol_map = {str(t): float(v) for t, v in zip(scored["ticker"], scored["vol"]) if pd.notna(v)}
        return _final_weights(selected, score_map, vol_map, weighting, max_weight)


class QualWeeklyFrog(_Buffered):
    """Weekly Frog-in-the-Pan consistency (sub-tactic a, weekly variant)."""

    name: str = "qual_wfrog"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in ("W", "M"):
            raise ValueError(f"rebalance must be one of ('W', 'M'), got {rebalance!r}")
        self.rebalance = rebalance
        self._init_state()

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        self._maybe_reset(params, on)
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 6)
        buffer_top = _int_param(params, "buffer_top", 20)
        weeks = _int_param(params, "weeks", 26)
        trend_window = _int_param(params, "trend_window", 126)
        vol_window = _int_param(params, "vol_window", 126)
        min_weeks = _int_param(params, "min_weeks", max(12, int(0.6 * weeks)))
        max_weight = _float_param(params, "max_weight", 0.25)
        weighting = str(params.get("weighting", "equal")).strip().lower()
        use_sma200 = bool(params.get("use_sma200", False))
        _validate_common(params, weighting, max_weight)

        tickers = [
            str(t).upper()
            for t in market.universe(on, top_n)
            if str(t).upper() not in ("VNINDEX", "E1VFVN30")
        ]
        if not tickers:
            self._holdings = []
            return pd.Series(dtype=float)
        needed = max(weeks * 5 + 10, trend_window, vol_window, 200 if use_sma200 else 0)
        start = on - timedelta(days=_cal_days(needed))
        bars = market.bars(tickers, start, on)
        if bars is None or len(bars) == 0:
            self._holdings = []
            return pd.Series(dtype=float)
        bars = bars.assign(
            ac=pd.to_numeric(bars["close"], errors="coerce")
            * pd.to_numeric(bars["adj_factor"], errors="coerce")
        )
        records = []
        for ticker, g in bars.groupby("ticker", sort=False):
            ticker = str(ticker).upper()
            g = g.sort_values("date")
            gg = g.assign(ac=pd.to_numeric(g["ac"], errors="coerce")).dropna(subset=["ac"])
            ac = gg["ac"]
            if len(ac) < 60:
                continue
            s = pd.Series(ac.to_numpy(dtype=float), index=pd.to_datetime(gg["date"].to_numpy()))
            weekly = s.resample("W-FRI").last().dropna()
            if len(weekly) < min_weeks + 1:
                continue
            wret = weekly.pct_change(fill_method=None).dropna()
            tail_w = wret.tail(weeks)
            if len(tail_w) < min_weeks:
                continue
            cumw = float((1.0 + tail_w).prod() - 1.0)
            if not np.isfinite(cumw):
                continue
            fpos = float((tail_w > 0).mean())
            fneg = float((tail_w < 0).mean())
            frog = float(np.sign(cumw) * (fpos - fneg))
            daily = ac.pct_change(fill_method=None).dropna()
            if len(daily) < 40:
                continue
            if trend_window > 0:
                cumt = float((1.0 + daily.tail(trend_window)).prod() - 1.0)
                if not np.isfinite(cumt) or cumt <= 0:
                    continue
            if use_sma200:
                if len(ac) < 120 or not (ac.iloc[-1] > ac.tail(200).mean()):
                    continue
            vol_series = daily.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            records.append({"ticker": ticker, "frog": frog, "cumw": cumw, "vol": vol})
        if not records:
            self._holdings = []
            return pd.Series(dtype=float)
        scored = pd.DataFrame(records)
        scored["score"] = scored["frog"].rank(pct=True, method="average")
        scored = scored.sort_values(
            by=["score", "frog", "cumw", "ticker"],
            ascending=[False, False, False, True], kind="stable",
        )
        order = [str(t) for t in scored["ticker"]]
        selected = self._select_buffered(order, n_hold, buffer_top)
        score_map = {str(t): float(s) for t, s in zip(scored["ticker"], scored["score"])}
        vol_map = {str(t): float(v) for t, v in zip(scored["ticker"], scored["vol"]) if pd.notna(v)}
        return _final_weights(selected, score_map, vol_map, weighting, max_weight)


class QualCapture(_Buffered):
    """Upside-minus-downside capture vs VNINDEX (sub-tactic d)."""

    name: str = "qual_capture"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in ("W", "M"):
            raise ValueError(f"rebalance must be one of ('W', 'M'), got {rebalance!r}")
        self.rebalance = rebalance
        self._init_state()

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        self._maybe_reset(params, on)
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 10)
        buffer_top = _int_param(params, "buffer_top", 25)
        window = _int_param(params, "window", 252)
        vol_window = _int_param(params, "vol_window", 252)
        bab_weight = _float_param(params, "bab_weight", 0.0)
        use_sma200 = bool(params.get("use_sma200", True))
        sma_window = _int_param(params, "sma_window", 200)
        max_weight = _float_param(params, "max_weight", 0.25)
        weighting = str(params.get("weighting", "equal")).strip().lower()
        _validate_common(params, weighting, max_weight)
        min_obs = _int_param(params, "min_obs", max(40, int(0.6 * window)))
        min_side = _int_param(params, "min_side_obs", max(12, int(0.15 * window)))

        tickers = [
            str(t).upper()
            for t in market.universe(on, top_n)
            if str(t).upper() not in ("VNINDEX", "E1VFVN30")
        ]
        if not tickers:
            self._holdings = []
            return pd.Series(dtype=float)
        needed = max(window, vol_window, sma_window if use_sma200 else 0)
        start = on - timedelta(days=_cal_days(needed))
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0 or len(rets.columns) == 0:
            self._holdings = []
            return pd.Series(dtype=float)
        rets = rets.sort_index().apply(pd.to_numeric, errors="coerce")
        rets.index = pd.to_datetime(rets.index).date
        mvals = market.series("VNINDEX", start, on)
        if mvals is None or len(mvals) < 10:
            self._holdings = []
            return pd.Series(dtype=float)
        mret = mvals.sort_index().pct_change(fill_method=None)
        mret.index = pd.to_datetime(mret.index).date
        mret = mret[~mret.index.duplicated(keep="last")]

        sma_ok: dict[str, bool] = {}
        if use_sma200:
            bars = market.bars(tickers, start, on)
            if bars is not None and len(bars):
                bars = bars.assign(ac=pd.to_numeric(bars["close"], errors="coerce")
                                    * pd.to_numeric(bars["adj_factor"], errors="coerce"))
                for t, g in bars.groupby("ticker", sort=False):
                    g = g.sort_values("date")
                    ac = pd.to_numeric(g["ac"], errors="coerce").dropna()
                    if len(ac) >= max(30, int(0.6 * sma_window)):
                        sma_ok[str(t).upper()] = bool(ac.iloc[-1] > ac.tail(sma_window).mean())

        records = []
        for ticker in tickers:
            if ticker not in rets.columns:
                continue
            if use_sma200 and not sma_ok.get(ticker, False):
                continue
            series = rets[ticker].dropna()
            common = series.index.intersection(mret.dropna().index)
            if len(common) < min_obs:
                continue
            r = series.loc[common].tail(window).to_numpy(dtype=float)
            m = mret.loc[common].tail(window).to_numpy(dtype=float)
            up = m > 0
            dn = m < 0
            if up.sum() < min_side or dn.sum() < min_side:
                continue
            if np.mean(m[up]) == 0 or np.mean(m[dn]) == 0:
                continue
            cap_up = float(np.mean(r[up]) / np.mean(m[up]))
            cap_dn = float(np.mean(r[dn]) / np.mean(m[dn]))
            cap_score = cap_up - cap_dn
            beta = float(np.cov(r, m, ddof=1)[0, 1] / np.var(m, ddof=1)) if np.var(m, ddof=1) > 0 else np.nan
            alpha = float(np.mean(r) - beta * np.mean(m)) if np.isfinite(beta) else np.nan
            vol_series = series.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            records.append({"ticker": ticker, "capture": cap_score, "beta": beta,
                            "alpha": alpha, "vol": vol})
        if not records:
            self._holdings = []
            return pd.Series(dtype=float)
        scored = pd.DataFrame(records)
        scored["cap_rank"] = scored["capture"].rank(pct=True, method="average")
        if bab_weight > 0:
            scored["lowbeta_rank"] = (-scored["beta"]).rank(pct=True, method="average")
            scored["alpha_rank"] = scored["alpha"].rank(pct=True, method="average")
            scored["score"] = (1.0 - bab_weight) * scored["cap_rank"] + bab_weight * (
                0.5 * scored["lowbeta_rank"] + 0.5 * scored["alpha_rank"])
        else:
            scored["score"] = scored["cap_rank"]
        scored = scored.sort_values(
            by=["score", "capture", "ticker"], ascending=[False, False, True], kind="stable")
        order = [str(t) for t in scored["ticker"]]
        selected = self._select_buffered(order, n_hold, buffer_top)
        score_map = {str(t): float(s) for t, s in zip(scored["ticker"], scored["score"])}
        vol_map = {str(t): float(v) for t, v in zip(scored["ticker"], scored["vol"]) if pd.notna(v)}
        return _final_weights(selected, score_map, vol_map, weighting, max_weight)


class QualClenow(_Buffered):
    """Clenow trend quality: slope * R^2 of log-price regression (sub-tactic a)."""

    name: str = "qual_clenow"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in ("W", "M"):
            raise ValueError(f"rebalance must be one of ('W', 'M'), got {rebalance!r}")
        self.rebalance = rebalance
        self._init_state()

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        params = dict(params or {})
        self._maybe_reset(params, on)
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 10)
        buffer_top = _int_param(params, "buffer_top", 25)
        window = _int_param(params, "window", 252)
        vol_window = _int_param(params, "vol_window", 252)
        use_sma200 = bool(params.get("use_sma200", True))
        sma_window = _int_param(params, "sma_window", 200)
        max_weight = _float_param(params, "max_weight", 0.25)
        weighting = str(params.get("weighting", "equal")).strip().lower()
        _validate_common(params, weighting, max_weight)
        min_obs = _int_param(params, "min_obs", max(30, int(0.6 * window)))

        tickers = [
            str(t).upper()
            for t in market.universe(on, top_n)
            if str(t).upper() not in ("VNINDEX", "E1VFVN30")
        ]
        if not tickers:
            self._holdings = []
            return pd.Series(dtype=float)
        needed = max(window, vol_window, sma_window if use_sma200 else 0)
        start = on - timedelta(days=_cal_days(needed))
        bars = market.bars(tickers, start, on)
        if bars is None or len(bars) == 0:
            self._holdings = []
            return pd.Series(dtype=float)
        bars = bars.assign(
            ac=pd.to_numeric(bars["close"], errors="coerce")
            * pd.to_numeric(bars["adj_factor"], errors="coerce")
        )
        records = []
        for ticker, g in bars.groupby("ticker", sort=False):
            ticker = str(ticker).upper()
            g = g.sort_values("date")
            ac = pd.to_numeric(g["ac"], errors="coerce").dropna()
            if len(ac) < min_obs:
                continue
            if use_sma200 and not (ac.iloc[-1] > ac.tail(sma_window).mean()):
                continue
            y = np.log(ac.tail(window).to_numpy(dtype=float))
            y = y[np.isfinite(y)]
            if len(y) < min_obs:
                continue
            x = np.arange(len(y), dtype=float)
            n = float(len(y))
            dxx = n * float((x * x).sum()) - float(x.sum()) ** 2
            dyy = n * float((y * y).sum()) - float(y.sum()) ** 2
            dxy = n * float((x * y).sum()) - float(x.sum()) * float(y.sum())
            if dxx <= 0 or dyy <= 0:
                continue
            slope = dxy / dxx
            r2 = (dxy * dxy) / (dxx * dyy)
            score_raw = float(slope * r2 * 252.0)
            daily = ac.pct_change(fill_method=None).dropna()
            vol_series = daily.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            records.append({"ticker": ticker, "clenow": score_raw, "slope": float(slope),
                            "r2": float(r2), "vol": vol})
        if not records:
            self._holdings = []
            return pd.Series(dtype=float)
        scored = pd.DataFrame(records)
        scored["score"] = scored["clenow"].rank(pct=True, method="average")
        scored = scored.sort_values(
            by=["score", "clenow", "ticker"], ascending=[False, False, True], kind="stable")
        order = [str(t) for t in scored["ticker"]]
        selected = self._select_buffered(order, n_hold, buffer_top)
        score_map = {str(t): float(s) for t, s in zip(scored["ticker"], scored["score"])}
        vol_map = {str(t): float(v) for t, v in zip(scored["ticker"], scored["vol"]) if pd.notna(v)}
        return _final_weights(selected, score_map, vol_map, weighting, max_weight)
