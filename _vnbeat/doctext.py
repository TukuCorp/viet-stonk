import sys, os, re, json
from pypdf import PdfReader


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


def show(path, pats, ctx=0, limit=400):
    txt = pdf_text(path)
    lines = [l.strip() for l in txt.splitlines()]
    rx = re.compile("|".join(pats), re.I)
    n = 0
    for i, l in enumerate(lines):
        if rx.search(l):
            seg = " | ".join([x for x in lines[max(0, i - ctx): i + ctx + 1] if x])
            print(f"{i}: {seg[:limit]}")
            n += 1
            if n > 60:
                break


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pats = sys.argv[2:] or ["."]
    show(sys.argv[1], pats)
