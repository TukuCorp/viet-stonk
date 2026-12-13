"""Stage 1 fast in-memory screening for strat-regime (<=2024-12-31 only).

Loads bars_daily + adj_factors ONCE from Store(Path('data')) PIT view at
2024-12-31, date-filtered <=2024-12-31. No data >=2025-01-01 is touched.
Replicates T+2 fill lag and ~0.30% one-way cost on traded weight; ignores
lot/band/ADTV-cap frictions (exact engine handles those in Stage 2).
Output: _vnstrat/strat-regime/screen_results.tsv (UTF-8).
"""
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from vnq.store import Store  # noqa: E402

OUT = ROOT / "_vnstrat" / "strat-regime" / "screen_results.tsv"
START = date(2016, 1, 1)
END = date(2024, 12, 31)
ICT = timezone(timedelta(hours=7), "ICT")
ONEWAY_COST = 0.0030  # buy 0.15% + half-spread ~0.10-0.15%; sells add 0.10% tax

store = Store(ROOT / "data")
view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
bars = view.read("bars_daily", start=date(2015, 1, 1), end=END)
adj = view.read("adj_factors")
assert bars is not None and len(bars) > 0
bars = bars.copy()
bars["ticker"] = bars["ticker"].astype(str).str.upper()
bars["date"] = pd.to_datetime(bars["date"]).dt.normalize()
assert bars["date"].max() <= pd.Timestamp(END), bars["date"].max()
# precedence dedupe (mirrors vnq.market): vietstock > cafef_delisted > cafef > vndirect
rank = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
bars["_r"] = bars["source"].astype(str).str.lower().map(rank).fillna(4).astype(int) if "source" in bars else 4
bars = bars.sort_values("_r", kind="stable").drop_duplicates(["ticker", "date"], keep="first")

dates = pd.Index(sorted(bars["date"].unique()))
all_tickers = sorted(bars["ticker"].unique())
def pivot(col):
    p = bars.pivot(index="date", columns="ticker", values=col).reindex(index=dates)
    return p

close = pivot("close").apply(pd.to_numeric, errors="coerce")
value = pivot("value_vnd").apply(pd.to_numeric, errors="coerce") if "value_vnd" in bars else close * 0
volume = pivot("volume").apply(pd.to_numeric, errors="coerce") if "volume" in bars else close * 0
value = value.fillna(close * volume)

# cumulative PIT adj factor per bar: product of event factors with ex_date > bar date
adj_close = close.copy()
if adj is not None and len(adj):
    adj = adj.copy()
    adj["ticker"] = adj["ticker"].astype(str).str.upper()
    adj["ex_date"] = pd.to_datetime(adj["ex_date"])
    adj = adj[adj["ex_date"] <= pd.Timestamp(END)]
    for tkr, ev in adj.groupby("ticker"):
        if tkr not in adj_close.columns:
            continue
        ev = ev.groupby("ex_date")["adj_factor"].prod().sort_index()  # collapse dup ex_dates
        ex = ev.index.to_numpy()
        fac = ev.to_numpy(dtype=float)
        suffix = np.ones(len(fac) + 1)
        for i in range(len(fac) - 1, -1, -1):
            suffix[i] = suffix[i + 1] * fac[i]
        idx = np.searchsorted(ex, dates.to_numpy(), side="right")
        adj_close[tkr] = close[tkr] * suffix[idx]

VN = "VNINDEX"
stocks = [t for t in all_tickers if t not in (VN, "E1VFVN30")]
P = adj_close[stocks]
rets = P.pct_change(fill_method=None)
vn = close[VN].reindex(dates).ffill()
vn_ret = vn.pct_change()

# ---- rolling features (all use data <= t) ----
# Observation-basis per ticker (dropna, then window over that ticker's own
# trading observations) -- matches how exact Market-based strategies compute
# tail(w) means/momentum. Union-calendar rolling with min_periods=w would
# void a window after any single missing day (2016 MA200 artifact, see report).
def obs_roll(df, w, how="mean"):
    out = pd.DataFrame(index=df.index, columns=df.columns, dtype=float)
    for t in df.columns:
        s = df[t].dropna()
        if how == "mean":
            r = s.rolling(w, min_periods=w).mean()
        elif how == "max":
            r = s.rolling(w, min_periods=w).max()
        elif how == "std":
            r = s.rolling(w, min_periods=w).std()
        out.loc[r.index, t] = r.to_numpy(dtype=float)
    return out

def obs_shift_ratio(df, w_recent, w_far):
    out = pd.DataFrame(index=df.index, columns=df.columns, dtype=float)
    for t in df.columns:
        s = df[t].dropna()
        r = s.shift(w_recent) / s.shift(w_far) - 1.0
        out.loc[r.index, t] = r.to_numpy(dtype=float)
    return out

def obs_mom(df, w):
    out = pd.DataFrame(index=df.index, columns=df.columns, dtype=float)
    for t in df.columns:
        s = df[t].dropna()
        r = s / s.shift(w) - 1.0
        out.loc[r.index, t] = r.to_numpy(dtype=float)
    return out

