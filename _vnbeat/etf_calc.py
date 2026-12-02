import json, re, sys, statistics
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("_vnbeat/etf_pages.json", encoding="utf-8"))
def num(s):
    s = s.strip()
    if s.count(".") >= 1 and len(s.split(".")[-1]) == 3 and "," not in s:
        return float(s.replace(".", ""))
    return float(s.replace(".", "").replace(",", ".")) if s.count(",") else float(s)
for x in d:
    vs = [num(v) for v in x["vols"] if re.fullmatch(r"[0-9.]+", v or "")]
    ps = [num(v) for v in x["pxs"] if re.fullmatch(r"[0-9.,]+", v or "")]
    vals = []
    for v, p in zip(vs, ps):
        vals.append(v * p * 1000 / 1e9)  # thousand VND -> VND, -> VND bn
    med = statistics.median(vals) if vals else None
    print(x["ticker"], "n", len(vals), "median_bn", round(med, 2) if med else None,
          "mean_bn", round(sum(vals)/len(vals), 2) if vals else None,
          "max_bn", round(max(vals), 2) if vals else None)
