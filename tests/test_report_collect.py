"""Tests for vnq.report.collect: strategies vs benchmarks vs funds (bt-contract).

All tests are synthetic on tmp_path: a seeded Store with rising bars and fund
NAVs over a short in-sample window, a hand-written trials.tsv, and hand-written
G0 gate markdown. No real data, no repo trials.tsv, nothing touching 2025+.
"""

import csv
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.report.collect import collect
from vnq.store import Store
from vnq.strategies import STRATEGIES
from vnq.trials import TRIAL_COLUMNS

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
START = date(2019, 1, 2)
END = date(2019, 6, 28)
FUNDS = ("VEOF", "VESAF", "VMEEF", "DCDS", "DCDE")


def _seed_store(root: Path) -> Store:
    store = Store(root)
    days = [d.date() for d in pd.bdate_range("2019-01-02", "2019-06-28")]
    rows = []
    tickers = ["E1VFVN30"] + [f"STK{i:02d}" for i in range(8)] + ["VNINDEX"]
    for ticker in tickers:
        for i, d in enumerate(days):
            if ticker == "E1VFVN30":
                close = 10000.0 * (1.002**i) * (1.0 + 0.01 * math.sin(i / 7.0))
            elif ticker == "VNINDEX":
                close = 1000.0 * (1.0015**i) * (1.0 + 0.008 * math.sin(i / 9.0))
            else:
                j = int(ticker[3:])
                close = (
                    10000.0
                    * ((1.0003 + j * 0.0004) ** i)
                    * (1.0 + 0.01 * math.sin(i / 5.0 + j))
                )
            rows.append(
                {
                    "date": d,
                    "ticker": ticker,
                    "open": close * 0.999,
                    "high": close * 1.001,
                    "low": close * 0.999,
                    "close": close,
                    "volume": 1_000_000.0,
                    "value_vnd": close * 1_000_000.0,
                    "exchange": "HOSE",
                    "band_limit": 7.0,
                    "known_at": datetime(d.year, d.month, d.day, 15, 0, tzinfo=ICT),
                    "fetched_at": FETCHED,
                }
            )
    assert store.ingest("bars_daily", pd.DataFrame(rows)) == len(rows)

    nav_rows = []
    for f_idx, fund in enumerate(FUNDS):
        # VMEEF starts late (mid-window) to exercise null-before-start handling.
        first_i = 60 if fund == "VMEEF" else 0
        for i, d in enumerate(days):
            if i < first_i:
                continue
            known = datetime(d.year, d.month, d.day, 9, 0, tzinfo=ICT) + timedelta(days=1)
            nav_rows.append(
                {
                    "fund": fund,
                    "nav_date": d,
                    "nav": 10000.0 * ((1.0004 + f_idx * 0.0002) ** i),
                    "known_at": known,
                    "fetched_at": known + timedelta(hours=2),
                }
            )
    assert store.ingest("fund_nav", pd.DataFrame(nav_rows)) == len(nav_rows)
    return store


def _write_trial_row(path: Path, **row) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not path.is_file()
    base = {
        "ts": "2026-01-01T00:00:00+00:00",
        "git_sha": "test",
        "dirty": False,
        "config_hash": "x",
        "strategy": "c1_etf_trend",
        "params_json": "{}",
        "start": START.isoformat(),
        "end": END.isoformat(),
        "cost": "retail",
        "cagr": 0.01,
        "sharpe": 0.1,
        "mdd": -0.1,
        "turnover": 1.0,
        "touches_oos": False,
    }
    base.update(row)
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=list(TRIAL_COLUMNS), delimiter="\t", lineterminator="\n"
        )
        if needs_header:
            writer.writeheader()
        writer.writerow(base)


