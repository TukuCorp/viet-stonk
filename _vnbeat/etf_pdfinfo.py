import sys
import requests, fitz

sys.stdout.reconfigure(encoding="utf-8")
u = sys.argv[1]
r = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
doc = fitz.open(stream=r.content, filetype="pdf")
print("pages", doc.page_count)
for i in range(min(doc.page_count, 12)):
    pg = doc[i]
    t = pg.get_text("text")
    print(i + 1, "chars", len(t), "imgs", len(pg.get_images(full=True)), "drawings", len(pg.get_drawings()))
