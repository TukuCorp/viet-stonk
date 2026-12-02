import json, re, sys, urllib.request

if len(sys.argv) > 1:
    DOIS = json.load(open(sys.argv[1], encoding="utf-8-sig"))
else:
    DOIS = []

for doi in DOIS:
    url = "https://api.crossref.org/works/" + doi
    req = urllib.request.Request(url, headers={"User-Agent": "research-bot (mailto:research@example.org)"})
    print("#### DOI:", doi)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            m = json.load(r)["message"]
    except Exception as e:
        print("  ERR", e)
        continue
    print("  TITLE:", " ".join(m.get("title", [])))
    print("  JOURNAL:", " ".join(m.get("container-title", [])), "| YEAR:", (m.get("issued") or {}).get("date-parts"))
    ab = m.get("abstract") or ""
    ab = re.sub(r"<[^>]+>", " ", ab)
    ab = re.sub(r"\s+", " ", ab).strip()
    print("  ABS:", ab[:1600] if ab else "(none)")
