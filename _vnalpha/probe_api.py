import json
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

HEAD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

tests = [
    ("ssi_group", "https://iboard-query.ssi.com.vn/v2/stock/group?group=HOSE"),
    ("vnd_price", "https://api-finfo.vndirect.com.vn/v4/stock_prices?sort=date:desc&size=2&q=code:VNM"),
    ("tcbs_price", "https://apipubaws.tcbs.com.vn/stock-insight/v1/stock/second-tc-price?tickers=VNM"),
]

for name, url in tests:
    try:
        r = requests.get(url, headers=HEAD, timeout=20)
        body = r.text[:600].replace("\n", " ")
        print(name, r.status_code, len(r.text), body)
    except Exception as exc:
        print(name, "ERR", type(exc).__name__, str(exc)[:200])
