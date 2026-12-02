"""Fetch every URL cited in the lane files; save normalised text for figure checks.
Usage: python -X utf8 -I fetch_all.py <lane.md> [<lane.md> ...]
Writes C:/Users/tukum/Downloads/viet-stonk/_vnlessons/urlcheck/pages/<hash>.txt and status.csv."""
import csv, hashlib, io, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8")
OUT = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnlessons/urlcheck")
PAGES = OUT / "pages"
PAGES.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d").replace("Đ", "D")
    return re.sub(r"\s+", " ", s)


def to_text(r):
    ct = r.headers.get("content-type", "")
    if "pdf" in ct or r.content[:4] == b"%PDF":
        try:
            import fitz
            doc = fitz.open(stream=r.content, filetype="pdf")
            return " ".join(p.get_text() for p in doc)
        except Exception as e:
            return f"PDFERR {e}"
    t = r.text
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    import html
    return html.unescape(t)


def fetch(url):
    h = hashlib.md5(url.encode()).hexdigest()[:12]
    p = PAGES / f"{h}.txt"
    if p.exists() and p.stat().st_size > 200:
        return url, h, "cached", p.stat().st_size
    try:
        r = requests.get(url, headers=UA, timeout=40, verify=False)
        txt = norm(to_text(r))
        p.write_text(txt, encoding="utf-8")
        return url, h, r.status_code, len(txt)
    except Exception as e:
        return url, h, f"ERR {type(e).__name__}", 0


requests.packages.urllib3.disable_warnings()
urls = []
for f in sys.argv[1:]:
    for u in re.findall(r"https?://[^\s)\]|>\"']+", Path(f).read_text(encoding="utf-8")):
        u = u.rstrip(".,;")
        if u not in urls:
            urls.append(u)
with ThreadPoolExecutor(12) as ex:
    rows = list(ex.map(fetch, urls))
with open(OUT / "status.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["url", "hash", "status", "chars"])
    w.writerows(rows)
bad = [r for r in rows if r[3] < 500]
print(len(rows), "urls;", len(bad), "thin/failed")
for r in bad:
    print("  ", r[2], r[0][:110])
