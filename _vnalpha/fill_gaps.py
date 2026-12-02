import csv
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

BASE = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
HEAD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
PATH = "C:/Users/tukum/Downloads/viet-stonk/_vnalpha/liquidity_raw.csv"

missing = [
    ("2026-10-02", "HOSE"),
    ("2026-10-02", "HNX"),
    ("2026-10-20", "HOSE"),
    ("2026-10-20", "HNX"),
    ("2026-11-24", "HOSE"),
    ("2026-11-24", "HNX"),
    ("2026-11-24", "UPCOM"),
]

new_rows = []
for d, f in missing:
    r = requests.get(
        BASE,
        headers=HEAD,
        params={"sort": "date:desc", "size": 3000, "q": f"date:{d}~floor:{f}"},
        timeout=40,
    )
    data = r.json().get("data", []) if r.status_code == 200 else []
    print(d, f, r.status_code, len(data))
    for row in data:
        new_rows.append({
            "date": d,
            "floor": f,
            "code": row.get("code"),
            "close": row.get("close"),
            "nmVolume": row.get("nmVolume") or 0,
            "nmValue": row.get("nmValue") or 0,
            "ptVolume": row.get("ptVolume") or 0,
            "ptValue": row.get("ptValue") or 0,
        })

if new_rows:
    with open(PATH, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(new_rows[0].keys()))
        writer.writerows(new_rows)
print("appended", len(new_rows))
