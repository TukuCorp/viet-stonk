from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
store = Store(Path("data"))
# PIT view at 2024-12-31 close ICT = 2024-12-31 08:00 UTC; use 2025-01-01 UTC? careful OOS discipline:
# We must NEVER load >2024-12-31 data. View t = 2024-12-31 15:00 ICT = 08:00 UTC that day.
# But known_at for 2024 bars may be ... check. Use end filter <=2024-12-31 anyway.
t = datetime(2024,12,31,15,0,tzinfo=timezone.utc)
view = store.as_of(t)
bars = view.read("bars_daily", start=date(2015,1,1), end=date(2024,12,31))
print("bars rows", len(bars), "cols", list(bars.columns))
if len(bars):
    print("date min/max", bars["date"].min(), bars["date"].max())
    print("tickers", sorted(bars["ticker"].astype(str).str.upper().unique().tolist()))
    print("sources", bars.get("source", pd.Series(dtype=str)).value_counts().to_dict() if "source" in bars.columns else "no source col")
    print(bars.head(3).to_string())
adj = view.read("adj_factors", start=date(2015,1,1), end=date(2024,12,31))
print("adj rows", len(adj), list(adj.columns) if len(adj) else "")
if len(adj):
    print("adj ex minmax", adj["ex_date"].min(), adj["ex_date"].max(), "tickers", adj["ticker"].nunique())
delist = view.read("delistings")
print("delistings", len(delist))
if len(delist):
    print(delist.to_string())
listings = view.read("listings")
print("listings", len(listings))
if len(listings):
    print(listings.head(60).to_string())
# fund / index check via view tables dates only <=2024
try:
    fn = view.read("fund_nav", start=date(2016,1,1), end=date(2024,12,31))
    print("fund_nav rows", len(fn), fn.get("fund", fn.get("ticker", pd.Series(dtype=str))).value_counts().to_dict() if len(fn) else "")
except Exception as e:
    print("fund_nav err", e)
print("touches_oos check: max bar date <=2024-12-31:", bars["date"].max() if len(bars) else None)
