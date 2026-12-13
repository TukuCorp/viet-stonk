import pandas as pd
from pathlib import Path

rep = Path("vnstrat-strat-regime.md").read_text(encoding="utf-8")
trials = pd.read_csv("_vnstrat/strat-regime/trials.tsv", sep="\t")
scr = pd.read_csv("_vnstrat/strat-regime/screen_results.tsv", sep="\t")
print("trials rows:", len(trials), "touches_oos all False:", bool((trials["touches_oos"].astype(str) == "False").all()))
print("end max:", trials["end"].max(), "start min:", trials["start"].min())
print("screen variants:", len(scr), ">=20:", len(scr) >= 20)
for _, r in trials.iterrows():
    ok_hash = r["config_hash"] in rep
    ok_cagr = f"{r['cagr']*100:.2f}%" in rep
    print(r["strategy"], r["cost"], r["config_hash"], "in_report:", ok_hash, "cagr_in_report:", ok_cagr)
for token in ["VERIFIED", "SCREENED", "15.56", "touches_oos", "_vnstrat/strat-regime/strategies.py", "_vnstrat/strat-regime/trials.tsv"]:
    print("token", token, token in rep)
print("report chars:", len(rep))
