import sys, re
import requests, fitz
sys.stdout.reconfigure(encoding="utf-8")
u, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
r = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
doc = fitz.open(stream=r.content, filetype="pdf")
for i, pg in enumerate(doc):
    for ln in pg.get_text("text").split("\n"):
        if pat.search(ln):
            print(i + 1, "|", " ".join(ln.split())[:200])
