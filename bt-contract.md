# bt contract: shared by lanes btdata and btviz

Interfaces:
- `vnq.report.collect.collect(store, *, trials_path, reports_dir, start=date(2016,1,1), end=date(2024,12,31), cost="ssi", market_factory=None) -> dict`  (btdata)
- `vnq.report.html.render(data: dict) -> str`  (btviz; pure function, no I/O, stdlib only)

The dict (also saved as JSON; must be json.dumps-able, no NaN: use null):
```json
{
 "meta": {"generated": "2026-12-11T00:00:00+00:00", "start": "2016-01-01", "end": "2024-12-31", "cost": "ssi"},
 "dates": ["2016-01-08", "..."],
 "series": [
  {"id": "c1_etf_trend", "label": "C1 ETF trend", "kind": "strategy",
   "nav": [1.0, 1.01], "dd": [0.0, -0.02],
   "metrics": {"cagr": 0.081, "vol": 0.17, "sharpe": 0.51, "mdd": -0.29, "total_return": 1.02, "first_date": "2016-01-04"},
   "annual": {"2016": 0.05, "2017": 0.21}}
 ],
 "costs": [{"strategy": "c1_etf_trend", "cost": "retail", "cagr": 0.076, "sharpe": 0.48, "mdd": -0.30}],
 "gate": [{"strategy": "c1_etf_trend", "passed": false, "criteria_passed": 6, "criteria_total": 9, "failed": ["cagr_gt_vn30_etf"]}],
 "skipped": [{"id": "c3_quality_value", "reason": "no fundamentals data"}]
}
```
- `dates` = weekly grid (last trading day of each week). `nav`, `dd` have len(dates); null before the series starts. Each nav is rebased to 1.0 at its first non-null point.
- `kind`: strategy | etf (E1VFVN30) | index (VNINDEX) | fund (VEOF VESAF VMEEF DCDS DCDE) | blend (two: with and without DCDE).
- `metrics` are computed from DAILY data, the same way for every series. `annual` = calendar-year returns.
- Nothing dated 2025-01-01 or later may appear in `dates`, `series` or `costs`.
