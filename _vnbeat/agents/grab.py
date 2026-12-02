import sys, re, io, json
import requests
from bs4 import BeautifulSoup

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9,vi;q=0.8"}


def text_of(url, timeout=40):
    r = requests.get(url, headers=UA, timeout=timeout, allow_redirects=True)
    ct = r.headers.get("content-type", "")
    if "charset" not in ct.lower():
        r.encoding = "utf-8"
    if "pdf" in ct or url.lower().endswith(".pdf"):
        import fitz
        doc = fitz.open(stream=r.content, filetype="pdf")
        body = "\n".join(p.get_text() for p in doc)
        title = doc.metadata.get("title") or ""
        return r.status_code, title, body
    soup = BeautifulSoup(r.text, "html.parser")
    for bad in soup(["script", "style", "noscript", "svg"]):
        bad.decompose()
    title = (soup.title.get_text(strip=True) if soup.title else "")
    body = soup.get_text("\n")
    body = re.sub(r"[ \t\r\f\v]+", " ", body)
    body = re.sub(r"\n\s*\n+", "\n", body)
    return r.status_code, title, body


def main():
    args = sys.argv[1:]
    if not args:
        print("usage: grab.py URL [kw1|kw2|...] [--width N] [--hits N] [--head N]")
        return 2
    url = args[0]
    kws = []
    width, hits, head = 260, 3, 0
    i = 1
    while i < len(args):
        a = args[i]
        if a == "--width":
            width = int(args[i + 1]); i += 2
        elif a == "--hits":
            hits = int(args[i + 1]); i += 2
        elif a == "--head":
            head = int(args[i + 1]); i += 2
        else:
            kws.extend([k for k in a.split("|") if k]); i += 2 - 1
    try:
        code, title, body = text_of(url)
    except Exception as e:
        print("ERR", url, type(e).__name__, str(e)[:200])
        return 1
    print("URL:", url)
    print("STATUS:", code, "| TITLE:", title[:160], "| CHARS:", len(body))
    flat = re.sub(r"\s+", " ", body)
    if head:
        print("HEAD:", flat[:head])
    for kw in kws:
        pat = re.compile(kw, re.I)
        n = 0
        for m in pat.finditer(flat):
            s = max(0, m.start() - width // 3)
            print(f"[{kw}] ..." + flat[s:s + width].strip() + "...")
            n += 1
            if n >= hits:
                break
        if n == 0:
            print(f"[{kw}] NOHIT")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
