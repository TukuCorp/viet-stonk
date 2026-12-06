"""P3 tests: store multi-source precedence, C2 strategy behaviour, C2 golden trial.

All backtests here are in-sample (2019, end < 2025-01-01) and write trials
to ``tmp_path / "trials.tsv"`` only (DEC-007). The behavioural tests drive
C2 through a FakeMarket implementing only ``universe``/``returns`` — the
exact Market surface C2 is allowed to use.
"""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.market import Market
from vnq.store import Store
from vnq.strategies import STRATEGIES, C2MomLowVol
from vnq.trials import TrialConfig, run

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden" / "sim_c2_2019"
ICT = timezone(timedelta(hours=7), "ICT")
ON = date(2019, 2, 28)
N_DAYS = 40


# ---------------------------------------------------------------------------
# Fakes / builders
# ---------------------------------------------------------------------------


class FakeMarket:
    """Minimal Market stand-in exposing only universe() and returns()."""

    def __init__(self, returns_df: pd.DataFrame, universe_tickers: list[str]):
        self._returns = returns_df.sort_index()
        self._universe = list(universe_tickers)
        self.top_n_seen: int | None = None

    def universe(self, on, top_n) -> list[str]:
        self.top_n_seen = top_n
        return self._universe[:top_n]

    def returns(self, tickers, start, end) -> pd.DataFrame:
        idx_dates = pd.Index(self._returns.index).date
        mask = [start <= d <= end for d in idx_dates]
        sliced = self._returns.loc[mask]
        return sliced.reindex(columns=list(tickers))


def _panel(**specs) -> pd.DataFrame:
    """Daily-returns panel ending on ON; each spec is a list or callable(n)."""
    dates = pd.bdate_range(end=pd.Timestamp(ON), periods=N_DAYS)
    assert dates[-1].date() == ON
    data = {}
    for ticker, spec in specs.items():
        values = list(spec(N_DAYS)) if callable(spec) else list(spec)
        assert len(values) == N_DAYS, ticker
        data[ticker] = values
    return pd.DataFrame(data, index=dates)


def _const(rate: float):
    return lambda n: [rate] * n


def _alt(r1: float, r2: float):
    return lambda n: [r1 if i % 2 == 0 else r2 for i in range(n)]


def _params(**overrides):
    base = dict(
        top_n=50,
        n_hold=20,
        mom_window=20,
        skip_window=0,
        vol_window=20,
        vol_weight=0.5,
        min_history=15,
        max_weight=0.10,
        weighting="equal",
    )
    base.update(overrides)
    return base


def _bar(day, ticker, close, *, volume=1_000_000, source="vietstock", fetched=None):
    return {
        "date": day,
        "ticker": ticker,
        "open": float(close),
        "high": float(close),
        "low": float(close),
        "close": float(close),
        "volume": float(volume),
        "value_vnd": float(close) * float(volume),
        "exchange": "HOSE",
        "source": source,
        "known_at": datetime(day.year, day.month, day.day, 15, tzinfo=ICT),
        "fetched_at": fetched or datetime(2026, 12, 1, 9, tzinfo=ICT),
    }


def _ingest(store: Store, rows: list[dict]) -> None:
    assert store.ingest("bars_daily", pd.DataFrame(rows), None) == len(rows)


# ---------------------------------------------------------------------------
# Store multi-source precedence (regression for the P0/P1 dedup caveat)
# ---------------------------------------------------------------------------


def test_multi_source_vietstock_beats_newer_vndirect(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    day = date(2019, 1, 2)
    # vietstock ingested first, with the EARLIER fetched_at ...
    _ingest(store, [_bar(day, "AAA", 100.0, source="vietstock",
                         fetched=datetime(2024, 1, 10, 12, tzinfo=ICT))])
    # ... vndirect ingested later with a NEWER fetched_at, same (ticker, date).
    _ingest(store, [_bar(day, "AAA", 999.0, source="vndirect",
                         fetched=datetime(2024, 2, 20, 12, tzinfo=ICT))])

    market = Market(store.as_of(datetime(2024, 3, 1, 15, tzinfo=ICT)))
    bars = market.bars(["AAA"], day, day)
    assert len(bars) == 1
    assert bars.iloc[0]["close"] == 100.0, "vietstock must beat vndirect regardless of fetched_at"


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------


def test_c2_registered() -> None:
    assert "c2_mom_lowvol" in STRATEGIES
    strategy = STRATEGIES["c2_mom_lowvol"]
    assert isinstance(strategy, C2MomLowVol)
    assert strategy.name == "c2_mom_lowvol"
    assert strategy.rebalance == "M"
    # Instance-level rebalance override (engine reads the attribute).
    assert C2MomLowVol(rebalance="W").rebalance == "W"


# ---------------------------------------------------------------------------
# C2 ranking behaviour
# ---------------------------------------------------------------------------


def test_pure_momentum_picks_higher_momentum_name() -> None:
    panel = _panel(WINNER=_const(0.01), LOSER=_const(-0.01))
    market = FakeMarket(panel, ["WINNER", "LOSER"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.0, max_weight=1.0)
    )
    assert list(weights.index) == ["WINNER"]
    assert weights["WINNER"] == pytest.approx(1.0)


def test_pure_lowvol_picks_low_vol_name_and_pure_momentum_picks_other() -> None:
    # HIGHVOL drifts up ~1%/day on average but swings +-5pp; LOWVOL +0.2%/day flat.
    panel = _panel(HIGHVOL=_alt(0.06, -0.04), LOWVOL=_const(0.002))
    market = FakeMarket(panel, ["HIGHVOL", "LOWVOL"])

    mom = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.0, max_weight=1.0)
    )
    assert list(mom.index) == ["HIGHVOL"]

    lowvol = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=1.0, max_weight=1.0)
    )
    assert list(lowvol.index) == ["LOWVOL"]


