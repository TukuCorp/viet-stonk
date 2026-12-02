lines = open("_vnbeat/build_quant.py", encoding="utf-8").read().split(chr(10))
print("total lines", len(lines))
keys = ["A = md", "md = []", "FENCE =", "t1 = [", "t2 = [", "t3 = [", "csv_rows =", "A('## ", "doc = ", "with open(OUT"]
for i, l in enumerate(lines):
    for k in keys:
        if l.startswith(k):
            print(i + 1, k, "|", l[:70])
