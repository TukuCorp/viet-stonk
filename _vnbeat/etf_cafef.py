import re, sys
from concurrent.futures import ThreadPoolExecutor
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
U = [
 "https://cafef.vn/du-lieu/fuemav30-3017539/fuemav30-bao-cao-hoat-dong-dau-tu-thang-102026.chn",
 "https://cafef.vn/du-lieu/fuemavnd-3017945/fuemavnd-bao-cao-hoat-dong-dau-tu-thang-102026.chn",
 "https://cafef.vn/du-lieu/fuekiv30-3017944/fuekiv30-bao-cao-hoat-dong-dau-tu-thang-102026.chn",
 "https://cafef.vn/du-lieu/fuekivfs-3017942/fuekivfs-bao-cao-hoat-dong-dau-tu-thang-102026.chn",
 "https://cafef.vn/du-lieu/fuedcmid-3017524/fuedcmid-bao-cao-hoat-dong-dau-tu-thang-102026.chn",
]
def go(u):
    try:
        r = requests.get(u, headers=H, timeout=25)
        pdf = sorted(set(re.findall(r'["\']([^"\']+\.pdf[^"\']*)["\']', r.text, re.I)))
        return u.split("/")[5], r.status_code, pdf[:6]
    except Exception as e:
        return u.split("/")[5], type(e).__name__, []

with ThreadPoolExecutor(max_workers=5) as ex:
    for k, st, pdf in ex.map(go, U):
        print(k, st, len(pdf))
        for p in pdf:
            print("   ", p[:200])
        sys.stdout.flush()
