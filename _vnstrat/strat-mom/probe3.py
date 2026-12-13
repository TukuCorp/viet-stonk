import pandas as pd, numpy as np
df = pd.read_csv("_vnstrat/strat-mom/screen_results.tsv", sep="\t")
cols=[c for c in df.columns if c.startswith("ret20")]
print(df.sort_values("cagr",ascending=False).head(12)[["name","cagr","sharpe","mdd"]+cols].to_string(index=False))
print("\nfull log head:")
print(open("_vnstrat/strat-mom/screen_log.txt",encoding="utf-8").read().splitlines()[:35])
