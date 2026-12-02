"""For each source in sources.json, fetch (or reuse cached) page text and test its check needles.
Accepts '1.170' and '1,170' interchangeably. Writes url_check.csv. Usage: python -X utf8 -I check_sources.py"""
import csv, hashlib, json, re, sys, unicodedata
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnlessons")
PAGES = BASE / "urlcheck" / "pages"
PAGES.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"}
requests.packages.urllib3.disable_warnings()


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d").replace("Đ", "D")
    return re.sub(r"\s+", " ", s).lower()


def get(url):
    p = PAGES / (hashlib.md5(url.encode()).hexdigest()[:12] + ".txt")
    if p.exists() and p.stat().st_size > 500:
        return p.read_text(encoding="utf-8"), "cached"
    try:
        r = requests.get(url, headers=UA, timeout=45, verify=False)
        if r.content[:4] == b"%PDF" or "pdf" in r.headers.get("content-type", ""):
            import fitz
            t = " ".join(pg.get_text() for pg in fitz.open(stream=r.content, filetype="pdf"))
        else:
            import html
            t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", r.text)))
        t = re.sub(r"\s+", " ", t)
        p.write_text(t, encoding="utf-8")
        return t, str(r.status_code)
    except Exception as e:
        return "", f"ERR {type(e).__name__}"


def variants(n):
    n = norm(n)
    v = {n, n.replace(".", ","), n.replace(",", ".")}
    return v


rows = []
for s in json.loads((BASE / "sources.json").read_text(encoding="utf-8")):
    t, st = get(s["url"])
    nt = norm(t)
    hits = {n: any(v in nt for v in variants(n)) for n in s["check"]}
    ok = bool(t) and len(t) > 500 and all(hits.values())
    rows.append([s["id"], s["label"], st, len(t), "PASS" if ok else ("NOFETCH" if len(t) <= 500 else "MISS " + ",".join(k for k, v in hits.items() if not v)), s["url"]])
with open(BASE / "url_check.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "label", "status", "chars", "result", "url"])
    w.writerows(rows)
for r in rows:
    if r[4] != "PASS":
        print(r[0], r[1], r[2], r[4], r[5][:90])
print(sum(r[4] == "PASS" for r in rows), "/", len(rows), "pass")
