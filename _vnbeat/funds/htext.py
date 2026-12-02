import sys, re, html

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raw = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
    raw = re.sub(r"(?is)<(script|style|svg)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", "\n", raw)
    raw = html.unescape(raw)
    lines = [re.sub(r"\s+", " ", l).strip() for l in raw.splitlines()]
    lines = [l for l in lines if l]
    pat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
    for i, l in enumerate(lines):
        if pat is None or pat.search(l):
            print(f"{i}: {l[:200]}")
