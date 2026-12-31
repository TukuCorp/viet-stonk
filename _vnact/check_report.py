import csv
import re
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent.parent
sample = list(csv.DictReader((root / "research/lanes/vnopt-sample.tsv").open(encoding="utf-8"), delimiter="\t"))
text = (root / "research/lanes/vnact-verify.md").read_text(encoding="utf-8")

rows = []
for line in text.splitlines():
    if line.startswith("|") and "CONFIRMED" in line or line.startswith("| strat_") or line.startswith("| data_") or line.startswith("| exec_") or line.startswith("| hybrid_") or line.startswith("| bench_"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[2] in ("CONFIRMED", "DOWNGRADE_LABEL", "CORRECTION_NEEDED", "UNREACHABLE"):
            rows.append(cells)

sample_ids = [r["id"] for r in sample]
table_ids = [r[0] for r in rows]
print(f"sample rows={len(sample_ids)} table rows={len(table_ids)}")
print(f"order identical={sample_ids == table_ids}")
print(f"missing={sorted(set(sample_ids) - set(table_ids))} extra={sorted(set(table_ids) - set(sample_ids))}")
counts = Counter(r[2] for r in rows)
print(f"status counts={dict(counts)} total={sum(counts.values())}")
labels_ok = all(r[1] == s["label"] for r, s in zip(rows, sample)) if len(rows) == len(sample) else False
print(f"original labels match sample={labels_ok}")
urls_ok = all(r[3] == s["url"] for r, s in zip(rows, sample)) if len(rows) == len(sample) else False
print(f"checked urls match sample={urls_ok}")
print(f"dollar signs in report={text.count(chr(36))}")
for token in ("CONFIRMED | 18", "DOWNGRADE_LABEL | 2", "CORRECTION_NEEDED | 1", "UNREACHABLE | 4"):
    print(f"scorecard contains [{token}] = {token in text}")
print(f"utf8 ok, chars={len(text)}, lines={len(text.splitlines())}")
