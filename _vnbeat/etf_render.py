import sys, os
import requests, fitz

sys.stdout.reconfigure(encoding="utf-8")
url, outdir, pages = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True)
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
doc = fitz.open(stream=r.content, filetype="pdf")
for p in [int(x) for x in pages.split(",")]:
    pg = doc[p]
    pix = pg.get_pixmap(dpi=300)
    fp = os.path.join(outdir, f"p{p+1}.png")
    pix.save(fp)
    print("saved", fp, pix.width, pix.height)
