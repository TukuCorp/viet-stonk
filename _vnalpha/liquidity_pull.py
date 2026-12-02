import csv
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

sys.stdout.reconfigure(encoding="utf-8")

BASE = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
HEAD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
OUT = "C:/Users/tukum/Downloads/viet-stonk/_vnalpha/liquidity_raw.csv"


def get(params, tries=3):
    for attempt in range(tries):
        try:
            r = requests.get(BASE, headers=HEAD, params=params, timeout=40)
            if r.status_code == 200:
                return r.json().get("data", [])
        except Exception:
            pass
        time.sleep(1 + attempt)
    return []


hist = get({"sort": "date:desc", "size": 90, "q": "code:VNM"})
dates = sorted({row["date"] for row in hist})[-60:]
print("trading dates", len(dates), dates[0], dates[-1])

jobs = [(d, f) for d in dates for f in ("HOSE", "HNX", "UPCOM")]


def pull(job):
    d, f = job
    rows = get({"sort": "date:desc", "size": 3000, "q": f"date:{d}~floor:{f}"})
    out = []
    for row in rows:
        out.append({
            "date": d,
            "floor": f,
            "code": row.get("code"),
            "close": row.get("close"),
            "nmVolume": row.get("nmVolume") or 0,
            "nmValue": row.get("nmValue") or 0,
            "ptVolume": row.get("ptVolume") or 0,
            "ptValue": row.get("ptValue") or 0,
        })
    return out


all_rows = []
with ThreadPoolExecutor(max_workers=8) as pool:
    for i, chunk in enumerate(pool.map(pull, jobs), 1):
        all_rows.extend(chunk)
        if i % 30 == 0:
            print("done", i, "of", len(jobs), "rows", len(all_rows))

with open(OUT, "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(all_rows[0].keys()))
    writer.writeheader()
    writer.writerows(all_rows)

print("wrote", len(all_rows), "rows")
