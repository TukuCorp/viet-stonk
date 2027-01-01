"""The simulator and the G0 gate against answers worked out by hand, on made-up prices."""

import json
from datetime import date, timedelta
from types import SimpleNamespace

import pandas as pd
import pytest
from test_bench_g0 import GOLDEN, _golden_market, _synthetic_trials, _trial_result
from test_corporate_actions import _bar, _event, _run, _store, _weekdays

from vnq import bench, g0, trials
from vnq.market import Market, panel_market_factory
from vnq.strategies import STRATEGIES

CASH = 1_000_000_000.0


def _flat(days, ticker="AAA", close=10_000.0) -> list[dict]:
    return [_bar(d, ticker, close) for d in days]


def _held(trades: pd.DataFrame) -> int:
    return int((trades["shares"] * trades["side"].map({"buy": 1, "sell": -1})).sum())


def test_a_round_trip_costs_what_the_fee_table_says(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 30)
    res = _run(tmp_path, monkeypatch, _store(tmp_path, _flat(days)), {1: {"AAA": 0.5}}, days[0], days[-1])
    # 50,000 shares, 500m VND each way. Buy 0.15% + 0.05% spread = 1.0m; sell 0.15% + 0.05% + 0.10% tax = 1.5m.
    assert res.trades["shares"].tolist() == [50_000, 50_000] and res.trades["cost"].tolist() == pytest.approx([1e6, 1.5e6])
    assert res.trades["date"].tolist() == [days[2], date(2019, 2, 5)]  # signals on 2 January and 1 February, two sessions later
    assert res.nav.iloc[-1] == pytest.approx(CASH - 2.5e6)


@pytest.mark.parametrize("panel", [False, True], ids=["market", "panel"])
def test_a_jump_the_day_after_the_signal_is_paid_for_not_earned(tmp_path, monkeypatch, panel) -> None:
    days = _weekdays(date(2019, 1, 2), 10)
    store = _store(tmp_path, [_bar(d, "AAA", 10_000.0 if d == days[0] else 10_600.0) for d in days], [_event(days[1], "AAA", 0.9)])
    seen = []

    class Peeker:
        rebalance = "M"

        def target_weights(self, market, on, params):
            late = on + timedelta(days=30)
            bars = market.bars(["AAA"], on, late)
            seen.append((bars["date"].max(), set(bars["adj_factor"]), len(market.returns(["AAA"], on, late)), len(market.series("AAA", on, late))))
            return pd.Series({"AAA": 0.5})

    monkeypatch.setitem(STRATEGIES, "peeker", Peeker())
    config = trials.TrialConfig("peeker", {}, days[0], days[-1])
    factory = panel_market_factory(store, days[-1]) if panel else Market
    res = trials.run(config, store, trials_path=tmp_path / "t.tsv", market_factory=factory)
    assert seen == [(days[0], {1.0}, 1, 1)], "a strategy saw past its own day"
    assert res.trades["price"].tolist() == [10_600.0]
    assert res.nav.iloc[-1] == pytest.approx(CASH - 50_000 * 10_600 * 0.002)


def test_a_dividend_and_a_later_split_are_each_counted_once(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 20)
    bars = [_bar(d, "AAA", 10_000.0 if i < 8 else 9_500.0 if i < 14 else 4_750.0) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[8], "AAA", 0.95), _event(days[14], "AAA", 0.5)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.5}}, days[0], days[-1])
    # 50,000 shares get 500 VND each, less 5% tax: 1.25m VND is lost to tax and nothing else changes.
    assert res.nav.iloc[-1] == pytest.approx(CASH - 1e6 - 1.25e6)


def test_a_split_during_a_trading_halt_changes_nothing(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 20)
    bars = _flat(days, "BBB") + [_bar(d, "AAA", 10_000.0 if i < 8 else 5_000.0) for i, d in enumerate(days) if not 8 <= i < 12]
    res = _run(tmp_path, monkeypatch, _store(tmp_path, bars, [_event(days[10], "AAA", 0.5)]), {1: {"AAA": 0.5}}, days[0], days[-1])
    assert set(res.nav.iloc[2:].round(2)) == {CASH - 1e6}


