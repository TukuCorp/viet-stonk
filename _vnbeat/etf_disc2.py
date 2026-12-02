import re, sys, json
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                          "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

TARGETS = {
    "dcvfm": "https://dcvfm.com.vn/",
    "ssiam_vn30": "https://ssiam.com.vn/quy-etf-ssiam-vn30",
    "ssiam_vnfinlead": "https://ssiam.com.vn/quy-etf-ssiam-vnfin-lead",
    "mirae": "https://fundmanagement-miraeasset.com.vn/",
    "vinacap_vn100": "https://vinacapital.com/investment-solutions/onshore-funds/vinacapital-vn100-etf/",
    "kim": "https://kimvietnamfund.vn/",
    "ipaam": "https://ipaam.com.vn/",
}

def one(item):
    key, url = item
    try:
        r = requests.get(url, headers=HEADERS, timeout=12, allow_redirects=True)
        body = r.text
        pdfs = sorted(set(re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', body, re.I)))
        return key, {"status": r.status_code, "final": r.url, "pdfs": pdfs[:20]}
    except Exception as e:
        return key, {"error": type(e).__name__ + ": " + str(e)[:120]}

with ThreadPoolExecutor(max_workers=7) as ex:
    for key, res in ex.map(one, TARGETS.items()):
        print(key, json.dumps(res, ensure_ascii=False))
        sys.stdout.flush()
