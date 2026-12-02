import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

path = Path("vnalpha-vn-stack.md")
text = path.read_text(encoding="utf-8")
lines = text.splitlines()


def table_rows(start_marker, stop_marker):
    start = next(i for i, l in enumerate(lines) if start_marker in l)
    stop = next(i for i, l in enumerate(lines[start:], start) if stop_marker in l)
    return [l for l in lines[start:stop] if l.startswith("|")]


land = table_rows("| # | Source (category)", "Notes on the table")
data_rows = [l for l in land if re.match(r"^\| \d+ \|", l)]
print("LANDSCAPE_ROWS", len(data_rows))
for row in data_rows:
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    print("ROW", cells[0], "COLS", len(cells), "LABEL", cells[6])

score = table_rows("| Rank | Source | Coverage breadth", "The ranking separates")
score_rows = [l for l in score if re.match(r"^\| \d+ \|", l)]
print("SCORE_ROWS", len(score_rows))
ok = True
for row in score_rows:
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    nums = [int(cells[i]) for i in range(2, 6)]
    total = int(cells[6])
    if sum(nums) != total or not all(1 <= n <= 5 for n in nums):
        ok = False
        print("BAD_SCORE", cells[1], nums, total)
print("SCORE_ARITHMETIC", "OK" if ok else "FAIL")

pit = table_rows("| # | Pitfall |", "## 5.")
pit_rows = [l for l in pit if re.match(r"^\| \d+ \|", l)]
print("PITFALL_ROWS", len(pit_rows))
for row in pit_rows:
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    print("PIT", cells[0], "MITIGATION_LEN", len(cells[4]))

sources = re.findall(r"^\[S(\d+)\]", text, re.M)
print("SOURCES", len(sources), "UNIQUE", len(set(sources)))
print("SECTIONS", len(re.findall(r"^## ", text, re.M)))
print("BYTES", len(text.encode("utf-8")), "LINES", len(lines))
print("QUOTE_CHARS", text.count('"'))
