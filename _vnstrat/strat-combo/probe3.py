import sys
sys.path.insert(0, "src")
sys.path.insert(0, "_vnstrat/strat-combo")
import pandas as pd
import screen as S

scr = S.Screen()
cfg = S.C("mom126_n10_nosplit_dd50", score="mom126", n_hold=10, nosplit=True, dd_min=0.5)
held = []
for row in scr.signal_rows("M"):
    d = scr.dates[row]
    if d.year != 2016:
        continue
    w, held = scr.build(cfg, row, held, "main")
    sel = [(scr.tickers[i], round(float(w[i]), 3)) for i in range(len(w)) if w[i] > 0]
    print("SCREEN", d, sel)

tr = pd.read_csv("_vnstrat/strat-combo/trades_combo_funnel_mom126_nosplit_dd50_ssi.csv", parse_dates=["date", "signal_date"])
t16 = tr[tr.date.dt.year == 2016]
for sd, g in t16.groupby("signal_date"):
    buys = [(r.ticker, int(r.shares)) for r in g.itertuples() if r.side == "buy"]
    sells = [(r.ticker, int(r.shares)) for r in g.itertuples() if r.side == "sell"]
    print("EXACT sig", str(sd.date()), "buys", buys, "sells", sells)
