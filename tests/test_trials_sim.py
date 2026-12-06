"""Golden + behavioural tests for vnq.trials / vnq.sim (I2, I3) via trials.run.

The golden case runs C1 on a frozen synthetic 2019 E1VFVN30 slice
(`tests/golden/sim_c1_2019/prices.csv`, deterministic piecewise path, no split
or dividend events) through a tmp_path Store and a minimal Market adapter, so
it does not depend on the parallel vnq-p1 market implementation.
"""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

import vnq.sim
from vnq.store import Store
from vnq.strategies import STRATEGIES
from vnq.trials import TrialConfig, history, run

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "sim_c1_2019"
ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
BAR_COLUMNS = [
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "adj_factor", "exchange", "band_limit",
]


class FakeMarket:
    """Minimal Market adapter over a PIT View (the shared contract in the brief)."""

    def __init__(self, view):
        self.view = view

    def bars(self, tickers, start, end) -> pd.DataFrame:
        df = self.view.read("bars_daily", tickers=list(tickers) or None, start=start, end=end)
        if df.empty:
            return pd.DataFrame(columns=BAR_COLUMNS)
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"]).dt.date
        for col in BAR_COLUMNS:
            if col not in df.columns:
                df[col] = 1.0 if col == "adj_factor" else ""
        return df[BAR_COLUMNS].sort_values(["date", "ticker"]).reset_index(drop=True)

    def returns(self, tickers, start, end) -> pd.DataFrame:
        return self.bars(tickers, start, end)

    def universe(self, on, top_n) -> list[str]:
        df = self.bars([], on, on)
        return sorted(df["ticker"].unique().tolist())[:top_n]

    def series(self, name, start, end) -> pd.Series:
        df = self.bars([name], start, end)
        return pd.Series(df["close"].to_numpy(), index=df["date"])


def _ingest(store: Store, df: pd.DataFrame) -> None:
    rows = df.copy()
    rows["known_at"] = [
        datetime(d.year, d.month, d.day, 15, tzinfo=ICT) for d in rows["date"]
    ]
    rows["fetched_at"] = FETCHED
    assert store.ingest("bars_daily", rows) == len(rows)


def _golden_store(tmp_path: Path) -> Store:
    store = Store(tmp_path / "data")
    prices = pd.read_csv(GOLDEN / "prices.csv", parse_dates=["date"])
    prices["date"] = prices["date"].dt.date
    _ingest(store, prices)
    return store


def _c1_config(**overrides) -> TrialConfig:
    kw = dict(
        strategy="c1_etf_trend",
        params={"ticker": "E1VFVN30", "ma_window": 10},
        start=date(2019, 1, 2),
        end=date(2019, 3, 29),
        cost="ssi",
    )
    kw.update(overrides)
    return TrialConfig(**kw)


def test_sim_package_exports_nothing_public() -> None:
    # I2/D-3: vnq.sim has no public interface; only vnq.trials calls the engine.
    assert getattr(vnq.sim, "__all__", []) == []
    assert not hasattr(vnq.sim, "simulate")


def test_c1_registered() -> None:
    assert "c1_etf_trend" in STRATEGIES
    assert STRATEGIES["c1_etf_trend"].rebalance == "W"


def test_golden_c1_2019(tmp_path: Path) -> None:
    store = _golden_store(tmp_path)
    result = run(
        _c1_config(), store, trials_path=tmp_path / "trials.tsv", market_factory=FakeMarket
    )
    expected = json.loads((GOLDEN / "expected.json").read_text(encoding="utf-8"))

    assert result.touches_oos is False
    assert len(result.nav) == len(expected["nav"])
    for (day, value), exp in zip(result.nav.items(), expected["nav"], strict=True):
        assert day.isoformat() == exp["date"]
        assert value == pytest.approx(exp["nav"], rel=1e-9, abs=1e-6)

    assert len(result.trades) == len(expected["trades"])
    for (_, trade), exp in zip(result.trades.iterrows(), expected["trades"], strict=True):
        assert str(trade["date"]) == exp["date"]
        assert trade["ticker"] == exp["ticker"]
        assert trade["side"] == exp["side"]
        assert int(trade["shares"]) == exp["shares"]
        assert float(trade["price"]) == pytest.approx(exp["price"], rel=1e-9)
        assert float(trade["cost"]) == pytest.approx(exp["cost"], rel=1e-9, abs=1e-6)

    assert result.cagr == pytest.approx(expected["cagr"], rel=1e-9, abs=1e-12)
    assert result.sharpe == pytest.approx(expected["sharpe"], rel=1e-9, abs=1e-12)
    assert result.mdd == pytest.approx(expected["mdd"], rel=1e-9, abs=1e-12)
    assert result.turnover == pytest.approx(expected["turnover"], rel=1e-9, abs=1e-12)
    # Sanity: the trend filter traded (bought in the rise, sold in the fall).
    assert {t["side"] for t in expected["trades"]} == {"buy", "sell"}


