import sys
from doctext import pdf_text

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    wid = int(sys.argv[4]) if len(sys.argv) > 4 else 110
    lines = [l.strip() for l in pdf_text(path).splitlines()]
    for i, l in enumerate(lines[a:b], start=a):
        if l:
            print(f"{i}: {l[:wid]}")
