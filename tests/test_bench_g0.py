"""Tests for vnq.bench, vnq.g0 and the vnq trial/g0 CLI commands (P4).

All tests are synthetic and run on tmp_path: no real market data and no
repo-root trials.tsv is ever touched (DEC-007). Verdict golden cases live
in tests/golden/g0/cases.json and are built deterministically by helpers
below (fund paths with a known drop, ETF drift, stock drift).
"""

import json
import math
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from vnq import bench, g0
from vnq.cli import main as cli_main
from vnq.store import Store
from vnq.trials import UNLOGGED_TRIALS, TrialConfig, TrialResult

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "g0" / "cases.json"
ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)


class FakeMarket:
    """Minimal Market adapter: levels dict + stock list, no Store involved."""

    def __init__(self, levels, stocks=(), sectors=None):
        self.levels = {str(k).upper(): s for k, s in levels.items()}
        self.stocks = [str(s).upper() for s in stocks]
        if sectors is not None:
            self.sectors = {str(k).upper(): str(v) for k, v in sectors.items()}

    def series(self, name, start, end):
        s = self.levels.get(str(name).upper())
        if s is None:
            return pd.Series(dtype=float, index=pd.Index([], name="date"), name=str(name).upper())
        out = s[(s.index >= start) & (s.index <= end)]
        return out.copy()

    def returns(self, tickers, start, end):
        cols = {}
        for ticker in tickers:
            s = self.series(ticker, start, end)
            cols[str(ticker).upper()] = s.pct_change()
        out = pd.DataFrame(cols)
        out.index.name = "date"
        return out.sort_index()

    def universe(self, on, top_n):
        return list(self.stocks[:top_n])

    def bars(self, tickers, start, end):  # pragma: no cover - not used by bench
        return pd.DataFrame(columns=["date", "ticker", "close"])


def _levels(dates, returns_by_name, start_value=100.0):
    out = {}
    for name, rets in returns_by_name.items():
        vals = [start_value]
        for r in rets[1:]:
            vals.append(vals[-1] * (1.0 + r))
        out[name] = pd.Series(vals, index=pd.Index(list(dates), name="date"), name=name)
    return out


# --------------------------------------------------------------------------
# blend() window transitions
# --------------------------------------------------------------------------


def _blend_market(dates, fund_returns):
    levels = _levels(dates, fund_returns)
    return FakeMarket(levels)


def test_blend_2016_window_excludes_vesaf_vmeef():
    dates = [date(2016, 1, 4) + timedelta(days=i) for i in range(5)]
    rets = {
        "VEOF": [0, 0.10, 0.01, 0.0, 0.02],
        "DCDS": [0, 0.02, 0.01, 0.0, 0.02],
        "VESAF": [0, 0.99, 0.99, 0.99, 0.99],
        "VMEEF": [0, 0.99, 0.99, 0.99, 0.99],
        "DCDE": [0, -0.10, 0.05, 0.0, 0.02],
    }
    market = _blend_market(dates, rets)
    plain = bench.blend(market, dates[0], dates[-1], include_dcde=False)
    with_dcde = bench.blend(market, dates[0], dates[-1], include_dcde=True)
    assert plain.index.name == "date"
    assert plain.iloc[0] == pytest.approx(1.0)
    # Day 2: mean(VEOF .10, DCDS .02) = .06; day 3: .01; day 5: .02.
    assert plain.iloc[1] == pytest.approx(1.06)
    assert plain.iloc[-1] == pytest.approx(1.06 * 1.01 * 1.02)
    # Day 2 with DCDE: mean(.10, .02, -.10) = .0066667; day 3: mean(.01,.01,.05)
    assert with_dcde.iloc[1] == pytest.approx(1.0 + (0.10 + 0.02 - 0.10) / 3)
    assert with_dcde.iloc[2] == pytest.approx(
        (1.0 + (0.10 + 0.02 - 0.10) / 3) * (1.0 + (0.01 + 0.01 + 0.05) / 3)
    )