ma_stock = {w: obs_roll(P, w, "mean") for w in (50, 100, 150, 200)}
_vn_df = pd.DataFrame({VN: vn}, index=dates)
vn_ma = {w: obs_roll(_vn_df, w, "mean")[VN] for w in (50, 100, 150, 200)}
vn_dd = {}
for w in (126, 252):
    _mx = obs_roll(_vn_df, w, "max")[VN]
    vn_dd[w] = vn / _mx - 1.0
_vn_ret_df = pd.DataFrame({VN: vn_ret}, index=dates)
vn_vol = {}
for w in (20, 60):
    _sd = obs_roll(_vn_ret_df, w, "std")[VN]
    vn_vol[w] = _sd * np.sqrt(252)
mom = {w: obs_mom(P, w) for w in (63, 84, 126, 168, 189, 252)}
mom_skip126 = obs_shift_ratio(P, 21, 147)
mom_blend_rank_src = {w: mom[w] for w in (63, 126, 252)}
# vol on compressed (observation-basis) returns per ticker
rets_obs = pd.DataFrame(index=dates, columns=stocks, dtype=float)
for t in stocks:
    s = P[t].dropna()
    r = s.pct_change()
    rets_obs.loc[r.index, t] = r.to_numpy(dtype=float)
def _obs_std(rr, w, minp):
    out = pd.DataFrame(index=rr.index, columns=rr.columns, dtype=float)
    for t in rr.columns:
        s = rr[t].dropna()
        r = s.rolling(w, min_periods=minp).std() * np.sqrt(252)
        out.loc[r.index, t] = r.to_numpy(dtype=float)
    return out
stock_vol60 = _obs_std(rets_obs, 60, 40)
stock_vol20 = _obs_std(rets_obs, 20, 15)
# beta126 vs VNINDEX via rolling sums
def beta126():
    v = vn_ret
    out = {}
    # rolling moments over 126d window ending t (inclusive)
    rv = v.rolling(126, min_periods=80)
    mv = rv.mean(); vv = rv.var(ddof=0)
    for t in stocks:
        r = rets[t]
        mr = r.rolling(126, min_periods=80).mean()
        cov = (r * v).rolling(126, min_periods=80).mean() - mr * mv
        out[t] = cov / vv
    return pd.DataFrame(out, index=dates)
beta = beta126()

adv60 = value[stocks].rolling(60, min_periods=20).mean()

# breadth: fraction of stocks (with valid MA) above own MA / with positive 60d ret
breadth_ma = {}
for w in (50, 100, 200):
    above = (P > ma_stock[w]).astype(float)
    valid = P.notna() & ma_stock[w].notna()
    breadth_ma[w] = above.where(valid).mean(axis=1, skipna=True)
_m60 = obs_mom(P, 60)
pos60 = (_m60 > 0)
valid60 = _m60.notna()
breadth_pos60 = pos60.where(valid60).mean(axis=1, skipna=True)

date_list = list(dates)
idx_of = {d: i for i, d in enumerate(dates)}
is_window = np.array([START <= pd.Timestamp(d).date() <= END for d in dates])
cal_dates = [pd.Timestamp(d) for d in dates if START <= pd.Timestamp(d).date() <= END]
first_win = idx_of[cal_dates[0]]

monthly_sigs = sorted({d.to_period("M") for d in cal_dates})
monthly_idx = [idx_of[min(d for d in cal_dates if d.to_period("M") == p)] for p in monthly_sigs]
weekly_sigs = sorted({d.isocalendar()[:2] for d in cal_dates})
weekly_idx = [idx_of[min(d for d in cal_dates if (d.isocalendar()[0], d.isocalendar()[1]) == p)] for p in weekly_sigs]

def universe_top(i, top_n=50):
    row = adv60.iloc[i].dropna()
    if len(row) == 0:
        return []
    return list(row.sort_values(ascending=False).index[:top_n])

def pick_mom(i, univ, mom_w, n_hold, require_ma=None, require_pos=True, rel=False):
    m = mom[mom_w].iloc[i]
    if rel:
        m = m - (vn.iloc[i] / vn.iloc[i - mom_w] - 1.0 if i >= mom_w else np.nan)
    cand = []
    for t in univ:
        v = m.get(t, np.nan)
        if v is None or not np.isfinite(v):
            continue
        if require_pos and v <= 0:
            continue
        if require_ma is not None:
            mav = ma_stock[require_ma].iloc[i].get(t, np.nan)
            pv = P.iloc[i].get(t, np.nan)
            if not (np.isfinite(mav) and np.isfinite(pv) and pv > mav):
                continue
        cand.append((float(v), t))
    cand.sort(reverse=True)
    return [t for _, t in cand[:n_hold]]

def pick_lowvol(i, univ, n_hold):
    v60 = stock_vol60.iloc[i]; b = beta.iloc[i]
    cand = []
    for t in univ:
        vol = v60.get(t, np.nan); be = b.get(t, np.nan)
        if not np.isfinite(vol):
            continue
        score = vol + (0.10 * abs(be) if np.isfinite(be) else 0.20)
        cand.append((float(score), t))
    cand.sort()
    return [t for _, t in cand[:n_hold]]