def test_blend_ranks_steady_compounder_ahead_of_highvol_and_laggard() -> None:
    panel = _panel(
        HIGHMOM=_alt(0.06, -0.02),      # best momentum, worst volatility
        STEADY=_const(0.005),           # mid momentum, zero volatility
        LAGGARD=_alt(-0.015, -0.005),   # worst momentum, mid volatility
    )
    market = FakeMarket(panel, ["HIGHMOM", "STEADY", "LAGGARD"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.5, max_weight=1.0)
    )
    assert list(weights.index) == ["STEADY"]


def test_respects_top_n_universe_cut() -> None:
    panel = _panel(WINNER=_const(0.01), LOSER=_const(-0.01))
    market = FakeMarket(panel, ["LOSER", "WINNER"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(top_n=1, n_hold=1, vol_weight=0.0, max_weight=1.0)
    )
    assert market.top_n_seen == 1
    # WINNER would score higher but sits outside the top-1 universe.
    assert list(weights.index) == ["LOSER"]


def test_respects_n_hold_and_max_weight() -> None:
    panel = _panel(
        BEST=_const(0.004), SECOND=_const(0.003),
        THIRD=_const(0.002), FOURTH=_const(0.001),
    )
    market = FakeMarket(panel, ["FOURTH", "THIRD", "SECOND", "BEST"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=2, vol_weight=0.0, max_weight=0.10)
    )
    assert set(weights.index) == {"BEST", "SECOND"}
    assert (weights <= 0.10 + 1e-12).all()
    assert weights.sum() == pytest.approx(0.20)
    assert (weights >= 0.0).all()


def test_respects_min_history() -> None:
    short = [float("nan")] * (N_DAYS - 5) + [0.05] * 5  # huge but only 5 obs
    panel = _panel(SHORT=short, LONG=_const(0.001))
    market = FakeMarket(panel, ["SHORT", "LONG"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.0, min_history=15, max_weight=1.0)
    )
    assert list(weights.index) == ["LONG"]


def test_skip_window_ignores_recent_spike() -> None:
    spike = [0.0] * (N_DAYS - 5) + [0.05] * 5
    panel = _panel(SPIKE=spike, STEADY=_const(0.01))
    market = FakeMarket(panel, ["SPIKE", "STEADY"])

    recent = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.0, skip_window=0, max_weight=1.0)
    )
    assert list(recent.index) == ["SPIKE"]

    skipped = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=1, vol_weight=0.0, skip_window=5, max_weight=1.0)
    )
    assert list(skipped.index) == ["STEADY"]


def test_empty_universe_and_no_eligible_history_return_cash() -> None:
    empty_market = FakeMarket(_panel(AAA=_const(0.01)), [])
    weights = C2MomLowVol().target_weights(empty_market, ON, _params())
    assert isinstance(weights, pd.Series) and len(weights) == 0
    assert weights.dtype == float

    nan_panel = _panel(AAA=[float("nan")] * N_DAYS)
    weights2 = C2MomLowVol().target_weights(FakeMarket(nan_panel, ["AAA"]), ON, _params())
    assert len(weights2) == 0


def test_inverse_vol_tilts_to_lower_vol_and_equal_is_flat() -> None:
    panel = _panel(LOWVOL=_alt(0.011, 0.009), HIGHVOL=_alt(0.03, -0.01))
    market = FakeMarket(panel, ["LOWVOL", "HIGHVOL"])

    inv = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=2, vol_weight=0.0, weighting="inverse_vol", max_weight=1.0)
    )
    assert set(inv.index) == {"LOWVOL", "HIGHVOL"}
    assert inv["LOWVOL"] > inv["HIGHVOL"]
    assert inv.sum() == pytest.approx(1.0)
    assert all(w >= 0.0 and pd.notna(w) for w in inv)

    equal = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=2, vol_weight=0.0, weighting="equal", max_weight=1.0)
    )
    assert equal["LOWVOL"] == pytest.approx(equal["HIGHVOL"]) == pytest.approx(0.5)


