import re, sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}

def anchors(url, pat):
    r = requests.get(url, headers=H, timeout=25)
    out = []
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', r.text, re.S | re.I):
        href, txt = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        txt = " ".join(txt.split())
        if re.search(pat, txt + " " + href, re.I):
            out.append((txt[:110], href[:120]))
    return out

for u, pat in [
    ("https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vn30", r"factsheet|tháng 10|10/2026|báo cáo"),
    ("https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vndiamond", r"factsheet|tháng 10|10/2026|báo cáo"),
]:
    print("##", u)
    try:
        for t, h in anchors(u, pat)[:12]:
            print("  ", t, "|", h)
    except Exception as e:
        print("  ERR", type(e).__name__)

print("## KIM page hints")
try:
    r = requests.get("https://koreainvestment.com.vn/en/kim-fund/kim-growth-vn30-etf", headers=H, timeout=25)
    for m in re.finditer(r'(?:data-[a-z-]+|src|href)=["\']([^"\']*(?:api|factsheet|storage)[^"\']*)["\']', r.text, re.I):
        print("   ", m.group(1)[:140])
except Exception as e:
    print("   ERR", type(e).__name__)

print("## Dragon midcap variants")
B = "https://dragoncapitalprod.blob.core.windows.net/cms1public/"
for n in ["MR_DCVFMVNMIDCAP", "MR_DCVFM_VNMIDCAP", "MR_DCVFMVNMIDCAPETF", "MR_DCVFM_VNMidCap", "MR_DCVFMVNDCMIDCAP"]:
    u = f"{B}{n}_202610_VIE.pdf"
    try:
        r = requests.get(u, headers=H, timeout=12)
        print("   ", r.status_code, len(r.content), u[-60:])
    except Exception as e:
        print("   ERR", type(e).__name__)