def test_blend_2017_window_includes_vesaf_excludes_vmeef():
    dates = [date(2017, 5, 1) + timedelta(days=i) for i in range(5)]
    rets = {
        "VEOF": [0, 0.06, 0.0, 0.0, 0.0],
        "DCDS": [0, 0.03, 0.0, 0.0, 0.0],
        "VESAF": [0, 0.09, 0.0, 0.0, 0.0],
        "VMEEF": [0, 0.99, 0.99, 0.99, 0.99],
        "DCDE": [0, -0.30, 0.0, 0.0, 0.0],
    }
    market = _blend_market(dates, rets)
    plain = bench.blend(market, dates[0], dates[-1], include_dcde=False)
    with_dcde = bench.blend(market, dates[0], dates[-1], include_dcde=True)
    # Day 2 plain: mean(.06, .03, .09) = .06 (VMEEF ignored)
    assert plain.iloc[1] == pytest.approx(1.06)
    # Day 2 with DCDE: mean(.06, .03, .09, -.30) = -.03
    assert with_dcde.iloc[1] == pytest.approx(0.97)


def test_blend_2023_window_includes_vmeef():
    dates = [date(2023, 5, 1) + timedelta(days=i) for i in range(5)]
    rets = {
        "VEOF": [0, 0.04, 0.0, 0.0, 0.0],
        "DCDS": [0, 0.04, 0.0, 0.0, 0.0],
        "VESAF": [0, 0.04, 0.0, 0.0, 0.0],
        "VMEEF": [0, 0.08, 0.0, 0.0, 0.0],
        "DCDE": [0, -0.20, 0.0, 0.0, 0.0],
    }
    market = _blend_market(dates, rets)
    plain = bench.blend(market, dates[0], dates[-1], include_dcde=False)
    with_dcde = bench.blend(market, dates[0], dates[-1], include_dcde=True)
    assert plain.iloc[1] == pytest.approx(1.0 + (0.04 * 3 + 0.08) / 4)
    assert with_dcde.iloc[1] == pytest.approx(1.0 + (0.04 * 3 + 0.08 - 0.20) / 5)


def test_blend_transition_vesaf_joins_2017_05_01():
    dates = [date(2017, 4, 28), date(2017, 5, 1), date(2017, 5, 2)]
    rets = {
        "VEOF": [0, 0.10, 0.0],
        "DCDS": [0, 0.02, 0.0],
        "VESAF": [0, 0.04, 0.0],
        "VMEEF": [0, 0.99, 0.0],
        "DCDE": [0, 0.0, 0.0],
    }
    market = _blend_market(dates, rets)
    plain = bench.blend(market, dates[0], dates[-1], include_dcde=False)
    # 2017-05-01 is the first VESAF day: mean(.10, .02, .04), not mean(.10, .02).
    assert plain.loc[date(2017, 5, 1)] == pytest.approx(1.0 + (0.10 + 0.02 + 0.04) / 3)


def test_blend_transition_vmeef_joins_2023_05_01():
    dates = [date(2023, 4, 28), date(2023, 5, 1), date(2023, 5, 2)]
    rets = {
        "VEOF": [0, 0.08, 0.0],
        "DCDS": [0, 0.02, 0.0],
        "VESAF": [0, 0.02, 0.0],
        "VMEEF": [0, 0.08, 0.0],
        "DCDE": [0, 0.0, 0.0],
    }
    market = _blend_market(dates, rets)
    plain = bench.blend(market, dates[0], dates[-1], include_dcde=False)
    assert plain.loc[date(2023, 5, 1)] == pytest.approx(1.0 + (0.08 + 0.02 + 0.02 + 0.08) / 4)


def test_blend_no_data_is_empty():
    market = FakeMarket({})
    out = bench.blend(market, date(2020, 1, 1), date(2020, 1, 31), include_dcde=True)
    assert len(out) == 0
    assert out.index.name == "date"


