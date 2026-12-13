"""Verify all 5 necro lanes' trials.tsv and quantify the missing adj_factors tax (IS 2016-2024 only)."""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from vnq.store import Store

ROOT = Path("C:/Users/tukum/Downloads/viet-stonk")
LANES = ["strat-mom", "strat-regime", "strat-rev", "strat-qual", "strat-combo"]

# 1. Aggregate all VERIFIED trials.tsv rows across all 5 lanes
frames = []
for lane in LANES:
    p = ROOT / "_vnstrat" / lane / "trials.tsv"
    if p.is_file():
        df = pd.read_csv(p, sep="\t")
        df["lane"] = lane
        frames.append(df)

all_trials = pd.concat(frames, ignore_index=True)
assert (all_trials["touches_oos"] == False).all(), "OOS VIOLATION DETECTED!"
print(f"Total VERIFIED trials across 5 lanes: {len(all_trials)} (touches_oos=False on 100%)")

ssi = all_trials[all_trials["cost"] == "ssi"].sort_values("cagr", ascending=False)
print("\n=== TOP VERIFIED (cost=ssi, current store with missing adj_factors) ===")
print(ssi[["lane", "strategy", "cagr", "sharpe", "mdd", "turnover", "config_hash"]].to_string(index=False))

tcbs = all_trials[all_trials["cost"] == "tcbs"].sort_values("cagr", ascending=False)
print("\n=== VERIFIED (cost=tcbs) ===")
print(tcbs[["lane", "strategy", "cagr", "sharpe", "mdd", "turnover", "config_hash"]].to_string(index=False))

# 2. Extract adClose/close adjustment ratio from archived raw vndirect JSONs (<= 2024-12-31 ONLY)
raw_dir = ROOT / "data" / "raw" / "vndirect"
adj_rows = []
for fp in sorted(raw_dir.glob("*.json")):
    try:
        payload = json.loads(fp.read_text(encoding="utf-8"))
    except Exception:
        continue
    rows = payload.get("data", []) if isinstance(payload, dict) else payload
    if not isinstance(rows, list):
        continue
    for rec in rows:
        if not isinstance(rec, dict):
            continue
        d = rec.get("date")
        c = rec.get("close")
        ac = rec.get("adClose")
        t = rec.get("code")
        if d and t and c and ac and str(d) <= "2024-12-31":
            try:
                cf = float(c)
                acf = float(ac)
                if cf > 0 and acf > 0:
                    adj_rows.append((str(t).upper(), str(d), cf, acf, acf / cf))
            except (TypeError, ValueError):
                continue

print(f"\nRaw vndirect rows with adClose (<=2024-12-31): {len(adj_rows)}")
if adj_rows:
    adf = pd.DataFrame(adj_rows, columns=["ticker", "date", "close", "adClose", "ratio"])
    adf = adf.drop_duplicates(subset=["ticker", "date"], keep="last").sort_values(["ticker", "date"])
    print(f"Distinct tickers with adClose: {adf['ticker'].nunique()}")
    # Compare raw vs adClose CAGR 2016-2024 per ticker for top blue chips
    sample_tickers = ["ACB", "FPT", "HPG", "MWG", "MBB", "TCB", "VPB", "DGC", "SSI", "VCB"]
    print("\n=== RAW vs ADJ (Total Return) 2016-2024 CAGR for major VN stocks ===")
    for tk in sample_tickers:
        sub = adf[adf["ticker"] == tk]
        if len(sub) < 200:
            continue
        yrs = (pd.Timestamp(sub["date"].iloc[-1]) - pd.Timestamp(sub["date"].iloc[0])).days / 365.25
        raw_cagr = (sub["close"].iloc[-1] / sub["close"].iloc[0]) ** (1 / yrs) - 1
        adj_cagr = (sub["adClose"].iloc[-1] / sub["adClose"].iloc[0]) ** (1 / yrs) - 1
        print(f"  {tk:4s} ({sub['date'].iloc[0]}..{sub['date'].iloc[-1]}): raw={raw_cagr:6.1%}  adClose={adj_cagr:6.1%}  gap={adj_cagr-raw_cagr:+6.1%}/yr")
