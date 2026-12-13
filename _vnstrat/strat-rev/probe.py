from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
store = Store(Path("data"))
view = store.as_of(datetime(2024,12,31,15,0,tzinfo=timezone.utc))
bars = view.read("bars_daily", start=date(2015,1,1), end=date(2024,12,31))
print("bars rows", len(bars), "dates", bars["date"].min(), bars["date"].max())
print("cols", list(bars.columns))
print("tickers", sorted(bars["ticker"].astype(str).str.upper().unique()))
print(bars.groupby(bars["ticker"].astype(str).str.upper()).size().describe())
adj = view.read("adj_factors", start=date(2015,1,1), end=date(2024,12,31))
print("adj rows", len(adj))
if len(adj):
    print(sorted(adj["ticker"].astype(str).str.upper().unique()))
    print(adj.groupby(adj["ticker"].astype(str).str.upper()).size())
print("sources", bars["source"].value_counts().to_dict() if "source" in bars.columns else "no source")
print("exch", bars.groupby([bars["ticker"].astype(str).str.upper(),"exchange"]).size().head(20))
# value_vnd coverage / zeros
print("value nulls", bars["value_vnd"].isna().sum() if "value_vnd" in bars.columns else None)
print("vol nulls", bars["volume"].isna().sum() if "volume" in bars.columns else None)
# one ticker sample tail
sub = bars[bars["ticker"].astype(str).str.upper()=="VCB"].sort_values("date").tail(3)
print(sub.to_string())