def pick_mom_lowvol(i, univ, mom_w, n_hold):
    m = mom[mom_w].iloc[i]; v60 = stock_vol60.iloc[i]
    rows = []
    for t in univ:
        if np.isfinite(m.get(t, np.nan)) and np.isfinite(v60.get(t, np.nan)) and m[t] > 0:
            rows.append((t, float(m[t]), float(v60[t])))
    if not rows:
        return []
    df = pd.DataFrame(rows, columns=["t", "m", "v"])
    df["score"] = 0.7 * df["m"].rank(pct=True) + 0.3 * (-df["v"]).rank(pct=True)
    df = df.sort_values(["score", "m", "t"], ascending=[False, False, True])
    return list(df["t"][:n_hold])

def _pick_from_score(i, univ, score_row, n_hold, req_ma=None, require_pos=True):
    cand = []
    for t in univ:
        v = score_row.get(t, np.nan) if hasattr(score_row, "get") else np.nan
        if v is None or not np.isfinite(v):
            continue
        if require_pos and v <= 0:
            continue
        if req_ma is not None:
            mav = ma_stock[req_ma].iloc[i].get(t, np.nan)
            pv = P.iloc[i].get(t, np.nan)
            if not (np.isfinite(mav) and np.isfinite(pv) and pv > mav):
                continue
        cand.append((float(v), t))
    cand.sort(key=lambda kv: (-kv[0], kv[1]))
    return [t for _, t in cand[:n_hold]]

def _blend_score(i, univ):
    # average pct-rank of mom63/mom126/mom252 over universe
    ranks = []
    for w in (63, 126, 252):
        s = mom[w].iloc[i].reindex(univ)
        ranks.append(s.rank(pct=True))
    return pd.concat(ranks, axis=1).mean(axis=1, skipna=True)

def exposure(i, kind):
    """Return (scalar, is_off) using data <= dates[i]."""
    if kind == "always1":
        return 1.0, False
    if kind.startswith("mao"):  # mao150_30: 1 above MA150 else 0.30
        w, offv = kind[3:].split("_")
        s = 1.0 if vn.iloc[i] > vn_ma[int(w)].iloc[i] else float(offv) / 100.0
        return s, s < 0.99
    if kind == "ma150slope":
        s = 1.0 if (vn.iloc[i] > vn_ma[150].iloc[i] and vn_ma[150].iloc[i] > vn_ma[150].iloc[i - 20]) else 0.0
        return s, s == 0.0
    if kind == "ma100or200fast":  # on if above faster of MA100/MA200 (fast re-entry)
        s = 1.0 if vn.iloc[i] > min(vn_ma[100].iloc[i], vn_ma[200].iloc[i]) else 0.0
        return s, s == 0.0
    if kind.startswith("tier"):  # tier150_50: full above MA150, half above MA50
        whi, wlo = kind[4:].split("_")
        if vn.iloc[i] > vn_ma[int(whi)].iloc[i]:
            return 1.0, False
        if vn.iloc[i] > vn_ma[int(wlo)].iloc[i]:
            return 0.5, True
        return 0.0, True
    if kind.startswith("fastre"):  # fastre150: MA150 on, or MA50 + breadth50>=0.55
        w = int(kind[6:])
        on = (vn.iloc[i] > vn_ma[w].iloc[i]) or (vn.iloc[i] > vn_ma[50].iloc[i] and breadth_ma[50].iloc[i] >= 0.55)
        s = 1.0 if on else 0.0
        return s, s == 0.0
    if kind.startswith("calmre"):  # calmre150_50_v15: MA150 on, or (MA50 + vol60<15%)
        rest = kind[6:]
        whi, wlo, vpart = rest.split("_")
        vv = vn_vol[60].iloc[i]
        on = (vn.iloc[i] > vn_ma[int(whi)].iloc[i]) or (vn.iloc[i] > vn_ma[int(wlo)].iloc[i] and np.isfinite(vv) and vv < float(vpart[1:]) / 100.0)
        s = 1.0 if on else 0.0
        return s, s == 0.0
    if kind.startswith("calmhalf"):  # calmhalf150_50_v15: MA150=1, elif MA50: min(1,15%/vol60)
        rest = kind[8:]
        whi, wlo, vpart = rest.split("_")
        if vn.iloc[i] > vn_ma[int(whi)].iloc[i]:
            return 1.0, False
        if vn.iloc[i] > vn_ma[int(wlo)].iloc[i]:
            vv = vn_vol[60].iloc[i]
            s = float(min(1.0, (float(vpart[1:]) / 100.0) / vv)) if np.isfinite(vv) and vv > 0 else 1.0
            return s, s < 0.99
        return 0.0, True
    if kind.startswith("momre"):  # momre150_10: MA150 on, or VN mom63 > 10%
        whi, thr = kind[5:].split("_")
        on = (vn.iloc[i] > vn_ma[int(whi)].iloc[i]) or ((vn.iloc[i] / vn.iloc[i - 63] - 1.0) > float(thr) / 100.0)
        s = 1.0 if on else 0.0
        return s, s == 0.0
    parts = kind.split("+")
    scalars = []
    off = False
    for p in parts:
        if p.startswith("ma"):
            w = int(p[2:]); s = 1.0 if vn.iloc[i] > vn_ma[w].iloc[i] else 0.0
            scalars.append(s); off = off or s == 0.0
        elif p.startswith("dd"):
            # dd252_15  etc
            _, win, thr = p.split("_"); s = 1.0 if vn_dd[int(win)].iloc[i] > -float(thr) / 100.0 else 0.0
            scalars.append(s); off = off or s == 0.0
        elif p.startswith("br3_"):
            w = int(p[4:]); b = breadth_ma[w].iloc[i]
            s = 1.0 if b >= 0.60 else (0.5 if b >= 0.35 else 0.10)
            scalars.append(s); off = off or b < 0.35
        elif p.startswith("brlin_"):
            w = int(p[6:]); b = breadth_ma[w].iloc[i]
            s = float(np.clip((b - 0.20) / 0.60, 0.0, 1.0)) if np.isfinite(b) else 0.0
            scalars.append(s); off = off or s < 0.30
        elif p.startswith("brpos_"):
            b = breadth_pos60.iloc[i]
            s = 1.0 if b >= 0.60 else (0.5 if b >= 0.40 else 0.10)
            scalars.append(s); off = off or b < 0.40
        elif p.startswith("vt"):
            # vt20_15 = vol window 20, target 15%
            win, tgt = p[2:].split("_"); vv = vn_vol[int(win)].iloc[i]
            s = float(min(1.0, (float(tgt) / 100.0) / vv)) if np.isfinite(vv) and vv > 0 else 1.0
            scalars.append(s); off = off or s < 0.50
        elif p.startswith("momvn"):
            w = int(p[5:]); s = 1.0 if (vn.iloc[i] / vn.iloc[i - w] - 1.0) > 0 else 0.0
            scalars.append(s); off = off or s == 0.0
        else:
            raise ValueError(p)
    s = float(np.prod(scalars)) if scalars else 1.0
    return s, off

