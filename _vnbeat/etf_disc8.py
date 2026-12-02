import re, sys
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
T = {
 "ipaam_cat": "https://www.ipaam.com.vn/vi/category/ipaam-vn100/",
 "ma_sitemap": "https://fundmanagement-miraeasset.com.vn/sitemap.xml",
 "kim_sitemap": "https://koreainvestment.com.vn/sitemap.xml",
}
def go(kv):
    k, u = kv
    try:
        r = requests.get(u, headers=H, timeout=25)
        pdf = sorted({b for b in re.findall(r'["\']([^"\']+\.pdf)["\']', r.text, re.I)})
        return k, r.status_code, pdf[-14:]
    except Exception as e:
        return k, type(e).__name__, []

with ThreadPoolExecutor(max_workers=3) as ex:
    for k, st, pdf in ex.map(go, T.items()):
        print(k, st, len(pdf))
        for p in pdf:
            print("   ", p[:190])
        sys.stdout.flush()
