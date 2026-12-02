import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

HEAD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
urls = [
    ("overview_all", "https://api-finfo.vndirect.com.vn/v4/company_overview?size=3"),
    ("overview_one", "https://api-finfo.vndirect.com.vn/v4/company_overview?q=code:VNM"),
    ("industries", "https://api-finfo.vndirect.com.vn/v4/industries?size=5"),
    ("master", "https://api-finfo.vndirect.com.vn/v4/master_data?size=3"),
]
for name, url in urls:
    try:
        r = requests.get(url, headers=HEAD, timeout=25)
        print(name, r.status_code, len(r.text), r.text[:500].replace("\n", " "))
    except Exception as exc:
        print(name, "ERR", type(exc).__name__, str(exc)[:150])
