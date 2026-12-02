import sys, io
import requests, fitz

sys.stdout.reconfigure(encoding="utf-8")
url = sys.argv[1]
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
r.raise_for_status()
doc = fitz.open(stream=r.content, filetype="pdf")
for i, page in enumerate(doc):
    t = page.get_text("text")
    print(f"=== PAGE {i+1} ===")
    print(t.strip()[:4000])
