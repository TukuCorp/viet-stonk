import sys
sys.path.insert(0, "_vnstrat/strat-mom")
from screen import Screen
import pandas as pd
scr = Screen()
ma = scr.ma(200)
for d in ["2016-06-01","2016-12-01","2017-06-01"]:
    dt = pd.Timestamp(d).date()
    row = scr.dates.index(dt) if dt in scr.dates else max(i for i,x in enumerate(scr.dates) if x<=dt)
    print("\n===", scr.dates[row])
    df = pd.DataFrame({"close": scr.adj_close.iloc[row], "ma200": ma.iloc[row]})
    df["above"] = df.close > df.ma200
    print(df.sort_values("close", ascending=False).head(40).to_string())
    print("above count", int(df.above.sum()), "ma NaN", int(df.ma200.isna().sum()))
