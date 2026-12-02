import sys
sys.stdout.reconfigure(encoding="utf-8")
import requests
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
for u in sys.argv[1:]:
    try:
        r = requests.get(u, headers={"User-Agent": UA}, timeout=25, stream=True)
        print(f"{r.status_code} {r.headers.get('content-type','')[:30]:30s} {len(r.content)} {u}")
        r.close()
    except Exception as e:
        print(f"ERR {type(e).__name__} {u}")
