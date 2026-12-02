"""needles.py id:needle id:needle ... -> PASS/MISS per needle on cached pages (accepts . or , separators)."""
import hashlib, json, re, sys, unicodedata
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
B = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnlessons")
S = {s["id"]: s for s in json.load(open(B / "sources.json", encoding="utf-8"))}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"\s+", " ", "".join(c for c in s if not unicodedata.combining(c))).lower()


for arg in sys.argv[1:]:
    i, n = arg.split(":", 1)
    p = B / "urlcheck" / "pages" / (hashlib.md5(S[int(i)]["url"].encode()).hexdigest()[:12] + ".txt")
    t = norm(p.read_text(encoding="utf-8")) if p.exists() else ""
    n = norm(n)
    ok = any(v in t for v in {n, n.replace(".", ","), n.replace(",", ".")})
    print("PASS" if ok else "MISS", i, n)
