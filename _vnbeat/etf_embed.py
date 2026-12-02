import re, sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

for u, pat in [
    ("https://koreainvestment.com.vn/vi/etf", r"etf-fund-docs|factsheet|__NEXT_DATA__|storage/"),
    ("https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vn30", r"Upload/|\.pdf|__NEXT_DATA__|api/"),
]:
    try:
        r = requests.get(u, headers=H, timeout=25)
        body = r.text
        print("##", u, r.status_code, len(body))
        for m in sorted(set(re.findall(r'[^"\'\s]{0,60}(?:etf-fund-docs|factsheet|__NEXT_DATA__|Upload/[^"\'\s]{0,90})[^"\'\s]{0,60}', body)))[:12]:
            print("   ", m[:190])
    except Exception as e:
        print("## ERR", type(e).__name__, u)
