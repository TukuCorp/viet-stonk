import sys
import requests, fitz

sys.stdout.reconfigure(encoding="utf-8")
url = sys.argv[1]
pages = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0]
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
r.raise_for_status()
doc = fitz.open(stream=r.content, filetype="pdf")
for pno in pages:
    page = doc[pno]
    blocks = [b for b in page.get_text("blocks") if b[6] == 0]
    blocks.sort(key=lambda b: (round(b[1] / 4), b[0]))
    print(f"=== PAGE {pno+1} ===")
    for b in blocks:
        t = " ".join(b[4].split())
        if t:
            print(t)
