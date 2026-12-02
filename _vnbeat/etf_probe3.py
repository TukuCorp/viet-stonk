import sys
import requests

sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0"}
B = "https://dragoncapitalprod.blob.core.windows.net/cms1public/"
CAND = []
for name in ["MR_DCVFM_VNMidCapETF", "MR_DCVFM_VNMidcapETF", "MR_DCVFM_MidCapETF",
             "MR_DCVFM_VNMidCapETF_Monthly", "MF_DCVFM_VNMidCapETF"]:
    for m in ["202610", "202609"]:
        CAND.append(f"{name}_{m}_VIE.pdf")
for c in CAND:
    try:
        r = requests.get(B + c, headers=H, timeout=15)
        print(r.status_code, len(r.content), c)
    except Exception as e:
        print("ERR", type(e).__name__, c)
