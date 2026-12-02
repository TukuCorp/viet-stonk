import sys, os, re, json, hashlib

import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
TXT = os.path.join(BASE, "credit_txt")
RAW = os.path.join(BASE, "credit_raw")
os.makedirs(TXT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)

HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
}


def norm(t):
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


def pdf_text(path):
    try:
        from pypdf import PdfReader

        return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
    except Exception:
        import pdfplumber

        with pdfplumber.open(path) as pdf:
            return "\n".join((p.extract_text() or "") for p in pdf.pages)


def get(url, name=None):
    key = name or hashlib.md5(url.encode()).hexdigest()[:12]
    out = os.path.join(TXT, key + ".txt")
    if os.path.exists(out) and "--force" not in sys.argv:
        return {"key": key, "cached": True, "chars": os.path.getsize(out)}
    r = requests.get(url, headers=HDRS, timeout=120, allow_redirects=True)
    ct = r.headers.get("Content-Type", "").lower()
    if "pdf" in ct or url.lower().split("?")[0].endswith(".pdf") or r.content[:4] == b"%PDF":
        raw = os.path.join(RAW, key + ".pdf")
        with open(raw, "wb") as f:
            f.write(r.content)
        text = pdf_text(raw)
    else:
        soup = BeautifulSoup(r.content, "html.parser")
        for bad in soup(["script", "style", "noscript", "svg"]):
            bad.decompose()
        title = soup.title.get_text(strip=True) if soup.title else ""
        text = title + "\n" + soup.get_text("\n")
    text = norm(text)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    return {"key": key, "status": r.status_code, "chars": len(text)}


def find(key, pats, width=280, limit=8):
    p = os.path.join(TXT, key + ".txt")
    if not os.path.exists(p):
        return [{"err": "missing " + key}]
    flat = re.sub(r"\s+", " ", open(p, encoding="utf-8").read())
    hits = []
    seen = set()
    for pat in pats:
        for m in re.finditer(pat, flat, re.I):
            s = max(0, m.start() - width // 2)
            snip = flat[s:m.end() + width]
            if snip[:80] in seen:
                continue
            seen.add(snip[:80])
            hits.append(snip)
            if len(hits) >= limit:
                return hits
    return hits


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "get":
        print(json.dumps(get(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None), ensure_ascii=False))
    elif cmd == "find":
        pats = sys.argv[3].split("||")
        w = int(sys.argv[4]) if len(sys.argv) > 4 else 280
        lim = int(sys.argv[5]) if len(sys.argv) > 5 else 8
        for h in find(sys.argv[2], pats, w, lim):
            print("-", h)
