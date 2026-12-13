import sys
sys.path.insert(0, "src")
sys.path.insert(0, "_vnstrat/strat-combo")
from datetime import date, timedelta, datetime, timezone
from pathlib import Path
import pandas as pd
from vnq.store import Store
from vnq.market import Market

store = Store(Path("data"))
for on in (date(2016, 1, 4), date(2016, 6, 1), date(2019, 1, 2), date(2024, 1, 2)):
    view = store.as_of(datetime.combine(on, datetime.min.time(), tzinfo=timezone.utc).replace(hour=15))
    mkt = Market(view)
    tickers = ["BVH", "SSI", "VCB", "VIC", "VNM", "MWG", "HPG"]
    bars = mkt.bars(tickers, on - timedelta(days=630), on)
    print("ON", on)
    for t in tickers:
        g = bars[bars.ticker == t].sort_values("date")
        if len(g) < 10:
            print(t, "rows", len(g)); continue
        adj = g["close"] * g["adj_factor"]
        r = adj.pct_change().dropna()
        print(t, "rows", len(g), "adjret min", round(float(r.min()), 3),
              "n<-18%", int((r < -0.18).sum()), "adj_factor range", round(float(g.adj_factor.min()), 3), round(float(g.adj_factor.max()), 3))
