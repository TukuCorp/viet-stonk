from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
ROOT = Path(__file__).resolve().parents[2]
store = Store(ROOT / "data")
for on in (date(2022, 6, 1), date(2024, 12, 31), date(2019, 6, 3)):
    view = store.as_of(datetime.combine(on, time(15, 0), tzinfo=ICT))
    df = view.read("bars_daily", start=on - timedelta(days=60), end=on)
    print(on, "rows=", len(df), "cols=", list(df.columns)[:4])
    df2 = view.read("bars_daily", tickers=["HPG"], start=on - timedelta(days=60), end=on)
    print("  HPG rows=", len(df2))
