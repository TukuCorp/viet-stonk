from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
store = Store(Path("data"))
t = datetime(2024,12,31,15,0,tzinfo=timezone.utc)
view = store.as_of(t)
adj = view.read("adj_factors", start=date(2015,1,1), end=date(2024,12,31))
print(adj.sort_values(["ticker","ex_date"]).to_string())
bars = view.read("bars_daily", start=date(2015,1,1), end=date(2024,12,31))
print("\nper ticker rows/min/max")
g=bars.groupby(bars["ticker"].astype(str).str.upper()).agg(n=("close","size"), first=("date","min"), last=("date","max"), exch=("exchange","first"))
print(g.to_string())
# check VNINDEX vs E1 gap
idx=bars[bars["ticker"]=="VNINDEX"].sort_values("date")
print("\nVNINDEX 2017-12\n", idx[(idx.date>="2017-11-25")&(idx.date<="2018-01-10")][["date","close"]].to_string())
# check precedence duplicate sources per ticker-date
print("\ndup ticker-date-source combos counts >1 source:")
c=bars.groupby([bars["ticker"].astype(str).str.upper(),"date"])["source"].nunique()
print((c>1).sum(), "of", len(c))
# delistings at later view? DO NOT use >2024 data. Table empty means universe includes delisted while bars exist.
# fund nav columns
fn=view.read("fund_nav", start=date(2016,1,1), end=date(2024,12,31))
print("\nfund_nav cols", list(fn.columns))
print(fn.head(3).to_string())
