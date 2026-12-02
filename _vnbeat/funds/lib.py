import sys, os, re, hashlib, json
import requests
from pypdf import PdfReader

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(BASE, "cache")
os.makedirs(CACHE, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}


def get(url, force=False, timeout=60):
    name = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    ext = ".pdf" if ".pdf" in url.lower() else ".html"
    path = os.path.join(CACHE, name + ext)
    meta = path + ".meta.json"
    if os.path.exists(path) and os.path.getsize(path) > 0 and not force:
        m = json.load(open(meta, encoding="utf-8")) if os.path.exists(meta) else {}
        return path, m.get("status"), m.get("ctype", ""), url
    r = requests.get(url, headers=UA, timeout=timeout, allow_redirects=True)
    with open(path, "wb") as f:
        f.write(r.content)
    m = {"url": url, "status": r.status_code, "ctype": r.headers.get("Content-Type", ""), "final": r.url, "len": len(r.content)}
    json.dump(m, open(meta, "w", encoding="utf-8"), ensure_ascii=False)
    return path, r.status_code, m["ctype"], r.url


def pdf_text(path):
    out = path + ".txt"
    if os.path.exists(out):
        return open(out, encoding="utf-8").read()
    r = PdfReader(path)
    chunks = []
    for i, pg in enumerate(r.pages):
        chunks.append(f"\n=== PAGE {i+1} ===\n" + (pg.extract_text() or ""))
    txt = "".join(chunks)
    open(out, "w", encoding="utf-8").write(txt)
    return txt


def lines(path):
    return [l.strip() for l in pdf_text(path).splitlines()]


def grep(path, pats, ctx=0, limit=300, maxn=60):
    ls = lines(path)
    rx = re.compile("|".join(pats), re.I)
    n = 0
    for i, l in enumerate(ls):
        if rx.search(l):
            seg = " | ".join([x for x in ls[max(0, i - ctx): i + ctx + 1] if x])
            print(f"{i}: {seg[:limit]}")
            n += 1
            if n >= maxn:
                break


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    mode = sys.argv[1]
    if mode == "get":
        for u in sys.argv[2:]:
            try:
                p, st, ct, fin = get(u)
                print(f"{st} {os.path.getsize(p):>9} {ct[:30]:30} {p} {u}")
            except Exception as e:
                print("ERR", type(e).__name__, str(e)[:100], u)
    elif mode == "slice":
        path, a, b = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        wid = int(sys.argv[5]) if len(sys.argv) > 5 else 100
        for i, l in enumerate(lines(path)[a:b], start=a):
            if l:
                print(f"{i}: {l[:wid]}")
    elif mode == "grep":
        grep(sys.argv[2], sys.argv[3:])
