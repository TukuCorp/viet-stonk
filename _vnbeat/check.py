import re, sys

p = "vnbeat-quant.md"
t = open(p, encoding="utf-8").read()
lines = t.split(chr(10))

print("chars", len(t), "lines", len(lines))
print("fences", t.count(chr(96) * 3))

for term in ["khối ngoại", "giao dịch nội bộ", "tự doanh", "trần/sàn"]:
    print(term, "->", t.count(term))

# table row counts
def rows_between(start_marker, end_marker):
    i = t.index(start_marker)
    j = t.index(end_marker, i)
    block = t[i:j]
    return [l for l in block.split(chr(10)) if l.startswith("| ") and not l.startswith("| ---") and not l.split("|")[1].strip() in ("Factor", "Signal")]

t1 = rows_between("## 2. Table 1", "## 3. Table 2")
t2 = rows_between("## 3. Table 2", "## 4. Table 3")
t3 = rows_between("## 4. Table 3", "## 5. Chart-ready")

print("T1 rows", len(t1))
print("T2 rows", len(t2))
print("T3 rows", len(t3))

# pipe-count consistency
def pipe_ok(rows, n):
    bad = []
    for l in rows:
        if l.count("|") != n + 1:
            bad.append(l[:60])
    return bad

print("T1 bad", pipe_ok(t1, 9))
print("T2 bad", pipe_ok(t2, 6))
print("T3 bad", pipe_ok(t3, 9))

# csv block parse
m = re.search(chr(96) * 3 + "csv" + chr(10) + "(.*?)" + chr(96) * 3, t, re.S)
block = m.group(1).strip().split(chr(10))
print("csv header", block[0])
print("csv data rows", len(block) - 1)
badsum = []
for line in block[1:]:
    parts = line.split(",")
    if len(parts) != 8:
        badsum.append(("cols", line[:40]))
        continue
    s = sum(int(x) for x in parts[2:6])
    if s != int(parts[6]) or s > 20:
        badsum.append((s, parts[6], parts[0]))
print("csv bad", badsum)

totals = [int(l.split("|")[7].strip()) for l in t3]
print("t3 totals", totals)
print("sorted desc", totals == sorted(totals, reverse=True))
print("rowcount line:", [l for l in lines if l.startswith("Row counts")])
