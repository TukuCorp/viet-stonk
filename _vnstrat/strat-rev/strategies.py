"""Stage-2 mean-reversion / volume-flow strategies (strat-rev lane).

Strategy-protocol classes implementing the strongest SCREENED families from
`screen.py`/`refine.py` (see screen_results.tsv), expressed with only
`market.universe` / `market.bars` (no `vnq.store` / `vnq.sim` imports, zero
lookahead: every series ends at the signal date `on`).

Shared engine (`_RevBase.target_weights`):
- Universe: `market.universe(on, top_n)` (60d ADTV HOSE/HNX ranking, PIT,
  returned most-liquid first), minus VNINDEX/E1VFVN30, optionally sliced
  (`slice_lo`/`slice_hi`) to the mid-liquidity band.
- One `market.bars` read covering all lookbacks; per-ticker own-day series
  adj_close = close*adj_factor (dropna'd), adj_high, raw close, value, volume.
- Modes: "mom" (cumret over mom_window ending mom_skip own-days ago);
  "mom_pull" (rank blend of mom and -short_ret); "pullback" (-ret/-rsi/
  -dist20/-dd60 score_kind); "obv_mom" (rank blend of normalized 20d OBV
  trend and mom60); "amihud_mom" (rank blend of Amihud-improvement and mom);
  "relvol"/"accum"/"squeeze" mirrors of the screen modes.
- Filters: trend none/ma100/ma200/mom126pos/ma100_mom126; knife guards
  min_ret20/min_ret5/min_dd252; ret20_pos; relval_min; excl_limitup/down on
  the signal day (raw close return vs exchange band).
- Hysteresis buffer: previous holdings whose current rank <= buffer are kept,
  remaining slots filled in rank order (state reset when the signal date
  stops increasing or params change, so sequential trials never leak).
- Weighting: equal weight capped at max_weight; fixed_slot=True leaves slots
  failing filters in cash at 1/n_hold each.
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


class _RevBase:
    name: str = "rev_base"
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
    def _ma(adj: pd.Series, window: int) -> float:
        return float(adj.tail(window).mean()) if len(adj) >= window else float("nan")

    @staticmethod
    def _rsi(rets: pd.Series, window: int) -> float:
        tail = rets.tail(window)
        if len(tail) < max(4, int(0.8 * window)):
            return float("nan")
        gains = tail.clip(lower=0.0).mean()
        losses = -tail.clip(upper=0.0).mean()
        if losses <= 0:
            return 100.0
        return float(100.0 - 100.0 / (1.0 + gains / losses))

    @staticmethod
    def _dd(adj: pd.Series, adj_high: pd.Series, window: int) -> float:
        need = max(20, int(0.8 * window))
        if len(adj) < need or len(adj_high) < need:
            return float("nan")
        mx = float(adj_high.tail(window).max())
        if not np.isfinite(mx) or mx <= 0:
            return float("nan")
        return float(adj.iloc[-1]) / mx - 1.0

    @staticmethod
    def _obv20(rets: pd.Series, vol: pd.Series, window: int = 20) -> float:
        if len(rets) < window + 1 or len(vol) < window + 1:
            return float("nan")
        vol_aligned = vol.iloc[-len(rets):]  # rets[i] corresponds to vol on that day
        signed = np.sign(rets.to_numpy(dtype=float)) * np.nan_to_num(vol_aligned.to_numpy(dtype=float))
        obv = np.cumsum(np.nan_to_num(signed))
        denom = float(np.nansum(vol_aligned.tail(window).to_numpy(dtype=float)))
        if denom <= 0 or not np.isfinite(denom):
            return float("nan")
        return float((obv[-1] - obv[-1 - window]) / denom)

    @staticmethod
    def _amihud_imp(rets: pd.Series, value: pd.Series) -> float:
        if len(rets) < 60:
            return float("nan")
        amt = (value.iloc[-len(rets):] / 1e9).to_numpy(dtype=float)
        ami = np.abs(rets.to_numpy(dtype=float)) / np.where(amt > 0, amt, np.nan)
        a20 = float(np.nanmean(ami[-20:])) if np.isfinite(ami[-20:]).any() else float("nan")
        a60 = float(np.nanmean(ami[-60:])) if np.isfinite(ami[-60:]).any() else float("nan")
        if not (np.isfinite(a20) and np.isfinite(a60)) or a60 <= 0:
            return float("nan")
        return a20 / a60

    @staticmethod
    def _relval(value: pd.Series, w_short: int, w_long: int) -> float:
        if len(value) < w_long:
            return float("nan")
        ls = float(value.tail(w_long).mean()); ss = float(value.tail(w_short).mean())
        if not np.isfinite(ls) or ls <= 0 or not np.isfinite(ss):
            return float("nan")
        return ss / ls

    @staticmethod
    def _volratio(rets: pd.Series, w_short: int, w_long: int) -> float:
        if len(rets) < w_long:
            return float("nan")
        vs = float(rets.tail(w_short).std(ddof=1)) if w_short >= 2 else float("nan")
        vl = float(rets.tail(w_long).std(ddof=1)) if w_long >= 2 else float("nan")
        if not (np.isfinite(vs) and np.isfinite(vl)) or vl <= 0:
            return float("nan")
        return vs / vl

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        import json as _json

        p: dict[str, Any] = dict(self.defaults)
        p.update(dict(params or {}))
        mode = str(p.get("mode", "mom"))
        mom_window = _int_param(p, "mom_window", 126)
        mom_skip = _int_param(p, "mom_skip", 0)
        short_window = _int_param(p, "short_window", 10)
        top_n = _int_param(p, "top_n", 50)
        n_hold = _int_param(p, "n_hold", 20)
        max_weight = _float_param(p, "max_weight", 0.20)
        ma_window = _int_param(p, "ma_window", 200)
        trend = str(p.get("trend", "none"))
        buffer = _int_param(p, "buffer", 0)
        slice_lo = _int_param(p, "slice_lo", 0)
        slice_hi_raw = p.get("slice_hi", None)
        slice_hi = int(slice_hi_raw) if slice_hi_raw is not None else None
        fixed_slot = _bool_param(p, "fixed_slot", False)
        excl_limitup = _bool_param(p, "excl_limitup", False)
        excl_limitdown = _bool_param(p, "excl_limitdown", False)
        ret20_pos = _bool_param(p, "ret20_pos", False)
        min_ret20 = p.get("min_ret20", None)
        min_ret5 = p.get("min_ret5", None)
        min_dd252 = p.get("min_dd252", None)
        relval_min = p.get("relval_min", None)
        min_hist = _int_param(p, "min_hist", 120)
        score_kind = str(p.get("score_kind", "ret10"))
        ami_w = _float_param(p, "ami_w", 0.5)
        mom_w = _float_param(p, "mom_w", 0.7)
        if mode not in ("mom", "mom_pull", "pullback", "obv_mom", "amihud_mom", "relvol", "squeeze"):
            raise ValueError(f"unknown mode {mode!r}")
        if trend not in ("none", "ma100", "ma200", "ma50", "mom126pos", "mom252pos", "ma100_mom126"):
            raise ValueError(f"unknown trend {trend!r}")
        if n_hold < 1 or top_n < 1 or mom_window < 1 or short_window < 1 or ma_window < 1:
            raise ValueError("mom_window/short_window/top_n/n_hold/ma_window must be >= 1")
        if mom_skip < 0 or buffer < 0 or slice_lo < 0 or not 0.0 < max_weight <= 1.0:
            raise ValueError("mom_skip/buffer/slice_lo must be >= 0 and max_weight in (0, 1]")

        key = _json.dumps(p, sort_keys=True, default=str)
        if self._held_on is not None and (on <= self._held_on or key != self._held_key):
            self._held = []
        self._held_on = on
        self._held_key = key

        uni_full = [str(t).upper() for t in market.universe(on, top_n) if str(t).upper() not in _EXCLUDE]
        tickers = uni_full[slice_lo:slice_hi] if (slice_lo or slice_hi) else uni_full
        if not tickers:
            self._held = []
            return pd.Series(dtype=float)

        needed_parts = [mom_window + mom_skip, short_window, 60]
        if trend in ("ma200", "ma"):
            needed_parts.append(max(ma_window, 200))
        if trend == "ma100":
            needed_parts.append(100)
        if trend == "ma50":
            needed_parts.append(50)
        if trend == "ma100_mom126":
            needed_parts.append(max(100, 126))
        if trend == "mom126pos":
            needed_parts.append(126)
        if trend == "mom252pos":
            needed_parts.append(252)
        if min_dd252 is not None or score_kind == "dd252":
            needed_parts.append(252)
        if score_kind == "dd60":
            needed_parts.append(60)
        if mode in ("obv_mom", "relvol", "squeeze", "amihud_mom"):
            needed_parts.append(120)
        if mode == "squeeze":
            needed_parts.append(120)
        needed = max(needed_parts + [min_hist])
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
            adj = pd.to_numeric(g["close"], errors="coerce") * adjf
            adj_high = pd.to_numeric(g["high"], errors="coerce") * adjf
            value = pd.to_numeric(g["value_vnd"], errors="coerce")
            vol = pd.to_numeric(g["volume"], errors="coerce")
            raw_close = pd.to_numeric(g["close"], errors="coerce")
            m = adj.notna() & (adj > 0)
            exc = str(g["exchange"].iloc[-1]) if "exchange" in g.columns and len(g) else ""
            series[str(tkr)] = {
                "adj": adj[m].reset_index(drop=True),
                "adj_high": adj_high[m].reset_index(drop=True),
                "raw": raw_close[m].reset_index(drop=True),
                "value": value[m].reset_index(drop=True),
                "vol": vol[m].reset_index(drop=True),
                "exchange": exc.strip().upper(),
                "count": int(m.sum()),
            }

        def mom_of(tkr, L, sk):
            return self._mom(series[tkr]["adj"], L, sk)

        # raw components per ticker
        comp: dict[str, dict[str, float]] = {}
        for tkr, s in series.items():
            if s["count"] < min_hist:
                continue
            adj, rets = s["adj"], s["adj"].pct_change(fill_method=None).dropna()
            c: dict[str, float] = {}
            c["mom"] = self._mom(adj, mom_window, mom_skip)
            c["mom60"] = self._mom(adj, 60, 0)
            c["ret_short"] = self._mom(adj, short_window, 0)
            c["ret5"] = self._mom(adj, 5, 0)
            c["ret20"] = self._mom(adj, 20, 0)
            c["ret126"] = self._mom(adj, 126, 0)
            c["ret252"] = self._mom(adj, 252, 0)
            c["dd252"] = self._dd(adj, s["adj_high"], 252)
            if mode == "pullback":
                if score_kind.startswith("ret"):
                    c["score"] = -self._mom(adj, int(score_kind[3:]), 0)
                elif score_kind.startswith("rsi"):
                    c["score"] = -self._rsi(rets, int(score_kind[3:]))
                elif score_kind == "dist20":
                    mv = self._ma(adj, 20); c["score"] = -(float(adj.iloc[-1]) / mv - 1.0) if np.isfinite(mv) and mv > 0 else float("nan")
                elif score_kind in ("dd60", "dd252"):
                    c["score"] = -self._dd(adj, s["adj_high"], int(score_kind[2:]))
                else:
                    raise ValueError(f"unknown score_kind {score_kind!r}")
            elif mode == "obv_mom":
                c["obv"] = self._obv20(rets, s["vol"], 20)
            elif mode == "amihud_mom":
                c["amihud_imp"] = self._amihud_imp(rets, s["value"])
            elif mode == "relvol":
                c["relval"] = self._relval(s["value"], 20, 120)
            elif mode == "squeeze":
                c["volratio"] = self._volratio(rets, 20, 120)
            comp[tkr] = c

        def rankpct(values: dict[str, float], invert: bool = False) -> dict[str, float]:
            s = pd.Series({t: (-v if invert else v) for t, v in values.items() if np.isfinite(v)})
            if len(s) == 0:
                return {}
            r = s.rank(pct=True, method="average")
            return {t: float(v) for t, v in r.items()}

        scores: dict[str, float] = {}
        if mode == "mom":
            scores = {t: c["mom"] for t, c in comp.items() if np.isfinite(c.get("mom", float("nan")))}
        elif mode == "pullback":
            scores = {t: c["score"] for t, c in comp.items() if np.isfinite(c.get("score", float("nan")))}
        elif mode == "mom_pull":
            r_mom = rankpct({t: c["mom"] for t, c in comp.items()})
            r_pull = rankpct({t: c["ret_short"] for t, c in comp.items()}, invert=True)
            scores = {t: mom_w * r_mom.get(t, 0.0) + (1.0 - mom_w) * r_pull.get(t, 0.0)
                      for t in set(r_mom) & set(r_pull)}
        elif mode == "obv_mom":
            r_obv = rankpct({t: c.get("obv", float("nan")) for t, c in comp.items()})
            r_mom = rankpct({t: c.get("mom60", float("nan")) for t, c in comp.items()})
            scores = {t: 0.5 * r_obv.get(t, 0.0) + 0.5 * r_mom.get(t, 0.0) for t in set(r_obv) & set(r_mom)}
        elif mode == "amihud_mom":
            r_ami = rankpct({t: c.get("amihud_imp", float("nan")) for t, c in comp.items()}, invert=True)
            r_mom = rankpct({t: c.get("mom", float("nan")) for t, c in comp.items()})
            scores = {t: ami_w * r_ami.get(t, 0.0) + (1.0 - ami_w) * r_mom.get(t, 0.0)
                      for t in set(r_ami) & set(r_mom)}
        elif mode == "relvol":
            scores = {t: c.get("relval", float("nan")) for t, c in comp.items()}
            scores = {t: v for t, v in scores.items() if np.isfinite(v)}
        elif mode == "squeeze":
            scores = {t: -c.get("volratio", float("nan")) for t, c in comp.items()}
            scores = {t: v for t, v in scores.items() if np.isfinite(v)}

        kept: dict[str, float] = {}
        for tkr, sc in scores.items():
            s = series[tkr]; adj = s["adj"]; c = comp.get(tkr, {})
            if trend == "ma200" or (trend == "ma" and ma_window == 200):
                mv = self._ma(adj, 200)
                if not (np.isfinite(mv) and float(adj.iloc[-1]) > mv):
                    continue
            elif trend == "ma100":
                mv = self._ma(adj, 100)
                if not (np.isfinite(mv) and float(adj.iloc[-1]) > mv):
                    continue
            elif trend == "ma50":
                mv = self._ma(adj, 50)
                if not (np.isfinite(mv) and float(adj.iloc[-1]) > mv):
                    continue
            elif trend == "ma100_mom126":
                mv = self._ma(adj, 100)
                if not (np.isfinite(mv) and float(adj.iloc[-1]) > mv):
                    continue
                if not (np.isfinite(c.get("ret126", float("nan"))) and c["ret126"] > 0):
                    continue
            elif trend == "mom126pos":
                if not (np.isfinite(c.get("ret126", float("nan"))) and c["ret126"] > 0):
                    continue
            elif trend == "mom252pos":
                if not (np.isfinite(c.get("ret252", float("nan"))) and c["ret252"] > 0):
                    continue
            if min_ret20 is not None and not (np.isfinite(c.get("ret20", float("nan"))) and c["ret20"] > float(min_ret20)):
                continue
            if min_ret5 is not None and not (np.isfinite(c.get("ret5", float("nan"))) and c["ret5"] > float(min_ret5)):
                continue
            if min_dd252 is not None and not (np.isfinite(c.get("dd252", float("nan"))) and c["dd252"] > float(min_dd252)):
                continue
            if ret20_pos and not (np.isfinite(c.get("ret20", float("nan"))) and c["ret20"] > 0):
                continue
            if relval_min is not None:
                rv = self._relval(s["value"], 20, 120)
                if not (np.isfinite(rv) and rv >= float(relval_min)):
                    continue
            if (excl_limitup or excl_limitdown) and len(s["raw"]) >= 2:
                prev = float(s["raw"].iloc[-2]); last = float(s["raw"].iloc[-1])
                if prev > 0:
                    r1 = last / prev - 1.0
                    lim_up = 0.099 if s["exchange"] == "HNX" else 0.069
                    if excl_limitup and r1 >= lim_up:
                        continue
                    if excl_limitdown and r1 <= -lim_up:
                        continue
            kept[tkr] = sc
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
        if fixed_slot and selected:
            w_each = min(max_weight, 1.0 / max(n_hold, 1))
            weights = {t: w_each for t in selected}
        else:
            weights = {t: min(max_weight, 1.0 / max(len(selected), 1)) for t in selected} if selected else {}
            # equal weight normalized to fully invested (<= cap each); if 1/n > cap, cap binds
            if selected and len(selected) * max_weight < 1.0:
                weights = {t: max_weight for t in selected}
        out = pd.Series(weights, dtype=float)
        out = out[out > 0].sort_index().clip(lower=0.0, upper=max_weight)
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        self._held = [str(t) for t in out.index]
        return out.astype(float)


class RevMidMomBuf(_RevBase):
    """Mid-liquidity slice (ADTV ranks 15-50) 126d trend, hysteresis buffer 25."""

    name: str = "rev_midmom126_buf"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "mom", "mom_window": 126, "mom_skip": 0, "trend": "none",
        "slice_lo": 14, "top_n": 50, "n_hold": 15, "buffer": 25,
        "max_weight": 0.20, "min_hist": 120,
    }


class RevMidMomN10(_RevBase):
    """Mid-liquidity slice (ADTV ranks 15-50) 126d trend, concentrated n10."""

    name: str = "rev_midmom126_n10"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "mom", "mom_window": 126, "mom_skip": 0, "trend": "none",
        "slice_lo": 14, "top_n": 50, "n_hold": 10, "buffer": 0,
        "max_weight": 0.20, "min_hist": 120,
    }


class RevVolObvBuf(_RevBase):
    """Volume-flow accumulation: OBV20/mom60 rank blend, hysteresis buffer 30."""

    name: str = "rev_volobv_buf"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "obv_mom", "mom_window": 126, "mom_skip": 0, "trend": "none",
        "top_n": 50, "n_hold": 20, "buffer": 30,
        "max_weight": 0.20, "min_hist": 120,
    }


class RevMidAmihudMom(_RevBase):
    """Mid-liquidity slice: Amihud-improvement (0.3) / mom126 (0.7) blend."""

    name: str = "rev_midamihud_mom"
    rebalance: Literal["W", "M"] = "M"
    defaults = {
        "mode": "amihud_mom", "ami_w": 0.3, "mom_window": 126, "mom_skip": 0,
        "trend": "none", "slice_lo": 14, "top_n": 50, "n_hold": 15, "buffer": 0,
        "max_weight": 0.20, "min_hist": 120,
    }


__all__ = ["RevMidMomBuf", "RevMidMomN10", "RevVolObvBuf", "RevMidAmihudMom"]