def simulate(cfg):
    n = len(dates)
    targets_at_fill = {}  # fill_idx -> weights vector (np array len stocks)
    base_weights = np.zeros(len(stocks))
    base_off = False
    st_idx = {t: j for j, t in enumerate(stocks)}
    def weights_from(picks, scalar, i=None):
        w = np.zeros(len(stocks))
        if picks and scalar > 0:
            wm = cfg.get("weight_mode", "equal")
            if wm == "momprop" and i is not None:
                raw = np.array([max(float(mom[126].iloc[i].get(t, 0.0)), 0.01) for t in picks])
                raw = raw / raw.sum()
                for k, t in enumerate(picks):
                    w[st_idx[t]] = scalar * float(raw[k])
            elif wm == "invvol" and i is not None:
                raw = np.array([1.0 / max(float(stock_vol60.iloc[i].get(t, np.nan)) if np.isfinite(stock_vol60.iloc[i].get(t, np.nan)) else 0.3, 0.01) for t in picks])
                raw = raw / raw.sum()
                for k, t in enumerate(picks):
                    w[st_idx[t]] = scalar * float(raw[k])
            else:
                for t in picks:
                    w[st_idx[t]] = scalar / len(picks)
        return w
    sel_kind = cfg["sel"]  # mom126, mom252, rel126, mom63, momlv126, defsel handled below
    cadence = cfg["cadence"]  # M, W, Msel_Wexp
    if cadence == "M":
        events = [(i, True, True) for i in monthly_idx]
    elif cadence == "W":
        events = [(i, True, True) for i in weekly_idx]
    else:
        ev = {}
        for i in monthly_idx:
            ev.setdefault(i, [False, False])[0] = True
        for i in weekly_idx:
            ev.setdefault(i, [False, False])[1] = True
        events = [(i, v[0], v[1]) for i, v in sorted(ev.items())]
    cur_scalar = 1.0
    prev_picks: list[str] = []
    exited_this_month = False
    hybrid = cadence in ("Msel_Wexp", "Msel_Wexit")
    for (i, do_sel, do_exp) in events:
        if do_exp:
            cur_scalar, off = exposure(i, cfg["exp"])
            base_off = off
        if do_sel:
            exited_this_month = False
            univ = universe_top(i, cfg.get("top_n", 50))
            cur_scalar2, off2 = exposure(i, cfg["exp"]) if not hybrid else (cur_scalar, base_off)
            if cfg.get("defensive") and off2:
                picks = pick_lowvol(i, univ, cfg["n_hold"])
                w = weights_from(picks, cfg.get("def_exp", 0.5), i)
            else:
                scalar_sel = cur_scalar2
                req = cfg.get("req_ma")
                if sel_kind == "mom126":
                    picks = pick_mom(i, univ, 126, cfg["n_hold"], req, True, False)
                elif sel_kind == "mom252":
                    picks = pick_mom(i, univ, 252, cfg["n_hold"], req, True, False)
                elif sel_kind == "mom84":
                    picks = pick_mom(i, univ, 84, cfg["n_hold"], req, True, False)
                elif sel_kind == "mom168":
                    picks = pick_mom(i, univ, 168, cfg["n_hold"], req, True, False)
                elif sel_kind == "mom63":
                    picks = pick_mom(i, univ, 63, cfg["n_hold"], req, True, True)
                elif sel_kind == "rel126":
                    picks = pick_mom(i, univ, 126, cfg["n_hold"], req, True, True)
                elif sel_kind == "broad":
                    picks = list(univ[:cfg["n_hold"]])
                elif sel_kind == "momlv126":
                    picks = pick_mom_lowvol(i, univ, 126, cfg["n_hold"])
                elif sel_kind == "momblend":
                    picks = _pick_from_score(i, univ, _blend_score(i, univ), cfg["n_hold"], req, True)
                elif sel_kind == "momadj126":
                    sc = (mom[126].iloc[i] / stock_vol60.iloc[i])
                    picks = _pick_from_score(i, univ, sc, cfg["n_hold"], req, True)
                elif sel_kind == "momskip126":
                    picks = _pick_from_score(i, univ, mom_skip126.iloc[i], cfg["n_hold"], req, True)
                elif sel_kind == "mom126buf":
                    ranked = pick_mom(i, univ, 126, cfg.get("buffer_rank", 18), req, True, False)
                    keep = [t for t in prev_picks if t in ranked]
                    picks = list(keep)
                    for t in ranked:
                        if len(picks) >= cfg["n_hold"]:
                            break
                        if t not in picks:
                            picks.append(t)
                    picks = picks[:cfg["n_hold"]]
                else:
                    raise ValueError(sel_kind)
                prev_picks = list(picks)
                w = weights_from(picks, scalar_sel, i)
            base_weights = w
        else:
            # weekly exposure change only
            if cfg.get("defensive") and base_off:
                continue
            eff_scalar = cur_scalar
            if cadence == "Msel_Wexit":
                if base_off or exited_this_month:
                    eff_scalar = 0.0
                elif cur_scalar < 0.99:
                    exited_this_month = True
                    eff_scalar = 0.0
            idxs = np.where(base_weights > 0)[0]
            if len(idxs) > 0 and eff_scalar > 0:
                picks = [stocks[j] for j in idxs]
                # preserve relative weights: rescale to eff_scalar * (sum=1 base picks)
                w = weights_from(picks, eff_scalar, i)
            elif len(idxs) > 0:
                w = np.zeros(len(stocks))
            else:
                w = np.zeros(len(stocks))
            base_weights = w
        fill = i + 2
        if fill < n:
            targets_at_fill[fill] = base_weights.copy()
    # build held-at-close matrix
    held = np.zeros((n, len(stocks)))
    cur = np.zeros(len(stocks))
    traded = 0.0
    cost_at = np.zeros(n)
    prev = np.zeros(len(stocks))
    for idx in range(first_win, n):
        if idx in targets_at_fill:
            tgt = targets_at_fill[idx]
            delta = np.abs(tgt - prev).sum()
            traded += float(delta)
            cost_at[idx] = ONEWAY_COST * float(delta)
            cur = tgt
            prev = tgt
        held[idx] = cur
    held_ret = np.vstack([np.zeros((1, len(stocks))), held[:-1]])
    port_ret = np.nansum(rets.to_numpy(dtype=float) * held_ret, axis=1)
    # cost charged at fill close: reduce that day's return multiplicatively
    port_ret = (1.0 + port_ret) * (1.0 - cost_at) - 1.0
    port_ret[:first_win] = 0.0
    nav = np.cumprod(1.0 + port_ret)
    nav[:first_win] = 1.0
    nav_s = pd.Series(nav, index=dates)
    win = nav_s.iloc[first_win:]
    years = (cal_dates[-1] - cal_dates[0]).days / 365.25
    cagr = float(win.iloc[-1] ** (1.0 / years) - 1.0) if win.iloc[-1] > 0 else -1.0
    r = win.pct_change().dropna()
    sharpe = float(r.mean() / r.std(ddof=1) * np.sqrt(252)) if len(r) > 2 and r.std(ddof=1) > 0 else 0.0
    mdd = float((win / win.cummax() - 1.0).min())
    turnover = 0.5 * traded / years
    # annual returns
    annual = {}
    for y in range(2016, 2025):
        wy = win[win.index.year == y]
        if len(wy) == 0:
            annual[y] = np.nan
        else:
            prev_end = win[win.index.year < y]
            base = float(prev_end.iloc[-1]) if len(prev_end) else float(win.iloc[0])
            annual[y] = float(wy.iloc[-1] / base - 1.0)
    return dict(cagr=cagr, sharpe=sharpe, mdd=mdd, turnover=float(turnover), annual=annual, nav=win)

