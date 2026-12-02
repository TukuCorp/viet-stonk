import sys, re
sys.stdout.reconfigure(encoding="utf-8")
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
pat = sys.argv[2] if len(sys.argv) > 2 else ""
url = sys.argv[1]
r = requests.get(url, headers={"User-Agent": UA}, timeout=45)
soup = BeautifulSoup(r.content.decode("utf-8", errors="replace"), "html.parser")
seen = set()
for a in soup.find_all("a", href=True):
    href = urljoin(url, a["href"])
    label = " ".join(a.get_text(" ", strip=True).split())
    if not label or href in seen:
        continue
    if pat and not re.search(pat, href, re.I):
        continue
    seen.add(href)
    print(f"{label[:80]} | {href}")
