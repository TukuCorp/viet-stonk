"""Robustness audit for VERIFIED candidates (reads results/ + trials.tsv).

Per label: annual returns 2016-2024, sub-period CAGR 2016-19 vs 2020-24,
ticker concentration (cash-flow contribution method; top5 + >35% flag),
and touches_oos check on trials.tsv. Writes audit_summary.tsv and
audit_<label>.txt. Last raw closes <=2024-12-31 from PIT Market for
ending-position marks.
"""

import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
ICT = timezone(timedelta(hours=7), "ICT")


def sub_cagr(nav: pd.Series, lo: date, hi: date) -> float:
    seg = nav.loc[(nav.index >= lo) & (nav.index <= hi)]
    if len(seg) < 20:
        return float("nan")
    yrs = max((seg.index[-1] - seg.index[0]).days, 1) / 365.25
    return float((seg.iloc[-1] / seg.iloc[0]) ** (1.0 / yrs) - 1.0)


def annual_returns(nav: pd.Series) -> dict:
    out = {}
    for y in range(2016, 2025):
        seg = nav[[d.year == y for d in nav.index]]
        if len(seg) < 100:
            out[y] = float("nan")
            continue
        prev = nav[nav.index < date(y, 1, 1)]
        base = float(prev.iloc[-1]) if len(prev) else float(seg.iloc[0])
        out[y] = float(seg.iloc[-1] / base - 1.0)
    return out


def concentration(trades: pd.DataFrame, last_close: dict, total_profit: float) -> pd.DataFrame:
    if trades is None or len(trades) == 0:
        return pd.DataFrame(columns=["ticker", "contrib", "share_of_profit"])
    t = trades.copy()
    t["signed_shares"] = t.apply(
        lambda r: r["shares"] if r["side"] == "buy" else -r["shares"], axis=1)
    rows = []
    for ticker, g in t.groupby("ticker"):
        sells = float(g.loc[g["side"] == "sell", "notional"].sum())
        buys = float(g.loc[g["side"] == "buy", "notional"].sum())
        costs = float(g["cost"].sum())
        end_shares = float(g["signed_shares"].sum())
        end_val = end_shares * float(last_close.get(ticker, 0.0))
        contrib = sells - buys - costs + end_val
        rows.append({"ticker": ticker, "contrib": contrib, "end_shares": end_shares,
                     "end_value": end_val})
    df = pd.DataFrame(rows).sort_values("contrib", ascending=False)
    df["share_of_profit"] = df["contrib"] / total_profit if total_profit != 0 else float("nan")
    return df


def main():
    labels = sys.argv[1:]
    results = HERE / "results"
    if not labels:
        labels = sorted(p.stem.replace("nav_", "") for p in results.glob("nav_*.csv"))
    trials = pd.read_csv(HERE / "trials.tsv", sep="\t")
    oos_bad = int((trials["touches_oos"].astype(str).str.lower() == "true").sum()) if len(trials) else 0

    sys.path.insert(0, str(ROOT / "src"))
    from vnq.market import Market
    from vnq.store import Store

    store = Store(ROOT / "data")
    view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
    mkt = Market(view)

    summary_rows = []
    for label in labels:
        nav = pd.read_csv(results / f"nav_{label}.csv", parse_dates=["date"])
        nav["date"] = pd.to_datetime(nav["date"]).dt.date
        nav_s = nav.set_index("date")["nav"].sort_index()
        trades = pd.read_csv(results / f"trades_{label}.csv")
        tickers = sorted(trades["ticker"].unique()) if len(trades) else []
        last_close = {}
        if tickers:
            bars = mkt.bars(tickers, date(2024, 12, 1), date(2024, 12, 31))
            for t, g in bars.groupby("ticker"):
                g = g.sort_values("date")
                last_close[str(t)] = float(g["close"].iloc[-1])
        total_profit = float(nav_s.iloc[-1] - nav_s.iloc[0]) if len(nav_s) else 0.0
        conc = concentration(trades, last_close, total_profit)
        ann = annual_returns(nav_s)
        c1619 = sub_cagr(nav_s, date(2016, 1, 1), date(2019, 12, 31))
        c2024 = sub_cagr(nav_s, date(2020, 1, 1), date(2024, 12, 31))
        top1_share = float(conc["share_of_profit"].iloc[0]) if len(conc) else float("nan")
        flag = "FLAG>35%" if top1_share > 0.35 else "ok"
        lines = [f"# {label}", f"total_profit={total_profit:,.0f} flag={flag} top1_share={top1_share:.3f}",
                 f"cagr_2016_2019={c1619*100:.2f}% cagr_2020_2024={c2024*100:.2f}%",
                 "annual: " + " ".join(f"{y}={v*100:+.1f}%" for y, v in ann.items()),
                 "top5 contributors:"]
        if len(conc):
            for _, r in conc.head(5).iterrows():
                lines.append(
                    f"  {r['ticker']}: contrib {r['contrib']:,.0f} ({r['share_of_profit']*100:.1f}% of profit) end_shares={r['end_shares']:.0f}")
        (HERE / f"audit_{label}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        summary_rows.append({
            "label": label, "cagr_1619": c1619, "cagr_2024": c2024,
            "top1_ticker": str(conc["ticker"].iloc[0]) if len(conc) else "",
            "top1_share": top1_share, "flag": flag,
            **{f"ann_{y}": v for y, v in ann.items()},
        })
        print(f"{label}: 16-19 {c1619*100:.2f}% 20-24 {c2024*100:.2f}% top1 {top1_share*100:.1f}% {flag}")
    out = HERE / "audit_summary.tsv"
    new = pd.DataFrame(summary_rows)
    if out.exists():
        old = pd.read_csv(out, sep="\t")
        cols = list(dict.fromkeys(list(old.columns) + list(new.columns)))
        new = pd.concat([old, new], ignore_index=True).drop_duplicates(subset=["label"], keep="last")
        new = new.reindex(columns=cols)
    new.to_csv(out, sep="\t", index=False, encoding="utf-8", float_format="%.6f")
    print(f"trials rows={len(trials)} touches_oos_true={oos_bad}")


if __name__ == "__main__":
    main()
