import sys
sys.path.insert(0, "src")
sys.path.insert(0, "_vnstrat/strat-combo")
import pandas as pd
import screen as S

scr = S.Screen()
cfg = S.C("mom126_n10_nosplit_dd50", score="mom126", n_hold=10, nosplit=True, dd_min=0.5)
for row in scr.signal_rows("M"):
    d = scr.dates[row]
    if d.year != 2016:
        continue
    uni = scr.universe_at(row, 50)
    sc = scr.score_series(cfg, row, uni)
    cnt = scr.counts.iloc[row].reindex(uni)
    sc1 = sc.where(cnt >= 100)
    se = scr._feat_row("split_ever", row, uni)
    hp = scr._feat_row("hp252", row, uni)
    sc2 = sc1.where(se < 0.5)
    sc3 = sc2.where(hp >= 0.5)
    print(d, "uni", len(uni), "sc", int(sc.notna().sum()), "cnt>=100", int(sc1.notna().sum()),
          "nosplit", int(sc2.notna().sum()), "dd50", int(sc3.notna().sum()),
          "splitflagged_in_uni", [t for t in uni if se.get(t, 0) > 0.5][:12])
# FPT / VIC adj return minima in screen panel 2015
for t in ("FPT", "VIC", "DPM"):
    r = scr.rets[t].dropna()
    bad = r[r < -0.18]
    print(t, "screen-panel splitlike:", [(str(i), round(float(v), 3)) for i, v in bad.items()][:6],
          "min2015", round(float(r["2015"].min()), 3) if len(r["2015"]) else None)
