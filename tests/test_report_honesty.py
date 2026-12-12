"""Real-data regressions: cadence-neutral risk, short histories, price jumps."""

from datetime import date, timedelta

import pandas as pd

from vnq.report.collect import _metrics_daily
from vnq.report.html import render


def test_risk_does_not_depend_on_publishing_cadence():
    days = [d.date() for d in pd.bdate_range("2020-01-06", periods=520)]
    values = [100 * (1.001 ** i) * (1.02 if (i // 5) % 2 else 1.0) for i in range(len(days))]
    daily = pd.Series(values, index=days)
    weekly = daily[[d.weekday() == 4 for d in days]]
    a, b = _metrics_daily(daily), _metrics_daily(weekly)
    assert abs(a["vol"] - b["vol"]) < 0.01
    assert abs(a["sharpe"] - b["sharpe"]) < 0.1


def _series(sid, kind, nav, cagr):
    return {
        "id": sid, "label": sid, "kind": kind, "nav": nav, "dd": [0.0 if v else None for v in nav],
        "metrics": {"cagr": cagr, "vol": 0.1, "sharpe": 1.0, "mdd": -0.1, "total_return": 1.0,
                    "first_date": "2016-01-08"},
        "annual": {"2016": cagr},
    }


def test_short_history_fund_is_not_best_and_jumps_are_flagged():
    dates = [(date(2016, 1, 8) + timedelta(weeks=i)).isoformat() for i in range(12)]
    full = [1.0] * 6 + [1.4] * 6
    short = [None] * 8 + [1.0, 1.1, 1.2, 1.3]
    html = render({
        "meta": {"start": "2016-01-01", "end": "2016-03-31", "cost": "ssi"},
        "dates": dates,
        "series": [_series("OLDFUND", "fund", full, 0.10), _series("NEWFUND", "fund", short, 0.30)],
        "costs": [], "gate": [], "skipped": [],
    })
    tile = html.split("Best fund", 1)[1][:200]
    assert "OLDFUND" in tile
    assert "NEWFUND (from 2016)" in html
    assert "Data warning" in html and "OLDFUND +40%" in html
