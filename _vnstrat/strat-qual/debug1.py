from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from vnq.market import Market
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
store = Store(Path("data"))
on = date(2022, 6, 1)
view = store.as_of(datetime.combine(on, time(15, 0), tzinfo=ICT))
mkt = Market(view)
uni = mkt.universe(on, 50)
print("universe n=", len(uni), uni[:8])
start = on - timedelta(days=486)
rets = mkt.returns(uni[:5], start, on)
print("rets shape", rets.shape)
print(rets.iloc[-3:, :3].to_string())
s = mkt.series("VNINDEX", start, on)
print("vnindex n=", len(s), "head", list(s.head(3).items())[:2], "tail", list(s.tail(2).items()))
bars = mkt.bars(uni[:3], start, on)
print("bars n=", len(bars), list(bars.columns))
