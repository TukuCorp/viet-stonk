import sys, re
import requests, urllib3
urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
u, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
r = requests.get(u, headers=H, timeout=30, verify=False)
r.encoding = "utf-8"
html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", r.text)
txt = re.sub(r"(?s)<[^>]+>", "\n", html).replace("&nbsp;", " ")
lines = [" ".join(l.split()) for l in txt.split("\n")]
lines = [l for l in lines if l]
print("TOTAL", len(lines))
for l in lines[a:b]:
    print(l[:230])
