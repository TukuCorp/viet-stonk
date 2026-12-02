import sys
sys.stdout.reconfigure(encoding="utf-8")
p = "vnbeat-etf-dom.md"
s = open(p, encoding="utf-8").read()
PAIRS = [
    ["Vingroup group 16.8%", "diversified conglomerates 16.8% (VIC 11.4 plus MSN 5.3)"],
    ["| 3 (0.67%) | 1 (1.0bn) |", "| 3 (0.67% mgmt) | 1 (1.0bn) |"],
    ["| 3 (0.55%) | 0 (0.2bn) |", "| 3 (0.55% mgmt) | 0 (0.2bn) |"],
    ["| 3 (0.65%) | 0 (0.06bn) |", "| 3 (0.65% mgmt) | 0 (0.06bn) |"],
    ["| 3 (0.55%) | 0 (0.03bn) |", "| 3 (0.55% mgmt) | 0 (0.03bn) |"],
    ["| 3 (0.60%) | 0 (0.04bn) |", "| 3 (0.60% mgmt) | 0 (0.04bn) |"],
    ["| 3 (0.60%) | 0 (0.02bn) |", "| 3 (0.60% mgmt) | 0 (0.02bn) |"],
    ["| 3 (0.65%) | 0 (0.33bn) |", "| 3 (0.65% mgmt) | 0 (0.33bn) |"],
    ["| 3 (0.60%) | 0 (0.00bn) |", "| 3 (0.60% mgmt) | 0 (0.00bn) |"],
    ["median active fund sat near -8.8%, so the two plain VN30/VN100 trackers were about **1.5 points better", "median active fund sat near -9.3%, so the two plain VN30/VN100 trackers were about **2 points better"],
]
n = 0
for a, b in PAIRS:
    if a in s:
        s = s.replace(a, b)
        n += 1
    else:
        print("MISS:", a[:60])
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
print("applied", n, "of", len(PAIRS))
