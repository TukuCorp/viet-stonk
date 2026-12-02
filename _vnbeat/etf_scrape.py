import re, sys, json
from concurrent.futures import ThreadPoolExecutor
import requests, urllib3

urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
TICK = ["E1VFVN30", "FUESSV30", "FUEMAV30", "FUEKIV30", "FUEVFVND", "FUEMAVND",
        "FUESSVFL", "FUEKIVFS", "FUEDCMID", "FUEVN100", "FUEIP100", "FUESSV50", "FUEKIVND"]

def lines_of(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    txt = re.sub(r"(?s)<[^>]+>", "\n", html).replace("&nbsp;", " ")
    out = [" ".join(l.split()) for l in txt.split("\n")]
    return [l for l in out if l]

def grab(t):
    u = f"https://etf.com.vn/san-pham/{t}"
    r = requests.get(u, headers=H, timeout=30, verify=False)
    r.encoding = "utf-8"
    L = lines_of(r.text)
    d = {"ticker": t, "http": r.status_code, "n": len(L)}
    def after(label, k=1):
        for i, l in enumerate(L):
            if l == label and i + k < len(L):
                return L[i + 1:i + 1 + k]
        return None
    d["aum"] = after("Quy mô Vốn hóa Quỹ (AUM)")
    d["ter"] = after("TER:") or after("TER")
    d["units"] = after("triệu chứng chỉ quỹ lưu hành")
    d["spread"] = after("Độ rộng Spread:")
    d["vol_day"] = after("KL ngày:")
    d["price"] = None
    for i, l in enumerate(L):
        if re.fullmatch(r"[0-9.]+₫", l or ""):
            d["price"] = [l, L[i+1] if i+1 < len(L) else None, L[i+3] if i+3 < len(L) else None]
            break
    # top holdings: pattern ticker, name, sector, weight%
    hold = []
    for i, l in enumerate(L):
        if re.fullmatch(r"[A-Z]{3}", l) and i + 3 < len(L) and re.fullmatch(r"\d+(\.\d+)?", L[i+3] or ""):
            hold.append((l, L[i+3]))
        if l.startswith("Top 10"):
            pass
    d["top"] = hold[:10]
    # 10-session volumes
    vols, prices = [], []
    for i, l in enumerate(L):
        if l == "Vol:" and i + 1 < len(L):
            vols.append(L[i + 1])
        if l == "Giá" and i + 3 < len(L) and L[i + 1] == ":" and L[i + 3] == "k":
            prices.append(L[i + 2])
    d["vols"] = vols[:10]
    d["pxs"] = prices[:10]
    # performance block if any
    perf = {}
    for i, l in enumerate(L):
        if re.search(r"Hiệu suất|Lợi nhuận", l, re.I) and len(l) < 80:
            perf.setdefault(l, L[i+1:i+7])
    d["perf"] = perf
    return d

with ThreadPoolExecutor(max_workers=6) as ex:
    res = list(ex.map(grab, TICK))
json.dump(res, open("_vnbeat/etf_pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in res:
    print(d["ticker"], d["http"], "aum", d["aum"], "ter", d["ter"], "units", d["units"], "spread", d["spread"], "vols", d["vols"][:5])