CONFIGS = [
    # name, sel, exp, cadence, n_hold, req_ma, defensive, def_exp
    ("ng_mom126_top12_M", "mom126", "always1", "M", 12, None, False, 0),
    ("ng_mom252_top10_M", "mom252", "always1", "M", 10, None, False, 0),
    ("ng_rel126_top8_M", "rel126", "always1", "M", 8, None, False, 0),
    ("ma100_mom126_top12_M", "mom126", "ma100", "M", 12, None, False, 0),
    ("ma150_mom126_top12_M", "mom126", "ma150", "M", 12, None, False, 0),
    ("ma200_mom126_top12_M", "mom126", "ma200", "M", 12, None, False, 0),
    ("ma200_mom126_top8_M", "mom126", "ma200", "M", 8, None, False, 0),
    ("ma200_mom252_top10_M", "mom252", "ma200", "M", 10, None, False, 0),
    ("ma100_mom126_top12_reqMA100", "mom126", "ma100", "M", 12, 100, False, 0),
    ("ma150_mom126_top12_reqMA200", "mom126", "ma150", "M", 12, 200, False, 0),
    ("dd252_20_mom126_top12", "mom126", "dd_252_20", "M", 12, None, False, 0),
    ("dd252_15_mom126_top12", "mom126", "dd_252_15", "M", 12, None, False, 0),
    ("ma150+dd252_20_mom126_top12", "mom126", "ma150+dd_252_20", "M", 12, None, False, 0),
    ("br3_100_mom126_top12", "mom126", "br3_100", "M", 12, None, False, 0),
    ("br3_200_mom126_top12", "mom126", "br3_200", "M", 12, None, False, 0),
    ("brlin_100_mom126_top12", "mom126", "brlin_100", "M", 12, None, False, 0),
    ("brpos60_mom126_top12", "mom126", "brpos_", "M", 12, None, False, 0),
    ("vt20_15_mom126_top12", "mom126", "vt20_15", "M", 12, None, False, 0),
    ("vt60_20_mom126_top12", "mom126", "vt60_20", "M", 12, None, False, 0),
    ("vt60_15_mom126_top12", "mom126", "vt60_15", "M", 12, None, False, 0),
    ("ma150+vt60_20_mom126_top12", "mom126", "ma150+vt60_20", "M", 12, None, False, 0),
    ("momvn126_mom126_top12", "mom126", "momvn126", "M", 12, None, False, 0),
    ("ma200_rel126_top8_M", "rel126", "ma200", "M", 8, None, False, 0),
    ("ma200_momlv126_top12", "momlv126", "ma200", "M", 12, None, False, 0),
    ("ma150_mom126_top6_M", "mom126", "ma150", "M", 6, None, False, 0),
    ("ma150_mom126_top20_M", "mom126", "ma150", "M", 20, None, False, 0),
    ("ma150_mom63_top12_M", "mom63", "ma150", "M", 12, None, False, 0),
    ("ma200_mom126_top12_W", "mom126", "ma200", "W", 12, None, False, 0),
    ("ma100_mom126_top12_W", "mom126", "ma100", "W", 12, None, False, 0),
    ("ma150_mom126_top12_MselWexp", "mom126", "ma150", "Msel_Wexp", 12, None, False, 0),
    ("ma100_mom126_top12_MselWexp", "mom126", "ma100", "Msel_Wexp", 12, None, False, 0),
    ("br3_100_W_mom126_top12", "mom126", "br3_100", "W", 12, None, False, 0),
    ("ma200_defrot50_mom126_top12", "mom126", "ma200", "M", 12, None, True, 0.5),
    ("ma150_defrot50_mom126_top12", "mom126", "ma150", "M", 12, None, True, 0.5),
    ("ma200_defrot100lowvol_mom126_top12", "mom126", "ma200", "M", 12, None, True, 1.0),
    ("dd252_20_defrot50_mom126_top12", "mom126", "dd_252_20", "M", 12, None, True, 0.5),
    # ---- round 2 ----
    ("ma50_mom126_top12_M", "mom126", "ma50", "M", 12, None, False, 0),
    ("ma100_mom126_top12_reqMA200", "mom126", "ma100", "M", 12, 200, False, 0),
    ("ma100_mom126_top15_reqMA200", "mom126", "ma100", "M", 15, 200, False, 0),
    ("ma100_mom126_top12_reqMA150", "mom126", "ma100", "M", 12, 150, False, 0),
    ("ma150_mom126_top12_reqMA100", "mom126", "ma150", "M", 12, 100, False, 0),
    ("ma150_mom126_top15_reqMA200", "mom126", "ma150", "M", 15, 200, False, 0),
    ("ma150_mom126_top18_reqMA200", "mom126", "ma150", "M", 18, 200, False, 0),
    ("mao150_30_mom126_top12_reqMA200", "mom126", "mao150_30", "M", 12, 200, False, 0),
    ("mao100_30_mom126_top12_reqMA200", "mom126", "mao100_30", "M", 12, 200, False, 0),
    ("dd126_10_mom126_top12_reqMA200", "mom126", "dd_126_10", "M", 12, 200, False, 0),
    ("dd126_15_mom126_top12", "mom126", "dd_126_15", "M", 12, None, False, 0),
    ("dd252_10_mom126_top12", "mom126", "dd_252_10", "M", 12, None, False, 0),
    ("br3_50_mom126_top12_reqMA200", "mom126", "br3_50", "M", 12, 200, False, 0),
    ("ma150+br3_100_mom126_top12", "mom126", "ma150+br3_100", "M", 12, None, False, 0),
    ("ma150slope_mom126_top12_reqMA200", "mom126", "ma150slope", "M", 12, 200, False, 0),
    ("ma100or200fast_mom126_top12_reqMA200", "mom126", "ma100or200fast", "M", 12, 200, False, 0),
    ("ma150_momblend_top12_reqMA200", "momblend", "ma150", "M", 12, 200, False, 0),
    ("ma150_momblend_top15_reqMA200", "momblend", "ma150", "M", 15, 200, False, 0),
    ("ma100_momblend_top12_reqMA200", "momblend", "ma100", "M", 12, 200, False, 0),
    ("ma150_momadj126_top12_reqMA200", "momadj126", "ma150", "M", 12, 200, False, 0),
    ("ma150_momskip126_top12_reqMA200", "momskip126", "ma150", "M", 12, 200, False, 0),
    ("ma150_mom168_top12_reqMA200", "mom168", "ma150", "M", 12, 200, False, 0),
    ("ma150_mom84_top12_reqMA200", "mom84", "ma150", "M", 12, 200, False, 0),
    ("ma150_mom126buf18_top12_reqMA200", "mom126buf", "ma150", "M", 12, 200, False, 0),
    ("ma150_mom126_top12_reqMA200_momprop", "mom126", "ma150", "M", 12, 200, False, 0, {"weight_mode": "momprop"}),
    ("ma150_mom126_top12_reqMA200_invvol", "mom126", "ma150", "M", 12, 200, False, 0, {"weight_mode": "invvol"}),
    ("ma150_mom126_top12_reqMA200_MselWexp", "mom126", "ma150", "Msel_Wexp", 12, 200, False, 0),
    ("ma150_mom126_top12_reqMA200_MselWexit", "mom126", "ma150", "Msel_Wexit", 12, 200, False, 0),
    ("ma100_mom126_top12_reqMA200_MselWexp", "mom126", "ma100", "Msel_Wexp", 12, 200, False, 0),
    ("ma100_mom126_top12_reqMA200_MselWexit", "mom126", "ma100", "Msel_Wexit", 12, 200, False, 0),
    ("br3_100_mom126_top12_reqMA200_MselWexp", "mom126", "br3_100", "Msel_Wexp", 12, 200, False, 0),
    ("ma150_mom126_top12_reqMA200_top30u", "mom126", "ma150", "M", 12, 200, False, 0, {"top_n": 30}),
    ("ma150_rel126_top12_reqMA200", "rel126", "ma150", "M", 12, 200, False, 0),
    ("ma50_mom126_top12_reqMA200", "mom126", "ma50", "M", 12, 200, False, 0),
    # ---- round 3: broad universes + wider leaders + tiered/fast gates ----
    ("broad50_ng_M", "broad", "always1", "M", 50, None, False, 0),
    ("broad50_ma100_M", "broad", "ma100", "M", 50, None, False, 0),
    ("broad50_ma150_M", "broad", "ma150", "M", 50, None, False, 0),
    ("broad50_ma50_M", "broad", "ma50", "M", 50, None, False, 0),
    ("broad30_ma100_M", "broad", "ma100", "M", 30, None, False, 0),
    ("broad30_ma150_M", "broad", "ma150", "M", 30, None, False, 0),
    ("broad50_tier150_50_M", "broad", "tier150_50", "M", 50, None, False, 0),
    ("broad50_br3_100_M", "broad", "br3_100", "M", 50, None, False, 0),
    ("broad30_invvol_ma100_M", "broad", "ma100", "M", 30, None, False, 0, {"weight_mode": "invvol"}),
    ("broad30_invvol_ng_M", "broad", "always1", "M", 30, None, False, 0, {"weight_mode": "invvol"}),
    ("mom126_top25_ma150_reqMA200", "mom126", "ma150", "M", 25, 200, False, 0),
    ("mom126_top20_ma100_M", "mom126", "ma100", "M", 20, None, False, 0),
    ("mom126_top25_ma100_reqMA100", "mom126", "ma100", "M", 25, 100, False, 0),
    ("momblend_top20_ma150_reqMA200", "momblend", "ma150", "M", 20, 200, False, 0),
    ("momblend_top25_ma150_reqMA200", "momblend", "ma150", "M", 25, 200, False, 0),
    ("momblend_top20_ma100_reqMA200", "momblend", "ma100", "M", 20, 200, False, 0),
    ("broad50_ma150_MselWexp", "broad", "ma150", "Msel_Wexp", 50, None, False, 0),
    ("broad50_ma100_MselWexp", "broad", "ma100", "Msel_Wexp", 50, None, False, 0),
    ("tier150_50_mom126_top12_reqMA200", "mom126", "tier150_50", "M", 12, 200, False, 0),
    ("tier100_50_mom126_top12_reqMA200", "mom126", "tier100_50", "M", 12, 200, False, 0),
    ("fastre150_mom126_top12_reqMA200", "mom126", "fastre150", "M", 12, 200, False, 0),
    ("fastre150_broad50_M", "broad", "fastre150", "M", 50, None, False, 0),
    ("vt60_20_broad30_M", "broad", "vt60_20", "M", 30, None, False, 0),
    ("dd126_10_broad50_M", "broad", "dd_126_10", "M", 50, None, False, 0),
    ("ma150_momblend_top15_reqMA200_MselWexp", "momblend", "ma150", "Msel_Wexp", 15, 200, False, 0),
    ("ma100_momblend_top12_reqMA200_MselWexp", "momblend", "ma100", "Msel_Wexp", 12, 200, False, 0),
    # ---- round 4: calm-vol / momentum fast re-entry ----
    ("calmre150_50_v15_momblend_top15_reqMA200", "momblend", "calmre150_50_v15", "M", 15, 200, False, 0),
    ("calmre150_50_v18_momblend_top15_reqMA200", "momblend", "calmre150_50_v18", "M", 15, 200, False, 0),
    ("calmre150_50_v13_momblend_top15_reqMA200", "momblend", "calmre150_50_v13", "M", 15, 200, False, 0),
    ("calmre150_50_v15_mom126_top12_reqMA200", "mom126", "calmre150_50_v15", "M", 12, 200, False, 0),
    ("calmre150_50_v15_mom63_top12", "mom63", "calmre150_50_v15", "M", 12, None, False, 0),
    ("calmre150_50_v15_broad50", "broad", "calmre150_50_v15", "M", 50, None, False, 0),
    ("calmhalf150_50_v15_momblend_top15_reqMA200", "momblend", "calmhalf150_50_v15", "M", 15, 200, False, 0),
    ("calmhalf150_50_v20_momblend_top15_reqMA200", "momblend", "calmhalf150_50_v20", "M", 15, 200, False, 0),
    ("momre150_10_momblend_top15_reqMA200", "momblend", "momre150_10", "M", 15, 200, False, 0),
    ("momre150_5_momblend_top15_reqMA200", "momblend", "momre150_5", "M", 15, 200, False, 0),
    ("calmre150_50_v15_momblend_top15_reqMA200_MselWexp", "momblend", "calmre150_50_v15", "Msel_Wexp", 15, 200, False, 0),
    ("calmhalf150_50_v15_momblend_top15_MselWexp", "momblend", "calmhalf150_50_v15", "Msel_Wexp", 15, 200, False, 0),
    ("momre150_10_momblend_top15_reqMA200_MselWexp", "momblend", "momre150_10", "Msel_Wexp", 15, 200, False, 0),
    ("ma150_mom63_top12_MselWexp", "mom63", "ma150", "Msel_Wexp", 12, None, False, 0),
    ("calmre100_50_v15_momblend_top15_reqMA200", "momblend", "calmre100_50_v15", "M", 15, 200, False, 0),
    ("calmre150_50_v15_momblend_top20_reqMA200", "momblend", "calmre150_50_v15", "M", 20, 200, False, 0),
]

