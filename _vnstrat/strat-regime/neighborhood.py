import pandas as pd
df = pd.read_csv("_vnstrat/strat-regime/screen_results.tsv", sep="\t")
cols = ["variant", "cagr", "sharpe", "mdd", "turnover", "beats_market_9_73"]
# neighborhoods around the three exact candidates (SCREENED evidence)
groups = {
    "hybrid_calmhalf_blend15": ["calmhalf150_50_v15_momblend_top15_MselWexp", "calmhalf150_50_v20_momblend_top15_reqMA200", "calmre150_50_v15_momblend_top15_reqMA200_MselWexp", "calmre150_50_v15_momblend_top15_reqMA200", "ma150_momblend_top15_reqMA200_MselWexp", "ma150_momblend_top15_reqMA200"],
    "ma150_blend15_req200_monthly": ["ma150_momblend_top15_reqMA200", "ma150_momblend_top12_reqMA200", "momblend_top20_ma150_reqMA200", "momblend_top25_ma150_reqMA200", "ma100_momblend_top12_reqMA200", "ma150_mom126_top12_reqMA200", "ma150_momblend_top15_reqMA200_MselWexp"],
    "tier100_50_mom126_req200": ["tier100_50_mom126_top12_reqMA200", "tier150_50_mom126_top12_reqMA200", "ma100_mom126_top12_reqMA200", "ma150_mom126_top12_reqMA200", "mao100_30_mom126_top12_reqMA200", "mao150_30_mom126_top12_reqMA200"],
    "breadth_br3_100_mom126": ["br3_100_mom126_top12", "br3_200_mom126_top12", "brlin_100_mom126_top12", "brpos60_mom126_top12", "ma150+br3_100_mom126_top12", "br3_50_mom126_top12_reqMA200"],
}
rows = []
for g, names in groups.items():
    sub = df[df["variant"].isin(names)].copy()
    sub.insert(0, "group", g)
    rows.append(sub[["group"] + cols])
out = pd.concat(rows).sort_values(["group", "cagr"], ascending=[True, False])
out.to_csv("_vnstrat/strat-regime/neighborhood.tsv", sep="\t", index=False, encoding="utf-8")
print(out.to_string(index=False))
