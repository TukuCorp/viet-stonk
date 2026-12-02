import sys, re
import requests

sys.stdout.reconfigure(encoding="utf-8")
u = "https://dragoncapitalprod.blob.core.windows.net/cms1public?restype=container&comp=list&maxresults=5000&prefix=MR_DCVFM"
r = requests.get(u, timeout=40)
print("status", r.status_code, "bytes", len(r.text))
if r.status_code == 200:
    names = re.findall(r"<Name>([^<]+)</Name>", r.text)
    hits = [n for n in names if re.search(r"2026(09|10|11)", n)]
    for n in hits:
        print(n)
    print("total", len(names), "hits", len(hits))
