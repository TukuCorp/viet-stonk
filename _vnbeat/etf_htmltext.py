import re, sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
u = sys.argv[1]
r = requests.get(u, headers=H, timeout=30, verify=False)
html = r.text
html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
txt = re.sub(r"(?s)<[^>]+>", "\n", html)
txt = re.sub(r"&nbsp;?", " ", txt)
lines = [" ".join(l.split()) for l in txt.split("\n")]
lines = [l for l in lines if l]
print("LINES", len(lines))
for l in lines[:400]:
    print(l)
