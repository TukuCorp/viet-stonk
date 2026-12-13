import sys
sys.path.insert(0, "_vnstrat/strat-mom")
from screen import Screen
import pandas as pd
scr = Screen()
ma = scr.ma(200)
for d in ["2016-01-04","2016-02-01","2016-06-01","2016-12-01"]:
    row = scr.dates.index(pd.Timestamp(d).date())
    uni = scr.universe_at(row, 50)
    above = scr.adj_close.iloc[row].reindex(uni) > ma.iloc[row].reindex(uni)
    momp = scr.mom(120,10).iloc[row].reindex(uni) > 0
    print(d, "uni", len(uni), "aboveMA200", int(above.sum()), "mom120s10>0", int(momp.sum()), "both", int((above&momp).sum()))
print("ma200 first valid date per ticker (sample FPT, VCB, MWG):")
for t in ["FPT","VCB","MWG"]:
    s = ma[t].dropna()
    print(t, s.index[0] if len(s) else None)
print("adj_close rows 2015:", sum(1 for d in scr.dates if d.year==2015), "first date", scr.dates[0])
print("mom120s10 first valid FPT:", scr.mom(120,10)["FPT"].dropna().index[0])
