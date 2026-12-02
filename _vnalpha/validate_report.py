import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

path = Path("C:/Users/tukum/Downloads/viet-stonk/vnalpha-vn-micro.md")
text = path.read_text(encoding="utf-8")
lines = text.splitlines()

print("bytes", len(text.encode("utf-8")), "lines", len(lines))
print("h2", sum(1 for l in lines if l.startswith("## ")))
print("mojibake", sum(text.count(x) for x in ("Ã", "â€", "Â")))

matrix = text.split("## 4. Catalyst Bench US versus Vietnam adaptation matrix")[1].split("## 5.")[0]
rows = [l for l in matrix.splitlines() if re.match(r"^\| \d+ \|", l)]
print("matrix rows", len(rows))
for r in rows:
    cells = [c.strip() for c in r.strip("|").split("|")]
    print(cells[0], cells[1], "sev", cells[4], "feas", cells[5])

refs = {int(x) for x in re.findall(r"\[S(\d+)\]", text)}
defined = {int(x) for x in re.findall(r"^\[S(\d+)\]", text, flags=re.M)}
print("refs", len(refs), "defined", len(defined), "missing", sorted(refs - defined), "unused", sorted(defined - refs))

print("headers:")
for l in lines:
    if l.startswith("#"):
        print(" ", l)
