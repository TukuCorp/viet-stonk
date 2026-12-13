import sys
sys.path.insert(0, "src")
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from vnq.store import Store

store = Store(Path("data"))
ICT_END = datetime(2024, 12, 31, 15, 0, tzinfo=timezone(timedelta(hours=7)))
view = store.as_of(ICT_END)
for table, kwargs in [
    ("bars_daily", dict(start=date(2015,1,1), end=date(2024,12,31))),
    ("adj_factors", dict()),
    ("delistings", dict()),
    ("listings", dict()),
]:
    try:
        df = view.read(table, **kwargs)
        print(table, "rows", 0 if df is None else len(df))
        if df is not None and len(df):
            print(" cols", list(df.columns))
            for c in ("date","ticker","ex_date","effective_date"):
                if c in df.columns:
                    s = df[c].astype(str)
                    print(" ", c, "min", s.min(), "max", s.max(), "nuniq", df[c].nunique())
            if "ticker" in df.columns:
                tickers = sorted(df["ticker"].astype(str).str.upper().unique())
                print(" tickers n=", len(tickers), tickers[:80])
            if table=="bars_daily" and "date" in df.columns:
                # counts per year (only <=2024 by query)
                import pandas as pd
                d = pd.to_datetime(df["date"])
                print(df.assign(y=d.dt.year).groupby("y").size().to_dict())
                # known_at range?
                if "known_at" in df.columns:
                    print(" known_at min/max", df["known_at"].min(), df["known_at"].max())
    except Exception as e:
        print(table, "ERR", type(e).__name__, e)
