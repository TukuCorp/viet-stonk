import re
from pathlib import Path

path = Path("vnalpha-vn-stack.md")
text = path.read_text(encoding="utf-8")
lines = text.splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("| # | Source (category)"))
stop = next(i for i, l in enumerate(lines[start:], start) if l.startswith("Notes on the table"))
changed = 0
for i in range(start, stop):
    line = lines[i]
    if not re.match(r"^\| \d+ \|", line):
        continue
    cells = line.strip().strip("|").split("|")
    if len(cells) != 8:
        raise SystemExit(f"bad row {i}: {len(cells)} cols")
    if "2026-11-27" not in cells[7]:
        cells[7] = cells[7].rstrip() + " (2026-11-27)"
        lines[i] = "| " + " | ".join(c.strip() for c in cells) + " |"
        changed += 1
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("ROWS_UPDATED", changed)
