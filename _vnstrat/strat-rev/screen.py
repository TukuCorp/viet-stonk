"""Stage 1 fast in-memory screen: mean reversion / pullbacks / volume flow (strat-rev).

Loads bars_daily + adj_factors strictly <= 2024-12-31 ONCE from Store(Path("data"))
at a PIT view fixed on 2024-12-31, resolves source precedence exactly as
vnq.market (vietstock > cafef_delisted > cafef > vndirect), builds final-factor
adjusted prices, precomputes feature matrices, then screens configurations with
a daily-return portfolio engine approximating the exact simulator:
first-trading-day-of-month/week signals, T+2-trading-day fills at the close,
buy cost 0.20% / sell cost 0.30% of target-weight change (~0.50% round trip).

SCREENED numbers only: no 100-share lots, no locked bands, no 10% ADTV cap.
Rolling features use 80% min_periods (halted days are NaN rows; 100% would
black out tickers for a full window - bug found/fixed in strat-mom lane).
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
OUT = ROOT / "_vnstrat" / "strat-rev" / "screen_results.tsv"
START = date(2016, 1, 1)
END = date(2024, 12, 31)
EXCLUDE = {"VNINDEX", "E1VFVN30"}
SOURCE_RANK = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
BUY_COST = 0.0020
SELL_COST = 0.0030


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
    volm = piv("volume"); val = piv("value_vnd").fillna(close * volm)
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
    return close * adjcum, high * adjcum, low * adjcum, close, volm, val, exch, bars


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


def mp(window, frac=0.8, floor=10):
    return max(floor, int(round(frac * window)))


class Screen:
    def __init__(self):
        ac, ah, al, rawc, volm, val, exch, bars = load_panels()
        tickers = [t for t in ac.columns if t not in EXCLUDE]
        self.adj_close = ac.reindex(columns=tickers)
        self.adj_high = ah.reindex(columns=tickers)
        self.adj_low = al.reindex(columns=tickers)
        self.raw_close = rawc.reindex(columns=tickers)
        self.volume = volm.reindex(columns=tickers)
        self.value = val.reindex(columns=tickers)
        self.exch = exch
        self.bars = bars
        self.dates = list(self.adj_close.index)
        self.tickers = tickers
        self.tidx = {t: i for i, t in enumerate(tickers)}
        self.rets = self.adj_close.pct_change(fill_method=None)
        self.raw_rets = self.raw_close.pct_change(fill_method=None)
        self.counts = self.adj_close.notna().cumsum()
        self.R = np.nan_to_num(self.rets.to_numpy(dtype=float), nan=0.0)
        # ---- feature matrices ----
        F = {}
        for L in (5, 10, 20, 60, 90, 126, 180, 252):
            F[f"ret{L}"] = self.adj_close.pct_change(L, fill_method=None)
        for W in (20, 50, 100, 200):
            F[f"ma{W}"] = self.adj_close.rolling(W, min_periods=mp(W, 0.8, 15)).mean()
        F["dist20"] = self.adj_close / F["ma20"] - 1.0
        for W in (5, 14):
            gains = self.rets.clip(lower=0.0)
            losses = -self.rets.clip(upper=0.0)
            ag = gains.rolling(W, min_periods=mp(W, 0.8, 4)).mean()
            al_ = losses.rolling(W, min_periods=mp(W, 0.8, 4)).mean()
            rs = ag / al_.replace(0.0, np.nan)
            F[f"rsi{W}"] = 100.0 - 100.0 / (1.0 + rs)
            F[f"rsi{W}"] = F[f"rsi{W}"].where(al_ > 0, 100.0)
        F["dd60"] = self.adj_close / self.adj_high.rolling(60, min_periods=mp(60, 0.8, 40)).max() - 1.0
        F["dd252"] = self.adj_close / self.adj_high.rolling(252, min_periods=mp(252, 0.8, 150)).max() - 1.0
        F["prox60"] = self.adj_close / self.adj_high.rolling(60, min_periods=mp(60, 0.8, 40)).max()
        for W in (20, 60, 120):
            F[f"vol{W}"] = self.rets.rolling(W, min_periods=mp(W)).std()
            F[f"adtv{W}"] = self.value.rolling(W, min_periods=mp(W)).mean()
            F[f"adtvv{W}"] = self.volume.rolling(W, min_periods=mp(W)).mean()
        F["volratio20_120"] = F["vol20"] / F["vol120"].replace(0.0, np.nan)
        F["relval20_120"] = F["adtv20"] / F["adtv120"].replace(0.0, np.nan)
        F["relval20_60"] = F["adtv20"] / F["adtv60"].replace(0.0, np.nan)
        F["relvol20_120"] = F["adtvv20"] / F["adtvv120"].replace(0.0, np.nan)
        # ATR ratio (adjusted TR)
        pc = self.adj_close.shift(1)
        tr = pd.DataFrame(
            np.maximum(np.maximum((self.adj_high - self.adj_low).to_numpy(dtype=float),
                                  (self.adj_high - pc).abs().to_numpy(dtype=float)),
                       (self.adj_low - pc).abs().to_numpy(dtype=float)),
            index=self.adj_close.index, columns=self.tickers)
        atr10 = tr.rolling(10, min_periods=mp(10, 0.8, 7)).mean()
        atr60 = tr.rolling(60, min_periods=mp(60)).mean()
        F["atrratio10_60"] = atr10 / atr60.replace(0.0, np.nan)
        # up/down volume ratio (20d)
        up = self.volume.where(self.rets > 0, 0.0).rolling(20, min_periods=mp(20)).sum()
        dn = self.volume.where(self.rets < 0, 0.0).rolling(20, min_periods=mp(20)).sum()
        F["updown20"] = np.log((up + 1.0) / (dn + 1.0))
        # OBV trend normalized by 20d volume sum
        signed = np.sign(self.rets.fillna(0.0)) * self.volume.fillna(0.0)
        signed = signed.where(self.rets.notna(), 0.0)
        obv = signed.cumsum()
        volsum20 = self.volume.rolling(20, min_periods=mp(20)).sum()
        F["obv20"] = (obv - obv.shift(20)) / volsum20.replace(0.0, np.nan)
        # volume-weighted momentum 20d/60d
        for W in (20, 60):
            num = (self.rets * self.value).rolling(W, min_periods=mp(W)).sum()
            den = self.value.rolling(W, min_periods=mp(W)).sum()
            F[f"vwmom{W}"] = num / den.replace(0.0, np.nan)
        # Amihud illiquidity + improvement ratio
        ami = self.rets.abs() / (self.value / 1e9).replace(0.0, np.nan)
        F["amihud20"] = ami.rolling(20, min_periods=mp(20)).mean()
        F["amihud60"] = ami.rolling(60, min_periods=mp(60)).mean()
        F["amihud_imp"] = F["amihud20"] / F["amihud60"].replace(0.0, np.nan)  # <1 = improving
        # ADTV60 rank per row (1 = most liquid)
        F["adtv60_rank"] = F["adtv60"].rank(axis=1, ascending=False, method="first")
        self.F = F
        self._uni_cache: dict = {}
        self._sig_cache: dict = {}

    # ---- universe / signal calendar (cached) ----
    def universe_at(self, row: int, top_n: int) -> list[str]:
        key = (row, top_n)
        if key in self._uni_cache:
            return self._uni_cache[key]
        on = self.dates[row]
        lo = on.fromordinal(on.toordinal() - 60)
        sub = self.value[(self.value.index > lo) & (self.value.index <= on)]
        sub = sub[[c for c in sub.columns if self.exch.get(c, "") in ("HOSE", "HNX")]]
        sub = sub.where(sub > 0)
        meanv = sub.mean(skipna=True)
        meanv = meanv[meanv > 0]
        meanv = pd.Series({t: meanv[t] for t in sorted(meanv.index, key=lambda t: (-meanv[t], t))})
        out = [t for t in meanv.index[:top_n] if self.exch.get(t, "") in ("HOSE", "HNX")]
        self._uni_cache[key] = out
        return out

    def signal_dates(self, freq: str) -> list[int]:
        if freq in self._sig_cache:
            return self._sig_cache[freq]
        rows = [i for i, d in enumerate(self.dates) if START <= d <= END]
        out = []; seen = set()
        for i in rows:
            d = self.dates[i]
            key = d.isocalendar()[:2] if freq == "W" else (d.year, d.month)
            if key not in seen:
                seen.add(key); out.append(i)
        self._sig_cache[freq] = out
        return out

    def _row(self, feat, row, idx):
        return self.F[feat].iloc[row].reindex(idx)

    def _rankpct(self, s: pd.Series, invert=False):
        v = (-s if invert else s)
        return v.rank(pct=True, method="average")

    def scores_at(self, cfg, row, uni):
        mode = cfg["mode"]
        idx = pd.Index(uni)
        if mode == "pullback":
            kind = cfg.get("score_kind", "ret10")
            if kind.startswith("ret"):
                sc = -self._row(f"ret{kind[3:]}", row, idx)
            elif kind.startswith("rsi"):
                sc = -self._row(f"rsi{kind[3:]}", row, idx)
            elif kind == "dist20":
                sc = -self._row("dist20", row, idx)
            elif kind in ("dd60", "dd252"):
                sc = -self._row(kind, row, idx)
            else:
                raise ValueError(kind)
        elif mode == "pullback_blend":
            a = self._rankpct(self._row("ret10", row, idx), invert=True)
            b = self._rankpct(self._row("rsi14", row, idx), invert=True)
            c = self._rankpct(self._row("ret126", row, idx))
            sc = 0.4 * a + 0.3 * b + 0.3 * c
        elif mode == "pullback_vol":
            a = self._rankpct(self._row("ret10", row, idx), invert=True)
            b = self._rankpct(self._row("relval20_120", row, idx))
            sc = 0.6 * a + 0.4 * b
        elif mode == "relvol":
            sc = self._row(cfg.get("rel_feat", "relval20_120"), row, idx)
        elif mode == "relvol_mom":
            sc = 0.5 * self._rankpct(self._row("relval20_120", row, idx)) + 0.5 * self._rankpct(self._row("ret20", row, idx))
        elif mode == "liqmom126":
            sc = 0.5 * self._rankpct(self._row("relval20_60", row, idx)) + 0.5 * self._rankpct(self._row("ret126", row, idx))
        elif mode == "vwmom":
            sc = self._row(f"vwmom{cfg.get('vw_window', 20)}", row, idx)
        elif mode == "updown":
            sc = self._row("updown20", row, idx)
        elif mode == "obv":
            sc = self._row("obv20", row, idx)
        elif mode == "obv_mom":
            sc = 0.5 * self._rankpct(self._row("obv20", row, idx)) + 0.5 * self._rankpct(self._row("ret60", row, idx))
        elif mode == "accum":
            parts = [self._rankpct(self._row("relval20_120", row, idx)),
                     self._rankpct(self._row("updown20", row, idx)),
                     self._rankpct(self._row("ret20", row, idx))]
            sc = pd.concat(parts, axis=1).mean(axis=1)
        elif mode == "mom":
            mw = cfg.get("mom_window", 126); sk = cfg.get("mom_skip", 0)
            feat = self.F[f"ret{mw}"].shift(sk) if sk else self.F[f"ret{mw}"]
            sc = feat.iloc[row].reindex(idx)
        elif mode == "mom_pull":
            mw = cfg.get("mom_window", 126); sk = cfg.get("mom_skip", 0)
            feat = self.F[f"ret{mw}"].shift(sk) if sk else self.F[f"ret{mw}"]
            momw = float(cfg.get("mom_w", 0.7))
            sw = cfg.get("short_window", 10)
            sc = momw * self._rankpct(feat.iloc[row].reindex(idx)) + (1 - momw) * self._rankpct(self._row(f"ret{sw}", row, idx), invert=True)
            if cfg.get("vol_w"):
                vw = float(cfg["vol_w"])
                sc = (1 - vw) * sc + vw * self._rankpct(self._row("relval20_120", row, idx))
        elif mode == "amihud_imp":
            sc = -self._row("amihud_imp", row, idx)
        elif mode == "amihud_mom":
            aw = float(cfg.get("ami_w", 0.5))
            sc = aw * self._rankpct(-self._row("amihud_imp", row, idx)) + (1 - aw) * self._rankpct(self._row("ret126", row, idx))
        elif mode == "liq_imp_mom":
            sc = 0.5 * self._rankpct(self._row("relval20_60", row, idx)) + 0.5 * self._rankpct(self._row("ret126", row, idx))
        elif mode == "squeeze":
            feat = cfg.get("sq_feat", "volratio20_120")
            sc = -self._row(feat, row, idx)
        elif mode == "squeeze_break":
            feat = cfg.get("sq_feat", "volratio20_120")
            sc = 0.5 * self._rankpct(-self._row(feat, row, idx)) + 0.5 * self._rankpct(self._row("prox60", row, idx))
        elif mode == "squeeze_relvol":
            feat = cfg.get("sq_feat", "atrratio10_60")
            sc = 0.5 * self._rankpct(-self._row(feat, row, idx)) + 0.5 * self._rankpct(self._row("relval20_120", row, idx))
        else:
            raise ValueError(mode)
        sc = sc.reindex(idx)
        # eligibility
        need = cfg.get("min_hist", 100)
        cnt = self.counts.iloc[row].reindex(idx)
        sc = sc.where(cnt >= need)
        # trend filter
        trend = cfg.get("trend", "none")
        close = self.adj_close.iloc[row].reindex(idx)
        if trend == "ma200":
            sc = sc.where(close > self._row("ma200", row, idx))
        elif trend == "ma100":
            sc = sc.where(close > self._row("ma100", row, idx))
        elif trend == "ma50":
            sc = sc.where(close > self._row("ma50", row, idx))
        elif trend == "mom126pos":
            sc = sc.where(self._row("ret126", row, idx) > 0)
        elif trend == "mom252pos":
            sc = sc.where(self._row("ret252", row, idx) > 0)
        elif trend == "ma100_mom126":
            sc = sc.where(close > self._row("ma100", row, idx))
            sc = sc.where(self._row("ret126", row, idx) > 0)
        elif trend != "none":
            raise ValueError(trend)
        # knife guards
        if cfg.get("min_ret20") is not None:
            sc = sc.where(self._row("ret20", row, idx) > float(cfg["min_ret20"]))
        if cfg.get("min_ret5") is not None:
            sc = sc.where(self._row("ret5", row, idx) > float(cfg["min_ret5"]))
        if cfg.get("min_dd252") is not None:
            sc = sc.where(self._row("dd252", row, idx) > float(cfg["min_dd252"]))
        if cfg.get("ret20_pos"):
            sc = sc.where(self._row("ret20", row, idx) > 0)
        if cfg.get("relval_min") is not None:
            sc = sc.where(self._row("relval20_120", row, idx) >= float(cfg["relval_min"]))
        if cfg.get("excl_limitdown"):
            rr = self.raw_rets.iloc[row].reindex(idx)
            lim = pd.Series({t: (-0.099 if self.exch.get(t) == "HNX" else -0.069) for t in idx})
            sc = sc.where(rr > lim)
        if cfg.get("excl_limitup"):
            rr = self.raw_rets.iloc[row].reindex(idx)
            lim = pd.Series({t: (0.099 if self.exch.get(t) == "HNX" else 0.069) for t in idx})
            sc = sc.where(rr < lim)
        return sc.dropna()

    def run_config(self, cfg):
        sig = self.signal_dates(cfg.get("freq", "M"))
        n = len(self.tickers)
        held: list[str] = []
        fills = []
        top_n = cfg.get("top_n", 50)
        slice_lo = cfg.get("slice_lo", 0)
        for srow in sig:
            frow = srow + 2
            if frow >= len(self.dates):
                continue
            uni_full = self.universe_at(srow, top_n)
            slice_hi = cfg.get("slice_hi")
            uni = uni_full[slice_lo:slice_hi] if (slice_lo or slice_hi) else uni_full
            sc = self.scores_at(cfg, srow, uni)
            if len(sc) == 0:
                fills.append((frow, np.zeros(n))); held = []
                continue
            ranked = [t for t, _ in sorted(sc.items(), key=lambda kv: (-kv[1], kv[0]))]
            nh = cfg.get("n_hold", 20); buf = cfg.get("buffer", 0)
            selected: list[str] = []
            if buf and held:
                rank = {t: i + 1 for i, t in enumerate(ranked)}
                selected = [t for t in held if rank.get(t, 10**9) <= buf][:nh]
            for t in ranked:
                if len(selected) >= nh:
                    break
                if t not in selected:
                    selected.append(t)
            selected = selected[:nh]
            cap = cfg.get("max_weight", 0.20)
            raw = np.ones(len(selected))
            wt = capped(raw, cap) if selected else np.array([])
            if cfg.get("fixed_slot") and selected:
                wt = np.array([min(cap, 1.0 / max(nh, 1))] * len(selected), dtype=float)
            w = np.zeros(n)
            for t, wi in zip(selected, wt):
                w[self.tidx[t]] = wi
            held = [t for t in selected if w[self.tidx[t]] > 0]
            fills.append((frow, w.copy()))
        start_row = next(i for i, d in enumerate(self.dates) if d >= START)
        port = np.zeros(len(self.dates))
        turnover_sum = 0.0
        cost_by_row = {}
        pw = np.zeros(n)
        for frow, tw in sorted(fills):
            buys = float(np.clip(tw - pw, 0, None).sum()); sells = float(np.clip(pw - tw, 0, None).sum())
            cost_by_row[frow] = cost_by_row.get(frow, 0.0) + buys * BUY_COST + sells * SELL_COST
            turnover_sum += 0.5 * float(np.abs(tw - pw).sum())
            pw = tw
        cur_w = np.zeros(n)
        fill_map = {}
        for frow, tw in fills:
            fill_map.setdefault(frow, []).append(tw)
        for r in range(start_row + 1, len(self.dates)):
            port[r] = float(self.R[r] @ cur_w)
            if r in fill_map:
                for tw in fill_map[r]:
                    cur_w = tw
                port[r] -= cost_by_row.get(r, 0.0)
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
        sub1 = nav[[d.year <= 2019 for d in nav.index]]
        sub2 = nav[[d.year >= 2020 for d in nav.index]]
        def subcagr(sub):
            if len(sub) < 2 or sub.iloc[0] <= 0:
                return 0.0
            yy = max((sub.index[-1] - sub.index[0]).days, 1) / 365.25
            return float((sub.iloc[-1] / sub.iloc[0]) ** (1.0 / yy) - 1.0)
        return cagr, sharpe, mdd, turnover_sum / years, worst, yrs, subcagr(sub1), subcagr(sub2)


def configs():
    cfgs = []
    def add(name, family, **kw):
        base = dict(mode="pullback", score_kind="ret10", trend="ma200", n_hold=20,
                    top_n=50, freq="M", buffer=0, fixed_slot=False, min_hist=120)
        base.update(kw); base["name"] = name; base["family"] = family; cfgs.append(base)
    KNIFE = dict(min_ret20=-0.35, min_ret5=-0.25, min_dd252=-0.45)
    # a. Pullback-in-uptrend
    add("pb_ret10_ma200_n20", "a_pullback")
    add("pb_ret10_ma200_n10", "a_pullback", n_hold=10)
    add("pb_ret5_ma200_n20", "a_pullback", score_kind="ret5")
    add("pb_ret20_ma100_n20", "a_pullback", score_kind="ret20", trend="ma100")
    add("pb_ret10_ma100_n20", "a_pullback", trend="ma100")
    add("pb_ret10_mom126_n20", "a_pullback", trend="mom126pos")
    add("pb_rsi14_ma200_n20", "a_pullback", score_kind="rsi14")
    add("pb_rsi5_ma200_n20", "a_pullback", score_kind="rsi5")
    add("pb_dist20_ma200_n20", "a_pullback", score_kind="dist20")
    add("pb_dd60_ma200_n20", "a_pullback", score_kind="dd60")
    add("pb_ret10_ma200_n20_knife", "a_pullback", **KNIFE)
    add("pb_ret10_ma200_n20_fixed", "a_pullback", fixed_slot=True)
    add("pb_blend_ma200_n20", "a_pullback", mode="pullback_blend")
    add("pb_ret10_ma200_n20_buf30", "a_pullback", buffer=30)
    add("pb_vol_ma200_n20", "a_pullback", mode="pullback_vol", **KNIFE)
    add("pb_ret10_ma200_weekly_n20", "a_pullback", freq="W")
    add("pb_ret5_ma100_weekly_n15_buf25", "a_pullback", score_kind="ret5", trend="ma100",
        freq="W", n_hold=15, buffer=25)
    add("pb_ret10_ma200_n20_knife_exclld", "a_pullback", excl_limitdown=True, **KNIFE)
    add("pb_ret10_ma100_mom126_n20", "a_pullback", trend="ma100_mom126")
    # b. Pure short-term reversal (no trend filter)
    add("rev_ret5_W_n20", "b_reversal", trend="none", score_kind="ret5", freq="W")
    add("rev_ret5_M_n20", "b_reversal", trend="none", score_kind="ret5")
    add("rev_ret10_M_n20", "b_reversal", trend="none", score_kind="ret10")
    add("rev_ret20_M_n20", "b_reversal", trend="none", score_kind="ret20")
    add("rev_ret10_W_n20_buf30", "b_reversal", trend="none", score_kind="ret10", freq="W", buffer=30)
    add("rev_ret60_M_n20", "b_reversal", trend="none", score_kind="ret60")
    add("rev_rsi14_M_n20", "b_reversal", trend="none", score_kind="rsi14")
    add("rev_ret10_M_n20_knife", "b_reversal", trend="none", score_kind="ret10", **KNIFE)
    # c. Volume & liquidity surge / accumulation
    add("vol_relval_n20_pos20", "c_volume", mode="relvol", trend="none", ret20_pos=True)
    add("vol_relval_n20_ma100", "c_volume", mode="relvol", trend="ma100")
    add("vol_relval_mom20_n20", "c_volume", mode="relvol_mom", trend="none")
    add("vol_vwmom20_n20", "c_volume", mode="vwmom", trend="none")
    add("vol_vwmom20_n20_ma100", "c_volume", mode="vwmom", trend="ma100")
    add("vol_updown_n20", "c_volume", mode="updown", trend="none")
    add("vol_obv_n20", "c_volume", mode="obv", trend="none")
    add("vol_obv_mom60_n20", "c_volume", mode="obv_mom", trend="none")
    add("vol_accum_n20", "c_volume", mode="accum", trend="none", ret20_pos=True)
    add("vol_relmom126_n20", "c_volume", mode="liqmom126", trend="none")
    add("vol_relvolfeat_n20", "c_volume", mode="relvol", trend="none",
        rel_feat="relvol20_120", ret20_pos=True)
    # d. Amihud / mid-cap liquidity hybrid (slice ranks 15-50 of top50)
    add("mid_pullback_ret10_n15", "d_midcap", trend="ma100", slice_lo=14, n_hold=15,
        score_kind="ret10", **KNIFE)
    add("mid_mom126_n15", "d_midcap", mode="mom", mom_window=126, trend="none",
        slice_lo=14, n_hold=15)
    add("mid_relval_n15", "d_midcap", mode="relvol", trend="none", slice_lo=14, n_hold=15,
        ret20_pos=True)
    add("mid_liqmom_n15", "d_midcap", mode="liq_imp_mom", trend="none", slice_lo=14, n_hold=15)
    add("mid_amihudimp_n15", "d_midcap", mode="amihud_imp", trend="none", slice_lo=14, n_hold=15)
    add("mid_amihud_mom_n15", "d_midcap", mode="amihud_mom", trend="none", slice_lo=14, n_hold=15)
    add("ami_imp_top50_n20", "d_midcap", mode="amihud_imp", trend="mom126pos")
    add("mid_pb_blend_n15", "d_midcap", mode="pullback_blend", trend="ma100", slice_lo=14, n_hold=15)
    # e. Volatility compression / squeeze
    add("sq_volratio_ma100_n20", "e_squeeze", mode="squeeze", trend="ma100")
    add("sq_atrratio_ma200_n20", "e_squeeze", mode="squeeze", trend="ma200", sq_feat="atrratio10_60")
    add("sq_break_n20", "e_squeeze", mode="squeeze_break", trend="ma100")
    add("sq_relvol_n20", "e_squeeze", mode="squeeze_relvol", trend="ma100")
    add("sq_volratio_notrend_n20", "e_squeeze", mode="squeeze", trend="none")
    add("sq_break_atr_n20", "e_squeeze", mode="squeeze_break", trend="ma100", sq_feat="atrratio10_60")
    return cfgs


def main():
    scr = Screen()
    print(f"tickers={len(scr.tickers)} dates={scr.dates[0]}..{scr.dates[-1]}", flush=True)
    rows = []
    for cfg in configs():
        nav, to = scr.run_config(cfg)
        cagr, sharpe, mdd, turnover, worst, yrs, c1, c2 = scr.metrics(nav, to)
        rows.append({
            "name": cfg["name"], "family": cfg["family"],
            "params_json": json.dumps(cfg, sort_keys=True),
            "cagr": round(cagr, 6), "sharpe": round(sharpe, 4), "mdd": round(mdd, 6),
            "turnover": round(turnover, 4), "worst_year": round(worst, 6),
            "cagr_2016_2019": round(c1, 6), "cagr_2020_2024": round(c2, 6),
            "beats_market_9.73": cagr > 0.0973, "beats_funds_15.56": cagr > 0.1556,
            "label": "SCREENED",
            **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())},
        })
        print(f"{cfg['name']:38s} CAGR {cagr*100:7.2f}% Sh {sharpe:5.2f} MDD {mdd*100:6.1f}% TO {turnover:4.2f}", flush=True)
    df = pd.DataFrame(rows).sort_values("cagr", ascending=False)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, sep="\t", index=False, encoding="utf-8")
    print(f"\nwrote {OUT} rows={len(df)}")
    print(df.head(15)[["name", "family", "cagr", "sharpe", "mdd", "turnover"]].to_string(index=False))
    print("beats funds:", int(df["beats_funds_15.56"].sum()), " beats market:", int(df["beats_market_9.73"].sum()))


if __name__ == "__main__":
    main()
