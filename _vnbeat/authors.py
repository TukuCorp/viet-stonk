import json, urllib.request

DOIS = [
    "10.1016/j.irfa.2017.05.007",
    "10.1007/s12197-026-09773-x",
    "10.1016/j.irle.2023.106137",
    "10.1111/1759-3441.12249",
    "10.1002/rfe.1149",
    "10.1002/rfe.70052",
    "10.1016/j.qref.2021.07.001",
    "10.5539/ijef.v8n7p207",
    "10.1016/j.pacfin.2023.102176",
    "10.1016/j.jbef.2017.12.002",
]

for doi in DOIS:
    url = "https://api.openalex.org/works/https://doi.org/" + doi
    req = urllib.request.Request(url, headers={"User-Agent": "research-bot (mailto:research@example.org)"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            d = json.load(r)
        names = [a["author"]["display_name"] for a in d.get("authorships", [])]
        print(doi, "|", d.get("publication_year"), "|", "; ".join(names))
    except Exception as e:
        print(doi, "ERR", e)
