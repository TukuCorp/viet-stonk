"""Stage-2 multi-factor composite / core-satellite / adaptive strategies.

Market-only classes (only `market.universe` / `market.bars`; no vnq.store or
vnq.sim imports, zero lookahead: every series ends at the signal date `on`).
One `market.bars` call per rebalance covers the universe plus VNINDEX;
per-ticker features are computed on each ticker's own dropna'd adjusted
series (adj_close = close * adj_factor):

- momentum mom{63,84,126,168,252}: adj[-1]/adj[-1-L] - 1
- vol60 / dvol60: std / downside-deviation of last 60 daily adj returns
- er126: Kaufman efficiency ratio |adj[-1]-adj[-127]| / sum|diff(adj)| (126d)
- ma{W}r for W in 50/100/200: adj[-1] / mean(adj.tail(W))   (min 80% of W rows)
- hp252: adj[-1] / max(adj.tail(252))  (min 200 rows); dd126 analogous (126d)
- split flag: any single-day adj return < -0.18 in the ticker's observed
  history (impossible under VN price bands => unadjusted split/stock
  dividend). The flag accumulates on the instance across calls (reset when
  the signal date stops increasing or params change, so sequential trials
  never leak state). `nosplit` excludes flagged tickers (PIT-known only).

Score modes mirror `_vnstrat/strat-combo/screen.py` exactly in spirit:
"mom{L}", "comp3" (mom126/dvol/er ranks), "comp4" (mom126/er/lowvol/volconf
ranks), "compmom" (mom63/126/252 rank blend + er126), "lowvolmom", "maratio",
"hp252", "ew". Filters: req_ma (close > own MAW), mom_pos, dd_min (hp252 >=),
exit_ma/exit_dd (monthly asymmetric-exit form), nosplit/nosplit_recent
(recent = flag in last 252 own rows, tracked via a per-ticker counter).
Selection: top `n_hold` by score (optional rank `buffer` hysteresis),
weighting equal/inv_vol(vol60), iterative cap at `max_weight`, optional
fixed_slot (slots failing filters stay in cash), optional regime scale
(none/ma100bin/ma150bin/tier100_50/tier150_50/breadth) from VNINDEX MAs
computed on the VNINDEX rows of the same bars call.
"""

import json
from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import numpy as np
import pandas as pd

_EXCLUDE = {"VNINDEX", "E1VFVN30"}


