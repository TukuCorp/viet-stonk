import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

sys.stdout.reconfigure(encoding="utf-8")
text = Path("vnalpha-vn-stack.md").read_text(encoding="utf-8")
urls = []
for u in re.findall(r"https://[^\s\)]+", text):
    u = u.rstrip(".,;")
    if u not in urls:
        urls.append(u)


def check(url):
    try:
        r = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "vi,en;q=0.8"},
            timeout=20,
            stream=True,
            verify=False,
        )
        return url, r.status_code, r.headers.get("content-type", "")[:40]
    except Exception as exc:
        return url, "ERR", type(exc).__name__


with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(check, urls))

for url, status, note in results:
    print(status, url, "|", note)
print("TOTAL", len(results))
