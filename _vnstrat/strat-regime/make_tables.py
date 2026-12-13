import pandas as pd

scr = pd.read_csv("_vnstrat/strat-regime/screen_results.tsv", sep="\t")
print("## Screening top 20 (SCREENED, cost approx 0.30% one-way, T+2)")
cols = ["variant", "cagr", "sharpe", "mdd", "turnover", "beats_market_9_73", "beats_funds_15_56"]
t = scr.head(20)[cols].copy()
for c in ("cagr", "mdd"):
    t[c] = (t[c] * 100).round(2)
t["sharpe"] = t["sharpe"].round(3); t["turnover"] = t["turnover"].round(2)
print("| " + " | ".join(t.columns) + " |")
print("| " + " | ".join("---" for _ in t.columns) + " |")
for _, r in t.iterrows():
    print("| " + " | ".join(str(x) for x in r.tolist()) + " |")
print()
print("## Full screening count:", len(scr), "variants; beats market:", int((scr.cagr > 0.0973).sum()), "; beats funds 15.56%:", int((scr.cagr > 0.1556).sum()))
print("cagr range:", round(float(scr.cagr.min()*100),2), "to", round(float(scr.cagr.max()*100),2))
# family medians
def fam(v):
    for k in ("calm", "broad", "vt", "br", "dd", "tier", "ma50", "ma100", "ma150", "ma200", "momvn", "fastre", "momre", "ng_"):
        if v.startswith(k):
            return k
    return "other"
scr["fam"] = scr.variant.map(fam)
print(scr.groupby("fam")["cagr"].agg(["count", "median", "max"]).round(4).to_string())
