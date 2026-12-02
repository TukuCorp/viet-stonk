import sys, re, os, unicodedata
sys.stdout.reconfigure(encoding="utf-8")

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)

path = sys.argv[1]
pat = sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 260
text = open(path, encoding="utf-8").read()
lines = text.split("\n")
hits = 0
for i, l in enumerate(lines):
    if re.search(pat, l, re.I):
        hits += 1
        print(f"[{i}] " + l[:width])
        if hits > 40:
            print("... more")
            break
print(f"-- {hits} lines matched in {os.path.basename(path)}")
