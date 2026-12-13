from datetime import date, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store

s = Store(Path("data"))
v = s.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=timezone.utc))
b = v.read("bars_daily", start=date(2016, 1, 1), end=date(2024, 12, 31))
a = v.read("adj_factors", start=date(2016, 1, 1), end=date(2024, 12, 31))
print("bars cols:", list(b.columns), "rows:", len(b))
print("adj_factors tickers:", sorted(a["ticker"].unique().tolist()) if len(a) else [])
if "adj_close" in b.columns:
    print("adj_close non-null:", b["adj_close"].notna().sum())
b = b.sort_values(["ticker", "date"])
b["ret"] = b.groupby("ticker")["close"].pct_change()
big_drops = b[b["ret"] < -0.10][["ticker", "date", "close", "ret", "source"]]
print("Single-day drops < -10%:", len(big_drops), "distinct tickers:", big_drops["ticker"].nunique())
print(big_drops.head(20).to_string(index=False))
