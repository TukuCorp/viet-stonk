import sys
sys.path.insert(0, "src")
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
ICT = timezone(timedelta(hours=7), "ICT")
store = Store(Path("data"))
view = store.as_of(datetime(2024,12,31,15,0,tzinfo=ICT))
bars = view.read("bars_daily", start=date(2015,1,1), end=date(2024,12,31))
bars["ticker"]=bars["ticker"].astype(str).str.upper()
bars["date"]=pd.to_datetime(bars["date"]).dt.normalize()
rank={"vietstock":0,"cafef_delisted":1,"cafef":2,"vndirect":3}
bars["_r"]=bars["source"].astype(str).str.lower().map(rank).fillna(4).astype(int)
bars=bars.sort_values("_r",kind="stable").drop_duplicates(["ticker","date"],keep="first")
dates=pd.Index(sorted(bars["date"].unique()))
close=bars.pivot(index="date",columns="ticker",values="close").reindex(index=dates)
stocks=[t for t in close.columns if t not in ("VNINDEX","E1VFVN30")]
P=close[stocks]
ma200=P.rolling(200,min_periods=200).mean()
mom126=P/P.shift(126)-1
for d in ["2016-01-04","2016-03-01","2016-06-01","2016-09-01","2016-12-01","2017-01-03"]:
    ts=pd.Timestamp(d)
    if ts not in P.index:
        # nearest
        ts=P.index[P.index<=ts][-1]
    i=P.index.get_loc(ts)
    above=(P.iloc[i]>ma200.iloc[i])
    both=above & (mom126.iloc[i]>0)
    print(d,"idxdate",ts.date(),"nP",int(P.iloc[i].notna().sum()),"nMA200",int(ma200.iloc[i].notna().sum()),"aboveMA200",int(above.sum()),"above+mom>0",int(both.sum()))
    print("  ", list(both[both].index)[:15])
vn=close["VNINDEX"]
for w in (100,150,200):
    ma=vn.rolling(w,min_periods=w).mean()
    print("VN ma",w,"2016-01..12 above count", int((vn.loc["2016-01-01":"2016-12-31"]>ma.loc["2016-01-01":"2016-12-31"]).sum()), "of", int(vn.loc["2016-01-01":"2016-12-31"].notna().sum()))
