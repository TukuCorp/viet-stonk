"""Stage 1 fast in-memory multi-factor screen (strat-combo).

Loads bars_daily + adj_factors strictly <= 2024-12-31 ONCE from Store at a PIT
view fixed 2024-12-31 (2015warm-up included), precedence-resolved like
vnq.market, final-factor adjusted prices for the 5 adj_factors tickers.
Monthly signals (weekly only for drift-preserved stop variants), T+2 fills,
buy 0.20% / sell 0.30% drag on target-weight changes (~0.50% round trip).
No lots/bands/ADTV caps: SCREENED, never VERIFIED.

Sub-tactics: (a) orthogonal rank composites, (b) quality funnels,
(c) core-satellite static/dynamic, (d) asymmetric exits (monthly filter and
weekly drift-preserved stops), (e) multi-horizon/subportfolio ensembles,
plus split-aware universe ablation (single-day adj return < -18% is
impossible under VN price bands => unadjusted split/stock dividend).
"""
from __future__ import annotations

import json
import math
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from vnq.store import Store

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_vnstrat" / "strat-combo" / "screen_results.tsv"
START = date(2016, 1, 1)
END = date(2024, 12, 31)
EXCLUDE = {"VNINDEX", "E1VFVN30"}
ADJ5 = {"BVH", "SSI", "VCB", "VIC", "VNM"}
SOURCE_RANK = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
BUY_COST = 0.0020
SELL_COST = 0.0030


def load_panels():
    store = Store(Path("data"))
    view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=timezone.utc))
    bars = view.read("bars_daily", start=date(2015, 1, 1), end=END)
    adj = view.read("adj_factors", start=date(2015, 1, 1), end=END)
    assert len(bars) and pd.to_datetime(bars["date"]).max().date() <= END, "OOS leak bars"
    bars = bars.copy()
    bars["ticker"] = bars["ticker"].astype(str).str.upper()
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    bars["_rank"] = bars["source"].astype(str).str.lower().map(SOURCE_RANK).fillna(4).astype(int)
    bars = bars.sort_values("_rank", kind="stable").drop_duplicates(["ticker", "date"], keep="first")
    bars = bars.drop(columns=["_rank"])
    exch = (bars.sort_values("date").groupby("ticker")["exchange"].last()
            .astype(str).str.upper().str.strip().replace("", "HOSE").to_dict())
    def piv(col):
        return bars.pivot_table(index="date", columns="ticker", values=col, aggfunc="last").sort_index()
    close = piv("close"); high = piv("high"); volm = piv("volume"); val = piv("value_vnd")
    val = val.fillna(close * volm)
    adjcum = pd.DataFrame(1.0, index=close.index, columns=close.columns)
    if len(adj):
        dates_ord = np.array([d.toordinal() for d in close.index], dtype=np.int64)
        adj = adj.copy(); adj["ticker"] = adj["ticker"].astype(str).str.upper()
        for tkr, ev in adj.groupby("ticker"):
            if tkr not in adjcum.columns:
                continue
            ev = ev.groupby("ex_date")["adj_factor"].prod().sort_index().reset_index()
            ex = np.array([pd.Timestamp(d).date().toordinal() for d in ev["ex_date"]], dtype=np.int64)
            fac = ev["adj_factor"].to_numpy(dtype=float)
            suffix = np.ones(len(fac) + 1)
            for i in range(len(fac) - 1, -1, -1):
                suffix[i] = suffix[i + 1] * fac[i]
            idx = np.searchsorted(ex, dates_ord, side="right")
            adjcum[tkr] = suffix[idx]
    adj_close = close * adjcum
    return adj_close, high * adjcum, val, exch, bars


def capped(raw: np.ndarray, cap: float, total: float = 1.0) -> np.ndarray:
    raw = np.asarray(raw, float)
    w = np.zeros(len(raw))
    active = [i for i, r in enumerate(raw) if r > 0]
    rem = total
    while active and rem > 1e-12:
        tot = raw[active].sum()
        if tot <= 0:
            break
        shares = {i: rem * raw[i] / tot for i in active}
        over = [i for i in active if shares[i] > cap + 1e-12]
        if not over:
            for i in active:
                w[i] = shares[i]
            break
        for i in over:
            w[i] = cap; rem -= cap; active.remove(i)
    return w


