import sys
import requests
sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json, text/plain, */*"}
C = [
 "https://koreainvestment.com.vn/api/etf/fund?code=FUEKIV30",
 "https://koreainvestment.com.vn/api/funds",
 "https://koreainvestment.com.vn/api/etf/documents?fundCode=FUEKIV30",
 "https://koreainvestment.com.vn/api/v1/etf/FUEKIV30",
 "https://koreainvestment.com.vn/en/api/etf",
]
for u in C:
    try:
        r = requests.get(u, headers=H, timeout=12)
        print(r.status_code, r.headers.get("content-type", "")[:30], len(r.text), u)
        if r.status_code == 200 and "json" in r.headers.get("content-type", ""):
            print("   ", r.text[:300])
    except Exception as e:
        print("ERR", type(e).__name__, u)