def test_zero_volatility_weighting_is_finite_and_safe() -> None:
    # FLATWIN has literally zero realized vol; inverse-vol must not blow up.
    panel = _panel(FLATWIN=_const(0.01), SWINGY=_alt(0.03, -0.01))
    market = FakeMarket(panel, ["FLATWIN", "SWINGY"])
    weights = C2MomLowVol().target_weights(
        market, ON, _params(n_hold=2, vol_weight=0.5, weighting="inverse_vol", max_weight=1.0)
    )
    assert set(weights.index) == {"FLATWIN", "SWINGY"}
    assert weights.notna().all()
    assert (weights >= 0.0).all()
    assert weights.sum() <= 1.0 + 1e-9


@pytest.mark.parametrize(
    "override",
    [
        {"vol_weight": 1.5},
        {"vol_weight": -0.1},
        {"max_weight": 0.0},
        {"max_weight": 1.5},
        {"weighting": "bogus"},
        {"top_n": 0},
        {"n_hold": 0},
        {"mom_window": 0},
        {"skip_window": -1},
        {"rebalance": "D"},
    ],
)
def test_invalid_params_raise(override) -> None:
    panel = _panel(AAA=_const(0.01))
    market = FakeMarket(panel, ["AAA"])
    with pytest.raises(ValueError):
        C2MomLowVol().target_weights(market, ON, _params(**override))


def test_invalid_instance_rebalance_raises() -> None:
    with pytest.raises(ValueError):
        C2MomLowVol(rebalance="D")


# ---------------------------------------------------------------------------
# PIT: future bars after `on` must not change weights at `on`
# ---------------------------------------------------------------------------


def _pit_panel_rows(days, *, aaa_start=10_000.0, bbb_start=10_000.0):
    rows = []
    for i, d in enumerate(days):
        rows.append(_bar(d, "AAA", aaa_start * (1.003**i)))
        rows.append(_bar(d, "BBB", bbb_start * (1.001**i)))
    return rows


def test_pit_future_bars_do_not_affect_weights(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    days = [d.date() for d in pd.bdate_range("2019-01-02", "2019-02-28")]
    _ingest(store, _pit_panel_rows(days))
    params = _params(
        top_n=10, n_hold=1, mom_window=10, vol_window=10,
        vol_weight=0.0, min_history=8, max_weight=1.0,
    )
    at_on = Market(store.as_of(datetime(2019, 2, 28, 15, tzinfo=ICT)))
    before = C2MomLowVol().target_weights(at_on, ON, params)
    assert list(before.index) == ["AAA"]

    # Wild future bars after `on`: AAA collapses, BBB explodes.
    future_days = [d.date() for d in pd.bdate_range("2019-03-01", "2019-03-15")]
    future = []
    for i, d in enumerate(future_days):
        future.append(_bar(d, "AAA", 1_000.0))
        future.append(_bar(d, "BBB", 100_000.0 * (1.05**i)))
    _ingest(store, future)

    later_view = Market(store.as_of(datetime(2019, 3, 15, 15, tzinfo=ICT)))
    after = C2MomLowVol().target_weights(later_view, ON, params)
    assert list(after.index) == list(before.index)
    assert after.to_numpy() == pytest.approx(before.to_numpy())


# ---------------------------------------------------------------------------
# Golden end-to-end trial (in-sample 2019 synthetic panel, real Market)
# ---------------------------------------------------------------------------


def _golden_params() -> dict:
    return {
        "top_n": 4,
        "n_hold": 2,
        "mom_window": 10,
        "skip_window": 0,
        "vol_window": 10,
        "vol_weight": 0.5,
        "min_history": 8,
        "max_weight": 0.5,
        "weighting": "equal",
    }


def test_golden_c2_2019(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    prices = pd.read_csv(GOLDEN / "prices.csv", parse_dates=["date"])
    prices["date"] = prices["date"].dt.date
    rows = prices.to_dict("records")
    for row in rows:
        d = row["date"]
        row["known_at"] = datetime(d.year, d.month, d.day, 15, tzinfo=ICT)
        row["fetched_at"] = datetime(2026, 12, 1, 9, tzinfo=ICT)
    assert store.ingest("bars_daily", pd.DataFrame(rows), None) == len(rows)

    trials_path = tmp_path / "trials.tsv"
    result = run(
        TrialConfig(
            strategy="c2_mom_lowvol",
            params=_golden_params(),
            start=date(2019, 1, 2),
            end=date(2019, 3, 29),
            cost="ssi",
        ),
        store,
        trials_path=trials_path,
    )
    expected = json.loads((GOLDEN / "expected.json").read_text(encoding="utf-8"))

    assert result.touches_oos is False
    assert len(result.nav) == len(expected["nav"])
    for (day, value), exp in zip(result.nav.items(), expected["nav"], strict=True):
        assert day.isoformat() == exp["date"]
        assert value == pytest.approx(exp["nav"], rel=1e-9, abs=1e-6)

    assert len(result.trades) == len(expected["trades"])
    assert len(result.trades) >= 1, "golden C2 run must actually trade"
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

    lines = trials_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2, "exactly one trial row appended (plus header)"