class Screen:
    def __init__(self):
        self.adj_close, self.adj_high, self.value, self.exch, self.bars = load_panels()
        self.dates = list(self.adj_close.index)
        self.tickers = [t for t in self.adj_close.columns if t not in EXCLUDE]
        self.adj_close = self.adj_close.reindex(columns=self.tickers)
        self.adj_high = self.adj_high.reindex(columns=self.tickers)
        self.value = self.value.reindex(columns=self.tickers)
        self.rets = self.adj_close.pct_change(fill_method=None)
        self.counts = self.adj_close.notna().cumsum()
        self.R = np.nan_to_num(self.rets.to_numpy(dtype=float), nan=0.0)
        self.tidx = {t: i for i, t in enumerate(self.tickers)}
        vi = self.bars[self.bars["ticker"] == "VNINDEX"].sort_values("date").set_index("date")["close"]
        self.vi_close = vi.reindex(pd.Index(self.dates)).astype(float)
        self.vi_ret = self.vi_close.pct_change(fill_method=None)
        self._uni_cache = {}
        self._build_features()

    def _build_features(self):
        ac, r = self.adj_close, self.rets
        mp = lambda w: max(10, int(0.8 * w))
        F = {}
        for L in (63, 84, 126, 168, 252):
            F[f"mom{L}"] = ac.pct_change(L, fill_method=None)
        F["vol60"] = r.rolling(60, min_periods=mp(60)).std()
        neg2 = np.minimum(r.to_numpy(dtype=float), 0.0) ** 2
        ddf = pd.DataFrame(neg2, index=r.index, columns=r.columns)
        F["dvol60"] = np.sqrt(ddf.rolling(60, min_periods=mp(60)).mean())
        F["dvol126"] = np.sqrt(ddf.rolling(126, min_periods=mp(126)).mean())
        for W in (50, 100, 200):
            F[f"ma{W}r"] = ac / ac.rolling(W, min_periods=max(20, int(0.8 * W))).mean()
        F["dd126"] = ac / ac.rolling(126, min_periods=mp(126)).max() - 1.0
        F["hp252"] = ac / ac.rolling(252, min_periods=mp(252)).max()
        # Kaufman efficiency ratio 126d: net move / total path
        path = ac.diff().abs().rolling(126, min_periods=mp(126)).sum()
        F["er126"] = (ac - ac.shift(126)).abs() / path.replace(0, np.nan)
        F["upfrac126"] = (r > 0).astype(float).where(r.notna()).rolling(126, min_periods=mp(126)).mean()
        adv20 = self.value.rolling(20, min_periods=10).mean()
        adv126 = self.value.rolling(126, min_periods=mp(126)).mean()
        F["volconf"] = adv20 / adv126.replace(0, np.nan)
        F["beta60"] = r.rolling(60, min_periods=mp(60)).corr(self.vi_ret)
        # split-like events: single-day adj return < -18% (beyond any VN band)
        ev = (r < -0.18).fillna(False)
        F["split_ever"] = ev.cummax().astype(float)
        ev12 = (r < -0.12).fillna(False)
        F["split12_ever"] = ev12.cummax().astype(float)
        F["split_recent252"] = ev.rolling(252, min_periods=1).sum().gt(0).astype(float)
        self.feat = F
        # index regime series (own index rows, rolling on union rows; vi has NaNs pre-2016 only)
        vi = self.vi_close
        self.vi_ma = {W: vi.rolling(W, min_periods=int(0.8 * W)).mean() for W in (50, 100, 150, 200)}
        above50 = (ac > ac.rolling(50, min_periods=40).mean())
        cnt_ok = self.counts >= 100
        self.breadth50 = above50.where(cnt_ok).sum(axis=1) / cnt_ok.sum(axis=1).replace(0, np.nan)

    # ---------- helpers ----------
    def universe_at(self, row: int, top_n: int = 50) -> list[str]:
        key = (row, top_n)
        if key in self._uni_cache:
            return self._uni_cache[key]
        on = self.dates[row]
        lo = on.fromordinal(on.toordinal() - 60)
        sub = self.value[(self.value.index > lo) & (self.value.index <= on)]
        sub = sub[[c for c in sub.columns if self.exch.get(c, "") in ("HOSE", "HNX")]]
        meanv = sub.where(sub > 0).mean(skipna=True)
        meanv = meanv[meanv > 0].sort_values(ascending=False, kind="stable")
        meanv = pd.Series({t: meanv[t] for t in sorted(meanv.index, key=lambda t: (-meanv[t], t))})
        out = list(meanv.index[:top_n])
        self._uni_cache[key] = out
        return out

    def signal_rows(self, freq: str) -> list[int]:
        rows = [i for i, d in enumerate(self.dates) if START <= d <= END]
        out, seen = [], set()
        for i in rows:
            d = self.dates[i]
            if freq == "M":
                k = (d.year, d.month)
            elif freq == "BM":
                if d.month % 2 == 0:
                    continue
                k = (d.year, d.month)
            elif freq == "Q":
                if d.month not in (1, 4, 7, 10):
                    continue
                k = (d.year, d.month)
            else:
                k = d.isocalendar()[:2]
            if k not in seen:
                seen.add(k); out.append(i)
        return out

    def regime_scale(self, cfg, row) -> float:
        mode = cfg.get("regime", "none")
        if mode == "none":
            return 1.0
        v = float(self.vi_close.iloc[row])
        def above(W):
            m = float(self.vi_ma[W].iloc[row])
            return np.isfinite(m) and v > m
        if mode == "ma100bin":
            return 1.0 if above(100) else 0.0
        if mode == "ma150bin":
            return 1.0 if above(150) else 0.0
        if mode == "tier100_50":
            return 1.0 if above(100) else (0.5 if above(50) else 0.0)
        if mode == "tier150_50":
            return 1.0 if above(150) else (0.5 if above(50) else 0.0)
        if mode == "breadth":
            b = float(self.breadth50.iloc[row])
            if not np.isfinite(b):
                return 0.0
            return 1.0 if b > 0.5 else (0.5 if b > 0.35 else 0.0)
        raise ValueError(mode)

    def _feat_row(self, name, row, uni):
        return self.feat[name].iloc[row].reindex(uni)

    def score_series(self, cfg, row, uni):
        mode = cfg.get("score", "mom126")
        if mode == "ew":
            return pd.Series(1.0, index=uni)
        if mode.startswith("mom") and mode[3:].isdigit():
            return self._feat_row(mode, row, uni)
        if mode == "comp3":
            parts = [(self._feat_row("mom126", row, uni), 0.50),
                     (self._feat_row("er126", row, uni), 0.25),
                     (-self._feat_row("dvol60", row, uni), 0.25)]
        elif mode == "comp4":
            parts = [(self._feat_row("mom126", row, uni), 0.40),
                     (self._feat_row("er126", row, uni), 0.20),
                     (-self._feat_row("vol60", row, uni), 0.20),
                     (self._feat_row("volconf", row, uni), 0.20)]
        elif mode == "compmom":
            parts = [(self._feat_row("mom63", row, uni), 0.20),
                     (self._feat_row("mom126", row, uni), 0.30),
                     (self._feat_row("mom252", row, uni), 0.30),
                     (self._feat_row("er126", row, uni), 0.20)]
        elif mode == "lowvolmom":
            parts = [(self._feat_row("mom126", row, uni), 0.50),
                     (-self._feat_row("vol60", row, uni), 0.30),
                     (-self._feat_row("beta60", row, uni), 0.20)]
        elif mode == "maratio":
            return self._feat_row("ma200r", row, uni)
        elif mode == "hp252":
            return self._feat_row("hp252", row, uni)
        else:
            raise ValueError(mode)
        sc = None
        for s, w in parts:
            rk = s.rank(pct=True)
            sc = w * rk if sc is None else sc + w * rk
        return sc.reindex(uni)

    def build(self, cfg, row, held, state_key):
        """Return (weight vector, selected tickers). held: buffer state list (mutated via return)."""
        uni = self.universe_at(row, cfg.get("top_n", 50))
        sc = self.score_series(cfg, row, uni)
        need = cfg.get("min_hist", 100)
        cnt = self.counts.iloc[row].reindex(uni)
        sc = sc.where(cnt >= need)
        # funnel step: drop worst quantile by quality features
        for fname, q, keep_high in cfg.get("funnel", []):
            fv = self._feat_row(fname, row, uni)
            sc = self._apply_funnel(sc, fv, q, keep_high)
        # filters
        if cfg.get("req_ma"):
            W = int(cfg["req_ma"])
            sc = sc.where(self._feat_row(f"ma{W}r", row, uni) > 1.0)
        if cfg.get("mom_pos"):
            sc = sc.where(self._feat_row("mom126", row, uni) > 0)
        if cfg.get("nosplit"):
            sc = sc.where(self._feat_row("split_ever", row, uni) < 0.5)
        if cfg.get("nosplit12"):
            sc = sc.where(self._feat_row("split12_ever", row, uni) < 0.5)
        if cfg.get("nosplit_recent"):
            sc = sc.where(self._feat_row("split_recent252", row, uni) < 0.5)
        if cfg.get("exit_ma"):
            W = int(cfg["exit_ma"])
            sc = sc.where(self._feat_row(f"ma{W}r", row, uni) > 1.0)
        if cfg.get("exit_dd") is not None:
            sc = sc.where(self._feat_row("dd126", row, uni) >= -float(cfg["exit_dd"]))
        if cfg.get("dd_min"):
            sc = sc.where(self._feat_row("hp252", row, uni) >= float(cfg["dd_min"]))
        sc = sc.dropna()
        n = len(self.tickers)
        w = np.zeros(n)
        if len(sc) == 0:
            return w, []
        ranked = [t for t, _ in sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))]
        nh = cfg.get("n_hold", 12); buf = cfg.get("buffer", 0)
        selected = []
        if buf and held:
            rank = {t: i + 1 for i, t in enumerate(ranked)}
            selected = [t for t in held if rank.get(t, 10 ** 9) <= buf][:nh]
        for t in ranked:
            if len(selected) >= nh:
                break
            if t not in selected:
                selected.append(t)
        selected = selected[:nh]
        cap = cfg.get("max_weight", 0.20)
        wmode = cfg.get("weighting", "equal")
        if wmode == "inv_vol":
            vr = self._feat_row("vol60", row, uni)
            med = float(np.nanmedian(vr.reindex(selected).to_numpy(dtype=float))) if selected else 1.0
            if not np.isfinite(med) or med <= 0:
                med = 1.0
            raw = np.array([(1.0 / float(vr.get(t, np.nan))) if np.isfinite(vr.get(t, np.nan)) and vr.get(t, 0) > 0 else 1.0 / med for t in selected], float)
        else:
            raw = np.ones(len(selected))
        total = cfg.get("total", 1.0)
        wt = capped(raw, cap, total) if selected else np.array([])
        if cfg.get("fixed_slot") and selected:
            if wmode == "equal":
                wt = np.array([min(cap, total / max(nh, 1))] * len(selected), float)
            else:
                wt = wt * (len(selected) / max(nh, 1))
        scale = self.regime_scale(cfg, row)
        wt = wt * scale
        for t, wi in zip(selected, wt):
            if wi > 0:
                w[self.tidx[t]] = wi
        new_held = [t for t in selected if w[self.tidx[t]] > 0]
        return w, new_held

    def _apply_funnel(self, sc, fv, q, keep_high):
        # q = fraction dropped from bad tail. keep_high=True: drop bottom q of fv.
        if keep_high:
            thr = fv.quantile(q)
            return sc.where(fv >= thr)
        thr = fv.quantile(1 - q)
        return sc.where(fv <= thr)

    def build_any(self, cfg, row, held_map):
        kind = cfg.get("kind", "single")
        if kind == "single":
            return self.build(cfg, row, held_map.get("main", []), "main")
        if kind == "ensemble":
            subs = cfg["subs"]
            acc = np.zeros(len(self.tickers)); held_out = []
            for i, sub in enumerate(subs):
                key = f"sub{i}"
                wsub, hsub = self.build(sub, row, held_map.get(key, []), key)
                acc += wsub / len(subs)
                held_out += hsub
            return acc, held_out
        if kind == "core_sat":
            core_frac, sat_frac = self.core_sat_fracs(cfg, row)
            core = dict(cfg["core"]); core["total"] = core_frac; core.pop("regime", None)
            sat = dict(cfg["sat"]); sat["total"] = sat_frac; sat.pop("regime", None)
            wc, hc = self.build(core, row, held_map.get("core", []), "core")
            ws, hs = self.build(sat, row, held_map.get("sat", []), "sat")
            w = wc + ws
            cap = cfg.get("max_weight", 0.20)
            over = w > cap
            if over.any():
                w[over] = cap
            tot = w.sum()
            if tot > 1.0:
                w *= 1.0 / tot
            return w, [t for t in hc + hs if w[self.tidx[t]] > 0]
        raise ValueError(kind)

    def core_sat_fracs(self, cfg, row):
        dyn = cfg.get("dyn")
        if not dyn:
            return float(cfg.get("core_frac", 0.45)), float(cfg.get("sat_frac", 0.55))
        v = float(self.vi_close.iloc[row])
        def above(W):
            m = float(self.vi_ma[W].iloc[row])
            return np.isfinite(m) and v > m
        if above(100):
            return 0.40, 0.60
        if above(50):
            return 0.50, 0.30
        return 0.30, 0.0

    def run_monthly(self, cfg):
        sig = self.signal_rows(cfg.get("freq", "M"))
        n = len(self.tickers)
        held_map = {}
        fills = []  # (fill_row, target weights)
        for srow in sig:
            frow = srow + 2
            if frow >= len(self.dates):
                continue
            w, held = self.build_any(cfg, srow, held_map)
            # update buffer states from build returns: rebuild bookkeeping
            # (build_any handled sub-states internally for the call; persist via held_map keys)
            self._persist_held(cfg, srow, held_map)
            fills.append((frow, w.copy()))
            held_map["main"] = held if cfg.get("kind", "single") == "single" else held_map.get("main", [])
        return self._eval_fills(fills)

    def _persist_held(self, cfg, srow, held_map):
        # build_any already consumed held_map values; for buffer persistence we
        # recompute selection held lists simply: store last selected per subkey
        # by re-running build is wasteful; instead build() callers above used
        # held_map copies. Persist by tracking in build_any wrapper below.
        pass

    def _eval_fills(self, fills):
        n = len(self.tickers)
        start_row = next(i for i, d in enumerate(self.dates) if d >= START)
        port = np.zeros(len(self.dates))
        fill_map = {}
        for frow, tw in fills:
            fill_map.setdefault(frow, []).append(tw)
        cur_w = np.zeros(n); pw = np.zeros(n); turnover_sum = 0.0
        cost_by_row = {}
        for frow, tw in sorted(fills):
            buys = float(np.clip(tw - pw, 0, None).sum()); sells = float(np.clip(pw - tw, 0, None).sum())
            cost_by_row[frow] = cost_by_row.get(frow, 0.0) + buys * BUY_COST + sells * SELL_COST
            turnover_sum += 0.5 * float(np.abs(tw - pw).sum())
            pw = tw
        cur_w = np.zeros(n)
        for r in range(start_row + 1, len(self.dates)):
            port_r = float(self.R[r] @ cur_w)
            if r in fill_map:
                for tw in fill_map[r]:
                    cur_w = tw
                port_r -= cost_by_row.get(r, 0.0)
            port[r] = port_r
        nav = pd.Series(np.cumprod(1.0 + port[start_row:]), index=self.dates[start_row:])
        return nav, turnover_sum

    def run_weekly_stop(self, cfg):
        """Monthly selection; weekly drift-preserved asymmetric stops."""
        n = len(self.tickers)
        start_row = next(i for i, d in enumerate(self.dates) if d >= START)
        months = self.signal_rows("M")
        month_set = set(months)
        weeks = self.signal_rows("W")
        week_set = set(weeks)
        port = np.zeros(len(self.dates))
        cur_w = np.zeros(n)
        pending = {}  # fill_row -> target
        turnover_sum = 0.0
        held_map = {}
        sel_cfg = cfg["sel"]
        exit_ma = int(cfg.get("exit_ma", 50)); exit_dd = float(cfg.get("exit_dd", 0.20))
        for r in range(start_row + 1, len(self.dates)):
            if r in pending:
                tw = pending.pop(r)
                buys = float(np.clip(tw - cur_w, 0, None).sum()); sells = float(np.clip(cur_w - tw, 0, None).sum())
                turnover_sum += 0.5 * float(np.abs(tw - cur_w).sum())
                cost = buys * BUY_COST + sells * SELL_COST
                cur_w = tw.copy()
            else:
                cost = 0.0
            ret = float(self.R[r] @ cur_w)
            port[r] = ret - cost
            # drift weights to next day fractions
            if cur_w.sum() > 0:
                grown = cur_w * (1.0 + self.R[r])
                denom = 1.0 + ret
                if denom > 0:
                    cur_w = grown / denom
            # signals at close of r
            if r in month_set and r + 2 < len(self.dates):
                wsel, _held = self.build(sel_cfg, r, held_map.get("main", []), "main")
                held_map["main"] = _held
                pending[r + 2] = wsel
            elif r in week_set and r + 2 < len(self.dates) and cur_w.sum() > 0:
                ma_r = self.feat[f"ma{exit_ma}r"].iloc[r].to_numpy(dtype=float)
                dd_r = self.feat["dd126"].iloc[r].to_numpy(dtype=float)
                tw = cur_w.copy()
                stop = (ma_r < 1.0) | (dd_r < -exit_dd)
                tw = np.where(np.isfinite(stop) & stop, 0.0, tw)
                tw = np.where(np.isfinite(ma_r) | np.isfinite(dd_r), tw, tw)
                if np.any(tw != cur_w):
                    pending[r + 2] = tw
        nav = pd.Series(np.cumprod(1.0 + port[start_row:]), index=self.dates[start_row:])
        return nav, turnover_sum

    def metrics(self, nav, turnover_sum):
        days = (nav.index[-1] - nav.index[0]).days
        years = max(days, 1) / 365.25
        cagr = float(nav.iloc[-1] ** (1.0 / years) - 1.0) if nav.iloc[-1] > 0 else -1.0
        r = nav.pct_change().dropna()
        sharpe = float(r.mean() / r.std(ddof=1) * math.sqrt(252)) if len(r) > 1 and r.std(ddof=1) > 0 else 0.0
        mdd = float((nav / nav.cummax() - 1.0).min())
        yrs = {}; prev = 1.0
        for y in sorted({d.year for d in nav.index}):
            sub = nav[[d.year == y for d in nav.index]]
            if len(sub):
                yrs[y] = float(sub.iloc[-1] / prev - 1.0); prev = float(sub.iloc[-1])
        worst = min(yrs.values()) if yrs else 0.0
        return cagr, sharpe, mdd, turnover_sum / years, worst, yrs


