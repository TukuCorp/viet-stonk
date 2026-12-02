import sys, os, re, hashlib, json
import requests
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "raw")
TXT = os.path.join(BASE, "txt")
os.makedirs(RAW, exist_ok=True)
os.makedirs(TXT, exist_ok=True)

HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "vi,en;q=0.8",
}

def slug(name):
    s = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-")
    return s[:80] if s else hashlib.md5(name.encode()).hexdigest()[:10]

def norm(t):
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()

def get(url, name=None):
    key = slug(name or url)
    try:
        r = requests.get(url, headers=HDRS, timeout=60)
    except Exception as e:
        return {"key": key, "err": str(e)[:120]}
    ct = r.headers.get("Content-Type", "")
    out = os.path.join(TXT, key + ".txt")
    if "pdf" in ct.lower() or url.lower().endswith(".pdf"):
        open(os.path.join(RAW, key + ".pdf"), "wb").write(r.content)
        return {"key": key, "pdf": True, "status": r.status_code, "bytes": len(r.content)}
    html = r.text
    open(os.path.join(RAW, key + ".html"), "w", encoding="utf-8").write(html)
    soup = BeautifulSoup(html, "html.parser")
    for bad in soup(["script", "style", "noscript", "svg"]):
        bad.decompose()
    txt = norm(soup.get_text("\n"))
    open(out, "w", encoding="utf-8").write(txt)
    return {"key": key, "status": r.status_code, "chars": len(txt)}

def find(key, pats, width=260, limit=6):
    p = os.path.join(TXT, key + ".txt")
    if not os.path.exists(p):
        return [{"err": "no text for " + key}]
    t = open(p, encoding="utf-8").read()
    flat = re.sub(r"\s+", " ", t)
    hits = []
    for pat in pats:
        for m in re.finditer(pat, flat, re.I):
            s = max(0, m.start() - width // 2)
            hits.append({"pat": pat, "snip": flat[s:m.end() + width]})
            if len(hits) >= limit:
                break
    return hits

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pdftxt":
        import fitz
        key = sys.argv[2]
        doc = fitz.open(os.path.join(RAW, key + ".pdf"))
        parts = []
        for i, page in enumerate(doc):
            parts.append("\n[page %d]\n" % (i + 1))
            parts.append(page.get_text("text"))
        txt = norm("\n".join(parts))
        open(os.path.join(TXT, key + ".txt"), "w", encoding="utf-8").write(txt)
        print(json.dumps({"key": key, "pages": doc.page_count, "chars": len(txt)}))
        sys.exit(0)
    if cmd == "get":
        print(json.dumps(get(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None), ensure_ascii=False))
    elif cmd == "find":
        key = sys.argv[2]
        pats = sys.argv[3].split("||")
        w = int(sys.argv[4]) if len(sys.argv) > 4 else 260
        lim = int(sys.argv[5]) if len(sys.argv) > 5 else 6
        for h in find(key, pats, w, lim):
            print(json.dumps(h, ensure_ascii=False))