def test_fund_series_normalized_and_complete():
    dates = [date(2024, 1, 2) + timedelta(days=i) for i in range(4)]
    rets = {name: [0, 0.01, 0.01, 0.01] for name in ("VEOF", "VESAF", "VMEEF", "DCDS", "DCDE")}
    rets["E1VFVN30"] = [0, 0.02, 0.02, 0.02]
    market = FakeMarket(_levels(dates, rets))
    series = bench.fund_series(market, dates[0], dates[-1])
    assert set(series) == {"VEOF", "VESAF", "VMEEF", "DCDS", "DCDE", "E1VFVN30"}
    for s in series.values():
        assert s.iloc[0] == pytest.approx(1.0)
    assert series["E1VFVN30"].iloc[-1] == pytest.approx(1.02**3)


# --------------------------------------------------------------------------
# random_control()
# --------------------------------------------------------------------------


def _random_panel(n_days=300, n_tickers=40, drift=0.0004, seed=7):
    dates = [d.date() for d in pd.bdate_range("2023-01-02", periods=n_days)]
    tickers = [f"STK{i:02d}" for i in range(n_tickers)]
    rng = np.random.default_rng(seed)
    rets = rng.normal(drift, 0.01, size=(n_days, n_tickers))
    rets[0] = 0.0
    levels = {}
    for j, ticker in enumerate(tickers):
        levels[ticker] = pd.Series(
            100.0 * np.cumprod(1.0 + rets[:, j]),
            index=pd.Index(dates, name="date"),
            name=ticker,
        )
    market = FakeMarket(levels, stocks=tickers)
    result = SimpleNamespace(
        config=SimpleNamespace(start=dates[0], end=dates[-1]),
        turnover=2.0,
        cagr=0.1,
        sharpe=0.5,
        mdd=-0.1,
        nav=levels[tickers[0]],
    )
    return market, result, dates, tickers


def test_random_control_deterministic_shape_and_finite():
    market, result, _, _ = _random_panel()
    a = bench.random_control(market, result, n=50, seed=0)
    b = bench.random_control(market, result, n=50, seed=0)
    c = bench.random_control(market, result, n=50, seed=1)
    pd.testing.assert_frame_equal(a, b)
    assert list(a.columns) == ["seed", "cagr", "sharpe", "mdd", "turnover"]
    assert len(a) == 50
    assert (a["seed"] == 0).all()
    assert np.isfinite(a[["cagr", "sharpe", "mdd", "turnover"]].to_numpy()).all()
    assert (a["turnover"] >= 0).all()
    assert (a["mdd"] <= 0).all()
    # A different seed draws different portfolios.
    assert not np.allclose(a["cagr"].to_numpy(), c["cagr"].to_numpy())
    # Turnover is targeted near the strategy's 2.0 (generous band: discrete
    # whole-name replacements make exact targeting impossible).
    assert a["turnover"].mean() == pytest.approx(2.0, abs=0.7)


def test_random_control_cost_drag_is_net():
    market, result, _, _ = _random_panel()
    ssi = bench.random_control(market, result, n=40, seed=0, cost="ssi")
    tcbs = bench.random_control(market, result, n=40, seed=0, cost="tcbs")
    # Same seed => same portfolios; the cheaper broker must not do worse.
    assert (tcbs["cagr"] >= ssi["cagr"] - 1e-12).all()
    assert np.allclose(tcbs["turnover"].to_numpy(), ssi["turnover"].to_numpy())


def test_random_control_1000_fast():
    market, result, _, _ = _random_panel(n_days=300, n_tickers=50)
    t0 = time.perf_counter()
    out = bench.random_control(market, result, n=1000, seed=0)
    elapsed = time.perf_counter() - t0
    assert len(out) == 1000
    assert elapsed < 2.0, f"random_control n=1000 took {elapsed:.2f}s"


def test_random_control_with_sector_metadata_smoke():
    market, result, _, tickers = _random_panel(n_days=120, n_tickers=20)
    sectors = {t: ("BANK" if i < 10 else "TECH") for i, t in enumerate(tickers)}
    market.sectors = sectors
    out = bench.random_control(market, result, n=30, seed=3)
    assert len(out) == 30
    assert np.isfinite(out["cagr"]).all()


