"""Second fetch for 4 rows: print only windows around specific terms."""
import re
import ssl
import urllib.request
from io import BytesIO
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
CTX = ssl.create_default_context()


class Stripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag in ("p", "div", "tr", "li", "h1", "h2", "h3", "td", "br"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        raw = r.read(6_000_000)
        ctype = r.headers.get("Content-Type", "")
    if "pdf" in ctype or url.lower().split("?")[0].endswith(".pdf"):
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(raw))
        return "\n".join((p.extract_text() or "") for p in reader.pages)
    text = raw.decode("utf-8", errors="replace")
    p = Stripper()
    p.feed(text)
    return " ".join(p.parts)


def show(name, url, terms):
    print(f"===== {name} =====")
    try:
        text = re.sub(r"\s+", " ", fetch(url))
    except Exception as e:
        print(f"ERROR {type(e).__name__}: {e}")
        return
    print(f"len={len(text)}")
    low = text.lower()
    for t in terms:
        pos = low.find(t.lower())
        cnt = low.count(t.lower())
        print(f"-- term [{t}] count={cnt}")
        start = 0
        shown = 0
        while shown < 2:
            pos = low.find(t.lower(), start)
            if pos < 0:
                break
            print("   ..." + text[max(0, pos - 160): pos + 260] + "...")
            start = pos + len(t)
            shown += 1
    print()


show("data_ssc_pdf_pipeline",
     "https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&dDocName=APPSSCGOVVN1620166575&dID=175284&filename=41.pdf",
     ["quarterly financial statements", "Article 14", "within 20 days", "within 30 days", "consolidated financial statements"])
show("hybrid_midcap_vesaf_sat",
     "https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VESAF_Monthly-Factsheet_Oct-2026-EN.pdf",
     ["1.75", "Management fee", "19.2"])
show("hybrid_div_income_core",
     "https://vps.com.vn/en/post/dividends-and-what-you-need-to-know",
     ["5%", "personal income tax", "tax", "dividend"])
show("hybrid_vn_plus_global",
     "https://www.legal500.com/intelligence/vietnam/corporate-commercial-law/3-things-about-overseas-securities-investment-by-vietnamese-residents",
     ["own account", "securities firms", "eligible securities", "SBV", "individuals"])
