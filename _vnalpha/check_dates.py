import csv
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

rows = Counter()
with open("C:/Users/tukum/Downloads/viet-stonk/_vnalpha/liquidity_raw.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        rows[(r["date"], r["floor"])] += 1

dates = sorted({d for d, _ in rows})
for d in dates:
    print(d, "HOSE", rows[(d, "HOSE")], "HNX", rows[(d, "HNX")], "UPCOM", rows[(d, "UPCOM")])
