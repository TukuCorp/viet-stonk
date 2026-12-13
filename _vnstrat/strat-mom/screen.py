"""Stage 1 fast in-memory momentum/breakout/hysteresis screen (strat-mom).

Loads bars_daily + adj_factors strictly <= 2024-12-31 ONCE from
Store(Path("data")) at a PIT view fixed on 2024-12-31, resolves source
precedence exactly as vnq.market (vietstock > cafef_delisted > cafef >
vndirect), builds final-factor adjusted prices, then screens many
configurations with a daily-return portfolio engine that approximates the
exact simulator: first-trading-day-of-month/week signals, T+2-trading-day
fills at the close, buy cost 0.20% / sell cost 0.30% of target-weight change
(commission + half-spread proxy + sale tax; ~0.50% round trip).

Screen numbers are SCREENED, never VERIFIED: no 100-share lots, no locked
price bands, no 10% ADTV participation cap, no per-name fill failures, and
adjusted prices use adj_factors knowable by 2024-12-31 (small look-ahead vs
the PIT simulator for the 5 tickers that have adj_factors at all).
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
OUT = ROOT / "_vnstrat" / "strat-mom" / "screen_results.tsv"
START = date(2016, 1, 1)
END = date(2024, 12, 31)
EXCLUDE = {"VNINDEX", "E1VFVN30"}
SOURCE_RANK = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
BUY_COST = 0.0020   # 0.15% commission + 0.05% half-spread proxy
SELL_COST = 0.0030  # + 0.10% sale tax


def load_panels():
    store = Store(Path("data"))
    view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=timezone.utc))
    bars = view.read("bars_daily", start=date(2015, 1, 1), end=END)
    adj = view.read("adj_factors", start=date(2015, 1, 1), end=END)
    assert len(bars) and bars["date"].max() <= END, "OOS leak in bars load"
    if len(adj):
        assert adj["ex_date"].max() <= END, "OOS leak in adj load"
    bars = bars.copy()
    bars["ticker"] = bars["ticker"].astype(str).str.upper()
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    bars["_rank"] = bars["source"].astype(str).str.lower().map(SOURCE_RANK).fillna(4).astype(int)
    bars = bars.sort_values("_rank", kind="stable").drop_duplicates(["ticker", "date"], keep="first")
    bars = bars.drop(columns=["_rank"])
    exch = (bars.sort_values("date").groupby("ticker")["exchange"].last()
            .astype(str).str.upper().str.strip().replace("", "HOSE").to_dict())
    def piv(col):
        p = bars.pivot_table(index="date", columns="ticker", values=col, aggfunc="last")
        return p.sort_index()
    close = piv("close"); high = piv("high"); low = piv("low")
    volm = piv("volume"); val = piv("value_vnd")
    val = val.fillna(close * volm)
    # cumulative adj factor final-as-of-2024: product of event factors with ex_date > d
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
    adj_high = high * adjcum
    return adj_close, adj_high, val, exch, bars


def capped(raw: np.ndarray, cap: float) -> np.ndarray:
    w = np.zeros(len(raw)); active = [i for i, r in enumerate(raw) if r > 0]; rem = 1.0
    raw = np.asarray(raw, float)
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
        # VNINDEX daily returns aligned to calendar
        vi = self.bars[self.bars["ticker"] == "VNINDEX"].sort_values("date").set_index("date")["close"]
        vi = vi.reindex(pd.Index(self.dates)).astype(float)
        self.vi_close = vi
        self.vi_ret = vi.pct_change(fill_method=None)
        self._mom_cache = {}; self._vol_cache = {}; self._dvol_cache = {}
        self._ma_cache = {}; self._high_cache = {}

    # ---- signal helpers (matrices aligned to rows) ----
    def mom(self, L, skip):
        k = (L, skip)
        if k not in self._mom_cache:
            self._mom_cache[k] = self.adj_close.pct_change(L, fill_method=None).shift(skip)
        return self._mom_cache[k]

    def vol(self, V, skip=0):
        k = (V, skip)
        if k not in self._vol_cache:
            # min_periods=80% of window: union-row windows contain halted
            # (NaN) days; requiring 100% non-NaN blacked out every ticker
            # for months at a time (bug found 2026-12-13, fixed here).
            self._vol_cache[k] = self.rets.rolling(V, min_periods=max(10, int(0.8 * V))).std().shift(skip)
        return self._vol_cache[k]

    def dvol(self, V, skip=0):
        k = (V, skip)
        if k not in self._dvol_cache:
            neg2 = np.minimum(self.rets.to_numpy(dtype=float), 0.0) ** 2
            df = pd.DataFrame(neg2, index=self.rets.index, columns=self.rets.columns)
            self._dvol_cache[k] = np.sqrt(df.rolling(V, min_periods=max(10, int(0.8 * V))).mean()).shift(skip)
        return self._dvol_cache[k]

    def ma(self, W):
        if W not in self._ma_cache:
            self._ma_cache[W] = self.adj_close.rolling(W, min_periods=max(20, int(0.8 * W))).mean()
        return self._ma_cache[W]

    def highprox(self, W, prior=False):
        k = (W, prior)
        if k not in self._high_cache:
            mx = self.adj_high.rolling(W, min_periods=max(20, int(0.8 * W))).max()
            if prior:
                mx = mx.shift(1)
            self._high_cache[k] = self.adj_close / mx
        return self._high_cache[k]

    def universe_at(self, row: int, top_n: int) -> list[str]:
        on = self.dates[row]
        lo = on.fromordinal(on.toordinal() - 60)
        sub = self.value[(self.value.index > lo) & (self.value.index <= on)]
        sub = sub[[c for c in sub.columns if self.exch.get(c, "") in ("HOSE", "HNX")]]
        sub = sub.where(sub > 0)
        meanv = sub.mean(skipna=True)
        meanv = meanv[meanv > 0].sort_values(ascending=False, kind="stable")
        # deterministic tie-break by ticker
        meanv = pd.Series({t: meanv[t] for t in sorted(meanv.index, key=lambda t: (-meanv[t], t))})
        return [t for t in meanv.index[:top_n] if self.exch.get(t, "") in ("HOSE", "HNX")]

    def signal_dates(self, freq: str) -> list[int]:
        rows = [i for i, d in enumerate(self.dates) if START <= d <= END]
        out = []; seen = set()
        for i in rows:
            d = self.dates[i]
            if freq == "M":
                key = (d.year, d.month)
            elif freq == "Q":
                if d.month not in (1, 4, 7, 10):
                    continue
                key = (d.year, d.month)
            elif freq == "BM":  # bi-monthly: Jan/Mar/May/Jul/Sep/Nov
                if d.month % 2 == 0:
                    continue
                key = (d.year, d.month)
            else:
                key = d.isocalendar()[:2]
            if key not in seen:
                seen.add(key); out.append(i)
        return out

    def scores_at(self, cfg, row, uni):
        mode = cfg["mode"]; L = cfg.get("lookback", 120); skip = cfg.get("skip", 10)
        V = cfg.get("vol_window", 60)
        momdf = self.mom(L, skip)
        if mode == "mom":
            sc = momdf.iloc[row]
        elif mode == "riskadj":
            v = self.vol(V, skip).iloc[row]
            sc = momdf.iloc[row] / v.replace(0, np.nan)
        elif mode == "sortino":
            dv = self.dvol(V, skip).iloc[row]
            sc = momdf.iloc[row] / dv.replace(0, np.nan)
        elif mode == "ir":
            vi_mom = self.vi_close.pct_change(L).shift(skip).iloc[row]
            excess = momdf.iloc[row] - vi_mom
            tv = (self.rets.sub(self.vi_ret, axis=0)).rolling(V, min_periods=max(10, int(0.8 * V))).std().shift(skip).iloc[row]
            sc = excess / tv.replace(0, np.nan)
        elif mode in ("high", "donchian"):
            sc = self.highprox(cfg.get("high_window", 252), prior=(mode == "donchian")).iloc[row]
        elif mode == "blend":
            parts = []
            for bl, bs in cfg.get("blend_windows", ((60, 10), (120, 10), (252, 10))):
                s = self.mom(bl, bs).iloc[row].reindex(uni)
                parts.append(s.rank(pct=True))
            sc = pd.concat(parts, axis=1).mean(axis=1)
        elif mode == "blend_risk":
            parts = []
            for bl, bs in cfg.get("blend_windows", ((120, 10), (252, 10))):
                s = (self.mom(bl, bs) / self.vol(V, bs).replace(0, np.nan)).iloc[row].reindex(uni)
                parts.append(s.rank(pct=True))
            lv = (-self.vol(V, 0).iloc[row].reindex(uni)).rank(pct=True)
            sc = 0.85 * pd.concat(parts, axis=1).mean(axis=1) + 0.15 * lv
        elif mode == "maratio":
            sc = (self.adj_close.iloc[row] / self.ma(cfg.get("ma_window", 200)).iloc[row]).reindex(uni)
        elif mode == "highmom":
            hp = self.highprox(252).iloc[row].reindex(uni).rank(pct=True)
            mm = self.mom(cfg.get("lookback", 120), cfg.get("skip", 0)).iloc[row].reindex(uni).rank(pct=True)
            sc = 0.5 * hp + 0.5 * mm
        else:
            raise ValueError(mode)
        sc = sc.reindex(uni)
        # eligibility: enough own-history obs
        need = cfg.get("min_hist", max(40, int(0.8 * L)))
        cnt = self.counts.iloc[row].reindex(uni)
        sc = sc.where(cnt >= need)
        # absolute / trend filters
        filt = cfg.get("filter", "none")
        if filt in ("mom_pos", "both"):
            fm = self.mom(cfg.get("filter_mom_lookback", L), cfg.get("filter_mom_skip", skip)).iloc[row].reindex(uni)
            sc = sc.where(fm > 0)
        if filt in ("ma", "both"):
            maw = cfg.get("ma_window", 200)
            sc = sc.where(self.adj_close.iloc[row].reindex(uni) > self.ma(maw).iloc[row].reindex(uni))
        if cfg.get("dd_min"):
            sc = sc.where(self.highprox(252).iloc[row].reindex(uni) >= float(cfg["dd_min"]))
        if cfg.get("vol_excl_pct"):
            vv = self.vol(cfg.get("vol_window", 60), 0).iloc[row].reindex(sc.index)
            thr = vv.quantile(float(cfg["vol_excl_pct"]))
            sc = sc.where(vv <= thr)
        if cfg.get("excl_limitup"):
            r1 = self.rets.iloc[row].reindex(sc.index)
            lim = pd.Series({t: (0.099 if self.exch.get(t) == "HNX" else 0.069) for t in sc.index})
            sc = sc.where(r1 < lim)
        if cfg.get("ir_pos"):
            vi_mom = self.vi_close.pct_change(cfg.get("filter_mom_lookback", L), fill_method=None).shift(cfg.get("filter_mom_skip", skip)).iloc[row]
            fm = self.mom(cfg.get("filter_mom_lookback", L), cfg.get("filter_mom_skip", skip)).iloc[row].reindex(uni)
            sc = sc.where(fm - vi_mom > 0)
        return sc.dropna()

    def run_config(self, cfg):
        sig = self.signal_dates(cfg.get("freq", "M"))
        n = len(self.tickers)
        w = np.zeros(n); prev_w = np.zeros(n); held: list[str] = []
        daily = np.zeros(len(self.dates)); turnover_sum = 0.0
        last_cost_row = -1
        fills = []
        targets = []
        for srow in sig:
            frow = srow + 2
            if frow >= len(self.dates):
                continue
            uni = self.universe_at(srow, cfg.get("top_n", 30))
            sc = self.scores_at(cfg, srow, uni)
            if len(sc) == 0:
                fills.append((frow, np.zeros(n))); targets.append({})
                continue
            ranked = [t for t, _ in sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))]
            nh = cfg.get("n_hold", 10); buf = cfg.get("buffer", 0)
            selected: list[str] = []
            if buf and held:
                rank = {t: i + 1 for i, t in enumerate(ranked)}
                selected = [t for t in held if rank.get(t, 10**9) <= buf]
                selected = selected[:nh]
            for t in ranked:
                if len(selected) >= nh:
                    break
                if t not in selected:
                    selected.append(t)
            selected = selected[:nh]
            # weights
            wmode = cfg.get("weighting", "equal"); cap = cfg.get("max_weight", 0.20)
            volr = self.vol(cfg.get("vol_window", 60), 0).iloc[srow]
            medv = float(np.nanmedian(volr.reindex(selected).to_numpy(dtype=float))) if selected else 1.0
            if not np.isfinite(medv) or medv <= 0:
                medv = 1.0
            raw = []
            rankpct = {t: 1.0 - i / max(len(ranked), 1) for i, t in enumerate(ranked)}
            adtv_map = {}
            if wmode in ("adtv", "sqrt_adtv") and selected:
                _on = self.dates[srow]; _lo = _on.fromordinal(_on.toordinal() - 60)
                _sub = self.value[(self.value.index > _lo) & (self.value.index <= _on)]
                _m = _sub.mean(skipna=True)
                adtv_map = {t: float(_m.get(t, 0.0)) for t in selected}
            for t in selected:
                if wmode == "inv_vol":
                    v = float(volr.get(t, np.nan)); raw.append(1.0 / v if np.isfinite(v) and v > 0 else 1.0 / medv)
                elif wmode in ("adtv", "sqrt_adtv"):
                    a = adtv_map.get(t, 0.0)
                    raw.append((a if wmode == "adtv" else math.sqrt(a)) if a > 0 else 1.0)
                elif wmode == "score":
                    s = float(sc.get(t, 0.0))
                    raw.append(max(s, 0.0) + 0.02 if cfg["mode"] not in ("high", "donchian") else max(s, 0.01))
                else:
                    raw.append(1.0)
            wt = capped(np.array(raw, float), cap) if selected else np.array([])
            if cfg.get("fixed_slot") and selected:
                # brief: slots failing the absolute filter stay in cash (1/n_hold each);
                # non-equal weightings keep relative weights scaled by passers/n_hold
                if wmode == "equal":
                    wt = np.array([min(cap, 1.0 / max(nh, 1))] * len(selected), dtype=float)
                else:
                    wt = wt * (len(selected) / max(nh, 1))
            w = np.zeros(n)
            for t, wi in zip(selected, wt):
                w[self.tidx[t]] = wi
            held = [t for t in selected if w[self.tidx[t]] > 0]
            fills.append((frow, w.copy()))
            targets.append({t: float(w[self.tidx[t]]) for t in held})
        # daily portfolio returns with T+2 fills + costs
        start_row = next(i for i, d in enumerate(self.dates) if d >= START)
        port = np.zeros(len(self.dates))
        cur_w = np.zeros(n); prev_fill = start_row
        pending = sorted(fills)
        fi = 0
        cost_by_row = {}
        pw = np.zeros(n)
        for frow, tw in pending:
            buys = float(np.clip(tw - pw, 0, None).sum()); sells = float(np.clip(pw - tw, 0, None).sum())
            drag = buys * BUY_COST + sells * SELL_COST
            cost_by_row[frow] = cost_by_row.get(frow, 0.0) + drag
            turnover_sum += 0.5 * float(np.abs(tw - pw).sum())
            pw = tw
        cur_w = np.zeros(n); prev_row = start_row
        fill_map = {}
        for frow, tw in pending:
            fill_map.setdefault(frow, []).append(tw)
        for r in range(start_row + 1, len(self.dates)):
            if r in fill_map:
                # old weights earn up to today's close, then trades happen at close
                port[r] = float(self.R[r] @ cur_w)
                for tw in fill_map[r]:
                    cur_w = tw
                port[r] -= cost_by_row.get(r, 0.0)
                # multiplicative cost approx: apply as return subtraction (small)
            else:
                port[r] = float(self.R[r] @ cur_w)
        nav = pd.Series(np.cumprod(1.0 + port[start_row:]), index=self.dates[start_row:])
        return nav, turnover_sum

    def metrics(self, nav, turnover_sum):
        days = (nav.index[-1] - nav.index[0]).days
        years = max(days, 1) / 365.25
        cagr = float(nav.iloc[-1] ** (1.0 / years) - 1.0) if nav.iloc[-1] > 0 else -1.0
        r = nav.pct_change().dropna()
        sharpe = float(r.mean() / r.std(ddof=1) * math.sqrt(252)) if len(r) > 1 and r.std(ddof=1) > 0 else 0.0
        mdd = float((nav / nav.cummax() - 1.0).min())
        # worst calendar year
        yrs = {}
        prev = 1.0
        for y in sorted({d.year for d in nav.index}):
            sub = nav[[d.year == y for d in nav.index]]
            if len(sub):
                yrs[y] = float(sub.iloc[-1] / prev - 1.0); prev = float(sub.iloc[-1])
        worst = min(yrs.values()) if yrs else 0.0
        return cagr, sharpe, mdd, turnover_sum / years, worst, yrs


def configs():
    cfgs = []
    def add(name, **kw):
        base = dict(mode="mom", lookback=120, skip=10, vol_window=60, n_hold=10,
                    top_n=30, weighting="equal", max_weight=0.20, freq="M",
                    filter="none", buffer=0)
        base.update(kw); base["name"] = name; cfgs.append(base)
    # A medium/long momentum with skip
    for L in (60, 120, 180, 252):
        for sk in (0, 5, 10, 21):
            add(f"mom_L{L}_s{sk}", lookback=L, skip=sk)
    # B risk-adjusted / sortino / IR
    for L in (120, 180, 252):
        add(f"riskadj_L{L}_s10", mode="riskadj", lookback=L, skip=10)
    add("riskadj_L120_s5", mode="riskadj", lookback=120, skip=5)
    add("riskadj_L180_s21", mode="riskadj", lookback=180, skip=21)
    for L in (120, 252):
        add(f"sortino_L{L}_s10", mode="sortino", lookback=L, skip=10)
    for L in (120, 180):
        add(f"ir_L{L}_s10", mode="ir", lookback=L, skip=10)
    # C 52-week high / Donchian
    add("high252", mode="high", high_window=252, lookback=126, skip=10)
    add("high252_ma200", mode="high", high_window=252, lookback=126, skip=10, filter="ma")
    add("high252_both", mode="high", high_window=252, lookback=126, skip=10, filter="both")
    add("high126", mode="high", high_window=126, lookback=126, skip=10)
    add("high126_ma200", mode="high", high_window=126, lookback=126, skip=10, filter="ma")
    add("donchian55_prior", mode="donchian", high_window=55, lookback=60, skip=5, min_hist=50)
    add("donchian126_prior_ma", mode="donchian", high_window=126, lookback=126, skip=10, filter="ma")
    # D concentration & weighting on base mom120 s10
    for nh in (5, 8, 12, 15, 20):
        add(f"mom120s10_n{nh}", n_hold=nh)
    for nh in (8, 15):
        add(f"mom120s10_n{nh}_invvol", n_hold=nh, weighting="inv_vol")
    add("mom120s10_n10_invvol", weighting="inv_vol")
    add("mom120s10_n10_score_c20", weighting="score")
    add("mom120s10_n8_score_c15", n_hold=8, weighting="score", max_weight=0.15)
    add("mom120s10_n8_score_c25", n_hold=8, weighting="score", max_weight=0.25)
    add("mom120s10_n5_score_c25", n_hold=5, weighting="score", max_weight=0.25)
    # E hysteresis buffers + absolute filters
    add("hyst_mom120s10_n8_b20", n_hold=8, buffer=20)
    add("hyst_mom120s10_n8_b20_mompos", n_hold=8, buffer=20, filter="mom_pos")
    add("hyst_mom120s10_n8_b20_ma200", n_hold=8, buffer=20, filter="ma")
    add("hyst_mom180s10_n8_b20_both", lookback=180, n_hold=8, buffer=20, filter="both")
    add("hyst_mom120s21_n10_b20", lookback=120, skip=21, n_hold=10, buffer=20)
    add("hyst_mom120s10_n10_b30", n_hold=10, buffer=30)
    add("hyst_mom120s10_n8_b15_ma", n_hold=8, buffer=15, filter="ma")
    add("mom120s10_ma200", filter="ma")
    add("mom120s10_mompos", filter="mom_pos")
    add("mom120s10_both", filter="both")
    add("mom180s10_both", lookback=180, filter="both")
    # F weekly
    add("mom120s10_weekly", freq="W")
    add("riskadj120_weekly", mode="riskadj", freq="W")
    add("high252_weekly_ma", mode="high", high_window=252, lookback=126, freq="W", filter="ma")
    add("hyst_weekly_mom120_n8_b20_ma", freq="W", n_hold=8, buffer=20, filter="ma")
    # G universe size
    add("mom120s10_top20", top_n=20)
    add("mom120s10_top50", top_n=50)
    add("mom120s10_top20_ma", top_n=20, filter="ma")
    add("riskadj180_top20_ma", mode="riskadj", lookback=180, top_n=20, filter="ma")
    add("riskadj180_top50", mode="riskadj", lookback=180, top_n=50)
    # I v2: multi-horizon blends, MA-ratio trend, broad baskets, fast exits, quarterly
    add("blend60_120_252_n10", mode="blend")
    add("blend60_120_252_n20_top50", mode="blend", n_hold=20, top_n=50)
    add("blend60_120_252_n15_top50_invvol", mode="blend", n_hold=15, top_n=50, weighting="inv_vol")
    add("blend_risk_lowvol_n20_top50", mode="blend_risk", n_hold=20, top_n=50, weighting="inv_vol")
    add("blend_risk_n10_top30", mode="blend_risk")
    add("blend_ma200_n10", mode="blend", filter="ma")
    add("maratio200_n10", mode="maratio", lookback=200, filter="ma")
    add("maratio200_n20_top50", mode="maratio", lookback=200, n_hold=20, top_n=50)
    add("maratio100_n15_top50", mode="maratio", lookback=100, ma_window=100, n_hold=15, top_n=50)
    add("broadtrend_n30_top50_ma200", n_hold=30, top_n=50, filter="ma")
    add("broadtrend_n30_top50_both", n_hold=30, top_n=50, filter="both")
    add("broadtrend_n25_top50_ma100", n_hold=25, top_n=50, filter="ma", ma_window=100)
    add("mom252s0_n20_top50", lookback=252, skip=0, n_hold=20, top_n=50)
    add("mom252s0_n20_top50_ma200", lookback=252, skip=0, n_hold=20, top_n=50, filter="ma")
    add("mom180s10_n20_top50_invvol", lookback=180, n_hold=20, top_n=50, weighting="inv_vol")
    add("mom120s10_ma50fast", filter="ma", ma_window=50)
    add("mom120s10_ma100", filter="ma", ma_window=100)
    add("mom120s10_fastmom60exit", filter="mom_pos", filter_mom_lookback=60, filter_mom_skip=0)
    add("mom180s10_ma100_dd70", lookback=180, filter="ma", ma_window=100, dd_min=0.7)
    add("riskadj180_top50_ma100", mode="riskadj", lookback=180, top_n=50, filter="ma", ma_window=100)
    add("riskadj180_top50_dd70", mode="riskadj", lookback=180, top_n=50, dd_min=0.7)
    add("riskadj180_top50_irpos", mode="riskadj", lookback=180, top_n=50, ir_pos=True)
    add("high252_n20_top50_ma200", mode="high", high_window=252, lookback=126, n_hold=20, top_n=50, filter="ma")
    add("high252_n15_score", mode="high", high_window=252, lookback=126, n_hold=15, weighting="score", max_weight=0.15)
    add("mom120s10_quarterly", freq="Q")
    add("riskadj180_quarterly_top50", mode="riskadj", lookback=180, top_n=50, freq="Q")
    add("blend_quarterly_n15", mode="blend", freq="Q", n_hold=15, top_n=50)
    add("mom120s10_bimonthly_hyst", freq="BM", n_hold=8, buffer=20, filter="ma", ma_window=100)
    add("hyst_broad_n20_b40_top50", n_hold=20, top_n=50, buffer=40, filter="ma", ma_window=100)
    add("broadscore_n30_top50_score", n_hold=30, top_n=50, weighting="score", max_weight=0.10)
    add("riskadj180_top50_score_c15", mode="riskadj", lookback=180, top_n=50, weighting="score", max_weight=0.15)
    add("mom120s10_top15_n8", top_n=15, n_hold=8)
    add("mom120s0_top50_n20", lookback=120, skip=0, n_hold=20, top_n=50)
    # J v3: focus broad/long/no-skip winners + liquidity weighting + hysteresis broad
    for L in (90, 150, 180):
        add(f"mom{L}s0_top50_n20", lookback=L, skip=0, n_hold=20, top_n=50)
    add("mom120s0_top50_n25", lookback=120, skip=0, n_hold=25, top_n=50)
    add("mom120s0_top50_n30", lookback=120, skip=0, n_hold=30, top_n=50)
    add("mom120s0_top50_n20_ma200", lookback=120, skip=0, n_hold=20, top_n=50, filter="ma")
    add("mom120s0_top50_n20_invvol", lookback=120, skip=0, n_hold=20, top_n=50, weighting="inv_vol")
    add("mom120s0_top50_n20_adtv", lookback=120, skip=0, n_hold=20, top_n=50, weighting="adtv", max_weight=0.25)
    add("mom120s0_top50_n20_sqrtadtv", lookback=120, skip=0, n_hold=20, top_n=50, weighting="sqrt_adtv", max_weight=0.20)
    add("mom120s0_top50_n20_score", lookback=120, skip=0, n_hold=20, top_n=50, weighting="score")
    add("mom180s0_top50_n20_adtv", lookback=180, skip=0, n_hold=20, top_n=50, weighting="adtv", max_weight=0.25)
    add("mom252s0_top50_n20_adtv", lookback=252, skip=0, n_hold=20, top_n=50, weighting="adtv", max_weight=0.25)
    add("blend_n25_top50_adtv", mode="blend", n_hold=25, top_n=50, weighting="adtv", max_weight=0.25)
    add("blend_n20_top50_sqrtadtv", mode="blend", n_hold=20, top_n=50, weighting="sqrt_adtv")
    add("blend_n20_top50_ma200", mode="blend", n_hold=20, top_n=50, filter="ma")
    add("blend_n20_top50_both252", mode="blend", n_hold=20, top_n=50, filter="both", filter_mom_lookback=252, filter_mom_skip=0)
    add("blend_quarterly_n20_top50", mode="blend", freq="Q", n_hold=20, top_n=50)
    add("mom120s0_quarterly_n20_top50", lookback=120, skip=0, freq="Q", n_hold=20, top_n=50)
    add("riskadj180s0_top50_n20", mode="riskadj", lookback=180, skip=0, n_hold=20, top_n=50)
    add("riskadj252s0_top50_n20", mode="riskadj", lookback=252, skip=0, n_hold=20, top_n=50)
    add("riskadj120s0_top50_n20_adtv", mode="riskadj", lookback=120, skip=0, n_hold=20, top_n=50, weighting="adtv", max_weight=0.25)
    add("maratio200_n25_top50_adtv", mode="maratio", lookback=200, n_hold=25, top_n=50, weighting="adtv", max_weight=0.25)
    add("high252_n25_top50_ma200_adtv", mode="high", high_window=252, lookback=126, n_hold=25, top_n=50, filter="ma", weighting="adtv", max_weight=0.25)
    add("hyst_mom120s0_n20_b35_top50", lookback=120, skip=0, n_hold=20, top_n=50, buffer=35)
    add("hyst_blend_n20_b35_top50", mode="blend", n_hold=20, top_n=50, buffer=35)
    add("hyst_mom120s0_n20_b35_ma200", lookback=120, skip=0, n_hold=20, top_n=50, buffer=35, filter="ma")
    add("all50_riskadj_score_c10", mode="riskadj", lookback=180, skip=0, n_hold=50, top_n=50, weighting="score", max_weight=0.10)
    add("all50_blend_score_c10", mode="blend", n_hold=50, top_n=50, weighting="score", max_weight=0.10)
    # K v4: fixed-slot cash filters, ultra-long horizon, vol/dd/limit exclusions, high+mom
    add("mom120s0_n20_ma200_fixed", lookback=120, skip=0, n_hold=20, top_n=50, filter="ma", fixed_slot=True)
    add("blend_n20_ma200_fixed", mode="blend", n_hold=20, top_n=50, filter="ma", fixed_slot=True)
    add("mom252s0_n20_ma200_fixed", lookback=252, skip=0, n_hold=20, top_n=50, filter="ma", fixed_slot=True)
    add("maratio200_n20_fixed", mode="maratio", lookback=200, n_hold=20, top_n=50, filter="ma", fixed_slot=True)
    add("high252_n20_ma200_fixed", mode="high", high_window=252, lookback=126, n_hold=20, top_n=50, filter="ma", fixed_slot=True)
    add("mom120s0_both_fixed", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("mom375s0_n20_top50", lookback=375, skip=0, n_hold=20, top_n=50, min_hist=250)
    add("mom375s21_n20_top50", lookback=375, skip=21, n_hold=20, top_n=50, min_hist=250)
    add("mom500s0_n20_top50", lookback=500, skip=0, n_hold=20, top_n=50, min_hist=300)
    add("sortino180s0_n20_top50", mode="sortino", lookback=180, skip=0, n_hold=20, top_n=50)
    add("ir180s0_n20_top50", mode="ir", lookback=180, skip=0, n_hold=20, top_n=50)
    add("blendrisk_s0_n20_top50", mode="blend_risk", lookback=180, skip=0, n_hold=20, top_n=50,
        blend_windows=[[120, 0], [252, 0]])
    add("highmom_n20_top50", mode="highmom", n_hold=20, top_n=50)
    add("highmom_n20_top50_ma200", mode="highmom", n_hold=20, top_n=50, filter="ma")
    add("mom120s0_n20_volexcl70", lookback=120, skip=0, n_hold=20, top_n=50, vol_excl_pct=0.7)
    add("mom120s0_n20_dd50", lookback=120, skip=0, n_hold=20, top_n=50, dd_min=0.5)
    add("mom120s0_n20_excllimit", lookback=120, skip=0, n_hold=20, top_n=50, excl_limitup=True)
    add("blend_n20_excllimit_ma200fixed", mode="blend", n_hold=20, top_n=50, filter="ma", fixed_slot=True, excl_limitup=True)
    # L v5: fixed-slot combos + neighbors of v4 winners
    add("mom120s0_both_fixed_excllimit", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True, excl_limitup=True)
    add("mom120s0_ma200_fixed_excllimit", lookback=120, skip=0, n_hold=20, top_n=50, filter="ma", fixed_slot=True, excl_limitup=True)
    add("mom150s0_both_fixed", lookback=150, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("mom180s0_both_fixed", lookback=180, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("mom120s5_both_fixed", lookback=120, skip=5, n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("mom120s0_both_fixed_n15", lookback=120, skip=0, n_hold=15, top_n=50, filter="both", fixed_slot=True)
    add("mom120s0_both_fixed_n25", lookback=120, skip=0, n_hold=25, top_n=50, filter="both", fixed_slot=True)
    add("blend_both_fixed", mode="blend", n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("high252_both_fixed", mode="high", high_window=252, lookback=126, n_hold=20, top_n=50, filter="both", fixed_slot=True)
    add("mom120s0_both_fixed_invvol", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True, weighting="inv_vol")
    add("mom120s0_both_fixed_score", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True, weighting="score")
    add("mom120s0_both_fixed_dd50", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True, dd_min=0.5)
    add("mom120s0_both_fixed_hyst20", lookback=120, skip=0, n_hold=20, top_n=50, filter="both", fixed_slot=True, buffer=30)
    add("mom120s0_ma150_fixed", lookback=120, skip=0, n_hold=20, top_n=50, filter="ma", ma_window=150, fixed_slot=True)
    # H C2-like reference (short momentum, no skip, broad)
    add("c2like_mom20_n20_top50_invvol", lookback=20, skip=0, n_hold=20, top_n=50,
        weighting="inv_vol", vol_window=20, min_hist=15)
    return cfgs


def main():
    scr = Screen()
    rows = []
    for cfg in configs():
        nav, to = scr.run_config(cfg)
        cagr, sharpe, mdd, turnover, worst, yrs = scr.metrics(nav, to)
        rows.append({
            "name": cfg["name"], "params_json": json.dumps(cfg, sort_keys=True),
            "cagr": round(cagr, 6), "sharpe": round(sharpe, 4), "mdd": round(mdd, 6),
            "turnover": round(turnover, 4), "worst_year": round(worst, 6),
            "beats_market_9.73": cagr > 0.0973, "beats_funds_15.56": cagr > 0.1556,
            "label": "SCREENED",
            **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())},
        })
        print(f"{cfg['name']:42s} CAGR {cagr*100:7.2f}% Sh {sharpe:5.2f} MDD {mdd*100:6.1f}% TO {turnover:4.2f} worst {worst*100:6.1f}%")
    df = pd.DataFrame(rows).sort_values("cagr", ascending=False)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, sep="\t", index=False, encoding="utf-8")
    print(f"\nwrote {OUT} rows={len(df)}")
    print(df.head(15)[["name", "cagr", "sharpe", "mdd", "turnover", "worst_year"]].to_string(index=False))
    print("beats funds:", int(df["beats_funds_15.56"].sum()), " beats market:", int(df["beats_market_9.73"].sum()))


if __name__ == "__main__":
    main()
