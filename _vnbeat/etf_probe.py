import sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

CAND = [
 "https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf",
 "https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20September%202026.pdf",
 "https://ipaam.com.vn/wp-content/uploads/2026/11/20261031_Bao-cao-NAV_FUEIP100-1.pdf",
 "https://ipaam.com.vn/wp-content/uploads/2026/10/20260930_Bao-cao-NAV_FUEIP100-1.pdf",
 "https://www.ipaam.com.vn/wp-content/uploads/2026/11/20261031_Bao-cao-NAV_FUEIP100-1.pdf",
 "https://ipaam.com.vn/wp-content/uploads/2026/11/20261031_Factsheet_FUEIP100.pdf",
]
for u in CAND:
    try:
        r = requests.get(u, headers=H, timeout=20, stream=True)
        head = r.raw.read(200, decode_content=True) if r.status_code == 200 else b""
        print(r.status_code, r.headers.get("content-type"), len(head), u)
    except Exception as e:
        print("ERR", type(e).__name__, u)