def _int_param(p, name, default):
    try:
        return int(p.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer, got {p.get(name)!r}") from exc


def _float_param(p, name, default):
    try:
        return float(p.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {p.get(name)!r}") from exc


def _bool_param(p, name, default):
    v = p.get(name, default)
    if isinstance(v, bool):
        return v
    if isinstance(v, str):
        return v.strip().lower() in ("1", "true", "yes")
    return bool(v)


def _capped(raw: np.ndarray, cap: float, total: float = 1.0) -> np.ndarray:
    raw = np.asarray(raw, dtype=float)
    w = np.zeros(len(raw))
    active = [i for i, r in enumerate(raw) if r > 0]
    rem = float(total)
    while active and rem > 1e-12:
        tot = float(raw[active].sum())
        if tot <= 0:
            break
        shares = {i: rem * raw[i] / tot for i in active}
        over = [i for i in active if shares[i] > cap + 1e-12]
        if not over:
            for i in active:
                w[i] = shares[i]
            break
        for i in over:
            w[i] = cap
            rem -= cap
            active.remove(i)
    return w


class _ComboBase:
    name: str = "combo_base"
    rebalance: Literal["W", "M"] = "M"
    defaults: dict[str, Any] = {}

    def __init__(self, rebalance: Literal["W", "M"] | None = None):
        if rebalance is not None:
            if rebalance not in ("W", "M"):
                raise ValueError(f"rebalance must be 'W' or 'M', got {rebalance!r}")
            self.rebalance = rebalance
        self._split: set[str] = set()
        self._split_counter: dict[str, int] = {}
        self._held: dict[str, list[str]] = {}
        self._last_on: date | None = None
        self._last_key: str | None = None

    # ---------- state ----------
    def _maybe_reset(self, on: date, key: str) -> None:
        if self._last_on is not None and (on <= self._last_on or key != self._last_key):
            self._split = set()
            self._split_counter = {}
            self._held = {}
        self._last_on = on
        self._last_key = key

    # ---------- per-ticker features (own-series) ----------
    @staticmethod
    def _ticker_features(adj: pd.Series, value: pd.Series) -> dict[str, float]:
        f: dict[str, float] = {"count": float(len(adj))}
        n = len(adj)
        if n < 2:
            return f
        rets = adj.pct_change(fill_method=None).dropna()
        for L in (63, 84, 126, 168, 252):
            f[f"mom{L}"] = float(adj.iloc[-1] / adj.iloc[-1 - L] - 1.0) if n > L else float("nan")
        tail60 = rets.tail(60)
        f["vol60"] = float(tail60.std(ddof=1)) if len(tail60) >= 2 else float("nan")
        neg = np.minimum(tail60.to_numpy(dtype=float), 0.0)
        f["dvol60"] = float(np.sqrt(np.mean(neg ** 2))) if len(tail60) >= 2 else float("nan")
        if n >= 127:
            path = float(np.abs(np.diff(adj.tail(127).to_numpy(dtype=float))).sum())
            f["er126"] = float(abs(adj.iloc[-1] - adj.iloc[-127]) / path) if path > 0 else float("nan")
        else:
            f["er126"] = float("nan")
        for W in (50, 100, 200):
            need = max(20, int(0.8 * W))
            f[f"ma{W}r"] = float(adj.iloc[-1] / adj.tail(W).mean()) if n >= need else float("nan")
        f["hp252"] = float(adj.iloc[-1] / adj.tail(252).max()) if n >= 200 else float("nan")
        f["dd126"] = float(adj.iloc[-1] / adj.tail(126).max() - 1.0) if n >= 100 else float("nan")
        if len(value.dropna()) >= 40:
            v = value.dropna()
            f["volconf"] = float(v.tail(20).mean() / v.tail(126).mean()) if v.tail(126).mean() > 0 else float("nan")
        else:
            f["volconf"] = float("nan")
        return f

    def _collect(self, market, on: date, top_n: int, needed: int):
        """One bars call (universe + VNINDEX). Returns (feat, vi, uni)."""
        uni = [str(t).upper() for t in market.universe(on, top_n) if str(t).upper() not in _EXCLUDE]
        if not uni:
            return {}, pd.Series(dtype=float), []
        start = on - timedelta(days=needed * 2 + 90)
        bars = market.bars(uni + ["VNINDEX"], start, on)
        feat: dict[str, dict[str, float]] = {}
        vi = pd.Series(dtype=float)
        if bars is None or len(bars) == 0:
            return feat, vi, uni
        bars = bars.copy()
        bars["ticker"] = bars["ticker"].astype(str).str.upper()
        bars["date"] = pd.to_datetime(bars["date"]).dt.date
        for tkr, g in bars.groupby("ticker", sort=False):
            g = g.sort_values("date").drop_duplicates("date", keep="last")
            close = pd.to_numeric(g["close"], errors="coerce")
            adjf = pd.to_numeric(g["adj_factor"], errors="coerce").fillna(1.0)
            adj = (close * adjf)
            m = adj.notna() & (adj > 0)
            adj_s = adj[m].reset_index(drop=True)
            if str(tkr) == "VNINDEX":
                vi = close[m].reset_index(drop=True)
                continue
            if len(adj_s) == 0:
                continue
            val = pd.to_numeric(g.get("value_vnd"), errors="coerce") if "value_vnd" in g.columns else pd.Series(dtype=float)
            val_s = val[m].reset_index(drop=True) if len(val) == len(adj) else pd.Series(dtype=float)
            f = self._ticker_features(adj_s, val_s)
            # split detection on adj returns (own series, this window)
            r = adj_s.pct_change(fill_method=None).dropna()
            bad = r < -0.18
            if bool(bad.any()):
                self._split.add(str(tkr))
                self._split_counter[str(tkr)] = int(self._split_counter.get(str(tkr), 0) + int(bad.sum()))
            else:
                self._split_counter.setdefault(str(tkr), 0)
            f["split_ever"] = 1.0 if str(tkr) in self._split else 0.0
            # recent-split proxy: counter>0 and a bad day within the window tail
            tail_bad = bool((r.tail(252) < -0.18).any()) if len(r) else False
            f["split_recent"] = 1.0 if tail_bad else 0.0
            feat[str(tkr)] = f
        return feat, vi, uni

    # ---------- scoring / selection ----------
    @staticmethod
    def _rank(vals: dict[str, float]) -> dict[str, float]:
        s = pd.Series(vals, dtype=float)
        rk = s.rank(pct=True)
        return {t: (float(v) if pd.notna(v) else float("nan")) for t, v in rk.items()}

    def _scores(self, feat: dict, uni: list[str], cfg: Mapping[str, Any]) -> dict[str, float]:
        mode = str(cfg.get("score", "mom126"))
        def col(name):
            return {t: float(feat.get(t, {}).get(name, float("nan"))) for t in uni}
        if mode == "ew":
            return {t: 1.0 for t in uni}
        if mode.startswith("mom") and mode[3:].isdigit():
            return col(mode)
        if mode == "maratio":
            return col("ma200r")
        if mode == "hp252":
            return col("hp252")
        if mode == "comp3":
            parts = [(col("mom126"), 0.50), (col("er126"), 0.25),
                     ({t: -v for t, v in col("dvol60").items()}, 0.25)]
        elif mode == "comp4":
            parts = [(col("mom126"), 0.40), (col("er126"), 0.20),
                     ({t: -v for t, v in col("vol60").items()}, 0.20),
                     (col("volconf"), 0.20)]
        elif mode == "compmom":
            parts = [(col("mom63"), 0.20), (col("mom126"), 0.30),
                     (col("mom252"), 0.30), (col("er126"), 0.20)]
        elif mode == "lowvolmom":
            parts = [(col("mom126"), 0.50), ({t: -v for t, v in col("vol60").items()}, 0.50)]
        else:
            raise ValueError(f"unknown score mode {mode!r}")
        out: dict[str, float] = {}
        for vals, w in parts:
            rk = self._rank(vals)
            for t in uni:
                v = rk.get(t, float("nan"))
                out[t] = out.get(t, 0.0) + (w * v if np.isfinite(v) else 0.0) if t in out else (w * v if np.isfinite(v) else float("nan"))
        # tickers missing any component rank become NaN via first component;
        # recompute cleanly: require finite rank in every part
        clean: dict[str, float] = {}
        for t in uni:
            tot = 0.0
            ok = True
            for vals, w in parts:
                v = self._rank(vals).get(t, float("nan"))
                if not np.isfinite(v):
                    ok = False
                    break
                tot += w * v
            clean[t] = tot if ok else float("nan")
        return clean

    def _regime_scale(self, cfg: Mapping[str, Any], vi: pd.Series, feat: dict, uni: list[str]) -> float:
        mode = str(cfg.get("regime", "none"))
        if mode == "none":
            return 1.0
        def above(W):
            need = int(0.8 * W)
            if len(vi) < need:
                return False
            return float(vi.iloc[-1]) > float(vi.tail(W).mean())
        if mode == "ma100bin":
            return 1.0 if above(100) else 0.0
        if mode == "ma150bin":
            return 1.0 if above(150) else 0.0
        if mode == "tier100_50":
            return 1.0 if above(100) else (0.5 if above(50) else 0.0)
        if mode == "tier150_50":
            return 1.0 if above(150) else (0.5 if above(50) else 0.0)
        if mode == "breadth":
            ok = [t for t in uni if np.isfinite(feat.get(t, {}).get("ma50r", np.nan)) and feat[t]["count"] >= 100]
            if not ok:
                return 0.0
            b = float(np.mean([feat[t]["ma50r"] > 1.0 for t in ok]))
            return 1.0 if b > 0.5 else (0.5 if b > 0.35 else 0.0)
        raise ValueError(f"unknown regime {mode!r}")

    def _select_weights(self, feat, uni, vi, cfg: Mapping[str, Any], state_key: str,
                        total: float | None = None, scale: float | None = None) -> dict[str, float]:
        top_n = _int_param(cfg, "top_n", 50)
        n_hold = _int_param(cfg, "n_hold", 12)
        cap = _float_param(cfg, "max_weight", 0.20)
        min_hist = _int_param(cfg, "min_hist", 100)
        if scale is None:
            scale = self._regime_scale(cfg, vi, feat, uni)
        if total is None:
            total = _float_param(cfg, "total", 1.0)
        sc = self._scores(feat, uni, cfg)

        def fv(t, name):
            return float(feat.get(t, {}).get(name, float("nan")))

        kept: dict[str, float] = {}
        for t, s in sc.items():
            if not np.isfinite(s):
                continue
            if fv(t, "count") < min_hist:
                continue
            if _bool_param(cfg, "nosplit", False) and fv(t, "split_ever") > 0.5:
                continue
            if _bool_param(cfg, "nosplit_recent", False) and fv(t, "split_recent") > 0.5:
                continue
            if cfg.get("req_ma"):
                W = int(cfg["req_ma"])
                if not (np.isfinite(fv(t, f"ma{W}r")) and fv(t, f"ma{W}r") > 1.0):
                    continue
            if _bool_param(cfg, "mom_pos", False):
                if not (np.isfinite(fv(t, "mom126")) and fv(t, "mom126") > 0):
                    continue
            if cfg.get("dd_min") is not None and float(cfg["dd_min"]) > 0:
                if not (np.isfinite(fv(t, "hp252")) and fv(t, "hp252") >= float(cfg["dd_min"])):
                    continue
            if cfg.get("exit_ma"):
                W = int(cfg["exit_ma"])
                if not (np.isfinite(fv(t, f"ma{W}r")) and fv(t, f"ma{W}r") > 1.0):
                    continue
            if cfg.get("exit_dd") is not None:
                if not (np.isfinite(fv(t, "dd126")) and fv(t, "dd126") >= -float(cfg["exit_dd"])):
                    continue
            kept[t] = s
        # funnel: drop worst quantile by quality features (applied on kept scores)
        for fname, q, keep_high in cfg.get("funnel", []) or []:
            vals = pd.Series({t: fv(t, str(fname)) for t in kept}, dtype=float)
            if len(vals) < 4:
                continue
            if keep_high:
                thr = float(vals.quantile(float(q)))
                kept = {t: s for t, s in kept.items() if np.isfinite(vals.get(t, np.nan)) and vals[t] >= thr}
            else:
                thr = float(vals.quantile(1.0 - float(q)))
                kept = {t: s for t, s in kept.items() if np.isfinite(vals.get(t, np.nan)) and vals[t] <= thr}
        if not kept:
            self._held[state_key] = []
            return {}
        ranked = sorted(kept, key=lambda t: (-kept[t], t))
        buffer = _int_param(cfg, "buffer", 0)
        selected: list[str] = []
        if buffer and self._held.get(state_key):
            rank = {t: i + 1 for i, t in enumerate(ranked)}
            selected = [t for t in self._held[state_key] if rank.get(t, 10 ** 9) <= buffer][:n_hold]
        for t in ranked:
            if len(selected) >= n_hold:
                break
            if t not in selected:
                selected.append(t)
        selected = selected[:n_hold]
        weighting = str(cfg.get("weighting", "equal")).strip().lower()
        if weighting == "inv_vol":
            vols = [fv(t, "vol60") for t in selected]
            pos = [v for v in vols if np.isfinite(v) and v > 0]
            med = float(np.median(pos)) if pos else 1.0
            if not np.isfinite(med) or med <= 0:
                med = 1.0
            raw = np.array([(1.0 / v) if np.isfinite(v) and v > 0 else 1.0 / med for v in vols], dtype=float)
        else:
            raw = np.ones(len(selected), dtype=float)
        wt = _capped(raw, cap, total * scale) if selected else np.array([])
        if _bool_param(cfg, "fixed_slot", False) and selected:
            if weighting == "inv_vol":
                wt = wt * (len(selected) / max(n_hold, 1))
            else:
                wt = np.array([min(cap, total * scale / max(n_hold, 1))] * len(selected), dtype=float)
        out = {t: float(w) for t, w in zip(selected, wt) if w > 0}
        self._held[state_key] = list(out.keys())
        return out

    @staticmethod
    def _to_series(weights: Mapping[str, float], cap: float) -> pd.Series:
        out = pd.Series(dict(weights), dtype=float)
        out = out[out > 0].sort_index().clip(lower=0.0, upper=cap)
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        return out


class ComboFunnelMom(_ComboBase):
    """Sequential funnel: split-stability filter + 252d-high proximity, then
    126d momentum rank (top 10, equal weight). Candidate A."""

    name: str = "combo_funnel_mom126_nosplit_dd50"
    defaults = {"score": "mom126", "n_hold": 10, "top_n": 50, "weighting": "equal",
                "max_weight": 0.20, "min_hist": 100, "nosplit": True, "dd_min": 0.5}

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        p: dict[str, Any] = dict(self.defaults)
        p.update(dict(params or {}))
        key = json.dumps(p, sort_keys=True, default=str)
        self._maybe_reset(on, key)
        feat, vi, uni = self._collect(market, on, _int_param(p, "top_n", 50), 270)
        w = self._select_weights(feat, uni, vi, p, "main")
        return self._to_series(w, _float_param(p, "max_weight", 0.20))


class ComboCompositeTier(_ComboBase):
    """Orthogonal composite: mom63/126/252 rank blend + efficiency-ratio
    rank, tiered VNINDEX MA100/MA50 exposure throttle. Candidate B."""

    name: str = "combo_compmom_tier"
    defaults = {"score": "compmom", "n_hold": 12, "top_n": 50, "weighting": "equal",
                "max_weight": 0.20, "min_hist": 100, "regime": "tier100_50"}

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        p: dict[str, Any] = dict(self.defaults)
        p.update(dict(params or {}))
        key = json.dumps(p, sort_keys=True, default=str)
        self._maybe_reset(on, key)
        feat, vi, uni = self._collect(market, on, _int_param(p, "top_n", 50), 270)
        w = self._select_weights(feat, uni, vi, p, "main")
        return self._to_series(w, _float_param(p, "max_weight", 0.20))


class ComboCoreSatDyn(_ComboBase):
    """Dynamic core-satellite: defensive trend core (top-20 mom126 above own
    MA200) + concentrated satellite (top-8 mom126), split-filtered;
    fractions by VNINDEX vs MA100/MA50 (bull 40/60, mid 50/30, bear 30/0).
    Candidate C."""

    name: str = "combo_coresat_dyn_nosplit"
    defaults = {
        "core": {"score": "mom126", "n_hold": 20, "top_n": 50, "req_ma": 200,
                 "nosplit": True, "weighting": "equal", "max_weight": 0.20, "min_hist": 100},
        "sat": {"score": "mom126", "n_hold": 8, "top_n": 50, "nosplit": True,
                "weighting": "equal", "max_weight": 0.20, "min_hist": 100},
        "max_weight": 0.20,
    }

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        p: dict[str, Any] = dict(self.defaults)
        p.update(dict(params or {}))
        key = json.dumps(p, sort_keys=True, default=str)
        self._maybe_reset(on, key)
        core_cfg = dict(self.defaults["core"]); core_cfg.update(dict(p.get("core") or {}))
        sat_cfg = dict(self.defaults["sat"]); sat_cfg.update(dict(p.get("sat") or {}))
        feat, vi, uni = self._collect(market, on, 50, 270)

        def above(W):
            need = int(0.8 * W)
            return len(vi) >= need and float(vi.iloc[-1]) > float(vi.tail(W).mean())

        if above(100):
            core_frac, sat_frac = 0.40, 0.60
        elif above(50):
            core_frac, sat_frac = 0.50, 0.30
        else:
            core_frac, sat_frac = 0.30, 0.0
        wc = self._select_weights(feat, uni, vi, core_cfg, "core", total=core_frac, scale=1.0)
        ws = self._select_weights(feat, uni, vi, sat_cfg, "sat", total=sat_frac, scale=1.0) if sat_frac > 0 else {}
        merged: dict[str, float] = {}
        for src in (wc, ws):
            for t, w in src.items():
                merged[t] = merged.get(t, 0.0) + w
        cap = _float_param(p, "max_weight", 0.20)
        merged = {t: min(w, cap) for t, w in merged.items()}
        return self._to_series(merged, cap)


__all__ = ["ComboFunnelMom", "ComboCompositeTier", "ComboCoreSatDyn"]
