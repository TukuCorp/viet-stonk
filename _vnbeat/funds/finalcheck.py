# -*- coding: utf-8 -*-
import sys, re
sys.stdout.reconfigure(encoding="utf-8")

doc = open(r"C:\Users\tukum\Downloads\viet-stonk\vnbeat-funds.md", encoding="utf-8").read()
lines = doc.splitlines()
blocks, cur = [], []
for l in lines:
    if l.startswith("|"):
        cur.append(l)
    else:
        if cur:
            blocks.append(cur)
            cur = []
if cur:
    blocks.append(cur)


def names(b):
    return [r.split("|")[1].strip() for r in b[2:]]


t1, t1b, t2 = names(blocks[0]), names(blocks[1]), names(blocks[2])
print("t1", len(t1), "t1b", len(t1b), "t2", len(t2))
print("t1 missing from t2:", [x for x in t1 if x not in t2])
print("t1 missing from t1b:", [x for x in t1 if x not in t1b])
print("t2 missing from t1:", [x for x in t2 if x not in t1])

# every t1 row has a return or n/f/n/a in each of YTD, 1Y, 3Y, 5Y
for r in blocks[0][2:]:
    c = [x.strip() for x in r.split("|")[1:-1]]
    for idx, lab in ((3, "YTD"), (4, "1Y"), (5, "3Y"), (6, "5Y")):
        v = c[idx]
        if v == "":
            print("  empty", c[0], lab)
print("rows:", sum(len(b) - 2 for b in blocks))
print("n/f count:", doc.count("n/f"))
