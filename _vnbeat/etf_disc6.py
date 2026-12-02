import re, sys
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
T = {
 "dc_mid": "https://maintenance.dragoncapital.com.vn/cap-nhat-hoat-dong-quy-vfmvndcmidcap/?fund_code=FUEDCMID&report_type=cap-nhat-hoat-dong-quy",
 "ma_reports": "https://fundmanagement-miraeasset.com.vn/bao-cao-tai-chinh",
 "kim_etf": "https://koreainvestment.com.vn/vi/etf",
}
def go(kv):
    k, u = kv
    try:
        r = requests.get(u, headers=H, timeout=20)
        hrefs = re.findall(r'["\']([^"\']+\.pdf[^"\']*)["\']', r.text, re.I)
        return k, r.status_code, sorted(set(hrefs))[-12:]
    except Exception as e:
        return k, type(e).__name__, []

with ThreadPoolExecutor(max_workers=3) as ex:
    for k, st, pdf in ex.map(go, T.items()):
        print(k, st, len(pdf))
        for h in pdf:
            print("   ", h[:180])
        sys.stdout.flush()

for mm, day in [("11", "20261031"), ("10", "20260930")]:
    u = f"https://www.ipaam.com.vn/wp-content/uploads/2026/{mm}/{day}_Factsheet_FUEIP100.pdf"
    try:
        r = requests.get(u, headers=H, timeout=15)
        print("IP100", r.status_code, r.headers.get("content-type"), len(r.content), u)
    except Exception as e:
        print("IP100 ERR", type(e).__name__, u)
