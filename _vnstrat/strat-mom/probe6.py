import sys
sys.path.insert(0, "_vnstrat/strat-mom")
from screen import Screen
import numpy as np, pandas as pd
scr = Screen()
raw = scr.bars.copy()
raw["ticker"]=raw["ticker"].str.upper()
# use non-adj tickers raw close jumps < -25% single day
adj_tickers={"BVH","SSI","VCB","VIC","VNM"}
for tkr, g in raw.sort_values("date").groupby("ticker"):
    if tkr in ("VNINDEX","E1VFVN30"): continue
    c = g.drop_duplicates("date").sort_values("date").set_index("date")["close"].astype(float)
    r = c.pct_change()
    big = r[r < -0.25]
    if len(big):
        print(tkr, "ADJ" if tkr in adj_tickers else "   ", len(big), [(str(d), round(float(v),2)) for d,v in big.head(6).items()])
print("--- FPT sample closes around big drops / yearly")
fpt = raw[raw.ticker=="FPT"].drop_duplicates("date").sort_values("date")
print(fpt.groupby(fpt["date"].dt.year if hasattr(fpt["date"],"dt") else pd.to_datetime(fpt["date"]).dt.year)["close"].last())
print("adj tickers raw vs vndirect duplicate price check BVH same-date sources:")
bvh = raw[raw.ticker=="BVH"]
piv = bvh.pivot_table(index="date", columns="source", values="close", aggfunc="first")
both = piv.dropna(axis=0, how="any")
if both.shape[1]>=2:
    ratio = (both.iloc[:,0]/both.iloc[:,1]).describe()
    print(ratio.to_string()); print(both.head().to_string())
