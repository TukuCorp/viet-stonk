import re, sys
sys.stdout.reconfigure(encoding="utf-8")
p = "vnbeat-etf-dom.md"
raw = open(p, encoding="utf-8").read()
lines = raw.split(chr(10))
print("lines", len(lines), "chars", len(raw))
tables = {}
cur = None
for ln in lines:
    if ln.startswith("### "):
        cur = ln[4:][:40]
    elif ln.startswith("## "):
        cur = ln[3:][:40]
    if ln.startswith("|"):
        tables.setdefault(cur, []).append(ln)
total_rows = 0
for k, v in tables.items():
    data = [x for x in v if not re.match(r"^\|\s*-+", x)]
    rows = max(0, len(data) - 1) if data else 0
    total_rows += rows
    cols = data[0].count("|") - 1 if data else 0
    print(f"  {k}: rows={rows} cols={cols}")
    for x in data:
        c = x.count("|") - 1
        if c != cols:
            print("    COLCOUNT MISMATCH", c, x[:90])
        cells = [t.strip() for t in x.strip("|").split("|")]
        if any(t == "" for t in cells):
            print("    EMPTY CELL", x[:90])
print("TOTAL DATA ROWS", total_rows)
tick = ["E1VFVN30","FUESSV30","FUEMAV30","FUEKIV30","FUEVFVND","FUEMAVND","FUESSV50","FUESSVFL","FUEKIVFS","FUEDCMID","FUEVN100","FUEIP100"]
missing = [t for t in tick if ("| " + t + " |") not in raw]
print("missing tickers:", missing)
print("has TER col:", "| Mgmt fee | TER |" in raw)
print("VERIFIED count:", raw.count("VERIFIED"), "NOT FOUND count:", raw.count("NOT FOUND"))