class _BadWeights:
    """Strategy stub violating long-only (negative) or sum<=1 rules."""

    name = "bad_weights"
    rebalance = "W"

    def __init__(self, weights: dict[str, float]):
        self._weights = weights

    def target_weights(self, market, on, params) -> pd.Series:
        return pd.Series(self._weights, dtype=float)


@pytest.mark.parametrize(
    "weights",
    [{"E1VFVN30": -0.1}, {"E1VFVN30": 0.7, "OTHER": 0.7}],
)
def test_negative_and_overweight_rejected(tmp_path: Path, monkeypatch, weights) -> None:
    store = _golden_store(tmp_path)
    monkeypatch.setitem(STRATEGIES, "bad_weights", _BadWeights(weights))
    config = TrialConfig(
        strategy="bad_weights", params={},
        start=date(2019, 1, 2), end=date(2019, 3, 29), cost="ssi",
    )
    with pytest.raises(ValueError, match="weight"):
        run(config, store, trials_path=tmp_path / "trials.tsv", market_factory=FakeMarket)


def test_unknown_strategy_rejected(tmp_path: Path) -> None:
    store = _golden_store(tmp_path)
    with pytest.raises(ValueError, match="unknown strategy"):
        run(
            _c1_config(strategy="no_such_strategy"), store,
            trials_path=tmp_path / "trials.tsv", market_factory=FakeMarket,
        )


def test_trials_tsv_append_only(tmp_path: Path) -> None:
    store = _golden_store(tmp_path)
    path = tmp_path / "trials.tsv"
    run(_c1_config(), store, trials_path=path, market_factory=FakeMarket)
    lines1 = path.read_text(encoding="utf-8").splitlines()
    assert lines1[0].split("\t") == [
        "ts", "git_sha", "dirty", "config_hash", "strategy", "params_json",
        "start", "end", "cost", "cagr", "sharpe", "mdd", "turnover", "touches_oos",
    ]
    assert len(lines1) == 2

    run(_c1_config(), store, trials_path=path, market_factory=FakeMarket)
    lines2 = path.read_text(encoding="utf-8").splitlines()
    assert len(lines2) == 3
    assert lines2[1] == lines1[1], "append mutated the first trial row"

    hist = history(path)
    assert len(hist) == 2
    assert hist.iloc[0]["strategy"] == "c1_etf_trend"
    assert hist.iloc[0]["touches_oos"] in (False, "False")


def _tiny_store(tmp_path: Path, start: date, n_days: int) -> Store:
    store = Store(tmp_path / "data")
    days = []
    d = start
    while len(days) < n_days:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    rows = pd.DataFrame(
        [
            {
                "date": day, "ticker": "E1VFVN30",
                "open": 10000.0 + 100 * i, "high": 10130.0 + 100 * i,
                "low": 9970.0 + 100 * i, "close": 10100.0 + 100 * i,
                "volume": 1_000_000, "value_vnd": (10100.0 + 100 * i) * 1_000_000,
                "adj_factor": 1.0, "exchange": "HOSE", "band_limit": 7.0,
            }
            for i, day in enumerate(days)
        ]
    )
    _ingest(store, rows)
    return store


def test_touches_oos_flag(tmp_path: Path) -> None:
    # Bars span the 2025-01-01 boundary so both windows run end-to-end.
    store = _tiny_store(tmp_path / "a", date(2024, 12, 23), 12)
    in_sample = run(
        _c1_config(start=date(2024, 12, 23), end=date(2024, 12, 31)),
        store, trials_path=tmp_path / "in.tsv", market_factory=FakeMarket,
    )
    assert in_sample.touches_oos is False

    store2 = _tiny_store(tmp_path / "b", date(2024, 12, 23), 12)
    oos = run(
        _c1_config(start=date(2024, 12, 23), end=date(2025, 1, 2)),
        store2, trials_path=tmp_path / "oos.tsv", market_factory=FakeMarket,
    )
    assert oos.touches_oos is True

    hist = history(tmp_path / "oos.tsv")
    assert hist.iloc[0]["touches_oos"] in (True, "True")


def test_history_missing_file_is_empty_with_columns(tmp_path: Path) -> None:
    hist = history(tmp_path / "nope.tsv")
    assert len(hist) == 0
    assert "touches_oos" in hist.columns
