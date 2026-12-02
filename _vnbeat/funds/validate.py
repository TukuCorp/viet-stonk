# -*- coding: utf-8 -*-
import re, sys, io, csv

sys.stdout.reconfigure(encoding="utf-8")
NL = chr(10)
doc = open(r"C:\Users\tukum\Downloads\viet-stonk\vnbeat-funds.md", encoding="utf-8").read()
lines = doc.splitlines()

# 1. table shape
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
print("tables:", len(blocks))
ok = True
for bi, b in enumerate(blocks, 1):
    widths = [len([c for c in r.split("|")[1:-1]]) for r in b]
    if len(set(widths)) != 1:
        ok = False
        print("  MISMATCH table", bi, widths)
    else:
        print("  table", bi, "rows", len(b) - 2, "cols", widths[0])

# 2. cited sources exist
cited = set()
for m in re.finditer(r"\bS(\d+)\b", doc):
    cited.add(int(m.group(1)))
src_ids = set(int(m.group(1)) for m in re.finditer(r"^\d+\. S(\d+) - ", doc, re.M))
print("cited", sorted(cited))
print("missing source entries:", sorted(cited - src_ids))
print("unused source entries:", sorted(src_ids - cited))

# 3. every Table 1 row has a currency and a cum/p.a. marker in 3Y/5Y
t1 = blocks[0]
for r in t1[2:]:
    cells = [c.strip() for c in r.split("|")[1:-1]]
    fund = cells[0]
    cur = cells[1]
    if not any(x in cur for x in ("VND", "USD", "EUR")):
        print("  no currency:", fund)
    for label, idx in (("3Y", 5), ("5Y", 6)):
        v = cells[idx]
        if not any(x in v for x in ("cum.", "p.a.", "n/a", "n/f")):
            print("  basis missing:", fund, label, v)

# 4. CSV
csv_txt = doc.split(chr(96) * 3 + "csv" + NL)[1].split(chr(96) * 3)[0]
rows = list(csv.DictReader(io.StringIO(csv_txt)))
print("csv rows", len(rows))
for r in rows:
    for k in ("mgmt_fee_pct", "aum_usd_m"):
        if r[k]:
            float(r[k])
    for k in ("return_3y_pct", "return_5y_pct", "vnindex_5y_pct"):
        if r[k]:
            float(r[k])
print("csv numeric ok")

# 5. no stray markers
for bad in ("None", "nan", "TODO", "XXX", "Floor"):
    if bad in doc:
        print("  stray token:", bad)
print("chars", len(doc))
print("OK" if ok else "SHAPE ERRORS")
