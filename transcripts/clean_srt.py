"""Turn a rolling YouTube auto-caption .srt into linear text + paragraph transcript."""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1])
raw = src.read_text(encoding="utf-8")

ts = r"(\d{2}):(\d{2}):(\d{2}),(\d{3})"
pat = re.compile(rf"^\s*(\d+)\s*\n{ts} --> {ts}\s*\n(.*?)(?=\n\s*\n|\Z)", re.S | re.M)

cues = []
for m in pat.finditer(raw):
    _idx, h, mi, s, ms, _h2, _m2, _s2, _ms2, body = m.groups()
    start = int(h) * 3600 + int(mi) * 60 + int(s) + int(ms) / 1000
    text = " ".join(line.strip() for line in body.strip().splitlines())
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if text:
        cues.append((start, text))

# Collapse rolling duplicates: drop any cue whose text is contained in the previous text
linear = []
for start, text in cues:
    if linear:
        prev_start, prev_text = linear[-1]
        if text.lower() in prev_text.lower():
            continue
        if prev_text.lower() in text.lower():
            linear[-1] = (prev_start, text)
            continue
    linear.append((start, text))

def mmss(t):
    return f"{int(t) // 60:02d}:{int(t) % 60:02d}"

lines = []
buf = []
buf_start = None
for start, text in linear:
    if buf_start is None:
        buf_start = start
    buf.append(text)
    joined = " ".join(buf)
    if len(joined) > 700 or re.search(r"[.?!]$", text) and len(joined) > 350:
        lines.append(f"[{mmss(buf_start)}] {joined}")
        buf, buf_start = [], None
if buf:
    lines.append(f"[{mmss(buf_start)}] " + " ".join(buf))

out = "\n\n".join(lines)
Path(sys.argv[2]).write_text(out + "\n", encoding="utf-8")
print(f"cues={len(cues)} linear={len(linear)} paragraphs={len(lines)}")
words = len(re.sub(r"\[.*?\]", "", out).split())
print(f"words={words} chars={len(out)}")
print(out[:1500])
