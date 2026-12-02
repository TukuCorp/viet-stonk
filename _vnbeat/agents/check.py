import sys, re, csv, io

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
path = r"C:/Users/tukum/Downloads/viet-stonk/vnbeat-agents.md"
with open(path, encoding="utf-8") as f:
    lines = f.read().split("\n")

sections = [l for l in lines if l.startswith("## ")]
tables = {}
cur = None
for l in lines:
    if l.startswith("## "):
        cur = l[3:].strip()
        tables[cur] = 0
    elif cur and l.startswith("|") and not re.match(r"^\|[\s:-]+\|", l) and "---" not in l:
        if not re.match(r"^\|\s*#\s*\|", l):
            tables[cur] += 1

fail = 0
print("SECTIONS:", len(sections))
for s in sections:
    print("  -", s)

t1 = [k for k in tables if k.startswith("2.")][0]
t2 = [k for k in tables if k.startswith("3.")][0]
t3 = [k for k in tables if k.startswith("4.")][0]
print("T1 rows:", tables[t1], "T2 rows:", tables[t2], "T3 rows:", tables[t3])
if tables[t1] != 8 or tables[t2] != 6 or tables[t3] != 7:
    print("FAIL row counts"); fail += 1

rows = [l for l in lines if l.startswith("| ") and l.count("|") >= 5]
bad_url = [l[:60] for l in rows if "http" not in l and "---" not in l and not l.startswith("| #")]
if bad_url:
    print("FAIL rows without URL:", len(bad_url))
    for b in bad_url:
        print("   ", b)
    fail += 1

labels = sum(l.count("VERIFIED") + l.count("PARTIAL") + l.count("NOT FOUND") + l.count("CLAIMED") for l in rows)
if labels < 15:
    print("FAIL too few labels in rows:", labels); fail += 1

need = ["Method and evidence limits", "Table 1", "Table 2", "Table 3",
        "Six architecture patterns", "Chart-ready CSV", "What the sources agree on",
        "Where sources conflict", "Sources"]
body = "\n".join(lines)
for n in need:
    if n not in body:
        print("FAIL missing section:", n); fail += 1

fence = chr(96) * 3
m = re.search(fence + r"csv\n(.*?)\n" + fence, body, re.S)
if not m:
    print("FAIL csv block"); fail += 1
else:
    rdr = list(csv.DictReader(io.StringIO(m.group(1))))
    print("CSV rows:", len(rdr), "cols:", list(rdr[0].keys()))
    if len(rdr) != 8 or len(rdr[0]) != 6:
        print("FAIL csv shape"); fail += 1
    sharpes = [r["reported_sharpe"] for r in rdr if r["reported_sharpe"] != "NA"]
    print("numeric sharpes:", sharpes)

if re.search(r"<[a-zA-Z/][^>]{0,20}>", body):
    print("FAIL raw html tag present"); fail += 1
for bad in ("\u00c3", "\u00e2\u20ac", "\ufffd"):
    if bad in body:
        print("FAIL mojibake marker:", repr(bad)); fail += 1

print("urls:", body.count("https://"), "| chars:", len(body))
print("RESULT:", "PASS" if fail == 0 else str(fail) + " FAILURES")
