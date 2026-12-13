import sys
sys.path.insert(0, "src")
from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store

store = Store(Path("data"))
view = store.as_of(datetime(2024, 12, 31, 15, tzinfo=timezone.utc))
bars = view.read("bars_daily", start=date(2015, 1, 1), end=date(2024, 12, 31))
adj = view.read("adj_factors", start=date(2015, 1, 1), end=date(2024, 12, 31))
print("adj tickers", sorted(adj.ticker.unique()) if len(adj) else adj)
if len(adj):
    print(adj.groupby("ticker").size().to_string())
    print(adj.head(20).to_string())
rank = {"vietstock": 0, "cafef_delisted": 1, "cafef": 2, "vndirect": 3}
bars["ticker"] = bars["ticker"].astype(str).str.upper()
bars["date"] = pd.to_datetime(bars["date"]).dt.date
bars["_r"] = bars["source"].astype(str).str.lower().map(rank).fillna(4)
bars = bars.sort_values("_r", kind="stable").drop_duplicates(["ticker", "date"], keep="first")
for t, g in bars.groupby("ticker"):
    if t in ("VNINDEX", "E1VFVN30"):
        continue
    g = g.sort_values("date")
    r = g["close"].pct_change()
    bad = g[r < -0.18]
    if len(bad):
        print(t, "n_splitlike", len(bad), "worst", round(float(r.min()), 3),
              "dates", [str(d) for d in bad["date"][:8]])
print("--- single day <-18% count total ---")
# VNINDEX check
vi = bars[bars.ticker == "VNINDEX"].sort_values("date")
print("VNINDEX", vi.date.min(), vi.date.max(), len(vi), float(vi.close.iloc[0]), float(vi.close.iloc[-1]))
e = bars[bars.ticker == "E1VFVN30"].sort_values("date")
print("E1VF", e.date.min(), e.date.max(), len(e))
# 2017-12 gap
sub = e[(e.date >= date(2017, 11, 20)) & (e.date <= date(2018, 1, 15))]
print(sub[["date", "close"]].to_string(index=False))
