"""Stage 2: exact vnq.trials.run() verification (strat-mom).

Registers candidates into vnq.strategies.STRATEGIES in-process and runs the
exact simulator via vnq.trials.run() (2016-01-01..2024-12-31 only;
touches_oos asserted False). Writes _vnstrat/strat-mom/trials.tsv (appended
by trials.run), audit.json (annual returns, sub-period CAGRs, ticker
contribution reconstruction from trades), and prints one summary line/run.

Usage: python verify.py [A|B|C|ALL|COST]  (default ALL = A,B,C on ssi)
  COST = also run tcbs+retail on the best ssi candidate (reads audit.json).
"""
from __future__ import annotations

import json
import sys
import time
from datetime import date
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from strategies import MomBlendAbsFixed, MomExclLimit, MomRiskAdj180, MomSkipAbsFixed  # noqa: E402

from vnq.store import Store  # noqa: E402
from vnq.strategies import STRATEGIES  # noqa: E402
from vnq.trials import TrialConfig, run  # noqa: E402

HERE = Path(__file__).resolve().parent
TRIALS = HERE / "trials.tsv"
AUDIT = HERE / "audit.json"
START, END = date(2016, 1, 1), date(2024, 12, 31)

CANDIDATES = {
    "A": MomBlendAbsFixed,
    "B": MomExclLimit,
    "C": MomRiskAdj180,
}

# exact neighborhood params (screened fixed-screen neighbors)
NEIGHBORS = [
    ("mom120_plain_n20", MomExclLimit, {**MomExclLimit.defaults, "excl_limitup": False}),
    ("mom120_both_fixed_excllimit", MomSkipAbsFixed,
     {**MomSkipAbsFixed.defaults, "skip": 0, "excl_limitup": True}),
]


def annual_returns(nav: pd.Series) -> dict:
    out = {}
    prev = None
    for y in sorted({d.year for d in nav.index}):
        sub = nav[[d.year == y for d in nav.index]]
        base = float(prev) if prev is not None else float(nav.iloc[0])
        out[str(y)] = round(float(sub.iloc[-1]) / base - 1.0, 6)
        prev = float(sub.iloc[-1])
    return out


def subperiod_cagr(nav: pd.Series, y0: int, y1: int) -> float:
    sub = nav[[y0 <= d.year <= y1 for d in nav.index]]
    if len(sub) < 2:
        return 0.0
    yrs = max((sub.index[-1] - sub.index[0]).days, 1) / 365.25
    return round(float((sub.iloc[-1] / sub.iloc[0]) ** (1.0 / yrs) - 1.0), 6)


def ticker_contrib(trades: pd.DataFrame, store: Store) -> list[dict]:
    """Approximate per-ticker PnL from fills: sells(price*shares-cost) -
    buys(price*shares+cost) + residual shares * last raw close <=2024-12-31.
    Residual share counts ignore engine split-scaling (BVH/SSI/VCB/VIC/VNM),
    so those tickers' rows are approximate; see report caveat."""
    if trades is None or len(trades) == 0:
        return []
    t = trades.copy()
    t["cash"] = [(-(r.price * r.shares + r.cost) if r.side == "buy" else (r.price * r.shares - r.cost))
                 for r in t.itertuples()]
    t["dshares"] = [r.shares if r.side == "buy" else -r.shares for r in t.itertuples()]
    from datetime import datetime, timezone
    view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=timezone.utc))
    last_close = {}
    bars = view.read("bars_daily", start=date(2024, 1, 1), end=END)
    if len(bars):
        b = bars.copy(); b["ticker"] = b["ticker"].astype(str).str.upper()
        last_close = b.sort_values("date").groupby("ticker")["close"].last().astype(float).to_dict()
    rows = []
    for tkr, g in t.groupby(t.groupby("ticker")["ticker"].transform(lambda s: s.astype(str).str.upper())):
        resid = int(g["dshares"].sum())
        lc = float(last_close.get(str(tkr).upper(), 0.0))
        rows.append({
            "ticker": str(tkr).upper(), "contrib_vnd": round(float(g["cash"].sum() + resid * lc), 0),
            "resid_shares": resid, "last_close": lc,
            "buys": int((g["side"] == "buy").sum()), "sells": int((g["side"] == "sell").sum()),
        })
    total_pos = sum(r["contrib_vnd"] for r in rows if r["contrib_vnd"] > 0) or 1.0
    for r in rows:
        r["share_of_positive"] = round(r["contrib_vnd"] / total_pos, 4) if r["contrib_vnd"] > 0 else 0.0
    return sorted(rows, key=lambda r: -r["contrib_vnd"])


def do_run(store, cls, name_override, params, cost, label_note=""):
    strat = cls()
    if name_override:
        strat.name = name_override
    STRATEGIES[strat.name] = strat
    t0 = time.time()
    res = run(
        TrialConfig(strategy=strat.name, params=params, start=START, end=END, cost=cost),
        store, trials_path=TRIALS,
    )
    dt = time.time() - t0
    rec = {
        "label": "VERIFIED", "note": label_note, "strategy": strat.name, "cost": cost,
        "params": params, "config_hash": res.config_hash,
        "cagr": round(res.cagr, 6), "sharpe": round(res.sharpe, 4), "mdd": round(res.mdd, 6),
        "turnover": round(res.turnover, 4), "touches_oos": bool(res.touches_oos),
        "beats_market_9.73": bool(res.cagr > 0.0973), "beats_funds_15.56": bool(res.cagr > 0.1556),
        "annual_returns": annual_returns(res.nav),
        "cagr_2016_2019": subperiod_cagr(res.nav, 2016, 2019),
        "cagr_2020_2024": subperiod_cagr(res.nav, 2020, 2024),
        "n_trades": int(len(res.trades)),
        "ticker_contrib_top10": ticker_contrib(res.trades, store)[:10],
        "final_nav": float(res.nav.iloc[-1]), "seconds": round(dt, 1),
    }
    assert rec["touches_oos"] is False
    audit = json.loads(AUDIT.read_text(encoding="utf-8")) if AUDIT.is_file() else []
    audit.append(rec)
    AUDIT.write_text(json.dumps(audit, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{strat.name:28s} cost={cost:6s} CAGR {res.cagr*100:7.2f}% Sharpe {res.sharpe:5.2f} "
          f"MDD {res.mdd*100:6.1f}% TO {res.turnover:4.2f} hash={res.config_hash} ({dt:.0f}s)", flush=True)
    return rec


def main():
    mode = sys.argv[1].upper() if len(sys.argv) > 1 else "ALL"
    store = Store(Path("data"))
    if mode in CANDIDATES:
        cls = CANDIDATES[mode]
        do_run(store, cls, None, dict(cls.defaults), "ssi")
    elif mode == "NEIGHBORS":
        for nm, cls, params in NEIGHBORS:
            do_run(store, cls, nm, params, "ssi", label_note="neighborhood")
    elif mode == "COST":
        audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        ssi = [r for r in audit if r["cost"] == "ssi" and r["strategy"] in
               {c.name for c in CANDIDATES.values()}]
        best = max(ssi, key=lambda r: r["cagr"])
        cls = next(c for c in CANDIDATES.values() if c.name == best["strategy"])
        for cost in ("tcbs", "retail"):
            do_run(store, cls, None, dict(best["params"]), cost, label_note="cost sensitivity")
    else:  # ALL
        for cls in CANDIDATES.values():
            do_run(store, cls, None, dict(cls.defaults), "ssi")


if __name__ == "__main__":
    main()
