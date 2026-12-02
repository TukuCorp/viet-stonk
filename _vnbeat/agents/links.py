import sys, re, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"}


def main():
    url = sys.argv[1]
    pat = re.compile(sys.argv[2] if len(sys.argv) > 2 else ".", re.I)
    r = requests.get(url, headers=UA, timeout=40)
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for a in soup.find_all("a", href=True):
        h = urljoin(url, a["href"])
        if pat.search(h) and h not in out:
            out.append(h)
    print(f"LINKS {url} status={r.status_code} n={len(out)}")
    for h in out[:80]:
        print(h)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
