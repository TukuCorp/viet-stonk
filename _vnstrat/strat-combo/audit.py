"""Audit exact-verified candidates: annual returns, sub-period split,
ticker concentration from trades, screened ablation pairs, neighborhood.
Reads nav_*.csv / trades_*.csv written by verify.py; writes
audit_summary.tsv + audit_detail.json. In-sample dates only (<=2024-12-31).
"""
import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
END = date(2024, 12, 31)


def metrics(nav: pd.Series):
    nav = nav.dropna()
    if len(nav) < 2:
        return 0.0, 0.0, 0.0
    d0 = nav.index[0].date() if hasattr(nav.index[0], "date") else nav.index[0]
    d1 = nav.index[-1].date() if hasattr(nav.index[-1], "date") else nav.index[-1]
    years = max((d1 - d0).days, 1) / 365.25
    cagr = float((nav.iloc[-1] / nav.iloc[0]) ** (1.0 / years) - 1.0) if nav.iloc[0] > 0 else 0.0
    r = nav.pct_change().dropna()
    sharpe = float(r.mean() / r.std(ddof=1) * math.sqrt(252)) if len(r) > 1 and r.std(ddof=1) > 0 else 0.0
    mdd = float((nav / nav.cummax() - 1.0).min())
    return cagr, sharpe, mdd


def annual_returns(nav: pd.Series):
    out = {}
    prev = float(nav.iloc[0])
    years = sorted({d.year for d in nav.index})
    for y in years:
        sub = nav[[d.year == y for d in nav.index]]
        if len(sub):
            out[y] = float(sub.iloc[-1] / prev - 1.0)
            prev = float(sub.iloc[-1])
    return out


def last_closes():
    from vnq.store import Store
    store = Store(Path("data"))
    view = store.as_of(datetime(2024, 12, 31, 15, tzinfo=timezone.utc))
    bars = view.read("bars_daily", start=date(2024, 1, 1), end=END)
    rank = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
    bars = bars.copy()
    bars["ticker"] = bars["ticker"].astype(str).str.upper()
    bars["date"] = pd.to_datetime(bars["date"]).dt.date
    assert bars["date"].max() <= END
    bars["_r"] = bars["source"].astype(str).str.lower().map(rank).fillna(4)
    bars = bars.sort_values("_r", kind="stable").drop_duplicates(["ticker", "date"], keep="first")
    return bars.sort_values("date").groupby("ticker")["close"].last().to_dict()


def concentration(trades: pd.DataFrame, closes: dict):
    cf = {}
    shares = {}
    for _, row in trades.iterrows():
        t = str(row["ticker"]); sh = float(row["shares"]); notional = float(row["notional"]); cost = float(row["cost"])
        if str(row["side"]) == "buy":
            cf[t] = cf.get(t, 0.0) - (notional + cost)
            shares[t] = shares.get(t, 0.0) + sh
        else:
            cf[t] = cf.get(t, 0.0) + (notional - cost)
            shares[t] = shares.get(t, 0.0) - sh
    contrib = {}
    for t, v in cf.items():
        resid = shares.get(t, 0.0) * float(closes.get(t, 0.0))
        contrib[t] = v + resid
    pos = {t: v for t, v in contrib.items() if v > 0}
    tot = sum(pos.values())
    ranked = sorted(pos.items(), key=lambda kv: -kv[1])
    shares_pct = [(t, v / tot) for t, v in ranked] if tot > 0 else []
    return shares_pct, contrib


def main():
    closes = last_closes()
    detail = {}
    rows = []
    for nav_path in sorted(HERE.glob("nav_*_ssi.csv")):
        name = nav_path.name[len("nav_"):-len("_ssi.csv")]
        nav = pd.read_csv(nav_path, index_col=0, parse_dates=True).iloc[:, 0]
        nav.index = pd.to_datetime(nav.index)
        nav = nav[nav.index.date <= END]
        yrs = annual_returns(nav)
        sub1 = nav[(nav.index >= "2016-01-01") & (nav.index <= "2019-12-31")]
        sub2 = nav[(nav.index >= "2020-01-01") & (nav.index <= "2024-12-31")]
        c1, s1, m1 = metrics(sub1); c2, s2, m2 = metrics(sub2)
        tr_path = HERE / f"trades_{name}_ssi.csv"
        trades = pd.read_csv(tr_path) if tr_path.is_file() else pd.DataFrame()
        conc, _ = concentration(trades, closes) if len(trades) else ([], {})
        top5 = conc[:5]
        flag = bool(top5 and top5[0][1] > 0.35)
        detail[name] = {
            "annual": {str(k): round(v, 4) for k, v in yrs.items()},
            "sub_2016_2019": {"cagr": c1, "sharpe": s1, "mdd": m1},
            "sub_2020_2024": {"cagr": c2, "sharpe": s2, "mdd": m2},
            "top5": [(t, round(s * 100, 2)) for t, s in top5],
            "top1_share_pct": round(top5[0][1] * 100, 2) if top5 else None,
            "flag_gt35": flag,
            "n_trades": int(len(trades)),
        }
        rows.append({"strategy": name, "top1_pct": detail[name]["top1_share_pct"],
                     "top5": "; ".join(f"{t}:{s:.1f}%" for t, s in top5),
                     "flag_gt35pct": flag,
                     "sub16_19_cagr": round(c1, 4), "sub16_19_mdd": round(m1, 4),
                     "sub20_24_cagr": round(c2, 4), "sub20_24_sharpe": round(s2, 4),
                     "sub20_24_mdd": round(m2, 4), "n_trades": int(len(trades)),
                     **{f"ret{y}": round(v, 4) for y, v in sorted(yrs.items())}})
        print(name, "annual", {k: round(v * 100, 1) for k, v in yrs.items()})
        print(name, "16-19 cagr", round(c1 * 100, 2), "20-24 cagr", round(c2 * 100, 2),
              "s2", round(s2, 3), "top5", detail[name]["top5"], "flag", flag)
    pd.DataFrame(rows).to_csv(HERE / "audit_summary.tsv", sep="\t", index=False, encoding="utf-8")
    (HERE / "audit_detail.json").write_text(json.dumps(detail, indent=1), encoding="utf-8")
    print("wrote audit_summary.tsv, audit_detail.json")


if __name__ == "__main__":
    main()
