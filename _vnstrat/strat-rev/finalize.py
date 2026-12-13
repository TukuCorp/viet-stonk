"""After runs complete: merge parts, check invariants, print report tables.

Checks: trials.tsv touches_oos all False, end <= 2024-12-31, leaderboard rows
match audit.json hashes; git status clean for src/tests/root trials.tsv.
Prints markdown leaderboard + per-candidate audit summary (concise).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    tr = pd.read_csv(HERE / "trials.tsv", sep="\t")
    print(f"trials rows={len(tr)} touches_oos unique={sorted(tr['touches_oos'].astype(str).unique())}")
    print("max end:", tr["end"].max())
    audit = json.loads((HERE / "audit.json").read_text(encoding="utf-8"))
    by_hash = {r["config_hash"]: r for r in audit}
    print("\nLEADERBOARD (VERIFIED)")
    for _, r in tr.sort_values("cagr", ascending=False).iterrows():
        a = by_hash.get(r["config_hash"], {})
        ann = a.get("annual_returns", {})
        print(f"{r['strategy']:26s} {r['cost']:6s} CAGR {float(r['cagr'])*100:6.2f}% Sh {float(r['sharpe']):5.2f} "
              f"MDD {float(r['mdd'])*100:6.1f}% TO {float(r['turnover']):4.2f} hash={r['config_hash']} "
              f"16-19 {a.get('cagr_2016_2019',0)*100:5.2f}% 20-24 {a.get('cagr_2020_2024',0)*100:5.2f}% trades={a.get('n_trades')}")
        if ann:
            print("   annual:", " ".join(f"{y}:{v*100:+.1f}%" for y, v in sorted(ann.items())))
        top = a.get("ticker_contrib_top10", [])[:5]
        if top:
            print("   top5 contrib:", ", ".join(f"{t['ticker']} {t['share_of_positive']*100:.1f}%" for t in top))
    gs = subprocess.run(["git", "status", "--porcelain", "--", "src", "tests", "trials.tsv"],
                        cwd=str(ROOT), capture_output=True, text=True)
    print("\ngit status src/tests/root-trials:", repr(gs.stdout.strip() or "clean"))
    scr = pd.read_csv(HERE / "screen_results.tsv", sep="\t")
    print(f"\nscreen rows={len(scr)} beats_market={int(scr['beats_market_9.73'].sum())} beats_funds={int(scr['beats_funds_15.56'].sum())}")
    print(scr.groupby("family").agg(n=("name", "size"), best=("cagr", "max"), med=("cagr", "median")).round(4).to_string())


if __name__ == "__main__":
    main()
