import sys, time
sys.path.insert(0, "src")
sys.path.insert(0, "_vnstrat/strat-regime")
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from vnq.store import Store
from vnq.market import Market
from strategies import RegimeGateMom, BreadthMom, VolTargetMom, HybridWeeklyRegimeMom

ICT = timezone(timedelta(hours=7), "ICT")
store = Store(Path("data"))
tests = [
    ("regime_gate_mom blend", RegimeGateMom(), dict(gate_mode="ma", gate_ma=150, mom_window=126, sel="momblend", req_ma=200, n_hold=15, top_n=50), date(2021,6,1)),
    ("regime_gate_mom blend bear", RegimeGateMom(), dict(gate_mode="ma", gate_ma=150, mom_window=126, sel="momblend", req_ma=200, n_hold=15, top_n=50), date(2022,6,1)),
    ("breadth_mom", BreadthMom(), dict(breadth_ma=100, mom_window=126, req_ma=0, n_hold=12, top_n=50), date(2021,6,1)),
    ("vol_target_mom", VolTargetMom(), dict(vol_window=60, target_vol=0.20, mom_window=126, n_hold=12, top_n=50), date(2021,6,1)),
    ("hybrid calmhalf mid-month", HybridWeeklyRegimeMom(), dict(gate_mode="calmhalf", gate_ma=150, gate_ma_lo=50, calm_vol_pct=15.0, sel="momblend", req_ma=0, n_hold=15, top_n=50), date(2021,6,15)),
    ("hybrid calmhalf month-start", HybridWeeklyRegimeMom(), dict(gate_mode="calmhalf", gate_ma=150, gate_ma_lo=50, calm_vol_pct=15.0, sel="momblend", req_ma=0, n_hold=15, top_n=50), date(2021,6,1)),
    ("hybrid calmhalf 2016-03", HybridWeeklyRegimeMom(), dict(gate_mode="calmhalf", gate_ma=150, gate_ma_lo=50, calm_vol_pct=15.0, sel="momblend", req_ma=0, n_hold=15, top_n=50), date(2016,3,1)),
]
for name, strat, params, on in tests:
    t0 = time.time()
    market = Market(store.as_of(datetime(on.year, on.month, on.day, 15, 0, tzinfo=ICT)))
    try:
        w = strat.target_weights(market, on, params)
        print(name, on, f"{time.time()-t0:.1f}s n={len(w)} sum={float(w.sum()):.3f} top={list(w.sort_values(ascending=False).head(3).items())}")
    except Exception as e:
        print(name, on, "ERR", type(e).__name__, e, f"{time.time()-t0:.1f}s")
