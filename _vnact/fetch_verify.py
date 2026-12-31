"""Fetch each cited URL once; write concise plain-text evidence snippets.

No raw HTML/JSON is written out. Output is _vnact/evidence.md with
status lines and short text windows around claimed numbers/terms.
"""
import csv
import re
import ssl
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_vnact" / "evidence.md"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

KEY_TERMS = [
    "management fee", "expense ratio", "ongoing charges", "TER",
    "per year", "per month", "per annum", "VND", "commission",
    "redemption", "subscription", "minimum", "since inception",
    "YTD", "return", "tracking error", "NAV", "fee",
]


class Stripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag in ("p", "div", "tr", "li", "h1", "h2", "h3", "h4", "td", "br"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def to_text(raw: bytes, ctype: str, url: str) -> str:
    if "pdf" in ctype or url.lower().split("?")[0].endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(BytesIO(raw))
            pages = []
            for i, page in enumerate(reader.pages[:12]):
                try:
                    pages.append(page.extract_text() or "")
                except Exception:
                    pages.append("")
            return "\n".join(pages)
        except Exception as exc:
            return f"[PDF-EXTRACT-FAILED {type(exc).__name__}: {exc}]"
    text = raw.decode("utf-8", errors="replace")
    if "<html" in text[:2000].lower() or "<body" in text[:5000].lower():
        p = Stripper()
        try:
            p.feed(text)
            text = " ".join(p.parts)
        except Exception:
            text = re.sub(r"<[^>]+>", " ", text)
    return text


def norm(s: str) -> str:
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def claim_numbers(row):
    blob = row["annual_cost"] + " " + row["evidence_metric"]
    nums = re.findall(r"\d{1,3}(?:[,\.]\d{3})*(?:\.\d+)?%?|\d+\.\d+%?", blob)
    seen = []
    for n in nums:
        if n not in seen:
            seen.append(n)
    return seen


def snippets(text: str, row):
    low = text.lower()
    targets = []
    for n in claim_numbers(row):
        core = n.rstrip("%").strip()
        if len(core) >= 2:
            targets.append(core)
    for t in KEY_TERMS:
        targets.append(t.lower())
    found = []  # (pos, label, window)
    used = []
    for t in targets:
        start = 0
        hits = 0
        while hits < 2:
            pos = low.find(t, start)
            if pos < 0:
                break
            if all(abs(pos - u) > 120 for u in used):
                win = text[max(0, pos - 110): pos + 190]
                found.append((pos, t, norm(win)))
                used.append(pos)
            start = pos + len(t)
            hits += 1
        if len(found) >= 14:
            break
    found.sort()
    return [f"[{t}] {w}" for _, t, w in found[:12]]


def main():
    rows = list(csv.DictReader((ROOT / "research/lanes/vnopt-sample.tsv").open(encoding="utf-8"), delimiter="\t"))
    lines = [f"# Evidence snippets (derived text, not raw HTML)  rows={len(rows)}", ""]
    summary = []
    ctx = ssl.create_default_context()
    for row in rows:
        rid = row["id"]
        url = row["url"]
        status = "?"
        ctype = ""
        final = ""
        text = ""
        err = ""
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=25, context=ctx) as resp:
                status = str(resp.status)
                ctype = resp.headers.get("Content-Type", "")
                final = resp.geturl()
                raw = resp.read(4_000_000)
            text = to_text(raw, ctype, final)
        except urllib.error.HTTPError as e:
            status = f"HTTP {e.code}"
            err = e.reason or ""
            try:
                raw = e.read(200_000)
                text = to_text(raw, e.headers.get("Content-Type", "") if e.headers else "", url)
            except Exception:
                text = ""
        except Exception as e:
            status = "ERROR"
            err = f"{type(e).__name__}: {e}"
            text = ""
        ntext = norm(text)
        snips = snippets(ntext, row) if ntext else []
        summary.append(f"{rid}\t{status}\t{len(ntext)}\t{ctype[:60]}")
        lines.append(f"## {rid}  [{row['label']}]  status={status} len={len(ntext)} ctype={ctype}")
        lines.append(f"URL: {url}")
        if final and final != url:
            lines.append(f"FINAL: {final}")
        if err:
            lines.append(f"ERR: {err}")
        lines.append(f"CLAIM_COST: {row['annual_cost']}")
        lines.append(f"CLAIM_METRIC: {row['evidence_metric']}")
        if snips:
            lines.append("SNIPPETS:")
            for s in snips:
                lines.append(f"- {s[:340]}")
        else:
            lines.append("SNIPPETS: (none / empty text)")
        lines.append("")
        print(summary[-1], flush=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
