import re
from pathlib import Path
from bs4 import BeautifulSoup

html_path = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnalpha/catalyst-bench.html")
out_path = Path(r"C:/Users/tukum/Downloads/viet-stonk/_vnalpha/catalyst-bench.txt")

html = html_path.read_text(encoding="utf-8", errors="replace")
soup = BeautifulSoup(html, "html.parser")

for tag in soup(["script", "style", "noscript", "svg"]):
    tag.decompose()

main = soup.find("main") or soup.find("article") or soup.body
lines = []
for el in main.descendants:
    if getattr(el, "name", None) in ("h1", "h2", "h3", "h4", "p", "li", "figcaption", "th", "td", "blockquote"):
        if el.find(["p", "li", "h1", "h2", "h3", "h4"]):
            continue
        txt = " ".join(el.get_text(" ", strip=True).split())
        if txt:
            prefix = ""
            if el.name.startswith("h"):
                prefix = "#" * int(el.name[1]) + " "
            elif el.name == "li":
                prefix = "- "
            elif el.name == "blockquote":
                prefix = "> "
            lines.append(prefix + txt)

# Deduplicate adjacent identical lines
cleaned = []
for line in lines:
    if not cleaned or cleaned[-1] != line:
        cleaned.append(line)

out_path.write_text("\n\n".join(cleaned), encoding="utf-8")
print(f"Wrote {len(cleaned)} blocks, {out_path.stat().st_size} bytes")
