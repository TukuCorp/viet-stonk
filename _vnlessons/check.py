import re, sys
sys.stdout.reconfigure(encoding="utf-8")

p = "vnlessons-brokers.md"
t = open(p, encoding="utf-8").read()
lines = t.split(chr(10))
fence = chr(96) * 3
print("chars", len(t), "lines", len(lines))
print("fence pairs", t.count(fence), "csv blocks", t.count(fence + "csv"))
print("A rows", sum(1 for l in lines if re.match(r"\| A[0-9]{2} \|", l)))
print("B rows", sum(1 for l in lines if re.match(r"\| B[0-9]{2} \|", l)))
print("C rows", sum(1 for l in lines if re.match(r"\| C[0-9]{2} \|", l)))
print("A bad cell count", [l[:12] for l in lines if l.startswith("| A") and l.count("|") != 10])
print("B bad cell count", [l[:12] for l in lines if re.match(r"\| B[0-9]{2} ", l) and l.count("|") != 8])
print("C bad cell count", [l[:12] for l in lines if re.match(r"\| C[0-9]{2} ", l) and l.count("|") != 7])
print("labels A", sorted(set(re.findall(r"\| (VERIFIED|PARTIAL|CLAIMED|NOT FOUND|UNVERIFIED) \|", t))))
print("row-total", len(re.findall(r"\| [ABC][0-9]{2} \|", t)))
for kw in ["Lessons", "Insights", "Foresights", "Chart-ready", "Sources"]:
    print(kw, kw in t)
