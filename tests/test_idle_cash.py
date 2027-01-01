"""Interest on idle cash: a dated legal rate, switched on only by the `ssi_cash` cost preset."""

from datetime import date

import pandas as pd
import pytest
from test_corporate_actions import _bar, _Scripted, _store, _weekdays

from vnq.costs import COSTS, demand_rate
from vnq.strategies import STRATEGIES
from vnq.trials import TrialConfig, run


@pytest.mark.parametrize(("day", "rate"), [
    (date(2016, 1, 4), 0.010), (date(2019, 11, 18), 0.010), (date(2019, 11, 19), 0.008), (date(2020, 3, 17), 0.005),
    (date(2020, 5, 12), 0.005), (date(2020, 5, 13), 0.002), (date(2022, 9, 23), 0.005), (date(2022, 10, 25), 0.010),
    (date(2023, 4, 2), 0.010), (date(2023, 4, 3), 0.005), (date(2024, 12, 31), 0.005),
])
def test_the_rate_changes_on_the_day_a_decision_takes_effect(day, rate) -> None:
    assert demand_rate(day) == rate


@pytest.mark.parametrize("day", [date(2014, 10, 28), date(2025, 1, 1)])
def test_a_day_without_a_checked_rate_is_refused(day) -> None:
    with pytest.raises(ValueError, match="no sourced deposit rate"):
        demand_rate(day)


def _nav(tmp_path, monkeypatch, cost: str, weights: dict) -> pd.Series:
    days = _weekdays(date(2019, 11, 11), 11)  # across the cut of 19 November 2019
    store = _store(tmp_path / cost, [_bar(d, "AAA", 100_000.0) for d in days])
    monkeypatch.setitem(STRATEGIES, "scripted", _Scripted({11: weights}))
    config = TrialConfig(strategy="scripted", params={}, start=days[0], end=days[-1], cost=cost)
    return run(config, store, trials_path=tmp_path / "trials.tsv").nav


def test_idle_cash_earns_each_calendar_day_at_the_rate_of_that_day(tmp_path, monkeypatch) -> None:
    nav = _nav(tmp_path, monkeypatch, "ssi_cash", {})
    # Mon 11 to Mon 18 Nov: 7 nights at 1.0%, then the night of the 18th still at 1.0%, then 6 nights at 0.8%
    expected = 1e9
    for nights, rate in [(1, 0.010)] * 4 + [(3, 0.010)] + [(1, 0.010)] + [(1, 0.008)] * 3 + [(3, 0.008)]:
        expected *= 1 + rate * nights / 365
    assert nav.iloc[-1] == pytest.approx(expected, rel=1e-12)
    assert nav.iloc[0] == 1e9


def _cash_only(tmp_path, monkeypatch, days: list[date]) -> float:
    store = _store(tmp_path / "gap", [_bar(d, "AAA", 100_000.0) for d in days])
    monkeypatch.setitem(STRATEGIES, "scripted", _Scripted({}))
    config = TrialConfig(strategy="scripted", params={}, start=days[0], end=days[-1], cost="ssi_cash")
    return run(config, store, trials_path=tmp_path / "trials.tsv").nav.iloc[-1]


def test_a_rate_cut_during_a_market_closure_counts_from_its_own_day(tmp_path, monkeypatch) -> None:
    end = _cash_only(tmp_path, monkeypatch, [date(2019, 11, 15), date(2019, 11, 25)])
    assert end == pytest.approx(1e9 * (1 + (4 * 0.010 + 6 * 0.008) / 365), rel=1e-12)


@pytest.mark.parametrize("days", [[date(2024, 12, 30), date(2025, 1, 2)], [date(2014, 10, 28)]])
def test_a_run_that_leaves_the_checked_years_is_refused(tmp_path, monkeypatch, days) -> None:
    with pytest.raises(ValueError, match="no sourced deposit rate"):
        _cash_only(tmp_path, monkeypatch, days)


def test_only_the_cash_left_over_earns(tmp_path, monkeypatch) -> None:
    plain = _nav(tmp_path, monkeypatch, "ssi", {"AAA": 0.9})
    paid = _nav(tmp_path, monkeypatch, "ssi_cash", {"AAA": 0.9})
    earned = paid.iloc[-1] - plain.iloc[-1]
    assert 0 < earned < 0.4 * (_nav(tmp_path, monkeypatch, "ssi_cash", {}).iloc[-1] - 1e9)


def test_it_is_off_unless_asked_for(tmp_path, monkeypatch) -> None:
    assert [name for name, model in COSTS.items() if model.cash_interest] == ["ssi_cash"]
    assert set(_nav(tmp_path, monkeypatch, "ssi", {})) == {1e9}
    assert TrialConfig("x", {}, date(2019, 1, 1), date(2019, 1, 2)).cost == "ssi"


def test_the_trial_log_shows_which_runs_earned_interest(tmp_path, monkeypatch) -> None:
    for cost in ("ssi", "ssi_cash"):
        _nav(tmp_path, monkeypatch, cost, {})
    log = pd.read_csv(tmp_path / "trials.tsv", sep="\t")
    assert list(log["cost"]) == ["ssi", "ssi_cash"]
    assert log["config_hash"].nunique() == 2
