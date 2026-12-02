import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

lines = Path("C:/Users/tukum/Downloads/viet-stonk/vnalpha-vn-micro.md").read_text(encoding="utf-8").splitlines()

block = []
blocks = 0
problems = 0


def check(rows):
    global blocks, problems
    blocks += 1
    if len(rows) < 2:
        return
    header = rows[0]
    ncols = header.count("|") - 1
    for i, r in enumerate(rows):
        c = r.count("|") - 1
        if c != ncols:
            problems += 1
            print("MISMATCH block", blocks, "line", i, "cols", c, "expected", ncols, "::", r[:100])


for ln in lines:
    if ln.startswith("|"):
        block.append(ln)
    else:
        if block:
            check(block)
            block = []
if block:
    check(block)

print("table blocks", blocks, "problems", problems)
print("trailing whitespace lines", sum(1 for l in lines if l != l.rstrip()))
print("max line length", max(len(l) for l in lines))
