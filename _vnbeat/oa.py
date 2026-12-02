import json, sys, urllib.parse, urllib.request

BASE = "https://api.openalex.org/works"


def search(query, n=2):
    url = BASE + "?" + urllib.parse.urlencode(
        {"search": query, "per-page": n, "mailto": "research@example.org"}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "research-bot (research@example.org)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def abstract(inv):
    if not inv:
        return ""
    pos = []
    for w, idxs in inv.items():
        for i in idxs:
            pos.append((i, w))
    pos.sort()
    return " ".join(w for _, w in pos)


if len(sys.argv) > 1:
    QUERIES = json.load(open(sys.argv[1], encoding="utf-8-sig"))
else:
    QUERIES = []
for query in QUERIES:
    print("#### QUERY:", query)
    try:
        d = search(query)
    except Exception as e:
        print("  ERR", e)
        continue
    for p in d.get("results", []):
        print("  TITLE:", p.get("title"))
        print("  YEAR:", p.get("publication_year"), "| VENUE:", (p.get("primary_location") or {}).get("source", {}) and ((p.get("primary_location") or {}).get("source") or {}).get("display_name"))
        print("  DOI:", p.get("doi"), "| cites:", p.get("cited_by_count"))
        print("  ABS:", abstract(p.get("abstract_inverted_index"))[:1400])