def C(name, **kw):
    base = dict(score="mom126", n_hold=12, top_n=50, weighting="equal",
                max_weight=0.20, freq="M", buffer=0, regime="none", min_hist=100)
    base.update(kw); base["name"] = name
    return base


def configs():
    cfgs = []
    # baselines / ablations
    cfgs.append(C("mom126_n12", score="mom126", n_hold=12))
    cfgs.append(C("mom126_n20", score="mom126", n_hold=20))
    cfgs.append(C("ew_top20", score="ew", n_hold=20))
    cfgs.append(C("ew_top50", score="ew", n_hold=50, max_weight=0.10))
    # a. orthogonal composites
    cfgs.append(C("comp3_n12", score="comp3", n_hold=12))
    cfgs.append(C("comp4_n10", score="comp4", n_hold=10))
    cfgs.append(C("comp4_n12", score="comp4", n_hold=12))
    cfgs.append(C("comp4_n15", score="comp4", n_hold=15))
    cfgs.append(C("comp4_n12_ma200fixed", score="comp4", n_hold=12, req_ma=200, fixed_slot=True))
    cfgs.append(C("comp4_n12_tier", score="comp4", n_hold=12, regime="tier100_50"))
    cfgs.append(C("compmom_n12", score="compmom", n_hold=12))
    cfgs.append(C("comp4_n12_buf25", score="comp4", n_hold=12, buffer=25))
    cfgs.append(C("comp4_n12_breadth", score="comp4", n_hold=12, regime="breadth"))
    # b. funnels
    cfgs.append(C("funnel_vol40_mom126_n12", score="mom126", n_hold=12,
                  funnel=[["vol60", 0.40, False]]))
    cfgs.append(C("funnel_dvol50_mom252_n12", score="mom252", n_hold=12,
                  funnel=[["dvol60", 0.50, False], ["dd126", 0.30, True]]))
    cfgs.append(C("funnel2_mom126_n12_ma200", score="mom126", n_hold=12, req_ma=200,
                  funnel=[["vol60", 0.40, False], ["dvol60", 0.40, False]]))
    # c. core-satellite
    cfgs.append(C("coresat_base", kind="core_sat", core_frac=0.45, sat_frac=0.55,
                  core=dict(score="mom126", n_hold=20, top_n=50, req_ma=200, weighting="equal", max_weight=0.20, min_hist=100),
                  sat=dict(score="comp4", n_hold=6, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)))
    cfgs.append(C("coresat_dyn", kind="core_sat", dyn=True,
                  core=dict(score="mom126", n_hold=20, top_n=50, req_ma=200, weighting="equal", max_weight=0.20, min_hist=100),
                  sat=dict(score="comp4", n_hold=8, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)))
    cfgs.append(C("coresat_lvcore", kind="core_sat", core_frac=0.40, sat_frac=0.60,
                  core=dict(score="lowvolmom", n_hold=15, top_n=50, mom_pos=True, weighting="equal", max_weight=0.20, min_hist=100),
                  sat=dict(score="mom126", n_hold=8, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)))
    # d. asymmetric exits (monthly filter form)
    cfgs.append(C("comp4_n12_exit50dd20", score="comp4", n_hold=12, exit_ma=50, exit_dd=0.20, fixed_slot=True))
    cfgs.append(C("mom126_n12_exit100dd15", score="mom126", n_hold=12, exit_ma=100, exit_dd=0.15, fixed_slot=True))
    cfgs.append(C("comp4_n12_exitma100", score="comp4", n_hold=12, exit_ma=100, fixed_slot=True))
    # e. ensembles
    cfgs.append(C("ens_moms", kind="ensemble", subs=[
        dict(score="mom63", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="mom126", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="mom252", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)]))
    cfgs.append(C("ens_triple", kind="ensemble", subs=[
        dict(score="mom126", n_hold=15, top_n=50, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="comp4", n_hold=15, top_n=50, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="maratio", n_hold=15, top_n=50, weighting="equal", max_weight=0.20, min_hist=100, req_ma=200)]))
    cfgs.append(C("ens_funnel_mom", kind="ensemble", subs=[
        dict(score="mom126", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100,
             funnel=[["vol60", 0.40, False]]),
        dict(score="mom126", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)]))
    # f. split-aware ablation
    cfgs.append(C("mom126_n12_nosplit", score="mom126", n_hold=12, nosplit=True))
    cfgs.append(C("mom126_n20_nosplit", score="mom126", n_hold=20, nosplit=True))
    cfgs.append(C("comp4_n12_nosplit", score="comp4", n_hold=12, nosplit=True))
    cfgs.append(C("comp4_n8_nosplit", score="comp4", n_hold=8, nosplit=True))
    cfgs.append(C("comp4_n18_nosplit", score="comp4", n_hold=18, nosplit=True, max_weight=0.15))
    cfgs.append(C("comp3_n12_nosplit", score="comp3", n_hold=12, nosplit=True))
    cfgs.append(C("comp4_n12_nosplit_ma200fixed", score="comp4", n_hold=12, nosplit=True, req_ma=200, fixed_slot=True))
    cfgs.append(C("comp4_n12_nosplit_tier", score="comp4", n_hold=12, nosplit=True, regime="tier100_50"))
    cfgs.append(C("comp4_n12_nosplit12", score="comp4", n_hold=12, nosplit12=True))
    cfgs.append(C("funnel_n12_nosplit", score="mom126", n_hold=12, nosplit=True,
                  funnel=[["vol60", 0.40, False]]))
    cfgs.append(C("coresat_dyn_nosplit", kind="core_sat", dyn=True,
                  core=dict(score="mom126", n_hold=20, top_n=50, req_ma=200, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100),
                  sat=dict(score="comp4", n_hold=8, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100)))
    cfgs.append(C("ew_nosplit_top20", score="ew", n_hold=20, nosplit=True))
    cfgs.append(C("ens_triple_nosplit", kind="ensemble", subs=[
        dict(score="mom126", n_hold=15, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="comp4", n_hold=15, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="maratio", n_hold=15, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100, req_ma=200)]))
    cfgs.append(C("comp4_n12_nosplit_exit50", score="comp4", n_hold=12, nosplit=True, exit_ma=50, exit_dd=0.20, fixed_slot=True))
    cfgs.append(C("comp4_n12_nosplit_buf25", score="comp4", n_hold=12, nosplit=True, buffer=25))
    cfgs.append(C("comp4_n12_nosplit_invvol", score="comp4", n_hold=12, nosplit=True, weighting="inv_vol"))
    # g. regime-on-composite neighbors
    cfgs.append(C("comp4_n12_ma150bin", score="comp4", n_hold=12, regime="ma150bin"))
    cfgs.append(C("mom126_n12_ma150_reqma200", score="mom126", n_hold=12, regime="ma150bin", req_ma=200))
    cfgs.append(C("comp4_n12_nosplit_ma150bin", score="comp4", n_hold=12, nosplit=True, regime="ma150bin"))
    # i. round 2: neighbors/combinations of round-1 winners
    cfgs.append(C("mom84_n12_nosplit", score="mom84", n_hold=12, nosplit=True))
    cfgs.append(C("mom168_n12_nosplit", score="mom168", n_hold=12, nosplit=True))
    cfgs.append(C("mom252_n12_nosplit", score="mom252", n_hold=12, nosplit=True))
    cfgs.append(C("mom63_n12_nosplit", score="mom63", n_hold=12, nosplit=True))
    cfgs.append(C("mom126_n8_nosplit", score="mom126", n_hold=8, nosplit=True))
    cfgs.append(C("mom126_n10_nosplit", score="mom126", n_hold=10, nosplit=True))
    cfgs.append(C("mom126_n15_nosplit", score="mom126", n_hold=15, nosplit=True))
    cfgs.append(C("mom126_n12_nosplit_ma150bin", score="mom126", n_hold=12, nosplit=True, regime="ma150bin"))
    cfgs.append(C("mom126_n12_nosplit_tier", score="mom126", n_hold=12, nosplit=True, regime="tier100_50"))
    cfgs.append(C("mom126_n12_nosplit_reqma200", score="mom126", n_hold=12, nosplit=True, req_ma=200))
    cfgs.append(C("mom126_n12_nosplit_exit100dd15", score="mom126", n_hold=12, nosplit=True, exit_ma=100, exit_dd=0.15, fixed_slot=True))
    cfgs.append(C("mom126_n12_nosplit_buf20", score="mom126", n_hold=12, nosplit=True, buffer=20))
    cfgs.append(C("mom126_n12_nosplit_invvol", score="mom126", n_hold=12, nosplit=True, weighting="inv_vol"))
    cfgs.append(C("mom126_n12_nosplit_dd50", score="mom126", n_hold=12, nosplit=True, dd_min=0.5))
    cfgs.append(C("mom126_n12_nosplit_mompos", score="mom126", n_hold=12, nosplit=True, mom_pos=True, fixed_slot=True))
    cfgs.append(C("mom126_n12_nosplitrecent", score="mom126", n_hold=12, nosplit_recent=True))
    cfgs.append(C("mom126_n12_nosplitrecent_ma150", score="mom126", n_hold=12, nosplit_recent=True, regime="ma150bin"))
    cfgs.append(C("compmom_n12_nosplit", score="compmom", n_hold=12, nosplit=True))
    cfgs.append(C("compmom_n15_nosplit", score="compmom", n_hold=15, nosplit=True))
    cfgs.append(C("compmom_n12_nosplit_ma150bin", score="compmom", n_hold=12, nosplit=True, regime="ma150bin"))
    cfgs.append(C("compmom_n12_tier", score="compmom", n_hold=12, regime="tier100_50"))
    cfgs.append(C("comp3_n12_nosplit_ma150bin", score="comp3", n_hold=12, nosplit=True, regime="ma150bin"))
    cfgs.append(C("comp4_n12_tier_nosplitrecent", score="comp4", n_hold=12, nosplit_recent=True, regime="tier100_50"))
    cfgs.append(C("ens_triple_nosplit_ma150", kind="ensemble", subs=[
        dict(score="mom126", n_hold=15, top_n=50, nosplit=True, regime="ma150bin", weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="comp4", n_hold=15, top_n=50, nosplit=True, regime="ma150bin", weighting="equal", max_weight=0.20, min_hist=100),
        dict(score="maratio", n_hold=15, top_n=50, nosplit=True, regime="ma150bin", weighting="equal", max_weight=0.20, min_hist=100, req_ma=200)]))
    cfgs.append(C("coresat_dyn_nosplit_tierfix", kind="core_sat", dyn=True,
                  core=dict(score="mom126", n_hold=20, top_n=50, nosplit=True, req_ma=200, weighting="equal", max_weight=0.20, min_hist=100),
                  sat=dict(score="mom126", n_hold=8, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100)))
    # j. round 3: neighborhood of mom126_n10_nosplit + compmom_tier
    cfgs.append(C("mom126_n9_nosplit", score="mom126", n_hold=9, nosplit=True))
    cfgs.append(C("mom126_n11_nosplit", score="mom126", n_hold=11, nosplit=True))
    cfgs.append(C("mom168_n10_nosplit", score="mom168", n_hold=10, nosplit=True))
    cfgs.append(C("mom84_n10_nosplit", score="mom84", n_hold=10, nosplit=True))
    cfgs.append(C("mom63_n10_nosplit", score="mom63", n_hold=10, nosplit=True))
    cfgs.append(C("mom126_n10_nosplitrecent", score="mom126", n_hold=10, nosplit_recent=True))
    cfgs.append(C("mom126_n10_nosplit_dd50", score="mom126", n_hold=10, nosplit=True, dd_min=0.5))
    cfgs.append(C("mom126_n10_nosplit_exit100dd15", score="mom126", n_hold=10, nosplit=True, exit_ma=100, exit_dd=0.15, fixed_slot=True))
    cfgs.append(C("mom126_n10_nosplit_invvol", score="mom126", n_hold=10, nosplit=True, weighting="inv_vol"))
    cfgs.append(C("mom126_n10_nosplit_buf20", score="mom126", n_hold=10, nosplit=True, buffer=20))
    cfgs.append(C("mom126_n10_nosplit_tier", score="mom126", n_hold=10, nosplit=True, regime="tier100_50"))
    cfgs.append(C("compmom_n10_nosplit", score="compmom", n_hold=10, nosplit=True))
    cfgs.append(C("compmom_n12_nosplit_tier", score="compmom", n_hold=12, nosplit=True, regime="tier100_50"))
    cfgs.append(C("compmom_n10_tier", score="compmom", n_hold=10, regime="tier100_50"))
    cfgs.append(C("mom63_n12_nosplit_tier", score="mom63", n_hold=12, nosplit=True, regime="tier100_50"))
    # h. weekly-stop variants (handled separately)
    cfgs.append(dict(name="wstop_comp4_n12", kind="weekly_stop", exit_ma=50, exit_dd=0.20,
                     sel=dict(score="comp4", n_hold=12, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)))
    cfgs.append(dict(name="wstop_comp4_n12_nosplit", kind="weekly_stop", exit_ma=50, exit_dd=0.20,
                     sel=dict(score="comp4", n_hold=12, top_n=50, nosplit=True, weighting="equal", max_weight=0.20, min_hist=100)))
    cfgs.append(dict(name="wstop_mom126_n15", kind="weekly_stop", exit_ma=100, exit_dd=0.15,
                     sel=dict(score="mom126", n_hold=15, top_n=50, weighting="equal", max_weight=0.20, min_hist=100)))
    return cfgs