def test_a_week_with_one_session_does_not_buy_twice(tmp_path, monkeypatch) -> None:
    """As on Friday 27 January 2023: Monday's signal came before Friday's orders were filled."""
    days = _weekdays(date(2019, 1, 4), 6)  # a Friday
    store = _store(tmp_path, _flat(days))
    weekly = SimpleNamespace(rebalance="W", target_weights=lambda market, on, params: pd.Series({"AAA": 0.4}))
    monkeypatch.setitem(STRATEGIES, "weekly", weekly)
    res = trials.run(trials.TrialConfig("weekly", {}, days[0], days[-1]), store, trials_path=tmp_path / "t.tsv")
    assert _held(res.trades) == 40_000


def test_a_waiting_order_that_could_not_fill_does_not_turn_the_next_one_around(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 4), 11)  # a Friday; its orders would fill on the 8th, which has no volume
    store = _store(tmp_path, [{**_bar(d, "AAA", 10_000.0), **({"volume": 0.0} if d == days[2] else {})} for d in days])
    plan = {days[0]: 0.8, days[1]: 0.6, days[6]: 0.6}
    weekly = SimpleNamespace(rebalance="W", target_weights=lambda market, on, params: pd.Series({"AAA": plan[on]}))
    monkeypatch.setitem(STRATEGIES, "weekly", weekly)
    res = trials.run(trials.TrialConfig("weekly", {}, days[0], days[-1]), store, trials_path=tmp_path / "t.tsv")
    assert abs(_held(res.trades) - 60_000) <= 200


def test_a_buy_after_a_share_dividend_is_still_in_whole_lots(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 30)
    bars = [_bar(d, "AAA", 10_000.0 if i < 8 else 8_000.0) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[8], "AAA", 0.867)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.5}, 2: {"AAA": 0.9}}, days[0], days[-1])
    assert 50_000 / 0.867 % 100 != 0 and res.trades["side"].tolist() == ["buy", "buy"]
    assert [n % 100 for n in res.trades["shares"]] == [0, 0], "HOSE took no odd lots before 12 September 2022"


def test_an_index_cannot_be_bought(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 10)
    store = _store(tmp_path, _flat(days, "VNINDEX", 900.0))
    for name in ("VNINDEX", "vnindex"):
        with pytest.raises(ValueError, match="index"):
            _run(tmp_path, monkeypatch, store, {1: {name: 0.5}}, days[0], days[-1])
    assert _run(tmp_path, monkeypatch, store, {1: {"VNINDEX": 0.0}}, days[0], days[-1]).trades.empty


def test_a_try_is_counted_once_whatever_the_order_of_its_settings(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 5)
    store, log = _store(tmp_path, _flat(days)), tmp_path / "t.tsv"
    idle = SimpleNamespace(rebalance="M", target_weights=lambda market, on, params: pd.Series(dtype=float))
    monkeypatch.setitem(STRATEGIES, "idle", idle)
    for params, cost in (({"a": 1, "b": 2}, "ssi"), ({"b": 2, "a": 1}, "ssi"), ({"a": 1, "b": 3}, "ssi"), ({"a": 1, "b": 2}, "tcbs")):
        trials.run(trials.TrialConfig("idle", params, days[0], days[-1], cost), store, trials_path=log)
    assert len(trials.history(log)) == 4 and trials.count(trials.history(log)) == trials.UNLOGGED_TRIALS + 3


# -- the G0 gate --------------------------------------------------------------

_CASES = json.loads(GOLDEN.read_text(encoding="utf-8"))
_WIN = {k: date.fromisoformat(v) for k, v in _CASES["windows"].items()}
_PASSING = next(c for c in _CASES["cases"] if c["expected_passed"])


