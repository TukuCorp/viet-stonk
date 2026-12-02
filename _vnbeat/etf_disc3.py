import re, sys, json
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

def pdfs(url, keep=r"factsheet|fact-sheet"):
    try:
        r = requests.get(url, headers=H, timeout=15)
        got = sorted(set(re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', r.text, re.I)))
        return r.status_code, [u for u in got if re.search(keep, u, re.I)][-8:]
    except Exception as e:
        return None, [type(e).__name__]

T = {
 "vinacap_vn100_ft": "https://vinacapital.com/investment-solutions/onshore-funds/vinacapital-vn100-etf/",
 "dragon_home": "https://www.dragoncapital.com.vn/",
 "dragon_etf": "https://dautu.dragoncapital.com.vn/product/etf/e1vfvn30",
 "ssiam_vn30_en": "https://ssiam.com.vn/en/fund-information-VN30",
 "mirae_vn30": "https://fundmanagement-miraeasset.com.vn/quy-etf-mafm-vn30",
 "ipaam_vn100": "https://www.ipaam.com.vn/vi/home/",
}
with ThreadPoolExecutor(max_workers=6) as ex:
    for k, (st, lst) in zip(T, ex.map(lambda kv: pdfs(kv[1]), T.items())):
        print(k, st, json.dumps(lst, ensure_ascii=False)[:1400])
        sys.stdout.flush()
