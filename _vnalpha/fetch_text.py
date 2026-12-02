import io
import re
import sys
import unicodedata
from pathlib import Path

import requests

sys.stdout.reconfigure(encoding="utf-8")

HEAD = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/140 Safari/537.36",
    "Accept-Language": "en,vi;q=0.8",
}
TEXT_DIR = Path("C:/Users/tukum/Downloads/viet-stonk/_vnalpha/texts")
TEXT_DIR.mkdir(parents=True, exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.replace("đ", "d").replace("Đ", "D")).lower()


def pdf_text(blob):
    import fitz

    doc = fitz.open(stream=blob, filetype="pdf")
    return "\n".join(page.get_text("text") for page in doc)


def html_text(blob):
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(blob, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    return "\n".join(
        " ".join(el.get_text(" ", strip=True).split())
        for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "td", "th"])
    )


def fetch(slug, url, patterns, width=340):
    try:
        r = requests.get(url, headers=HEAD, timeout=60)
    except Exception as exc:
        print(f"[{slug}] FETCH ERROR {type(exc).__name__}: {str(exc)[:160]}")
        return
    ctype = r.headers.get("content-type", "")
    body = r.content
    if "pdf" in ctype or url.lower().endswith(".pdf") or body[:4] == b"%PDF":
        try:
            text = pdf_text(body)
        except Exception as exc:
            print(f"[{slug}] PDF PARSE ERROR {exc}")
            return
    else:
        text = html_text(body)
    path = TEXT_DIR / f"{slug}.txt"
    path.write_text(text, encoding="utf-8")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    print(f"[{slug}] status={r.status_code} bytes={len(body)} lines={len(lines)} saved={path.name}")
    hits = 0
    for ln in lines:
        n = norm(ln)
        if any(p in n for p in patterns):
            print("  >", ln[:width])
            hits += 1
            if hits >= 14:
                break


if __name__ == "__main__":
    import json

    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for item in spec:
        fetch(item["slug"], item["url"], [norm(p) for p in item["patterns"]])
