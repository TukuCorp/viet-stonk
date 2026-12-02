import re, sys
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
T = {
 "dc_report": "https://www.dragoncapital.com.vn/individual/vi/report",
 "kim_vn30": "https://koreainvestment.com.vn/en/kim-fund/kim-growth-vn30-etf",
 "kim_vnfin": "https://koreainvestment.com.vn/en/kim-fund/kim-growth-vnfinselect-etf",
 "ma_vn30": "https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vn30",
 "ipaam_etf": "https://www.ipaam.com.vn/vi/quy-etf/",
}
def go(kv):
    k, u = kv
    try:
        r = requests.get(u, headers=H, timeout=20)
        hrefs = re.findall(r'(?:href|src)=["\']([^"\']+)["\']', r.text, re.I)
        pdf = sorted({h for h in hrefs if re.search(r'\.pdf', h, re.I)})
        doc = sorted({h for h in hrefs if re.search(r'doc|bao-cao|report|fact', h, re.I)}) 
        return k, r.status_code, pdf[-10:], doc[:8]
    except Exception as e:
        return k, type(e).__name__, [], []

with ThreadPoolExecutor(max_workers=5) as ex:
    for k, st, pdf, doc in ex.map(go, T.items()):
        print(k, st, "pdfs:", len(pdf))
        for h in pdf:
            print("   PDF", h[:170])
        for h in doc:
            print("   DOC", h[:170])
        sys.stdout.flush()
