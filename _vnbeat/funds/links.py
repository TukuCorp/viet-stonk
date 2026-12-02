import sys, re, os, urllib.parse

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path = sys.argv[1]
    base = sys.argv[2] if len(sys.argv) > 2 else ""
    html = open(path, encoding="utf-8", errors="ignore").read()
    seen = set()
    for m in re.finditer(r'href=["\']([^"\']+)["\']', html, re.I):
        u = urllib.parse.urljoin(base, m.group(1).replace("&amp;", "&"))
        if not re.search(r"\.pdf|factsheet|document|report|monthly", u, re.I):
            continue
        if u in seen:
            continue
        seen.add(u)
        print(u[:170])
