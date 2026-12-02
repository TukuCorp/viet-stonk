"""grep_src.py <ids comma> <kw1|kw2|...> [ctx] : show keyword contexts in cached source pages."""
import hashlib, json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
B = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnlessons")
S = {s["id"]: s for s in json.load(open(B / "sources.json", encoding="utf-8"))}
ids = [int(x) for x in sys.argv[1].split(",")]
kws = sys.argv[2].split("|")
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 120
for i in ids:
    p = B / "urlcheck" / "pages" / (hashlib.md5(S[i]["url"].encode()).hexdigest()[:12] + ".txt")
    x = p.read_text(encoding="utf-8") if p.exists() else ""
    for kw in kws:
        for m in list(re.finditer(re.escape(kw), x, re.I))[:3]:
            print(f"[{i}] {kw} | {x[max(0, m.start()-ctx):m.end()+ctx]}")
