import re, sys

sys.stdout.reconfigure(encoding="utf-8")
p = "vnalpha-vn-catalysts.md"
t = open(p, encoding="utf-8").read()

cards = re.split(r"\n### (C\d+)\.", t)
ids = re.findall(r"\n### (C\d+)\.", t)
print("cards:", len(ids), ids)

fields = ["Catalyst ID and name", "Catalyst Bench analogue", "Horizon and lead time",
          "Primary Vietnamese sources", "Why consensus misprices it",
          "How an AI agent captures it", "Dated 2024-2026 example", "Evidence label"]

for i, cid in enumerate(ids):
    block = cards[i * 2 + 2]
    missing = [f for f in fields if f not in block]
    urls = len(re.findall(r"https?://", block))
    ev = re.search(r"Evidence label \| ([A-Z ]+)", block)
    print(cid, "missing:", missing, "urls:", urls, "label:", ev.group(1).strip() if ev else "NONE")

rows = re.findall(r"^\| (\d+) \| (C\d+) \| (.+?) \| (\d) \| (\d) \| (\d) \| (\d) \| (\d+) \|", t, re.M)
print("score rows:", len(rows))
ok = True
for r in rows:
    s = sum(int(x) for x in r[3:7])
    flag = "OK" if s == int(r[7]) else "BAD"
    if flag == "BAD":
        ok = False
    print(r[0], r[1], r[3:7], "sum", s, "total", r[7], flag)
print("scores consistent:", ok)

src = t.split("## Sources")[1]
n = re.findall(r"^\d+\. ", src, re.M)
links = re.findall(r"https?://", src)
print("numbered sources:", len(n), "links:", len(links))
print("tables pipe-balanced:", all(line.count("|") >= 2 for line in t.splitlines() if line.startswith("|")))
