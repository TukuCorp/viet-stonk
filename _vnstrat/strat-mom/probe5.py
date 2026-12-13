import sys, math
sys.path.insert(0, "_vnstrat/strat-mom")
from screen import Screen, START
import numpy as np, pandas as pd
scr = Screen()
vi = scr.vi_close.dropna()
vi = vi[(vi.index>=START)]
print("VNINDEX rows", len(vi), vi.index[0], vi.index[-1])
yrs = (vi.index[-1]-vi.index[0]).days/365.25
print("VNINDEX CAGR %.4f%% total %.3f" % (((vi.iloc[-1]/vi.iloc[0])**(1/yrs)-1)*100, vi.iloc[-1]/vi.iloc[0]))
r = vi.pct_change().dropna(); print("VNINDEX sharpe %.3f mdd %.3f" % (r.mean()/r.std()*math.sqrt(252), (vi/vi.cummax()-1).min()))
# E1 from bars
e1 = scr.bars[scr.bars.ticker=="E1VFVN30"].sort_values("date").set_index("date")["close"]
e1 = e1[e1.index>=START]
print("E1 raw close CAGR %.4f%% (note 2017 gap fault)" % (((e1.iloc[-1]/e1.iloc[0])**(1/((e1.index[-1]-e1.index[0]).days/365.25))-1)*100))
# broad equal weight: mom config n_hold=50 top50 (all ranked held)
for name, cfg in [
 ("broad_all50_mom120", dict(mode="mom",lookback=120,skip=10,vol_window=60,n_hold=50,top_n=50,weighting="equal",max_weight=0.20,freq="M",filter="none",buffer=0)),
 ("broad_all50_riskadj180", dict(mode="riskadj",lookback=180,skip=10,vol_window=60,n_hold=50,top_n=50,weighting="equal",max_weight=0.20,freq="M",filter="none",buffer=0)),
]:
    nav, to = scr.run_config(cfg)
    print(name, scr.metrics(nav,to)[:5])
# buy and hold equal weight top50 at 2016-01-04 universe, no rebalance, from adj_close
uni = scr.universe_at(next(i for i,d in enumerate(scr.dates) if d>=START), 50)
print("initial uni50", uni)
sub = scr.adj_close[uni].dropna(how="any")
sub = sub[sub.index>=START]
vals = (sub/sub.iloc[0]).mean(axis=1)
yrs2=(vals.index[-1]-vals.index[0]).days/365.25
print("B&H EW50 (complete-case) CAGR %.2f%% n=%d" % (((vals.iloc[-1]/vals.iloc[0])**(1/yrs2)-1)*100, len(sub.columns)))
