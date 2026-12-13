import pandas as pd
from pathlib import Path

HERE = Path(__file__).resolve().parent
root = HERE.parents[1]
t = pd.read_csv(HERE / "trials.tsv", sep="\t")
assert len(t) == 5, len(t)
assert (t["touches_oos"].astype(str).str.lower() == "false").all()
assert (pd.to_datetime(t["end"]).dt.date <= pd.Timestamp("2024-12-31").date()).all()
assert (pd.to_datetime(t["start"]).dt.date >= pd.Timestamp("2016-01-01").date()).all()
rep = (root / "vnstrat-strat-combo.md").read_text(encoding="utf-8")
for h in t["config_hash"]:
    assert h in rep, h
for s in ("11.01%", "9.67%", "9.07%", "6068bc7b0fdaa68a", "05d6837ddb9421b6",
          "5b8061eab00377dd", "43a24c0c94b7635a", "442a9d57448b2bd2"):
    assert s in rep, s
scr = pd.read_csv(HERE / "screen_results.tsv", sep="\t")
assert len(scr) >= 20, len(scr)
best = t[t.cost == "ssi"].sort_values("cagr", ascending=False).iloc[0]
print(f"trials rows={len(t)} all_end<=2024-12-31 touches_oos_all_False=True")
print(f"screen rows={len(scr)}")
print(f"best ssi: {best.strategy} cagr={best.cagr*100:.2f}% sharpe={best.sharpe:.3f} mdd={best.mdd*100:.2f}% hash={best.config_hash}")
print("report contains all hashes and headline numbers: True")