# --------------------------------------------------------------------------
# deflated_sharpe() / probability_of_backtest_overfitting()
# --------------------------------------------------------------------------


def test_deflated_sharpe_bounds_and_monotonicity():
    for sr in (-0.05, 0.0, 0.05, 0.1, 0.3):
        for n_trials in (1, 10, 100, 10000):
            dsr = g0.deflated_sharpe(sr, n_trials, 250)
            assert 0.0 <= dsr <= 1.0
    # More trials tried => more deflation at the same observed Sharpe.
    assert g0.deflated_sharpe(0.08, 10, 250) > g0.deflated_sharpe(0.08, 1000, 250)
    # Higher observed Sharpe => higher DSR.
    assert g0.deflated_sharpe(0.02, 100, 250) < g0.deflated_sharpe(0.12, 100, 250)
    # Zero Sharpe cannot clear a positive deflation benchmark.
    assert g0.deflated_sharpe(0.0, 100, 250) < 0.5
    # Degenerate inputs stay in bounds instead of raising.
    assert 0.0 <= g0.deflated_sharpe(0.1, 100, 1) <= 1.0


def test_pbo_small_and_bounds():
    assert math.isnan(g0.probability_of_backtest_overfitting(pd.DataFrame()))
    one = pd.DataFrame({"sharpe": [0.5]})
    assert math.isnan(g0.probability_of_backtest_overfitting(one))
    positive = pd.DataFrame({"sharpe": [0.4, 0.9, 0.2, 0.7]})
    assert g0.probability_of_backtest_overfitting(positive) == 0.0
    mixed = pd.DataFrame({"sharpe": [0.4, -0.9, 0.2, -0.7]})
    pbo = g0.probability_of_backtest_overfitting(mixed)
    assert pbo == pytest.approx(0.5)
    assert 0.0 <= pbo <= 1.0


# --------------------------------------------------------------------------
# g0.verdict() golden cases
# --------------------------------------------------------------------------


def _golden_market(case):
    dates = [d.date() for d in pd.bdate_range("2023-01-02", "2024-03-28")]
    drop_dates = {date.fromisoformat(d) for d in case["drop_dates"]}

    def fund_returns(base):
        rets = []
        for d in dates:
            if d in drop_dates:
                rets.append(case["drop_factor"] - 1.0)
            else:
                rets.append(base)
        return rets

    levels = {}
    for name in ("VEOF", "VESAF", "VMEEF", "DCDS"):
        levels[name] = _levels(dates, {name: fund_returns(case["fund_daily"])})[name]
    levels["DCDE"] = _levels(dates, {"DCDE": fund_returns(case["dcde_daily"])})["DCDE"]
    levels["E1VFVN30"] = _levels(dates, {"E1VFVN30": [case["etf_daily"]] * len(dates)})["E1VFVN30"]
    tickers = [f"STK{i:02d}" for i in range(30)]
    rng = np.random.default_rng(123)
    stock_rets = rng.normal(case["stock_drift"], 0.01, size=(len(dates), len(tickers)))
    stock_rets[0] = 0.0
    for j, ticker in enumerate(tickers):
        levels[ticker] = pd.Series(
            100.0 * np.cumprod(1.0 + stock_rets[:, j]),
            index=pd.Index(dates, name="date"),
            name=ticker,
        )
    return FakeMarket(levels, stocks=tickers)


def _trial_result(start, end, metrics):
    idx = pd.Index([d.date() for d in pd.bdate_range(start, end)], name="date")
    nav = pd.Series(np.linspace(1.0, 1.05, len(idx)), index=idx)
    return TrialResult(
        config=TrialConfig(
            strategy="c1_etf_trend", params={}, start=start, end=end, cost="ssi"
        ),
        config_hash="x",
        nav=nav,
        trades=pd.DataFrame(),
        cagr=metrics["cagr"],
        sharpe=metrics["sharpe"],
        mdd=metrics["mdd"],
        turnover=metrics["turnover"],
        touches_oos=False,
    )


