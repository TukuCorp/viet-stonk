import sys, re
import requests, fitz

sys.stdout.reconfigure(encoding="utf-8")
url = sys.argv[1]
pages = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [0]
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
r.raise_for_status()
doc = fitz.open(stream=r.content, filetype="pdf")

def rows(page, tol=3.0):
    words = page.get_text("words")
    words.sort(key=lambda w: (round(w[1], 1), w[0]))
    out, cur, cury = [], [], None
    for w in words:
        if cury is None or abs(w[1] - cury) <= tol:
            cur.append(w)
            cury = w[1] if cury is None else cury
        else:
            out.append(sorted(cur, key=lambda z: z[0]))
            cur, cury = [w], w[1]
    if cur:
        out.append(sorted(cur, key=lambda z: z[0]))
    return out

for pno in pages:
    page = doc[pno]
    print(f"=== PAGE {pno+1} === W={page.rect.width:.0f} H={page.rect.height:.0f}")
    for rw in rows(page):
        print(f"{rw[0][1]:7.1f} {rw[0][0]:6.1f} | " + " ".join(f"[{w[0]:.0f}]{w[4]}" for w in rw))
