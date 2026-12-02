import re, sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
u = sys.argv[1]
pat = re.compile(sys.argv[2], re.I)
r = requests.get(u, headers=H, timeout=30)
r.encoding = "utf-8"
html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", r.text)
txt = re.sub(r"(?s)<[^>]+>", "\n", html)
txt = txt.replace("&nbsp;", " ").replace("&amp;", "&")
lines = [" ".join(l.split()) for l in txt.split("\n")]
seen = set()
for l in lines:
    if l and pat.search(l) and l not in seen:
        seen.add(l)
        print(l[:220])