def _synthetic_trials():
    return pd.DataFrame(
        [
            {"strategy": "c1_etf_trend", "start": "2023-01-02", "end": "2023-03-24",
             "cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "touches_oos": False, "config_hash": "a"},
            {"strategy": "c2_mom_lowvol", "start": "2024-01-02", "end": "2024-03-25",
             "cagr": 0.12, "sharpe": 0.9, "mdd": -0.05, "touches_oos": False, "config_hash": "b"},
            {"strategy": "c2_mom_lowvol", "start": "2024-01-02", "end": "2024-03-25",
             "cagr": 0.12, "sharpe": 0.9, "mdd": -0.05, "touches_oos": False, "config_hash": "b"},
        ]
    )


@pytest.mark.parametrize(
    "case", json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"], ids=lambda c: c["name"]
)
def test_verdict_golden_cases(case):
    win = json.loads(GOLDEN.read_text(encoding="utf-8"))["windows"]
    market = _golden_market(case)
    oos = _trial_result(
        date.fromisoformat(win["oos_start"]), date.fromisoformat(win["oos_end"]), case["oos"]
    )
    is_ = _trial_result(
        date.fromisoformat(win["is_start"]), date.fromisoformat(win["is_end"]), case["is"]
    )
    v = g0.verdict(oos, is_, _synthetic_trials(), market, random_n=100, random_seed=0)
    names = [c.name for c in v.criteria]
    assert names == [
        "cagr_gt_blend_with_dcde",
        "cagr_gt_blend_no_dcde",
        "cagr_gt_vn30_etf",
        "sharpe_gt_blend_with_dcde",
        "sharpe_gt_blend_no_dcde",
        "mdd_le_blend_with_dcde",
        "mdd_le_blend_no_dcde",
        "beats_random_95pct",
        "edge_not_only_oos",
    ]
    failed = {c.name for c in v.criteria if not c.passed}
    assert v.passed is case["expected_passed"], f"failed={sorted(failed)}"
    assert v.passed == (len(failed) == 0)
    for expected in case["expected_failed"]:
        assert expected in failed, f"{case['name']}: expected {expected} in {sorted(failed)}"
    assert v.n_trials == UNLOGGED_TRIALS + 2  # same count as the climb judge: a rerun is not a new try
    assert 0.0 <= v.dsr <= 1.0
    assert 0.0 <= v.pbo <= 1.0 or math.isnan(v.pbo)


def test_verdict_mdd_signed_convention():
    # Engine mdd is signed (<=0): -0.05 is BETTER than -0.20 and must pass.
    case = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"][0]
    win = json.loads(GOLDEN.read_text(encoding="utf-8"))["windows"]
    market = _golden_market(case)
    oos = _trial_result(
        date.fromisoformat(win["oos_start"]), date.fromisoformat(win["oos_end"]),
        {"cagr": 0.2, "sharpe": 1.0, "mdd": -0.05, "turnover": 1.0},
    )
    is_ = _trial_result(
        date.fromisoformat(win["is_start"]), date.fromisoformat(win["is_end"]),
        {"cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "turnover": 1.0},
    )
    v = g0.verdict(oos, is_, _synthetic_trials(), market, random_n=20, random_seed=0)
    mdd_criteria = [c for c in v.criteria if c.name.startswith("mdd_le")]
    assert len(mdd_criteria) == 2
    assert all(c.passed for c in mdd_criteria), [(c.name, c.value, c.threshold) for c in mdd_criteria]
    assert all(c.threshold < 0 for c in mdd_criteria), "blend mdd should be the -0.20 drop"


def test_touches_oos_audit_first_in_report():
    case = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"][0]
    win = json.loads(GOLDEN.read_text(encoding="utf-8"))["windows"]
    market = _golden_market(case)
    oos = _trial_result(
        date.fromisoformat(win["oos_start"]), date.fromisoformat(win["oos_end"]), case["oos"]
    )
    is_ = _trial_result(
        date.fromisoformat(win["is_start"]), date.fromisoformat(win["is_end"]), case["is"]
    )
    trials = pd.DataFrame(
        [
            {"strategy": "SAFE", "start": "2023-01-02", "end": "2023-03-24",
             "cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "touches_oos": False},
            {"strategy": "TOUCHED_FLAG", "start": "2024-01-02", "end": "2024-03-25",
             "cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "touches_oos": True},
            {"strategy": "TOUCHED_DATE", "start": "2025-01-02", "end": "2025-02-03",
             "cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "touches_oos": False},
            {"strategy": "TOUCHED_STR", "start": "2024-06-03", "end": "2024-07-01",
             "cagr": 0.1, "sharpe": 0.8, "mdd": -0.04, "touches_oos": "True"},
        ]
    ).assign(config_hash=list("abcd"))
    v = g0.verdict(oos, is_, trials, market, random_n=20, random_seed=0)
    assert set(v.touches_oos_rows["strategy"]) == {"TOUCHED_FLAG", "TOUCHED_DATE", "TOUCHED_STR"}
    md = v.summary_markdown
    assert md.startswith("## OOS Touch Audit (touches_oos)")
    audit_at = md.index("## OOS Touch Audit (touches_oos)")
    criteria_at = md.index("cagr_gt_blend_with_dcde")
    assert audit_at < criteria_at
    audit_section = md[audit_at:criteria_at]
    assert "TOUCHED_FLAG" in audit_section
    assert "TOUCHED_DATE" in audit_section
    assert "TOUCHED_STR" in audit_section
    assert "SAFE" not in audit_section
    report = g0.format_report(v, title="My G0 Report")
    assert report.startswith("# My G0 Report")
    assert report.index("## OOS Touch Audit (touches_oos)") < report.index("cagr_gt_blend_with_dcde")


def test_verdict_empty_trials():
    case = json.loads(GOLDEN.read_text(encoding="utf-8"))["cases"][0]
    win = json.loads(GOLDEN.read_text(encoding="utf-8"))["windows"]
    market = _golden_market(case)
    oos = _trial_result(
        date.fromisoformat(win["oos_start"]), date.fromisoformat(win["oos_end"]), case["oos"]
    )
    is_ = _trial_result(
        date.fromisoformat(win["is_start"]), date.fromisoformat(win["is_end"]), case["is"]
    )
    v = g0.verdict(oos, is_, pd.DataFrame(), market, random_n=10, random_seed=0)
    assert v.n_trials == UNLOGGED_TRIALS
    assert len(v.touches_oos_rows) == 0
    assert "## OOS Touch Audit (touches_oos)" in v.summary_markdown


# --------------------------------------------------------------------------
# CLI smoke tests on a synthetic in-sample store (tmp_path only)
# --------------------------------------------------------------------------


def _seed_cli_store(tmp_path: Path) -> Path:
    root = tmp_path / "data"
    store = Store(root)
    days = [d.date() for d in pd.bdate_range("2019-01-02", "2019-03-29")]
    tickers = ["E1VFVN30"] + [f"STK{i:02d}" for i in range(4)]
    rows = []
    for j, ticker in enumerate(tickers):
        for i, d in enumerate(days):
            if ticker == "E1VFVN30":
                close = 10000.0 * (1.002**i)
            else:
                close = 10000.0 * (1.0005**i) * (1.0 + 0.001 * ((i + j) % 5))
            rows.append(
                {
                    "date": d, "ticker": ticker,
                    "open": close * 0.999, "high": close * 1.001, "low": close * 0.999,
                    "close": close, "volume": 1_000_000.0,
                    "value_vnd": close * 1_000_000.0,
                    "exchange": "HOSE", "band_limit": 7.0,
                    "known_at": datetime(d.year, d.month, d.day, 15, 0, tzinfo=ICT),
                    "fetched_at": FETCHED,
                }
            )
    assert store.ingest("bars_daily", pd.DataFrame(rows), None) == len(rows)
    nav_rows = []
    for f_idx, fund in enumerate(("VEOF", "VESAF", "VMEEF", "DCDS", "DCDE")):
        for i, d in enumerate(days):
            known = datetime(d.year, d.month, d.day, 9, 0, tzinfo=ICT) + timedelta(days=1)
            nav_rows.append(
                {
                    "fund": fund, "nav_date": d,
                    "nav": 10000.0 * ((1.0005 + f_idx * 0.00005) ** i),
                    "known_at": known, "fetched_at": known + timedelta(hours=2),
                }
            )
    assert store.ingest("fund_nav", pd.DataFrame(nav_rows), None) == len(nav_rows)
    return root


def test_cli_trial_smoke(tmp_path: Path, capsys):
    root = _seed_cli_store(tmp_path)
    trials_path = tmp_path / "trials.tsv"
    rc = cli_main(
        [
            "trial", "--strategy", "c1_etf_trend",
            "--start", "2019-01-02", "--end", "2019-01-25",
            "--cost", "ssi",
            "--params", json.dumps({"ticker": "E1VFVN30", "ma_window": 5}),
            "--root", str(root), "--trials-path", str(trials_path),
        ]
    )
    out = capsys.readouterr().out
    assert rc == 0
    assert "cagr" in out.lower()
    lines = trials_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert "c1_etf_trend" in lines[1]
    assert "False" in lines[1]


def test_cli_g0_smoke(tmp_path: Path, capsys):
    root = _seed_cli_store(tmp_path)
    trials_path = tmp_path / "trials.tsv"
    report_path = tmp_path / "report.md"
    rc = cli_main(
        [
            "g0", "--strategy", "c1_etf_trend",
            "--is-start", "2019-01-02", "--is-end", "2019-01-30",
            "--oos-start", "2019-01-31", "--oos-end", "2019-02-22",
            "--cost", "ssi",
            "--params", json.dumps({"ticker": "E1VFVN30", "ma_window": 5}),
            "--root", str(root), "--trials-path", str(trials_path),
            "--report", str(report_path),
            "--random-n", "20", "--seed", "0",
        ]
    )
    out = capsys.readouterr().out
    assert rc in (0, 1)
    assert ("G0 verdict: PASS" in out) == (rc == 0)
    assert ("G0 verdict: FAIL" in out) == (rc == 1)
    assert report_path.is_file()
    report = report_path.read_text(encoding="utf-8")
    assert "## OOS Touch Audit (touches_oos)" in report
    assert report.index("## OOS Touch Audit (touches_oos)") < report.index(
        "cagr_gt_blend_with_dcde"
    )
    lines = trials_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3, "IS and OOS trials must both be appended"


def test_cli_g0_warns_on_non_ssi_cost(tmp_path: Path, capsys):
    root = _seed_cli_store(tmp_path)
    rc = cli_main(
        [
            "g0", "--strategy", "c1_etf_trend",
            "--is-start", "2019-01-02", "--is-end", "2019-01-30",
            "--oos-start", "2019-01-31", "--oos-end", "2019-02-22",
            "--cost", "tcbs",
            "--params", json.dumps({"ticker": "E1VFVN30", "ma_window": 5}),
            "--root", str(root), "--trials-path", str(tmp_path / "trials.tsv"),
            "--random-n", "10", "--seed", "0",
        ]
    )
    out = capsys.readouterr().out
    assert rc in (0, 1)
    assert "DEC-013" in out



def test_g0_fails_closed_when_benchmarks_missing():
    """Missing benchmark series (<2 obs) must fail closed, never compare against 0.0."""
    class _EmptyBenchMarket:
        def series(self, name, start, end):
            return pd.Series(dtype=float)

        def universe(self, on, top_n):
            return []

        def returns(self, tickers, start, end):
            return pd.DataFrame()

    days_is = [d.date() for d in pd.bdate_range("2019-01-02", "2019-06-28")]
    days_oos = [d.date() for d in pd.bdate_range("2019-07-01", "2019-12-31")]
    is_res = TrialResult(
        config=TrialConfig(strategy="c1_etf_trend", params={}, start=days_is[0], end=days_is[-1]),
        config_hash="is0",
        nav=pd.Series([1.0 + 0.001 * i for i in range(len(days_is))], index=days_is),
        trades=pd.DataFrame(),
        cagr=0.20, sharpe=1.5, mdd=-0.02, turnover=0.1, touches_oos=False,
    )
    oos_res = TrialResult(
        config=TrialConfig(strategy="c1_etf_trend", params={}, start=days_oos[0], end=days_oos[-1]),
        config_hash="oos0",
        nav=pd.Series([1.0 + 0.001 * i for i in range(len(days_oos))], index=days_oos),
        trades=pd.DataFrame(),
        cagr=0.25, sharpe=2.0, mdd=-0.01, turnover=0.1, touches_oos=False,
    )
    v = g0.verdict(oos_res, is_res, pd.DataFrame(), _EmptyBenchMarket(), random_n=10, random_seed=0)
    assert v.passed is False
    by_name = {c.name: c for c in v.criteria}
    for name in (
        "cagr_gt_blend_with_dcde",
        "cagr_gt_blend_no_dcde",
        "cagr_gt_vn30_etf",
        "sharpe_gt_blend_with_dcde",
        "sharpe_gt_blend_no_dcde",
        "mdd_le_blend_with_dcde",
        "mdd_le_blend_no_dcde",
        "edge_not_only_oos",
    ):
        assert by_name[name].passed is False, f"{name} should fail closed on missing benchmark"



def test_blend_mixed_daily_and_weekly_no_double_counting():
    """Mixing a daily fund and a weekly fund with identical total return must not inflate blend."""
    days = [date(2016, 1, 4), date(2016, 1, 5), date(2016, 1, 6), date(2016, 1, 7), date(2016, 1, 8)]
    # Both funds gain exactly +4% over the week; DCDS reports daily, VEOF reports start & end only.
    daily_vals = [100.0 * (1.04 ** (i / 4.0)) for i in range(5)]
    weekly_vals = [100.0, 104.0]

    class _MixedFreqMarket:
        def series(self, name, start, end):
            if name == "DCDS":
                return pd.Series(daily_vals, index=days, dtype=float)
            if name == "VEOF":
                return pd.Series(weekly_vals, index=[days[0], days[-1]], dtype=float)
            return pd.Series(dtype=float)

    b = bench.blend(_MixedFreqMarket(), days[0], days[-1], include_dcde=False)
    assert len(b) == 5
    # Equal-weight blend of two funds that each gained +4.0% must be ~1.04 (not inflated ~1.055).
    assert abs(float(b.iloc[-1]) - 1.04) < 0.002


def test_blend_ignores_reverting_nav_misprint():
    # Real case: DCDS printed 41030.9, 51858.3, 52429.6, 40870.3 around 2020-01-04.
    dates = [date(2020, 1, 2) + timedelta(days=i) for i in range(5)]
    levels = [41030.9, 51858.3, 52429.6, 40870.3, 40467.6]
    rets = {
        "VEOF": [0, 0.0, 0.0, 0.0, 0.0],
        "DCDS": [0] + [b / a - 1 for a, b in zip(levels, levels[1:], strict=False)],
        "VESAF": [0, 0.0, 0.0, 0.0, 0.0],
    }
    nav = bench.blend(_blend_market(dates, rets), dates[0], dates[-1], include_dcde=False)
    assert nav.pct_change().abs().max() < 0.01
    assert nav.iloc[-1] == pytest.approx(1.0 + (40467.6 / 41030.9 - 1.0) / 3, abs=2e-4)


def test_blend_keeps_real_crash_that_does_not_revert():
    dates = [date(2020, 3, 2) + timedelta(days=i) for i in range(6)]
    rets = {"VEOF": [0, -0.2, 0.0, 0.01, 0.0, 0.0], "DCDS": [0, 0, 0, 0, 0, 0], "VESAF": [0, 0, 0, 0, 0, 0]}
    nav = bench.blend(_blend_market(dates, rets), dates[0], dates[-1], include_dcde=False)
    assert nav.iloc[1] == pytest.approx(1.0 - 0.2 / 3)