def _verdict(market, **oos):
    return g0.verdict(
        _trial_result(_WIN["oos_start"], _WIN["oos_end"], {**_PASSING["oos"], **oos}),
        _trial_result(_WIN["is_start"], _WIN["is_end"], _PASSING["is"]),
        _synthetic_trials(), market, random_n=100,
    )


def test_a_tie_with_a_benchmark_is_not_a_win_and_an_equal_fall_is_no_worse() -> None:
    market = _golden_market(_PASSING)
    bars = {c.name: c.threshold for c in _verdict(market).criteria}
    for name in ("cagr_gt_blend_with_dcde", "cagr_gt_blend_no_dcde", "cagr_gt_vn30_etf"):
        assert not {c.name: c.passed for c in _verdict(market, cagr=bars[name]).criteria}[name]
    for name in ("sharpe_gt_blend_with_dcde", "sharpe_gt_blend_no_dcde"):
        assert not {c.name: c.passed for c in _verdict(market, sharpe=bars[name]).criteria}[name]
    for name in ("mdd_le_blend_with_dcde", "mdd_le_blend_no_dcde"):
        assert {c.name: c.passed for c in _verdict(market, mdd=bars[name]).criteria}[name]


@pytest.mark.parametrize(("beaten", "passes"), [(95, True), (94, False)])
def test_random_portfolios_that_tie_are_not_beaten(monkeypatch, beaten, passes) -> None:
    cagr = _PASSING["oos"]["cagr"]
    monkeypatch.setattr(g0, "random_control", lambda *_, **__: pd.DataFrame({"cagr": [cagr - 0.01] * beaten + [cagr] * (100 - beaten)}))
    found = next(c for c in _verdict(_golden_market(_PASSING)).criteria if c.name == "beats_random_95pct")
    assert found.passed is passes and found.value == beaten / 100


@pytest.mark.parametrize(("name", "window", "end", "fails"), [
    ("VEOF", "oos", "late", {"cagr_gt_blend_with_dcde", "cagr_gt_blend_no_dcde", "sharpe_gt_blend_with_dcde",
                             "sharpe_gt_blend_no_dcde", "mdd_le_blend_with_dcde", "mdd_le_blend_no_dcde"}),
    ("DCDE", "oos", "early", {"cagr_gt_blend_with_dcde", "sharpe_gt_blend_with_dcde", "mdd_le_blend_with_dcde"}),
    ("E1VFVN30", "oos", "late", {"cagr_gt_vn30_etf"}),
    ("DCDS", "is", "gone", {"edge_not_only_oos"}),
    ("DCDE", "oos", "hole", {"cagr_gt_blend_with_dcde", "sharpe_gt_blend_with_dcde", "mdd_le_blend_with_dcde"}),
])
def test_a_benchmark_that_covers_part_of_the_window_fails_closed(name, window, end, fails) -> None:
    """A fund whose prices stop adds 0% a day to the blend, which makes the blend easier to beat."""
    market = _golden_market(_PASSING)
    assert _verdict(market).passed
    first, last = _WIN[f"{window}_start"], _WIN[f"{window}_end"]
    middle, series = first + (last - first) / 2, market.levels[name]
    lost = {"late": lambda d: d > middle, "early": lambda d: d < middle, "gone": lambda d: True,
            "hole": lambda d: abs((d - middle).days) < 15}[end]
    market.levels[name] = series[[not (first <= d <= last and lost(d)) for d in series.index]]
    verdict = _verdict(market)
    assert {c.name for c in verdict.criteria if not c.passed} == fails
    assert all(name in c.detail for c in verdict.criteria if c.name in fails) and not verdict.passed


def test_a_fund_launched_later_is_not_missing_before_its_launch() -> None:
    days = [d.date() for d in pd.bdate_range("2017-01-02", "2017-12-29")]
    flat = pd.Series(1.0, index=days)
    late = flat[[d >= date(2017, 5, 2) for d in days]]
    market = SimpleNamespace(series=lambda name, start, end: late if name == "VESAF" else flat if name != "VMEEF" else flat[:0])
    assert bench.part_covered(market, days[0], days[-1], include_dcde=True) == []
