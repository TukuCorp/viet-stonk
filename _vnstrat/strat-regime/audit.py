"""Robustness audit for verified candidates from saved nav/trades CSVs.

Computes per candidate (ssi): annual returns 2016-2024, sub-period metrics
2016-2019 vs 2020-2024, ticker concentration (reconstructed-shares P&L
attribution vs adj_close, costs allocated from trades), plus VNINDEX annual
returns for context. Loads bars once, <=2024-12-31 only.
Output: audit_summary.tsv + audit_detail.json (UTF-8, concise).
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from vnq.store import Store  # noqa: E402

ICT = timezone(timedelta(hours=7), "ICT")
store = Store(ROOT / "data")
view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
bars = view.read("bars_daily", start=date(2015, 1, 1), end=date(2024, 12, 31))
adj = view.read("adj_factors")
bars = bars.copy()
bars["ticker"] = bars["ticker"].astype(str).str.upper()
bars["date"] = pd.to_datetime(bars["date"]).dt.normalize()
rank = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
bars["_r"] = bars["source"].astype(str).str.lower().map(rank).fillna(4).astype(int) if "source" in bars else 4
bars = bars.sort_values("_r", kind="stable").drop_duplicates(["ticker", "date"], keep="first")
dates = pd.Index(sorted(bars["date"].unique()))
close = bars.pivot(index="date", columns="ticker", values="close").reindex(index=dates)
adj_close = close.copy()
if adj is not None and len(adj):
    adj = adj.copy()
    adj["ticker"] = adj["ticker"].astype(str).str.upper()
    adj["ex_date"] = pd.to_datetime(adj["ex_date"])
    adj = adj[adj["ex_date"] <= pd.Timestamp(date(2024, 12, 31))]
    for tkr, ev in adj.groupby("ticker"):
        if tkr not in adj_close.columns:
            continue
        ev = ev.groupby("ex_date")["adj_factor"].prod().sort_index()
        ex = ev.index.to_numpy(); fac = ev.to_numpy(dtype=float)
        suffix = np.ones(len(fac) + 1)
        for i in range(len(fac) - 1, -1, -1):
            suffix[i] = suffix[i + 1] * fac[i]
        idx = np.searchsorted(ex, dates.to_numpy(), side="right")
        adj_close[tkr] = close[tkr] * suffix[idx]
vn = close["VNINDEX"].reindex(dates).ffill()


def metrics(nav: pd.Series):
    nav = nav.dropna()
    if len(nav) < 3:
        return dict(cagr=0.0, sharpe=0.0, mdd=0.0, total=0.0)
    years = max((pd.Timestamp(nav.index[-1]) - pd.Timestamp(nav.index[0])).days, 0) / 365.25
    total = float(nav.iloc[-1] / nav.iloc[0] - 1.0)
    cagr = float((nav.iloc[-1] / nav.iloc[0]) ** (1.0 / years) - 1.0) if years > 0 and nav.iloc[0] > 0 else 0.0
    r = nav.pct_change().dropna()
    sharpe = float(r.mean() / r.std(ddof=1) * np.sqrt(252)) if len(r) > 2 and r.std(ddof=1) > 0 else 0.0
    mdd = float((nav / nav.cummax() - 1.0).min())
    return dict(cagr=cagr, sharpe=sharpe, mdd=mdd, total=total)


def annual_returns(nav: pd.Series):
    nav = nav.copy()
    nav.index = pd.to_datetime(nav.index)
    out = {}
    for y in range(2016, 2025):
        wy = nav[nav.index.year == y]
        if len(wy) == 0:
            out[y] = None
            continue
        prev = nav[nav.index.year < y]
        base = float(prev.iloc[-1]) if len(prev) else float(nav.iloc[0])
        out[y] = float(wy.iloc[-1] / base - 1.0)
    return out


# VNINDEX context
vn_nav = vn.loc["2016-01-01":"2024-12-31"]
vn_ann = annual_returns(vn_nav)
print("VNINDEX annual:", {y: (round(v, 4) if v is not None else None) for y, v in vn_ann.items()})
print("VNINDEX metrics:", {k: round(v, 4) for k, v in metrics(vn_nav).items()})

summary_rows = []
detail = {"vnindex": {"annual": vn_ann, "metrics": metrics(vn_nav)}, "candidates": {}}

for nav_path in sorted(HERE.glob("nav_*_ssi.csv")):
    name = nav_path.stem[len("nav_"):-len("_ssi")]
    nav = pd.read_csv(nav_path, index_col=0, parse_dates=True).iloc[:, 0]
    nav = nav[(nav.index >= "2016-01-01") & (nav.index <= "2024-12-31")]
    trades = pd.read_csv(HERE / f"trades_{name}_ssi.csv", parse_dates=["date"]) if (HERE / f"trades_{name}_ssi.csv").is_file() else pd.DataFrame()
    ann = annual_returns(nav)
    m_all = metrics(nav)
    m1 = metrics(nav[nav.index.year <= 2019])
    m2 = metrics(nav[nav.index.year >= 2020])
    # concentration: reconstructed shares from trades; daily P&L vs adj_close
    contrib = {}
    if len(trades) and "ticker" in trades.columns:
        shares = pd.Series(dtype=float)
        daily_delta = trades.copy()
        daily_delta["date"] = pd.to_datetime(daily_delta["date"])
        daily_delta["signed"] = np.where(daily_delta["side"] == "sell", -daily_delta["shares"], daily_delta["shares"])
        # applied at fill-day close: shares held for next-day return change
        cost_by_ticker = daily_delta.groupby("ticker")["cost"].sum().to_dict() if "cost" in daily_delta else {}
        holdings = {}
        pnl = {}
        last_price = {}
        prev_date = None
        by_date = {d: g for d, g in daily_delta.groupby("date")}
        nav_dates = pd.to_datetime(nav.index)
        for d in nav_dates:
            # mark-to-market move from prev close to today for held shares
            if prev_date is not None:
                for t, sh in holdings.items():
                    if sh == 0:
                        continue
                    if t in adj_close.columns:
                        p_now = adj_close.loc[d, t] if d in adj_close.index else np.nan
                        p_prev = last_price.get(t, np.nan)
                        if pd.notna(p_now) and pd.notna(p_prev):
                            pnl[t] = pnl.get(t, 0.0) + sh * (float(p_now) - float(p_prev))
            # update fills at today's close
            if d in by_date:
                g = by_date[d]
                for _, row in g.iterrows():
                    holdings[row["ticker"]] = holdings.get(row["ticker"], 0) + float(row["signed"])
            for t in holdings:
                if t in adj_close.columns and d in adj_close.index and pd.notna(adj_close.loc[d, t]):
                    last_price[t] = float(adj_close.loc[d, t])
            prev_date = d
        # residual open-position value at final adj prices already in pnl via translation? add final mark vs avg cost approx via trades cashflows
        cashflow = {}
        for _, row in daily_delta.iterrows():
            amt = float(row["notional"]) + float(row["cost"]) if row["side"] == "buy" else -(float(row["notional"]) - float(row["cost"]))
            cashflow[row["ticker"]] = cashflow.get(row["ticker"], 0.0) + amt
        for t in set(list(pnl) + list(holdings)):
            final_val = holdings.get(t, 0.0) * last_price.get(t, 0.0)
            contrib[t] = float(-cashflow.get(t, 0.0) + final_val)
    total_contrib = sum(v for v in contrib.values() if v > 0)
    top5 = sorted(contrib.items(), key=lambda kv: -kv[1])[:5]
    top_share = (top5[0][1] / total_contrib) if top5 and total_contrib > 0 else 0.0
    detail["candidates"][name] = dict(
        metrics=m_all, sub2016_2019=m1, sub2020_2024=m2, annual=ann,
        top5_contributors=[{"ticker": t, "pnl_vnd": v, "share_of_positive": (v / total_contrib if total_contrib > 0 else 0.0)} for t, v in top5],
        top1_share=top_share, n_trades=int(len(trades)),
        bought_tickers=int(trades["ticker"].nunique()) if len(trades) else 0,
    )
    row = dict(candidate=name, cagr=round(m_all["cagr"], 6), sharpe=round(m_all["sharpe"], 4), mdd=round(m_all["mdd"], 6),
               cagr_16_19=round(m1["cagr"], 6), cagr_20_24=round(m2["cagr"], 6),
               mdd_16_19=round(m1["mdd"], 4), mdd_20_24=round(m2["mdd"], 4),
               ret2018=round(ann[2018], 4) if ann[2018] is not None else "",
               ret2020=round(ann[2020], 4) if ann[2020] is not None else "",
               ret2022=round(ann[2022], 4) if ann[2022] is not None else "",
               top1_ticker=top5[0][0] if top5 else "", top1_share=round(top_share, 4),
               top5=";".join(f"{t}:{v/1e9:.2f}bn" for t, v in top5), n_trades=int(len(trades)))
    summary_rows.append(row)
    print(row)

pd.DataFrame(summary_rows).to_csv(HERE / "audit_summary.tsv", sep="\t", index=False, encoding="utf-8")
(HERE / "audit_detail.json").write_text(json.dumps(detail, indent=1, default=str), encoding="utf-8")
print("wrote audit_summary.tsv / audit_detail.json")