def _seed_history(tmp_path: Path) -> Path:
    path = tmp_path / "trials.tsv"
    _write_trial_row(path, cost="retail", cagr=0.01, sharpe=0.1, mdd=-0.1)
    # Latest valid retail row for C1 must win over the older one above.
    _write_trial_row(path, cost="retail", cagr=0.07, sharpe=0.5, mdd=-0.2)
    _write_trial_row(
        path,
        strategy="c2_mom_lowvol",
        params_json='{"n_hold":20,"top_n":50}',
        cost="tcbs",
        cagr=0.06,
        sharpe=0.4,
        mdd=-0.15,
    )
    # Decoys (all later in the file): wrong window, OOS-touching, non-default params.
    _write_trial_row(path, cost="retail", end="2019-06-27", cagr=0.99)
    _write_trial_row(path, cost="tcbs", touches_oos=True, cagr=0.98)
    _write_trial_row(path, cost="tcbs", params_json='{"ma_window":5}', cagr=0.97)
    _write_trial_row(
        path,
        strategy="c2_mom_lowvol",
        params_json='{"n_hold":20,"top_n":50}',
        cost="retail",
        start="2019-01-03",
        cagr=0.96,
    )
    return path


def _gate_markdown() -> str:
    return """# G0 Verdict Report - synthetic fixture

## OOS Touch Audit (touches_oos)

| strategy | start | end | cost | cagr | sharpe | mdd | turnover | touches_oos | config_hash |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c1_etf_trend | 2025-01-01 | 2026-12-04 | ssi | 0.0562829 | 0.452352 | -0.200189 | 4.35558 | True | deadbeef |

## Verdict

- Passed (all criteria must hold): NO
- n_trials: 8

## Criteria

| Criterion | Value | Threshold | Passed | Detail |
| --- | --- | --- | --- | --- |
| cagr_gt_blend_with_dcde | 0.0562829 | -0.026567 | yes |  |
| cagr_gt_vn30_etf | 0.0562829 | 0.172228 | no |  |
| sharpe_gt_blend_no_dcde | 0.452352 | 0.0478559 | yes |  |
"""


def _by_id(data: dict) -> dict[str, dict]:
    return {s["id"]: s for s in data["series"]}