def main():
    scr = Screen()
    rows = []
    # VNINDEX reference row
    start_row = next(i for i, d in enumerate(scr.dates) if d >= START)
    nav_vi = scr.vi_close.iloc[start_row:].dropna()
    nav_vi = nav_vi / nav_vi.iloc[0]
    cagr, sharpe, mdd, _to, worst, yrs = scr.metrics(nav_vi, 0.0)
    rows.append({"name": "VNINDEX_ref", "params_json": "{}", "family": "ref",
                 "cagr": round(cagr, 6), "sharpe": round(sharpe, 4), "mdd": round(mdd, 6),
                 "turnover": 0.0, "worst_year": round(worst, 6),
                 "beats_market_9.73": cagr > 0.0973, "beats_funds_15.56": cagr > 0.1556,
                 "label": "SCREENED", **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())}})
    for cfg in configs():
        fam = cfg["name"].split("_")[0]
        if cfg.get("kind") == "weekly_stop":
            nav, to = scr.run_weekly_stop(cfg)
        else:
            # per-config held-state handling: patch build_any state persistence
            nav, to = scr.run_monthly_stateful(cfg)
        cagr, sharpe, mdd, turnover, worst, yrs = scr.metrics(nav, to)
        rows.append({
            "name": cfg["name"], "params_json": json.dumps(cfg, sort_keys=True, default=str),
            "family": fam,
            "cagr": round(cagr, 6), "sharpe": round(sharpe, 4), "mdd": round(mdd, 6),
            "turnover": round(turnover, 4), "worst_year": round(worst, 6),
            "beats_market_9.73": bool(cagr > 0.0973), "beats_funds_15.56": bool(cagr > 0.1556),
            "label": "SCREENED",
            **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())},
        })
        print(f"{cfg['name']:34s} CAGR {cagr*100:7.2f}% Sh {sharpe:5.2f} MDD {mdd*100:6.1f}% TO {turnover:4.2f} worst {worst*100:6.1f}% beatsF={cagr>0.1556}", flush=True)
    df = pd.DataFrame(rows).sort_values("cagr", ascending=False)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, sep="\t", index=False, encoding="utf-8")
    print(f"\nwrote {OUT} rows={len(df)}")
    print(df.head(20)[["name", "cagr", "sharpe", "mdd", "turnover", "worst_year", "beats_funds_15.56"]].to_string(index=False))
    print("beats funds:", int(df["beats_funds_15.56"].sum()), " beats market:", int(df["beats_market_9.73"].sum()))


