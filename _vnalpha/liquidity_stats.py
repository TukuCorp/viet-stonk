import csv
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "C:/Users/tukum/Downloads/viet-stonk/_vnalpha/liquidity_raw.csv"

val = defaultdict(float)
days = defaultdict(set)
floor_of = {}
floor_dates = defaultdict(set)

with open(PATH, encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        code = row["code"]
        f = row["floor"]
        d = row["date"]
        floor_dates[f].add(d)
        floor_of[code] = f
        v = float(row["nmValue"] or 0) + float(row["ptValue"] or 0)
        val[code] += v
        if v > 0:
            days[code].add(d)

adtv = {c: val[c] / len(floor_dates[floor_of[c]]) for c in val}
total = sum(adtv.values())

print("dates", {f: len(ds) for f, ds in floor_dates.items()}, "tickers", len(adtv), "market ADTV (VND bn)", round(total / 1e9, 1))
for thresh in (1, 5, 10, 20, 50, 100):
    n = sum(1 for v in adtv.values() if v >= thresh * 1e9)
    print(f">= {thresh}bn VND: {n}")

by_floor = defaultdict(list)
for c, v in adtv.items():
    by_floor[floor_of[c]].append(v)
for f, vs in sorted(by_floor.items()):
    vs.sort(reverse=True)
    print(
        f,
        "n=", len(vs),
        "total bn=", round(sum(vs) / 1e9, 1),
        "median bn=", round(vs[len(vs) // 2] / 1e9, 2),
        ">=20bn=", sum(1 for v in vs if v >= 20e9),
        ">=50bn=", sum(1 for v in vs if v >= 50e9),
    )

sorted_v = sorted(adtv.items(), key=lambda kv: kv[1], reverse=True)
for k in (10, 20, 50, 100):
    share = sum(v for _, v in sorted_v[:k]) / total * 100
    print(f"top {k} share of turnover: {share:.1f}%")

print("TOP 30")
for c, v in sorted_v[:30]:
    print(f"{c:6s} {floor_of[c]:6s} {v/1e9:8.1f}bn  days={len(days[c])}")
