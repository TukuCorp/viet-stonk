import re, sys, json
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

out = {}
for key, url in TARGETS.items():
    try:
        r = requests.get(url, headers=HEADERS, timeout=25, allow_redirects=True)
        pdfs = sorted(set(re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', r.text, re.I)))
        links = sorted(set(re.findall(r'href=["\']([^"\']*(?:factsheet|fact-sheet|bao-cao|report)[^"\']*)["\']', r.text, re.I)))
        out[key] = {"status": r.status_code, "final": r.url, "pdfs": pdfs[:25], "links": links[:25]}
    except Exception as e:
        out[key] = {"error": str(e)[:200]}

print(json.dumps(out, ensure_ascii=False, indent=1))
