import pandas as pd, json
df = pd.read_csv("_vnstrat/strat-mom/screen_results.tsv", sep="\t")
names = ["blend_both_fixed","mom120s5_both_fixed","high252_both_fixed","mom120s0_both_fixed","mom150s0_both_fixed","mom120s0_n20_excllimit","mom120s0_top50_n20","c2like_mom20_n20_top50_invvol","hyst_mom120s10_n8_b20","mom_L60_s10","donchian55_prior"]
cols=["name","cagr","sharpe","mdd","turnover","worst_year"]+[f"ret{y}" for y in range(2016,2025)]
sub=df[df.name.isin(names)].set_index("name").reindex(names)
print(sub[cols[1:]].to_string())
print("\ncounts:", len(df), "beats_market", int(df["beats_market_9.73"].sum()), "beats_funds", int(df["beats_funds_15.56"].sum()))
# subperiod screened CAGR approx from annual returns for top3 candidates
for n in names[:3]:
    r=sub.loc[n]
    import numpy as np
    def cagr(years):
        g=1.0
        for y in years: g*=(1+float(r[f"ret{y}"]))
        return g**(1/len(years))-1
    print(n, "2016-19 CAGR %.2f%% 2020-24 CAGR %.2f%%" % (cagr(range(2016,2020))*100, cagr(range(2020,2025))*100))
