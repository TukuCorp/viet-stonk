"""Where a run's return came from, on a made-up market with known answers."""

from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest
from made_up_market import ICT, random_walks

from vnq.climb import exposure
from vnq.market import panel_market_factory

BEGIN, END = date(2016, 12, 30), date(2017, 6, 30)
STOCKS = [f"S{k:02d}" for k in range(30)]


@pytest.fixture(scope="module")
def market(tmp_path_factory):
    store = random_walks(tmp_path_factory.mktemp("m"), "2015-07-01", "2017-06-30", datetime(2026, 12, 1, 9, tzinfo=ICT))
    return panel_market_factory(store, END)(store.as_of(datetime(2017, 6, 30, 15, tzinfo=ICT)))


def _nav(daily: pd.Series) -> pd.Series:
    return pd.concat([pd.Series({BEGIN: 100.0}), 100 * (1 + daily).cumprod()])


def _daily(market, names) -> pd.Series:
    return market.returns(names, BEGIN, END).iloc[1:].mean(axis=1)


def test_holding_every_stock_is_all_market(market) -> None:
    got = exposure.split(_nav(_daily(market, STOCKS)), market, 60)
    assert got["betas"] == pytest.approx({"market": 1, "momentum": 0, "small": 0, "calm": 0}, abs=0.01)
    assert got["fit"] == pytest.approx(1.0) and got["points"]["other"] == pytest.approx(0, abs=0.02)


def test_half_in_cash_is_half_the_market(market) -> None:
    got = exposure.split(_nav(_daily(market, STOCKS) / 2), market, 60)
    assert got["betas"]["market"] == pytest.approx(0.5, abs=0.01)


def test_leaning_on_last_years_winners_shows_as_momentum(market) -> None:
    daily = _daily(market, STOCKS)
    for first in pd.date_range("2017-01-01", "2017-06-01", freq="MS"):  # re-pick the ten winners each month
        days = [d for d in daily.index if (d.year, d.month) == (first.year, first.month)]
        before = market.series("VNINDEX", BEGIN - pd.Timedelta(days=9), days[0]).index[-2]
        closes = {t: market.series(t, date(2015, 7, 1), before).iloc[-253:-21] for t in STOCKS}
        winners = sorted(STOCKS, key=lambda t: closes[t].iloc[-1] / closes[t].iloc[0])[-10:]
        daily[days] = market.returns(winners, before, days[-1]).iloc[1:].mean(axis=1)
    betas = exposure.split(_nav(daily), market, 60)["betas"]
    assert betas["momentum"] > 0.3 and betas["momentum"] > 3 * max(abs(betas["small"]), abs(betas["calm"]))


def test_returns_from_nowhere_are_other_and_the_parts_add_up(market) -> None:
    index = _daily(market, STOCKS).index
    daily = pd.Series(0.002 + np.random.default_rng(1).normal(0, 0.002, len(index)), index=index)
    got = exposure.split(_nav(daily), market, 60)
    assert got["points"]["other"] > 0.8 * 100 * daily.sum() and got["fit"] < 0.2
    assert sum(got["points"].values()) == pytest.approx(100 * daily.sum(), abs=0.03)


def test_a_short_run_gets_no_answer(market) -> None:
    assert exposure.split(_nav(_daily(market, STOCKS)).iloc[:60], market, 60) is None
