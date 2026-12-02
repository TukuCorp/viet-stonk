import sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0"}
B = "https://dragoncapitalprod.blob.core.windows.net/cms1public/"
NAMES = ["MR_DCVFM_VN30ETF", "MR_DCVFM_VNDiamondETF", "MR_DCVFM_VNMidCapETF"]
SUF = ["202610_VIE.pdf", "202610_ENG.pdf"]
for n in NAMES:
    for s in SUF:
        u = B + n + "_" + s
        try:
            r = requests.get(u, headers=H, timeout=15)
            print(r.status_code, len(r.content), u)
        except Exception as e:
            print("ERR", type(e).__name__, u)