rows = []
for entry in CONFIGS:
    name, sel, exp, cad, nh, reqma, defen, defexp = entry[:8]
    extra = entry[8] if len(entry) > 8 else {}
    cfg = dict(sel=sel, exp=exp, cadence=cad, n_hold=nh, req_ma=reqma, defensive=defen, def_exp=float(defexp), **extra)
    r = simulate(cfg)
    row = dict(variant=name, sel=sel, exposure=exp, cadence=cad, n_hold=nh, req_ma=str(reqma),
               defensive=str(defen), def_exp=defexp, extra=str(extra), label="SCREENED",
               cagr=round(r["cagr"], 6), sharpe=round(r["sharpe"], 4), mdd=round(r["mdd"], 6),
               turnover=round(r["turnover"], 4),
               beats_market_9_73=str(r["cagr"] > 0.0973).lower(), beats_funds_15_56=str(r["cagr"] > 0.1556).lower())
    for y in range(2016, 2025):
        row[f"ret{y}"] = round(r["annual"][y], 4) if np.isfinite(r["annual"][y]) else ""
    rows.append(row)
    print(name, f"cagr={r['cagr']:.4f} sharpe={r['sharpe']:.3f} mdd={r['mdd']:.4f} to={r['turnover']:.2f}",
          "2018=%.3f 2020=%.3f 2022=%.3f" % (r["annual"][2018], r["annual"][2020], r["annual"][2022]), flush=True)

df = pd.DataFrame(rows)
df = df.sort_values("cagr", ascending=False)
df.to_csv(OUT, sep="\t", index=False, encoding="utf-8")
print("wrote", OUT, len(df), "variants")