def test_collect_rejects_oos_end_before_running_anything(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    trials_path = tmp_path / "trials.tsv"
    with pytest.raises(ValueError, match="2025"):
        collect(
            store,
            trials_path=trials_path,
            reports_dir=tmp_path / "reports",
            start=START,
            end=date(2025, 1, 1),
        )
    # Nothing ran: no trial was appended (not even a header).
    assert not trials_path.exists()


def test_collect_synthetic_store(tmp_path: Path) -> None:
    store = _seed_store(tmp_path / "data")
    trials_path = _seed_history(tmp_path)
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir(parents=True)
    (reports_dir / "g0-c1.md").write_text(_gate_markdown(), encoding="utf-8")
    # g0-c2.md deliberately missing -> omitted from "gate".

    data = collect(
        store, trials_path=trials_path, reports_dir=reports_dir, start=START, end=END
    )

    # meta + JSON shape (no NaN, nothing dated 2025+).
    assert data["meta"]["start"] == START.isoformat()
    assert data["meta"]["end"] == END.isoformat()
    assert data["meta"]["cost"] == "ssi"
    assert "generated" in data["meta"]
    dumped = json.dumps(data, allow_nan=False)
    assert "NaN" not in dumped
    assert all(d < "2025-01-01" for d in data["dates"])
    assert data["dates"] == sorted(data["dates"])
    # Weekly grid: every date is a weekday and the grid is roughly one per week.
    assert all(date.fromisoformat(d).weekday() < 5 for d in data["dates"])
    days = [date.fromisoformat(d) for d in data["dates"]]
    assert max(days) <= END
    assert 20 <= len(days) <= 27

    series = _by_id(data)
    kinds = {sid: s["kind"] for sid, s in series.items()}
    assert kinds["c1_etf_trend"] == "strategy"
    assert kinds["E1VFVN30"] == "etf"
    assert kinds["VNINDEX"] == "index"
    for fund in FUNDS:
        assert kinds[fund] == "fund", fund
    blend_ids = {sid for sid, k in kinds.items() if k == "blend"}
    assert len(blend_ids) == 2

    # Every series: nav/dd aligned to dates, rebased to 1.0 at first non-null.
    for s in data["series"]:
        assert len(s["nav"]) == len(data["dates"]), s["id"]
        assert len(s["dd"]) == len(data["dates"]), s["id"]
        first_values = [v for v in s["nav"] if v is not None]
        assert first_values, s["id"]
        assert first_values[0] == pytest.approx(1.0)
        assert all((v is None) == (d is None) for v, d in zip(s["nav"], s["dd"], strict=True))
        assert all(d <= 1e-12 for d in s["dd"] if d is not None), s["id"]
        m = s["metrics"]
        assert set(m) == {"cagr", "vol", "sharpe", "mdd", "total_return", "first_date"}
        assert m["first_date"] <= END.isoformat()
        assert m["mdd"] <= 1e-12
        # Metrics come from daily data; the weekly nav is rebased at its first
        # plotted point, so the two totals can differ by the few days between
        # a series' first daily point and the first weekly grid date.
        assert m["total_return"] == pytest.approx(first_values[-1] - 1.0, abs=0.05)
        assert s["annual"], s["id"]
        assert all(y == "2019" for y in s["annual"]), s["id"]

    assert set(series["c1_etf_trend"]["annual"]) == {"2019"}
    # Daily metrics, same way for every series: VEOF grows geometrically at
    # 1.0004/day in the seed, so its daily total/annual return is known exactly.
    veof = series["VEOF"]
    n_days = len(pd.bdate_range("2019-01-02", "2019-06-28"))
    expected_total = 1.0004 ** (n_days - 1) - 1.0
    assert veof["annual"]["2019"] == pytest.approx(expected_total, rel=1e-9)
    assert veof["metrics"]["total_return"] == pytest.approx(expected_total, rel=1e-9)
    years = (END - START).days / 365.25
    assert veof["metrics"]["cagr"] == pytest.approx(
        (1.0 + expected_total) ** (1.0 / years) - 1.0, rel=1e-9
    )
    assert veof["metrics"]["vol"] == pytest.approx(0.0, abs=1e-9)
    # Constant daily returns make Sharpe ill-defined (std ~ float noise, the
    # same degenerate case as the engine's _metrics); just require finite.
    assert veof["metrics"]["sharpe"] is not None
    assert math.isfinite(veof["metrics"]["sharpe"])
    assert veof["metrics"]["cagr"] > 0

    # Late-starting fund: nulls before its first NAV, then rebased at 1.0.
    vmeef = series["VMEEF"]
    assert vmeef["metrics"]["first_date"] > "2019-02-01"
    first_idx = next(i for i, v in enumerate(vmeef["nav"]) if v is not None)
    assert first_idx > 0
    assert all(v is None for v in vmeef["nav"][:first_idx])

    # Strategies actually traded in this fixture (none skipped).
    assert data["skipped"] == []
    assert {"c1_etf_trend", "c2_mom_lowvol", "c3_quality_value"} <= set(series)

    # costs: latest valid row per (strategy, cost) from history, no extra runs
    # for other costs; the just-run ssi rows are the latest ssi rows.
    costs = {(c["strategy"], c["cost"]): c for c in data["costs"]}
    assert costs[("c1_etf_trend", "retail")]["cagr"] == pytest.approx(0.07)
    assert costs[("c1_etf_trend", "retail")]["sharpe"] == pytest.approx(0.5)
    assert costs[("c1_etf_trend", "retail")]["mdd"] == pytest.approx(-0.2)
    assert costs[("c2_mom_lowvol", "tcbs")]["cagr"] == pytest.approx(0.06)
    for strat in ("c1_etf_trend", "c2_mom_lowvol", "c3_quality_value"):
        assert (strat, "ssi") in costs, strat
    assert all(c["cagr"] < 0.9 for c in data["costs"])  # decoys excluded

    # gate: only pass/fail counts and failed names; no OOS numbers copied.
    assert data["gate"] == [
        {
            "strategy": "c1_etf_trend",
            "passed": False,
            "criteria_passed": 2,
            "criteria_total": 3,
            "failed": ["cagr_gt_vn30_etf"],
        }
    ]
    assert "0.0562829" not in json.dumps(data["gate"])
    assert "0.452352" not in json.dumps(data["gate"])

    # The three strategy trials were appended through vnq.trials.run.
    rows = trials_path.read_text(encoding="utf-8").splitlines()
    assert len(rows) == 1 + 7 + 3  # header + seeded rows + 3 runs


class _EmptyStrategy:
    name = "c3_quality_value"
    rebalance = "M"

    def target_weights(self, market, on, params):
        return pd.Series(dtype=float)


class _RaisingStrategy:
    name = "c2_mom_lowvol"
    rebalance = "M"

    def target_weights(self, market, on, params):
        raise RuntimeError("no fundamentals data")


def test_collect_skips_flat_and_raising_strategies(tmp_path: Path, monkeypatch) -> None:
    store = _seed_store(tmp_path / "data")
    monkeypatch.setitem(STRATEGIES, "c3_quality_value", _EmptyStrategy())
    monkeypatch.setitem(STRATEGIES, "c2_mom_lowvol", _RaisingStrategy())

    data = collect(
        store,
        trials_path=tmp_path / "trials.tsv",
        reports_dir=tmp_path / "reports",
        start=START,
        end=END,
    )

    skipped = {s["id"]: s["reason"] for s in data["skipped"]}
    assert set(skipped) == {"c2_mom_lowvol", "c3_quality_value"}
    assert "no fundamentals data" in skipped["c2_mom_lowvol"]
    assert "flat" in skipped["c3_quality_value"].lower() or "position" in skipped[
        "c3_quality_value"
    ].lower()
    series_ids = set(_by_id(data))
    assert "c2_mom_lowvol" not in series_ids
    assert "c3_quality_value" not in series_ids
    assert "c1_etf_trend" in series_ids


def test_collect_without_gate_files_or_history(tmp_path: Path) -> None:
    store = _seed_store(tmp_path / "data")
    data = collect(
        store,
        trials_path=tmp_path / "trials.tsv",
        reports_dir=tmp_path / "no-such-dir",
        start=START,
        end=END,
    )
    assert data["gate"] == []
    # costs still carry the three just-run ssi rows (history created by the runs).
    assert {(c["strategy"], c["cost"]) for c in data["costs"]} == {
        ("c1_etf_trend", "ssi"),
        ("c2_mom_lowvol", "ssi"),
        ("c3_quality_value", "ssi"),
    }


def test_collect_records_store_and_clean_data_marker(tmp_path: Path) -> None:
    clean_store = _seed_store(tmp_path / "honest")
    clean_data = collect(
        clean_store,
        trials_path=tmp_path / "trials_clean.tsv",
        reports_dir=tmp_path / "no-such-dir",
        start=START,
        end=END,
    )
    assert clean_data["meta"]["store"].endswith("/honest") or clean_data["meta"]["store"] == "honest"
    assert clean_data["meta"]["clean_data"] is True

    legacy_store = _seed_store(tmp_path / "legacy")
    legacy_data = collect(
        legacy_store,
        trials_path=tmp_path / "trials_legacy.tsv",
        reports_dir=tmp_path / "no-such-dir",
        start=START,
        end=END,
    )
    assert legacy_data["meta"]["store"].endswith("/legacy") or legacy_data["meta"]["store"] == "legacy"
    assert legacy_data["meta"]["clean_data"] is False
