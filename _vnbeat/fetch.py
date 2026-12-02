import sys, os, re, json
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
os.makedirs(OUT, exist_ok=True)

def get(url, name):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        data = r.read()
    path = os.path.join(OUT, name)
    with open(path, "wb") as f:
        f.write(data)
    return len(data), path

if __name__ == "__main__":
    url, name = sys.argv[1], sys.argv[2]
    n, p = get(url, name)
    print(json.dumps({"bytes": n, "path": p}))
