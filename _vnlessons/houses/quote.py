import sys, re, unicodedata
sys.stdout.reconfigure(encoding="utf-8")

def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip().lower()

path = sys.argv[1]
quotes = open(sys.argv[2], encoding="utf-8").read().split("\n---\n")
body = norm(open(path, encoding="utf-8").read())
for q in quotes:
    q = q.strip()
    if not q:
        continue
    print(("FOUND " if norm(q) in body else "MISSING ") + q[:120])
