"""Corporate actions, delistings and panel parity through the public interfaces.

Red tests for the 2026-12-24 honest-base work: the engine used to read only the
same-day adj_factor (always 1.0 in a PIT view), so held shares never saw a split.
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import market as vnq_market
from vnq.costs import COSTS
from vnq.market import Market
from vnq.store import Store
from vnq.strategies import STRATEGIES
from vnq.trials import TrialConfig, run

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)


def _weekdays(start: date, n: int) -> list[date]:
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _bar(day: date, ticker: str, close: float, exchange: str = "HOSE", *, spread: float = 0.0) -> dict:
    return {
        "date": day, "ticker": ticker, "open": close, "high": close * (1 + spread),
        "low": close * (1 - spread), "close": close, "volume": 50_000_000.0,
        "value_vnd": close * 50_000_000.0, "exchange": exchange, "source": "vndirect",
        "known_at": datetime(day.year, day.month, day.day, 15, tzinfo=ICT), "fetched_at": FETCHED,
    }


def _event(day: date, ticker: str, factor: float) -> dict:
    return {
        "ticker": ticker, "ex_date": day, "adj_factor": factor, "source": "vndirect",
        "known_at": datetime(day.year, day.month, day.day, 9, tzinfo=ICT), "fetched_at": FETCHED,
    }


def _store(tmp_path: Path, bars: list[dict], events=(), delistings=()) -> Store:
    store = Store(tmp_path / "data")
    store.ingest("bars_daily", pd.DataFrame(bars))
    if events:
        store.ingest("adj_factors", pd.DataFrame(list(events)))
    if delistings:
        store.ingest("delistings", pd.DataFrame(list(delistings)))
    return store


class _Scripted:
    """Weights by month: {month: {ticker: weight}}."""

    name = "scripted"
    rebalance = "M"

    def __init__(self, by_month):
        self.by_month = by_month

    def target_weights(self, market, on, params) -> pd.Series:
        return pd.Series(self.by_month.get(on.month, {}), dtype=float)


def _run(tmp_path, monkeypatch, store, by_month, start, end, factory=None):
    monkeypatch.setitem(STRATEGIES, "scripted", _Scripted(by_month))
    config = TrialConfig(strategy="scripted", params={}, start=start, end=end, cost="ssi")
    return run(config, store, trials_path=tmp_path / "trials.tsv", market_factory=factory)


def test_split_keeps_held_nav_continuous(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 20)
    bars = [_bar(d, "AAA", 100_000.0 if i < 10 else 50_000.0) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[10], "AAA", 0.5)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.9}}, days[0], days[-1])
    assert res.nav.iloc[10] == pytest.approx(res.nav.iloc[9], rel=1e-9)
    assert res.nav.iloc[-1] == pytest.approx(res.nav.iloc[3], rel=1e-9)


def test_small_step_is_paid_as_taxed_cash_dividend(tmp_path, monkeypatch) -> None:
    # Steps with factor >= 0.90 are booked as cash dividends less 5% tax.
    days = _weekdays(date(2019, 1, 2), 20)
    bars = [_bar(d, "AAA", 100_000.0 if i < 10 else 95_000.0) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[10], "AAA", 0.95)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.9}}, days[0], days[-1])
    shares = int(res.trades.iloc[0]["shares"])
    tax = shares * 5_000.0 * COSTS["ssi"].div_tax
    assert res.nav.iloc[9] - res.nav.iloc[10] == pytest.approx(tax, rel=1e-6)


def test_pending_order_is_rescaled_across_ex_date(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 10)
    bars = [_bar(d, "AAA", 100_000.0 if i < 1 else 50_000.0) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[1], "AAA", 0.5)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.9}}, days[0], days[-1])
    assert int(res.trades.iloc[0]["shares"]) == 18_000


@pytest.mark.parametrize(("fill_close", "sells"), [(50_000.0, 1), (46_500.0, 0)])
def test_ex_date_band_reference_is_adjusted(tmp_path, monkeypatch, fill_close, sells) -> None:
    # Sell signal on the first February session fills at T+2, which is the ex-date.
    days = _weekdays(date(2019, 1, 28), 9)
    feb = next(i for i, d in enumerate(days) if d.month == 2)
    ex = feb + 2
    bars = [_bar(d, "AAA", 100_000.0 if i < ex else fill_close) for i, d in enumerate(days)]
    store = _store(tmp_path, bars, [_event(days[ex], "AAA", 0.5)])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.9}}, days[0], days[-1])
    assert int((res.trades["side"] == "sell").sum()) == sells


@pytest.mark.parametrize(("volume", "filled"), [(0.0, 0), (20_000.0, 2_000)])
def test_a_fill_needs_volume_on_the_day_itself(tmp_path, monkeypatch, volume, filled) -> None:
    days = _weekdays(date(2019, 1, 2), 10)
    bars = [_bar(d, "AAA", 100_000.0) for d in days]
    bars[2]["volume"] = volume  # the buy signalled on day 0 fills here
    res = _run(tmp_path, monkeypatch, _store(tmp_path, bars), {1: {"AAA": 0.9}}, days[0], days[-1])
    assert int(res.trades["shares"].sum()) == filled


def test_buying_with_unsettled_sale_money_costs_the_advance_fee(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 21), 20)
    bars = [_bar(d, t, 100_000.0) for d in days for t in ("AAA", "BBB")]
    res = _run(tmp_path, monkeypatch, _store(tmp_path, bars), {1: {"AAA": 0.9}, 2: {"BBB": 1.0}}, days[0], days[-1])
    first, sale, second = res.trades.to_dict("records")
    assert [first["side"], sale["side"], second["side"]] == ["buy", "sell", "buy"]
    paid = {id(t): t["shares"] * t["price"] for t in (first, second)}
    plain = first["cost"] / paid[id(first)]  # commission and spread only: paid from settled cash
    assert plain == pytest.approx(COSTS["ssi"].buy_comm + 0.0005)
    settled = 1_000_000_000.0 - paid[id(first)] - first["cost"]
    advanced = paid[id(second)] * (1 + plain) - settled
    assert second["cost"] - paid[id(second)] * plain == pytest.approx(advanced * COSTS["ssi"].advance_fee)
    cash = settled + sale["shares"] * sale["price"] - sale["cost"] - paid[id(second)] - second["cost"]
    assert 0 <= cash < 100 * 100_000 * 1.01, "the fee must be affordable, with less than one lot left over"


def test_delisted_holding_is_written_down_and_closed(tmp_path, monkeypatch) -> None:
    days = _weekdays(date(2019, 1, 2), 20)
    bars = [_bar(d, "BBB", 10_000.0) for d in days] + [_bar(d, "AAA", 100_000.0) for d in days[:10]]
    gone = {
        "ticker": "AAA", "effective_date": days[10], "source": "vndirect",
        "known_at": datetime(days[10].year, days[10].month, days[10].day, 9, tzinfo=ICT),
        "fetched_at": FETCHED,
    }
    store = _store(tmp_path, bars, delistings=[gone])
    res = _run(tmp_path, monkeypatch, store, {1: {"AAA": 0.9}}, days[0], days[-1])
    shares = int(res.trades.iloc[0]["shares"])
    assert res.nav.iloc[9] - res.nav.iloc[10] == pytest.approx(shares * 100_000.0 * 0.5, rel=1e-6)
    last = res.trades.iloc[-1]
    assert (last["ticker"], last["side"], int(last["shares"])) == ("AAA", "sell", shares)


def _parity_store(tmp_path) -> tuple[Store, list[date]]:
    days = _weekdays(date(2018, 12, 3), 60)
    bars = []
    for i, d in enumerate(days):
        bars.append(_bar(d, "AAA", (100_000.0 if i < 30 else 50_000.0) * (1 + 0.002 * (i % 7)), spread=0.01))
        bars.append(_bar(d, "BBB", 20_000.0 + 50 * i, "HNX", spread=0.01))
        bars.append({**_bar(d, "BBB", 999.0, "HNX"), "source": "cafef"} if i == 5 else _bar(d, "UPC", 5_000.0, "UPCOM"))
        if i < 40:
            bars.append(_bar(d, "DEL", 30_000.0 - 100 * i, spread=0.01))
        bars.append(_bar(d, "VNINDEX", 900.0 + i))
    gone = {"ticker": "DEL", "effective_date": days[40], "source": "vndirect",
            "known_at": datetime(days[40].year, days[40].month, days[40].day, 9, tzinfo=ICT), "fetched_at": FETCHED}
    return _store(tmp_path, bars, [_event(days[30], "AAA", 0.5)], [gone]), days


def test_panel_market_matches_market(tmp_path) -> None:
    store, days = _parity_store(tmp_path)
    factory = vnq_market.panel_market_factory(store, days[-1])
    tickers = ["AAA", "BBB", "DEL", "VNINDEX", "NOPE"]
    for i in (3, 29, 30, 31, 39, 40, 59):
        for hour in (8, 15):  # before the ex-date/close is known, and after
            view = store.as_of(datetime(days[i].year, days[i].month, days[i].day, hour, tzinfo=ICT))
            slow, fast = Market(view), factory(view)
            start = days[max(0, i - 25)]
            pd.testing.assert_frame_equal(slow.bars(tickers, start, days[i]), fast.bars(tickers, start, days[i]), check_dtype=False)
            pd.testing.assert_frame_equal(slow.returns(tickers, start, days[i]), fast.returns(tickers, start, days[i]), check_dtype=False)
            assert all(slow.universe(days[i], n) == fast.universe(days[i], n) for n in (0, 1, 3, 10))
            for name in ("VNINDEX", "AAA"):
                pd.testing.assert_series_equal(slow.series(name, start, days[i]), fast.series(name, start, days[i]), check_dtype=False)


def test_panel_market_gives_identical_trial(tmp_path, monkeypatch) -> None:
    store, days = _parity_store(tmp_path)
    plan = {12: {"AAA": 0.4, "DEL": 0.4}, 1: {"AAA": 0.3, "BBB": 0.3, "DEL": 0.3}, 2: {"BBB": 0.5}}
    slow = _run(tmp_path, monkeypatch, store, plan, days[0], days[-1])
    fast = _run(tmp_path, monkeypatch, store, plan, days[0], days[-1], vnq_market.panel_market_factory(store, days[-1]))
    pd.testing.assert_series_equal(slow.nav, fast.nav)
    pd.testing.assert_frame_equal(slow.trades, fast.trades)
