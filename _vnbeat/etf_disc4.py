import re, sys, json
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
T = {
 "dc_e1v": "https://dautu.dragoncapital.com.vn/product/etf/e1vfvn30",
 "dc_fvnd": "https://dautu.dragoncapital.com.vn/product/etf/fuevfvnd",
 "ma_vnd": "https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vndiamond",
 "ma_vn30": "https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vn30",
 "kim_vn30": "https://koreainvestment.com.vn/en/kim-fund/kim-growth-vn30-etf",
 "ipaam": "https://www.ipaam.com.vn/vi/home/",
}
def go(kv):
    k, u = kv
    try:
        r = requests.get(u, headers=H, timeout=20)
        hrefs = re.findall(r'href=["\']([^"\']+)["\']', r.text, re.I)
        pick = sorted({h for h in hrefs if re.search(r'factsheet|fact-sheet|bao-cao|report|.pdf', h, re.I)})
        return k, r.status_code, pick[:18]
    except Exception as e:
        return k, type(e).__name__, []

with ThreadPoolExecutor(max_workers=6) as ex:
    for k, st, pick in ex.map(go, T.items()):
        print(k, st)
        for h in pick:
            print("   ", h[:160])
        sys.stdout.flush()
