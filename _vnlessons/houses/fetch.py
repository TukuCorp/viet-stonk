import sys, os, re, hashlib, json
sys.stdout.reconfigure(encoding="utf-8")
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "texts")
os.makedirs(OUT, exist_ok=True)

def slug(url, ext):
    h = hashlib.md5(url.encode()).hexdigest()[:8]
    name = re.sub(r"[^a-zA-Z0-9]+", "-", urlparse(url).path)[-40:].strip("-")
    return f"{name}-{h}.{ext}"

def fetch(url, timeout=45):
    r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9,vi;q=0.8"}, timeout=timeout)
    r.raise_for_status()
    return r

def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "svg"]):
        t.decompose()
    title = soup.title.get_text(strip=True) if soup.title else ""
    txt = soup.get_text("\n")
    lines = [re.sub(r"[ \t]+", " ", l).strip() for l in txt.split("\n")]
    lines = [l for l in lines if l]
    return title, "\n".join(lines)

def main():
    url = sys.argv[1]
    force = "--force" in sys.argv
    r = fetch(url)
    ctype = r.headers.get("content-type", "")
    if "pdf" in ctype or url.lower().endswith(".pdf"):
        from io import BytesIO
        import pdfplumber
        path = os.path.join(OUT, slug(url, "txt"))
        if force or not os.path.exists(path):
            parts = []
            with pdfplumber.open(BytesIO(r.content)) as pdf:
                for i, p in enumerate(pdf.pages):
                    parts.append(f"[[page {i+1}]]")
                    parts.append(p.extract_text() or "")
            body = "\n".join(parts)
            open(path, "w", encoding="utf-8").write(body)
        body = open(path, encoding="utf-8").read()
        print(json.dumps({"file": path, "chars": len(body), "head": body[:300]}, ensure_ascii=False))
        return
    html = r.content.decode("utf-8", errors="replace")
    if "Ã" in html[:2000] and "charset" in html[:3000].lower():
        pass
    title, body = extract(html)
    path = os.path.join(OUT, slug(url, "txt"))
    open(path, "w", encoding="utf-8").write(title + "\n\n" + body)
    print(json.dumps({"file": path, "chars": len(body), "title": title}, ensure_ascii=False))

if __name__ == "__main__":
    main()
