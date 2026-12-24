"""Copy what VNDirect lacks (VNINDEX, fund NAVs) into data/honest and check the result.

The check replays the 2026-12-24 diagnosis: equal weight in the real monthly top 50
must land near 6% a year, far under the 21% of the hindsight list. Data <= 2024 only.
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from vnq.market import panel_market_factory
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
END = date(2024, 12, 31)


def main() -> None:
    old, new = Store(Path("data")), Store(Path("data/honest"))
    now = datetime.now(timezone.utc)
    if not len(new.as_of(now).read("fund_nav")):
        index = old.as_of(now).read("bars_daily", tickers=["VNINDEX"])
        index = index[index["source"] == "cafef"]
        print("VNINDEX rows", new.ingest("bars_daily", index))
        print("fund rows", new.ingest("fund_nav", old.as_of(now).read("fund_nav")))
    view = new.as_of(datetime(END.year, END.month, END.day, 15, tzinfo=ICT))
    bars = view.read("bars_daily", start=date(2016, 1, 1))
    daily = bars.groupby("date")["ticker"].nunique()
    print("tickers", bars["ticker"].nunique(), "days", len(daily), "thin days", daily[daily < 200].to_dict())
    gone = view.read("delistings")
    print("delisted by 2024:", len(gone), "adj events:", len(view.read("adj_factors")))
    market = panel_market_factory(new, END)(view)
    days = list(daily.index)
    ends = [d for d, n in zip(days, days[1:], strict=False) if d.month != n.month]
    growth, overlap = 1.0, []
    for start, stop in zip(ends, [*ends[1:], days[-1]], strict=True):
        names = [t for t in market.universe(start, 51) if t != "E1VFVN30"][:50]
        growth *= float((1 + market.returns(names, start, stop).fillna(0)).prod().mean())
        overlap.append(len(names))
    years = (days[-1] - ends[0]).days / 365.25
    print(f"equal-weight real top 50: {growth ** (1 / years) - 1:.2%} a year")
    etf = market.series("E1VFVN30", date(2016, 1, 1), END)
    print(f"E1VFVN30: {(etf.iloc[-1] / etf.iloc[0]) ** (365.25 / (etf.index[-1] - etf.index[0]).days) - 1:.2%}, "
          f"largest gap {pd.Series(pd.to_datetime(etf.index)).diff().max().days} days")


if __name__ == "__main__":
    main()
