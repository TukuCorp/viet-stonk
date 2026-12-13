"""Stage 1 fast in-memory screening for strat-qual (SCREENED evidence only).

Loads bars_daily + adj_factors strictly <= 2024-12-31 ONCE via a PIT
Market view at 2024-12-31 ICT, builds factor matrices, then simulates
monthly-rebalance portfolios with T+2 fill lag and ~0.45% round-trip cost
approximation (cost = sum|dw| * 0.225% charged on first effective day).
Universe each rebalance: trailing ~60-calendar-day ADTV top-50 among
HOSE/HNX stocks (VNINDEX/E1VFVN30 excluded from picks), mirroring
Market.universe. Delisted tickers stay in (no survivorship filter beyond
traded bars). Output: screen_results.tsv (+ screen_top_navs.tsv).
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from vnq.market import Market
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
HERE = Path(__file__).resolve().parent
END = date(2024, 12, 31)
START = date(2016, 1, 1)
EXCLUDE = {"VNINDEX", "E1VFVN30"}
COST_SIDE = 0.00225  # half of ~0.45% round trip, applied to sum|dw|


def load_panels():
    store = Store(Path("data"))
    view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
    mkt = Market(view)
    # Enumerate tickers from the liquid universe call over full history window.
    all_bars_probe = view.read("bars_daily", start=date(2015, 1, 1), end=END)
    tickers_all = sorted(all_bars_probe["ticker"].astype(str).str.upper().unique())
    bars = mkt.bars(tickers_all, date(2015, 1, 1), END)
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    stocks = [t for t in tickers_all if t not in EXCLUDE]
    adj_close = bars.assign(ac=bars["close"] * bars["adj_factor"]).pivot(
        index="date", columns="ticker", values="ac"
    )
    value = bars.pivot(index="date", columns="ticker", values="value_vnd")
    adj_close = adj_close.sort_index()
    value = value.reindex(index=adj_close.index)
    stock_p = adj_close[stocks]
    exch = {}
    for t in stocks:
        vals = bars.loc[bars["ticker"] == t, "exchange"].astype(str)
        vals = vals[vals.str.len() > 0]
        exch[t] = vals.mode().iloc[0] if len(vals) else ""
    vn = adj_close["VNINDEX"] if "VNINDEX" in adj_close else pd.Series(dtype=float)
    delist = view.read("delistings")
    return stock_p, value[stocks], vn, exch, delist


def rolling_beta(R, m, W, down_only=False):
    m_al = m.reindex(R.index)
    mask = R.notna() & m_al.notna().to_numpy()[:, None]
    if down_only:
        mask = mask & (m_al.to_numpy()[:, None] < 0)
    maskf = mask.astype(float)
    r0 = R.fillna(0.0)
    m0 = m_al.fillna(0.0).to_numpy()[:, None] * np.ones((1, R.shape[1]))
    m0 = pd.DataFrame(m0, index=R.index, columns=R.columns)
    mv = m0.where(mask)
    rv = r0.where(mask)
    n = maskf.rolling(W, min_periods=1).sum()
    Sr = rv.rolling(W, min_periods=1).sum()
    Sm = mv.rolling(W, min_periods=1).sum()
    Srr = (rv * rv).rolling(W, min_periods=1).sum()
    Smm = (mv * mv).rolling(W, min_periods=1).sum()
    Srm = (rv * mv).rolling(W, min_periods=1).sum()
    denom = n * Smm - Sm * Sm
    beta = (n * Srm - Sr * Sm) / denom.where(denom != 0)
    alpha = (Sr - beta * Sm) / n.where(n != 0)
    beta = beta.where(n >= 20)
    alpha = alpha.where(n >= 20)
    cnt = n.rename(columns=lambda c: c)
    return beta, alpha, cnt


def rolling_clenow(logP, W):
    y = logP
    mask = y.notna().astype(float)
    y0 = y.fillna(0.0)
    x = pd.DataFrame(
        np.tile(np.arange(len(y), dtype=float)[:, None], (1, y.shape[1])),
        index=y.index, columns=y.columns,
    )
    n = mask.rolling(W, min_periods=1).sum()
    Sx = (x * mask).rolling(W, min_periods=1).sum()
    Sy = y0.rolling(W, min_periods=1).sum()
    Sxx = (x * x * mask).rolling(W, min_periods=1).sum()
    Sxy = (x * y0).rolling(W, min_periods=1).sum()
    Syy = (y0 * y0).rolling(W, min_periods=1).sum()
    dxx = n * Sxx - Sx * Sx
    dyy = n * Syy - Sy * Sy
    dxy = n * Sxy - Sx * Sy
    slope = dxy / dxx.where(dxx != 0)
    r2 = (dxy * dxy) / (dxx * dyy).where((dxx * dyy) != 0)
    score = slope * r2 * 252.0
    min_n = max(30, int(0.6 * W))
    score = score.where(n >= min_n)
    slope = slope.where(n >= min_n)
    return score, slope, n


def build_factors(P, value, vn):
    R = P.pct_change(fill_method="pad")
    logP = np.log(P.where(P > 0))
    lr = logP.diff()
    mret = vn.reindex(R.index).pct_change(fill_method="pad")
    F = {}
    counts = {}
    for W in (84, 126, 252):
        minp = max(30, int(0.6 * W))
        cum = np.exp(lr.rolling(W, min_periods=minp).sum()) - 1.0
        F[f"cum{W}"] = cum
        vol = R.rolling(W, min_periods=minp).std()
        F[f"vol{W}"] = vol
        F[f"lowvol{W}"] = -vol
        cnt = R.rolling(W, min_periods=1).count()
        counts[W] = cnt
        F[f"sharpe{W}"] = R.rolling(W, min_periods=minp).mean() / vol
        # Frog-in-the-pan smoothness: sign(cum)*(frac_pos - frac_neg)
        pos = (R > 0).astype(float).where(R.notna())
        neg = (R < 0).astype(float).where(R.notna())
        fpos = pos.rolling(W, min_periods=minp).mean()
        fneg = neg.rolling(W, min_periods=minp).mean()
        F[f"frog{W}"] = np.sign(cum) * (fpos - fneg)
        F[f"frogid{W}"] = -(np.sign(cum) * (fpos - fneg))
        # Downside deviation / Sortino
        ddsq = (R.clip(upper=0.0) ** 2).rolling(W, min_periods=minp).mean()
        F[f"sortino{W}"] = R.rolling(W, min_periods=minp).mean() / np.sqrt(ddsq).where(ddsq > 0)
        # Drawdown-based: rolling peak within window
        runmax = P.rolling(W, min_periods=1).max()
        dd = P / runmax - 1.0
        mindd = dd.rolling(W, min_periods=minp).min()
        F[f"calmar{W}"] = cum / mindd.abs().where(mindd.abs() > 0)
        ulcer = np.sqrt((dd * dd).rolling(W, min_periods=minp).mean())
        F[f"ulcer{W}"] = ulcer
        F[f"martin{W}"] = cum / ulcer.where(ulcer > 0)
        F[f"lowulcer{W}"] = -ulcer
        # Beta family (needs market returns; VNINDEX starts 2016-01)
        beta, alpha, bcnt = rolling_beta(R, mret, W, down_only=False)
        F[f"beta{W}"] = beta.where(bcnt >= minp)
        F[f"lowbeta{W}"] = -beta.where(bcnt >= minp)
        F[f"alpha{W}"] = alpha.where(bcnt >= minp)
        dbeta, dalpha, dcnt = rolling_beta(R, mret, W, down_only=True)
        F[f"downbeta{W}"] = dbeta.where(dcnt >= max(15, int(0.25 * W)))
        F[f"lowdownbeta{W}"] = -dbeta.where(dcnt >= max(15, int(0.25 * W)))
        F[f"dalpha{W}"] = dalpha.where(dcnt >= max(15, int(0.25 * W)))
        # Capture
        mvals = mret.reindex(R.index)
        up_mask = (mvals > 0).to_numpy()[:, None] & R.notna().to_numpy()
        dn_mask = (mvals < 0).to_numpy()[:, None] & R.notna().to_numpy()
        r0 = R.fillna(0.0)
        m0 = pd.DataFrame(np.tile(mvals.fillna(0.0).to_numpy()[:, None], (1, R.shape[1])),
                          index=R.index, columns=R.columns)
        up_n = pd.DataFrame(up_mask.astype(float), index=R.index, columns=R.columns).rolling(W, min_periods=1).sum()
        dn_n = pd.DataFrame(dn_mask.astype(float), index=R.index, columns=R.columns).rolling(W, min_periods=1).sum()
        up_r = r0.where(up_mask).rolling(W, min_periods=1).sum() / up_n.where(up_n > 0)
        up_m = m0.where(up_mask).rolling(W, min_periods=1).sum() / up_n.where(up_n > 0)
        dn_r = r0.where(dn_mask).rolling(W, min_periods=1).sum() / dn_n.where(dn_n > 0)
        dn_m = m0.where(dn_mask).rolling(W, min_periods=1).sum() / dn_n.where(dn_n > 0)
        cap_up = up_r / up_m.where(up_m != 0)
        cap_dn = dn_r / dn_m.where(dn_m != 0)
        min_cap = max(15, int(0.25 * W))
        F[f"capture{W}"] = (cap_up - cap_dn).where((up_n >= min_cap) & (dn_n >= min_cap))
        F[f"capup{W}"] = cap_up.where(up_n >= min_cap)
        # Skew / tail
        F[f"skew{W}"] = R.rolling(W, min_periods=minp).skew()
        F[f"tail{W}"] = R.rolling(W, min_periods=minp).quantile(0.05)
        # Clenow trend quality
        clen, slope, cn = rolling_clenow(logP, W)
        F[f"clenow{W}"] = clen
        F[f"clenowslope{W}"] = slope.where(cn >= minp)
    # ADTV proxy: 42-row rolling mean of traded value (~60 calendar days)
    adtv = value.rolling(42, min_periods=10).mean()
    # SMA200 eligibility (stock-level trend quality)
    F["above_sma200"] = (P > P.rolling(200, min_periods=120).mean()).astype(float)
    F["above_sma200"] = F["above_sma200"].where(P.rolling(200, min_periods=120).mean().notna())
    # Weekly consistency (Frog on weekly returns, 26w/52w), mapped to daily by ffill
    Pw = P.copy()
    Pw.index = pd.to_datetime(Pw.index)
    Wk = Pw.resample("W-FRI").last()
    Rw = Wk.pct_change(fill_method="pad")
    for WW in (13, 26, 52):
        minpw = min(WW, max(8, int(0.6 * WW)))
        cumw = np.exp(np.log1p(Rw.fillna(0.0)).rolling(WW, min_periods=minpw).sum()) - 1.0
        posw = (Rw > 0).astype(float).where(Rw.notna()).rolling(WW, min_periods=minpw).mean()
        negw = (Rw < 0).astype(float).where(Rw.notna()).rolling(WW, min_periods=minpw).mean()
        fw = np.sign(cumw) * (posw - negw)
        fw.index = [d.date() if hasattr(d, "date") else d for d in fw.index]
        F[f"wfrog{WW}"] = fw.reindex(R.index).ffill()
        if WW == 52:
            cw = cumw
            cw.index = [d.date() if hasattr(d, "date") else d for d in cw.index]
            F["wcum52"] = cw.reindex(R.index).ffill()
    # Monthly consistency: fraction of positive months over 24/36 months
    Pm = P.copy()
    Pm.index = pd.to_datetime(Pm.index)
    Mth = Pm.resample("ME").last()
    Rm = Mth.pct_change(fill_method="pad")
    for WW in (24, 36):
        minpw = max(12, int(0.6 * WW))
        cumm = np.exp(np.log1p(Rm.fillna(0.0)).rolling(WW, min_periods=minpw).sum()) - 1.0
        posm = (Rm > 0).astype(float).where(Rm.notna()).rolling(WW, min_periods=minpw).mean()
        negm = (Rm < 0).astype(float).where(Rm.notna()).rolling(WW, min_periods=minpw).mean()
        fm = np.sign(cumm) * (posm - negm)
        fm.index = [d.date() if hasattr(d, "date") else d for d in fm.index]
        F[f"mfrog{WW}"] = fm.reindex(R.index).ffill()
        if WW == 24:
            cm = cumm
            cm.index = [d.date() if hasattr(d, "date") else d for d in cm.index]
            F["mcum24"] = cm.reindex(R.index).ffill()
    return F, R, adtv, counts


def metrics(nav, traded_total, years):
    nav = nav.dropna()
    if len(nav) < 2 or nav.iloc[0] <= 0:
        return 0.0, 0.0, 0.0, 0.0
    yrs = max((nav.index[-1] - nav.index[0]).days, 1) / 365.25
    cagr = float((nav.iloc[-1] / nav.iloc[0]) ** (1.0 / yrs) - 1.0)
    rets = nav.pct_change().dropna()
    sharpe = float(rets.mean() / rets.std(ddof=1) * np.sqrt(252)) if len(rets) >= 2 and rets.std(ddof=1) > 0 else 0.0
    dd = nav / nav.cummax() - 1.0
    mdd = float(dd.min()) if len(dd) else 0.0
    turnover = traded_total / 2.0 / yrs if yrs > 0 else 0.0
    return cagr, sharpe, mdd, turnover


def sub_cagr(nav, lo, hi):
    seg = nav[(nav.index >= lo) & (nav.index <= hi)]
    if len(seg) < 20:
        return np.nan
    yrs = max((seg.index[-1] - seg.index[0]).days, 1) / 365.25
    return float((seg.iloc[-1] / seg.iloc[0]) ** (1.0 / yrs) - 1.0)


VARIANTS = [
    # name, components[(factor,weight)], n_hold, buffer_top, trend_filter, weighting
    ("frog126_n10", [("frog126", 1.0)], 10, 25, "none", "equal"),
    ("frog252_n10", [("frog252", 1.0)], 10, 25, "none", "equal"),
    ("frog252_n8_b20", [("frog252", 1.0)], 8, 20, "none", "equal"),
    ("frog126_n15", [("frog126", 1.0)], 15, 25, "none", "equal"),
    ("frog252_n6_b20", [("frog252", 1.0)], 6, 20, "none", "equal"),
    ("frog252_n15_b25", [("frog252", 1.0)], 15, 25, "none", "equal"),
    ("frog252_invvol_n10", [("frog252", 1.0)], 10, 25, "none", "invvol"),
    ("clenow126_n10", [("clenow126", 1.0)], 10, 25, "none", "equal"),
    ("clenow252_n10", [("clenow252", 1.0)], 10, 25, "none", "equal"),
    ("clenow252_n8_b20", [("clenow252", 1.0)], 8, 20, "none", "equal"),
    ("clenow252_n6", [("clenow252", 1.0)], 6, 20, "none", "equal"),
    ("lowbeta126_trend_n10", [("lowbeta126", 1.0)], 10, 25, "cum126>0", "equal"),
    ("lowbeta252_trend_n10", [("lowbeta252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("downbeta252_trend_n10", [("lowdownbeta252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("downbeta126_trend_n15", [("lowdownbeta126", 1.0)], 15, 25, "cum126>0", "equal"),
    ("bab252_n10", [("lowbeta252", 0.5), ("alpha252", 0.5)], 10, 25, "cum252>0", "equal"),
    ("bab126_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "cum126>0", "equal"),
    ("sortino252_n10", [("sortino252", 1.0)], 10, 25, "none", "equal"),
    ("sortino126_n10", [("sortino126", 1.0)], 10, 25, "none", "equal"),
    ("sortino252_n6_b20", [("sortino252", 1.0)], 6, 20, "none", "equal"),
    ("calmar252_n10", [("calmar252", 1.0)], 10, 25, "none", "equal"),
    ("martin252_n10", [("martin252", 1.0)], 10, 25, "none", "equal"),
    ("ulcerlow252_trend_n10", [("lowulcer252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("capture252_n10", [("capture252", 1.0)], 10, 25, "none", "equal"),
    ("skew252_trend_n10", [("skew252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("tail252_n10", [("tail252", 1.0)], 10, 25, "none", "equal"),
    ("frog252_lowvol_n10", [("frog252", 0.7), ("lowvol252", 0.3)], 10, 25, "none", "equal"),
    ("clenow252_lowbeta_n10", [("clenow252", 0.6), ("lowbeta252", 0.4)], 10, 25, "cum252>0", "equal"),
    ("sortino252_clenow_n8", [("sortino252", 0.5), ("clenow252", 0.5)], 8, 20, "none", "equal"),
    # Round 2: trend-filtered frog, weekly consistency, SMA200, buffers, weighting
    ("frog252_trend_n10", [("frog252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("frog126_trend_n10", [("frog126", 1.0)], 10, 25, "cum126>0", "equal"),
    ("frog252_trend_n6_b20", [("frog252", 1.0)], 6, 20, "cum252>0", "equal"),
    ("frog252_trend_n15", [("frog252", 1.0)], 15, 25, "cum252>0", "equal"),
    ("frogcum252_n10", [("frog252", 0.5), ("cum252", 0.5)], 10, 25, "cum252>0", "equal"),
    ("frogcum252_n8_score", [("frog252", 0.5), ("cum252", 0.5)], 8, 20, "cum252>0", "score"),
    ("wfrog52_n10", [("wfrog52", 1.0)], 10, 25, "wcum52>0", "equal"),
    ("wfrog26_n10", [("wfrog26", 1.0)], 10, 25, "cum126>0", "equal"),
    ("wfrog52_sma200_n10", [("wfrog52", 1.0)], 10, 25, "sma200", "equal"),
    ("bab126_sma200_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "sma200", "equal"),
    ("bab252_sma200_n10", [("lowbeta252", 0.5), ("alpha252", 0.5)], 10, 25, "sma200", "equal"),
    ("bab126_invvol_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "cum126>0", "invvol"),
    ("sortino252_sma200_n10", [("sortino252", 1.0)], 10, 25, "sma200", "equal"),
    ("calmar252_sma200_n10", [("calmar252", 1.0)], 10, 25, "sma200", "equal"),
    ("clenow252_sma200_n10", [("clenow252", 1.0)], 10, 25, "sma200", "equal"),
    ("stead252_trend_n10", [("sharpe252", 1.0)], 10, 25, "cum252>0", "equal"),
    ("mega_quality_n8", [("sortino252", 0.34), ("frog252", 0.33), ("clenow252", 0.33)], 8, 20, "cum252>0", "equal"),
    ("bab252_n6_b30", [("lowbeta252", 0.5), ("alpha252", 0.5)], 6, 30, "cum252>0", "equal"),
    ("downbab252_n10", [("lowdownbeta252", 0.5), ("dalpha252", 0.5)], 10, 25, "cum252>0", "equal"),
    ("capture252_sma200_n10", [("capture252", 1.0)], 10, 25, "sma200", "equal"),
    # Round 3: monthly consistency, BAB x weekly-frog, invvol winners, lag
    ("mfrog24_n10", [("mfrog24", 1.0)], 10, 25, "mcum24>0", "equal"),
    ("mfrog36_n10", [("mfrog36", 1.0)], 10, 25, "mcum24>0", "equal"),
    ("mfrog24_sma200_n8", [("mfrog24", 1.0)], 8, 20, "sma200", "equal"),
    ("bab_wfrog_n10", [("lowbeta126", 0.25), ("alpha126", 0.25), ("wfrog26", 0.5)], 10, 25, "cum126>0", "equal"),
    ("bab_wfrog_invvol_n10", [("lowbeta126", 0.25), ("alpha126", 0.25), ("wfrog26", 0.5)], 10, 25, "cum126>0", "invvol"),
    ("mega2_quality_n8", [("sortino252", 0.34), ("wfrog26", 0.33), ("clenow252", 0.33)], 8, 20, "cum252>0", "equal"),
    ("wfrog26_invvol_n10", [("wfrog26", 1.0)], 10, 25, "cum126>0", "invvol"),
    ("wfrog26_n8_b20", [("wfrog26", 1.0)], 8, 20, "cum126>0", "equal"),
    ("bab126_invvol_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0", "invvol"),
    ("bab126_invvol_n15", [("lowbeta126", 0.5), ("alpha126", 0.5)], 15, 25, "cum126>0", "invvol"),
    ("clenow252_lag21_n10", [("clenow252", 1.0)], 10, 25, "sma200", "equal", 50, 21),
    ("bab126_lag21_invvol_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "cum126>0", "invvol", 50, 21),
    ("wfrog26_uni35_n10", [("wfrog26", 1.0)], 10, 25, "cum126>0", "equal", 35, 0),
    ("bab126_invvol_uni35_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "cum126>0", "invvol", 35, 0),
    # Round 4: tune around winners
    ("bab126_invvol_n8_b20", [("lowbeta126", 0.5), ("alpha126", 0.5)], 8, 20, "cum126>0", "invvol"),
    ("bab126_invvol_n6_b20", [("lowbeta126", 0.5), ("alpha126", 0.5)], 6, 20, "cum126>0", "invvol"),
    ("bab126_invvol_n10_b20", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 20, "cum126>0", "invvol"),
    ("bab126_invvol_n10_b30", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 30, "cum126>0", "invvol"),
    ("bab126_alpha70_invvol_n10", [("lowbeta126", 0.3), ("alpha126", 0.7)], 10, 25, "cum126>0", "invvol"),
    ("bab126_alpha30_invvol_n10", [("lowbeta126", 0.7), ("alpha126", 0.3)], 10, 25, "cum126>0", "invvol"),
    ("bab126_invvol_sma200_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "sma200", "invvol"),
    ("bab126_invvol_cumsma_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0+sma200", "invvol"),
    ("bab84_invvol_n10", [("lowbeta84", 0.5), ("alpha84", 0.5)], 10, 25, "cum126>0", "invvol"),
    ("bab126_invvol126w_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0", "invvol126"),
    ("bab126_score_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0", "score"),
    ("bab126_invvol_cum252_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum252>0", "invvol"),
    ("wfrog26_invvol_n8_b20", [("wfrog26", 1.0)], 8, 20, "cum126>0", "invvol"),
    ("wfrog26_n6_b20", [("wfrog26", 1.0)], 6, 20, "cum126>0", "equal"),
    ("wfrog13_n10", [("wfrog13", 1.0)], 10, 25, "cum126>0", "equal"),
    ("wfrog13_invvol_n8", [("wfrog13", 1.0)], 8, 20, "cum126>0", "invvol"),
    # Round 5: score-weighting family
    ("bab126_score2_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0", "score2"),
    ("bab126_score_n8_b20", [("lowbeta126", 0.5), ("alpha126", 0.5)], 8, 20, "cum126>0", "score"),
    ("bab126_score_n6_b20", [("lowbeta126", 0.5), ("alpha126", 0.5)], 6, 20, "cum126>0", "score"),
    ("bab126_score_n12", [("lowbeta126", 0.5), ("alpha126", 0.5)], 12, 25, "cum126>0", "score"),
    ("bab84_score_n10", [("lowbeta84", 0.5), ("alpha84", 0.5)], 10, 25, "cum126>0", "score"),
    ("bab126_alpha70_score_n10", [("lowbeta126", 0.3), ("alpha126", 0.7)], 10, 25, "cum126>0", "score"),
    ("bab126_score_cumsma_n10", [("lowbeta126", 0.5), ("alpha126", 0.5)], 10, 25, "cum126>0+sma200", "score"),
    ("wfrog26_n6_score", [("wfrog26", 1.0)], 6, 20, "cum126>0", "score"),
    ("wfrog26_n8_score", [("wfrog26", 1.0)], 8, 20, "cum126>0", "score"),
    ("babwfrog_score_n8", [("lowbeta126", 0.25), ("alpha126", 0.25), ("wfrog26", 0.5)], 8, 20, "cum126>0", "score"),
    ("downbab252_score_n10", [("lowdownbeta252", 0.5), ("dalpha252", 0.5)], 10, 25, "cum252>0", "score"),
    ("capturebab_score_n10", [("capture252", 0.5), ("lowbeta252", 0.25), ("alpha252", 0.25)], 10, 25, "sma200", "score"),
]


def run_variant(spec, F, R, adtv, hose_hnx, rebal_idx):
    name, comps, n_hold, buf_top, trend, weighting = spec[:6]
    uni_n = spec[6] if len(spec) > 6 else 50
    lag = spec[7] if len(spec) > 7 else 0
    cols = list(R.columns)
    col_pos = {c: i for i, c in enumerate(cols)}
    holdings = []
    weights = np.zeros(len(cols))
    daily = pd.Series(0.0, index=R.index)
    traded_total = 0.0
    nav_by_date = {}
    eff = {}  # effective_from_idx -> weights
    for ri in rebal_idx:
        d = R.index[ri]
        if d < START:
            continue
        scores_now = {}
        fi = max(ri - lag, 0)
        uni_row = adtv.iloc[ri]
        cand = [t for t in cols if hose_hnx.get(t, "") in ("HOSE", "HNX")
                and pd.notna(uni_row.get(t, np.nan)) and uni_row.get(t, 0) > 0]
        if not cand:
            new_hold = []
            score_order = []
        else:
            top_uni = sorted(cand, key=lambda t: (-float(uni_row[t]), t))[:uni_n]
            elig = list(top_uni)
            for tok in str(trend).split("+"):
                if tok in ("cum126>0", "cum252>0", "wcum52>0", "mcum24>0"):
                    fname = tok[:-2]
                    fr = F[fname].iloc[fi]
                    elig = [t for t in elig if pd.notna(fr.get(t, np.nan)) and fr.get(t, 0) > 0]
                elif tok == "sma200":
                    fr = F["above_sma200"].iloc[fi]
                    elig = [t for t in elig if pd.notna(fr.get(t, np.nan)) and fr.get(t, 0) > 0]
            score = pd.Series(0.0, index=elig)
            ok = pd.Series(True, index=elig)
            for fac, w in comps:
                s = F[fac].iloc[fi].reindex(elig)
                ok = ok & s.notna()
                score = score + w * s.rank(pct=True)
            elig2 = [t for t in elig if bool(ok.get(t, False))]
            if elig2:
                sc = score.reindex(elig2)
                order = list(sc.sort_values(ascending=False, kind="stable").index)
                rank_pos = {t: i + 1 for i, t in enumerate(order)}
                retained = [t for t in holdings if t in rank_pos and rank_pos[t] <= buf_top]
                new_hold = list(retained)
                for t in order:
                    if len(new_hold) >= n_hold:
                        break
                    if t not in new_hold:
                        new_hold.append(t)
                score_order = order
                scores_now = sc.to_dict()
            else:
                new_hold = []
                score_order = []
        holdings = new_hold
        if not holdings:
            w_new = np.zeros(len(cols))
        elif weighting in ("score", "score2"):
            raw = np.array([float(scores_now.get(t, 0.5)) for t in holdings])
            if weighting == "score2":
                raw = raw ** 2
            if raw.sum() <= 0:
                raw = np.ones(len(holdings))
            raw = raw / raw.sum()
            w_new = np.zeros(len(cols))
            for t, w in zip(holdings, raw):
                w_new[col_pos[t]] = float(w)
        elif weighting in ("invvol", "invvol126"):
            vkey = "vol126" if weighting == "invvol126" else "vol252"
            vol = F[vkey].iloc[fi]
            raw = np.array([1.0 / float(vol[t]) if pd.notna(vol.get(t, np.nan)) and float(vol.get(t, 0)) > 0 else 1.0
                            for t in holdings])
            raw = raw / raw.sum() if raw.sum() > 0 else np.ones(len(holdings)) / len(holdings)
            w_new = np.zeros(len(cols))
            for t, w in zip(holdings, raw):
                w_new[col_pos[t]] = float(w)
        else:
            w_new = np.zeros(len(cols))
            for t in holdings:
                w_new[col_pos[t]] = 1.0 / len(holdings)
        eff_from = ri + 3  # fill at close of T+2 (index ri+2); earn from ri+3
        if eff_from < len(R.index):
            eff[eff_from] = w_new.copy()
    # Build daily returns 2016..2024 with costs at weight changes
    R0 = R.fillna(0.0)
    cur = np.zeros(len(cols))
    nav = 1.0
    nav_series = {}
    traded_total = 0.0
    in_period = [i for i, d in enumerate(R.index) if START <= d <= END]
    change_at = {}
    for idx_from, w in sorted(eff.items()):
        change_at[idx_from] = w
    for i in in_period:
        if i in change_at:
            w_new = change_at[i]
            traded = float(np.abs(w_new - cur).sum())
            traded_total += traded
            nav *= (1.0 - traded * COST_SIDE)
            cur = w_new
        r = float(R0.iloc[i].to_numpy() @ cur) if cur.sum() > 0 else 0.0
        nav *= (1.0 + r)
        nav_series[R.index[i]] = nav
    nav_s = pd.Series(nav_series)
    nav_s.index.name = "date"
    cagr, sharpe, mdd, turnover = metrics(nav_s, traded_total, None)
    comp_str = "+".join(f"{f}x{w:g}" for f, w in comps)
    return {
        "variant": name, "components": comp_str, "n_hold": n_hold, "buffer_top": buf_top,
        "trend_filter": trend, "weighting": weighting, "label": "SCREENED",
        "cagr": cagr, "sharpe": sharpe, "mdd": mdd, "turnover": turnover,
        "cagr_1619": sub_cagr(nav_s, date(2016, 1, 1), date(2019, 12, 31)),
        "cagr_2024": sub_cagr(nav_s, date(2020, 1, 1), date(2024, 12, 31)),
        "final_nav": float(nav_s.iloc[-1]) if len(nav_s) else 1.0,
    }, nav_s


def main():
    P, value, vn, exch, delist = load_panels()
    hose_hnx = {t: exch.get(t, "") for t in P.columns}
    F, R, adtv, counts = build_factors(P, value, vn)
    # monthly rebalance indices: first trading day of each month
    rebal_idx = []
    seen = set()
    for i, d in enumerate(R.index):
        key = (d.year, d.month)
        if key not in seen:
            seen.add(key)
            rebal_idx.append(i)
    rows = []
    navs = {}
    for spec in VARIANTS:
        row, nav_s = run_variant(spec, F, R, adtv, hose_hnx, rebal_idx)
        rows.append(row)
        navs[spec[0]] = nav_s
    df = pd.DataFrame(rows).sort_values("cagr", ascending=False)
    out = HERE / "screen_results.tsv"
    df.to_csv(out, sep="\t", index=False, encoding="utf-8", float_format="%.6f")
    top5 = list(df.head(5)["variant"])
    nav_df = pd.DataFrame({k: navs[k] for k in top5})
    nav_df.to_csv(HERE / "screen_top_navs.tsv", sep="\t", encoding="utf-8", float_format="%.6f")
    lines = [
        f"variants={len(df)} tickers={len(P.columns)} dates={R.index[0]}..{R.index[-1]}",
        f"exchanges={ {e: sum(1 for v in hose_hnx.values() if v==e) for e in sorted(set(hose_hnx.values()))} }",
        f"delist_rows={len(delist) if delist is not None else 0}",
    ]
    for _, r in df.head(12).iterrows():
        lines.append(
            f"{r['variant']}: CAGR {r['cagr']*100:.2f}% Sharpe {r['sharpe']:.3f} "
            f"MDD {r['mdd']*100:.1f}% TO {r['turnover']:.2f} | 16-19 {r['cagr_1619']*100:.1f}% 20-24 {r['cagr_2024']*100:.1f}%"
        )
    lines.append("BOTTOM:")
    for _, r in df.tail(3).iterrows():
        lines.append(f"{r['variant']}: CAGR {r['cagr']*100:.2f}% Sharpe {r['sharpe']:.3f} MDD {r['mdd']*100:.1f}%")
    (HERE / "screen_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:5]))


if __name__ == "__main__":
    main()
