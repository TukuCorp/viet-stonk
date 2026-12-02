import sys, re, os
sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(BASE, "vnlessons-houses.md")
t = open(p, encoding="utf-8").read()
FENCE = chr(96) * 3

def table_rows(start_marker):
    i = t.index(start_marker)
    block = t[i:]
    rows = []
    for line in block.split("\n"):
        if line.startswith("|"):
            rows.append(line)
        elif rows:
            break
    body = [r for r in rows if not re.match(r"^\|\s*-", r)]
    return body[1:] if body else []

A = table_rows("## 2. Table A")
B = table_rows("## 3. Table B")
C = table_rows("## 4. Table C")

def cells(r):
    return [c.strip() for c in r.strip().strip("|").split("|")]

print("A rows", len(A), "B rows", len(B), "C rows", len(C))
houses = set()
episodes = set()
for r in A:
    c = cells(r)
    houses.add(c[3].split("(")[0].strip())
    episodes.add(c[2])
print("houses", sorted(houses))
print("episodes", len(episodes))

bad = []
for r in A:
    c = cells(r)
    if c[7] == "VERIFIED":
        if not c[8].startswith("http") or len(c) < 10 or not c[9]:
            bad.append(c[0])
for r in B:
    c = cells(r)
    if c[6] == "VERIFIED" and not c[7].startswith("http"):
        bad.append(c[0])
for r in C:
    c = cells(r)
    if c[5] == "VERIFIED" and not c[6].startswith("http"):
        bad.append(c[0])
print("verified rows missing url", bad)

print("B dates", [cells(r)[2] for r in B])
print("csv blocks", t.count(FENCE + "csv"))
print("lessons", len(re.findall(r"^\d+\. ", t[t.index("## 5. LESSONS"):t.index("## 6. INSIGHTS")], re.M)))
print("insights", len(re.findall(r"^\d+\. ", t[t.index("## 6. INSIGHTS"):t.index("## 7. FORESIGHTS")], re.M)))
print("foresights", len(re.findall(r"^\d+\. ", t[t.index("## 7. FORESIGHTS"):t.index("## 8. Chart")], re.M)))
print("dollar signs", t.count("$"))
