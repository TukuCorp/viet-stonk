import sys, re

path = sys.argv[1]
pat = sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 900
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 6

t = open(path, encoding="utf-8").read()
hits = [m for m in re.finditer(pat, t)]
print(f"matches={len(hits)}")
for m in hits[:limit]:
    s = max(0, m.start() - 120)
    print("=====", m.start())
    print(re.sub(r"\s+", " ", t[s:s + width]))
