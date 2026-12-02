import json, sys, time, urllib.parse, urllib.request

BASE = "https://api.semanticscholar.org/graph/v1/paper/search"


def search(query):
    url = BASE + "?" + urllib.parse.urlencode(
        {"query": query, "limit": 2, "fields": "title,abstract,year,venue,externalIds,citationCount"}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "research-bot"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.load(r)
    except Exception as e:
        return {"error": str(e)}


QUERIES = [
    "Trading of foreign investors and stock returns in an emerging market evidence from Vietnam",
    "Impact of margin cuts on stock returns and trading value Vietnamese stock market",
    "Advance disclosure of insider transactions empirical evidence Vietnamese stock market",
    "Does momentum work evidence from Vietnam stock market",
    "Is liquidity priced in the Vietnamese stock market",
]

for query in QUERIES:
    d = search(query)
    print("#### QUERY:", query)
    if "error" in d:
        print("  ERR", d["error"])
        continue
    for p in d.get("data", [])[:2]:
        print("  TITLE:", p.get("title"))
        print("  YEAR/venue:", p.get("year"), "|", p.get("venue"), "| cites", p.get("citationCount"))
        print("  IDs:", p.get("externalIds"))
        ab = (p.get("abstract") or "").replace(chr(10), " ")
        print("  ABS:", ab[:1300])
    time.sleep(1.5)
