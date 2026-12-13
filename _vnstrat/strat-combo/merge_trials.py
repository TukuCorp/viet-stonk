"""Merge per-candidate parallel trials logs into trials.tsv (single header,
dedup by config_hash, verbatim rows produced by vnq.trials.run())."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = ["trials_funnel.tsv", "trials_compmom.tsv", "trials_coresat.tsv",
       "trials_funnel_tcbs.tsv", "trials_funnel_retail.tsv",
       "trials_compmom_tcbs.tsv", "trials_compmom_retail.tsv",
       "trials_coresat_tcbs.tsv", "trials_coresat_retail.tsv"]
OUT = HERE / "trials.tsv"

rows = []
seen = set()
header = None
for name in SRC:
    p = HERE / name
    if not p.is_file():
        continue
    with p.open(encoding="utf-8") as fh:
        rdr = csv.DictReader(fh, delimiter="\t")
        header = rdr.fieldnames
        for r in rdr:
            h = r["config_hash"]
            if h in seen:
                continue
            seen.add(h)
            rows.append(r)
assert header, "no source trials files found"
# include any pre-existing main trials rows (idempotent re-runs)
if OUT.is_file():
    with OUT.open(encoding="utf-8") as fh:
        rdr = csv.DictReader(fh, delimiter="\t")
        for r in rdr:
            if r["config_hash"] not in seen:
                seen.add(r["config_hash"])
                rows.append(r)
with OUT.open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=header, delimiter="\t", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow(r)
print(f"wrote {OUT} rows={len(rows)}")
for r in rows:
    print(r["strategy"], r["cost"], r["config_hash"], "cagr", r["cagr"],
          "sharpe", r["sharpe"], "mdd", r["mdd"], "turnover", r["turnover"],
          "touches_oos", r["touches_oos"])
bad = [r for r in rows if str(r["touches_oos"]).lower() not in ("false", "0")]
assert not bad, f"touches_oos violations: {bad}"
print("all touches_oos == False")
