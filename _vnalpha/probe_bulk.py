import json
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

HEAD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
url = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
params = {"sort": "date:desc", "size": 3000, "q": "date:2026-11-26~floor:HOSE"}
r = requests.get(url, headers=HEAD, params=params, timeout=30)
print("status", r.status_code, "bytes", len(r.text))
try:
    j = r.json()
    data = j.get("data", [])
    print("rows", len(data))
    if data:
        print("keys", list(data[0].keys()))
        print("first", {k: data[0][k] for k in ("code", "date", "floor", "nmValue", "nmVolume", "close") if k in data[0]})
except Exception as exc:
    print("ERR", exc, r.text[:300])
