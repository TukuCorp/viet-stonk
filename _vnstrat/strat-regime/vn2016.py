import sys
sys.path.insert(0, "src")
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
ICT = timezone(timedelta(hours=7), "ICT")
store = Store(Path("data"))
view = store.as_of(datetime(2024, 12, 31, 15, 0, tzinfo=ICT))
bars = view.read("bars_daily", tickers=["VNINDEX"], start=date(2015, 1, 1), end=date(2024, 12, 31))
bars["date"] = pd.to_datetime(bars["date"])
s = bars.sort_values("date").set_index("date")["close"].astype(float)
for y in range(2016, 2025):
    wy = s[s.index.year == y].dropna()
    prev = s[s.index.year < y].dropna()
    base = float(prev.iloc[-1]) if len(prev) else float(s.loc["2015-12-31"].iloc[-1]) if "2015-12-31" in s.index.astype(str) else None
    print(y, "last", wy.index[-1].date(), float(wy.iloc[-1]), "prev_last", (prev.index[-1].date(), float(prev.iloc[-1])) if len(prev) else None,
          "ret_vs_prevclose=", round(float(wy.iloc[-1]/prev.iloc[-1]-1),4) if len(prev) else None)