# Stateful monthly runner with proper buffer persistence (monkey-patch free):
def _run_monthly_stateful(self, cfg):
    sig = self.signal_rows(cfg.get("freq", "M"))
    fills = []
    held_map = {}
    for srow in sig:
        frow = srow + 2
        if frow >= len(self.dates):
            continue
        w, held = self.build_any_stateful(cfg, srow, held_map)
        fills.append((frow, w.copy()))
    return self._eval_fills(fills)


def _build_any_stateful(self, cfg, row, held_map):
    kind = cfg.get("kind", "single")
    if kind == "single":
        w, h = self.build(cfg, row, held_map.get("main", []), "main")
        held_map["main"] = h
        return w, h
    if kind == "ensemble":
        acc = np.zeros(len(self.tickers)); held_out = []
        for i, sub in enumerate(cfg["subs"]):
            key = f"sub{i}"
            wsub, hsub = self.build(sub, row, held_map.get(key, []), key)
            held_map[key] = hsub
            acc += wsub / len(cfg["subs"]); held_out += hsub
        return acc, held_out
    if kind == "core_sat":
        core_frac, sat_frac = self.core_sat_fracs(cfg, row)
        core = dict(cfg["core"]); core["total"] = core_frac; core.pop("regime", None)
        sat = dict(cfg["sat"]); sat["total"] = sat_frac; sat.pop("regime", None)
        wc, hc = self.build(core, row, held_map.get("core", []), "core")
        ws, hs = self.build(sat, row, held_map.get("sat", []), "sat")
        held_map["core"] = hc; held_map["sat"] = hs
        w = wc + ws
        cap = cfg.get("max_weight", 0.20)
        w = np.minimum(w, cap)
        tot = w.sum()
        if tot > 1.0:
            w *= 1.0 / tot
        return w, [t for t in hc + hs if w[self.tidx[t]] > 0]
    raise ValueError(kind)


Screen.run_monthly_stateful = _run_monthly_stateful
Screen.build_any_stateful = _build_any_stateful


if __name__ == "__main__":
    main()
