"""Smoke-test strategy classes on real PIT Market at 2 dates (<=2024)."""

from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

from vnq.market import Market
from vnq.store import Store

from strategies import QualBab, QualCapture, QualClenow, QualWeeklyFrog

ICT = timezone(timedelta(hours=7), "ICT")
ROOT = Path(__file__).resolve().parents[2]
store = Store(ROOT / "data")
cases = [
    ("bab_score2", QualBab(), {"beta_window": 126, "trend_window": 126, "n_hold": 10,
                               "buffer_top": 25, "weighting": "score2", "beta_weight": 0.5,
                               "top_n": 50, "max_weight": 0.25}),
    ("bab_score_sma", QualBab(), {"beta_window": 126, "trend_window": 126, "n_hold": 10,
                                  "buffer_top": 25, "weighting": "score", "use_sma200": True}),
    ("wfrog", QualWeeklyFrog(), {"weeks": 26, "trend_window": 126, "n_hold": 6,
                                 "buffer_top": 20, "weighting": "equal"}),
    ("capture", QualCapture(), {"window": 252, "n_hold": 10, "buffer_top": 25,
                                "use_sma200": True, "weighting": "equal"}),
    ("capture_bab", QualCapture(), {"window": 252, "n_hold": 10, "buffer_top": 25,
                                    "use_sma200": True, "bab_weight": 0.5, "weighting": "score",
                                    "vol_window": 252}),
    ("clenow", QualClenow(), {"window": 252, "n_hold": 10, "buffer_top": 25,
                              "use_sma200": True, "weighting": "equal"}),
]
for on in (date(2020, 1, 2), date(2022, 6, 1)):
    view = store.as_of(datetime.combine(on, time(15, 0), tzinfo=ICT))
    mkt = Market(view)
    for name, strat, params in cases:
        w = strat.target_weights(mkt, on, dict(params))
        tot = float(w.sum()) if len(w) else 0.0
        mx = float(w.max()) if len(w) else 0.0
        print(f"{on} {name}: n={len(w)} sum={tot:.3f} max={mx:.3f} tickers={','.join(sorted(w.index)[:12])}")
print("SMOKE OK")
