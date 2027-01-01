"""Filings as a market read: nobody sees a filing before the market could have."""

from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest
from test_locked import SHELL, _source

from vnq import climb
from vnq.market import Market, panel_market_factory
from vnq.market._internal.filings import known_filings
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
ON = date(2017, 3, 31)
CLOSE = datetime(2017, 3, 31, 15, tzinfo=ICT)
COLUMNS = ["date", "ticker", "exchange", "kind", "title"]


def _row(ticker: str, known: datetime, title: str, exchange: str = "HOSE", url: str = "") -> dict:
    return {
        "ticker": ticker, "exchange": exchange, "title": title, "org": ticker, "excerpt": "company_news",
        "url": url or f"u/{ticker}/{title}", "published_at": known, "known_at": known, "fetched_at": FETCHED,
    }


def _at(hour: int, minute: int, day: int = 31) -> datetime:
    return datetime(2017, 3, day, hour, minute, tzinfo=ICT)


@pytest.fixture(scope="module")
def store(tmp_path_factory) -> Store:
    made = Store(tmp_path_factory.mktemp("filings"))
    made.ingest("filings", pd.DataFrame([
        _row("S00", _at(14, 0), "an hour old"),
        _row("S01", _at(14, 1), "a minute too new"),
        _row("S02", _at(9, 0, day=30), "first version", url="u/fixed"),
        _row("S02", _at(14, 30), "corrected version", url="u/fixed"),
        _row("S03", _at(23, 30, day=29), "late at night", exchange="HNX"),
        _row("S04", _at(9, 0, day=30), "not an exchange we checked", exchange="VSD"),
    ]))
    made.ingest("bars_daily", pd.DataFrame([{
        "date": ON, "ticker": f"S0{k}", "open": 1e4, "high": 1e4, "low": 1e4, "close": 1e4, "volume": 1e6,
        "value_vnd": 1e10, "exchange": "HOSE", "source": "vndirect", "known_at": CLOSE, "fetched_at": FETCHED,
    } for k in range(5)]))
    return made


def _markets(store: Store, at: datetime) -> list:
    return [Market(store.as_of(at)), panel_market_factory(store, date(2017, 4, 28))(store.as_of(at))]


NAMES = [f"s0{k}" for k in range(5)]  # any case, as in the other reads


def test_a_filing_is_invisible_until_an_hour_after_its_printed_time(store) -> None:
    for market in _markets(store, CLOSE):
        seen = market.filings(NAMES, date(2017, 3, 1), ON)
        assert list(seen.columns) == COLUMNS
        assert list(zip(seen["ticker"], seen["title"], seen["date"], strict=True)) == [
            ("S03", "late at night", date(2017, 3, 30)),
            ("S02", "first version", date(2017, 3, 30)),
            ("S00", "an hour old", ON),
        ]
    for market in _markets(store, CLOSE + timedelta(days=3)):
        seen = market.filings(NAMES, date(2017, 3, 1), date(2017, 4, 3))
        assert sorted(seen["title"]) == ["a minute too new", "an hour old", "corrected version", "late at night"]


def test_filings_are_picked_by_ticker_and_by_the_day_they_became_known(store) -> None:
    for market in _markets(store, CLOSE):
        assert market.filings(["S03"], date(2017, 3, 29), date(2017, 3, 29)).empty
        assert market.filings(["S03"], date(2017, 3, 30), ON)["exchange"].tolist() == ["HNX"]
        assert market.filings([], date(2017, 3, 1), ON).empty


@pytest.mark.parametrize("kind", [pd.Timestamp, np.datetime64], ids=["timestamp", "datetime64"])
def test_dates_may_come_as_pandas_or_numpy_values(store, kind) -> None:
    for market in _markets(store, CLOSE):
        assert market.filings(NAMES, kind(ON), kind(ON)).equals(market.filings(NAMES, ON, ON))


def test_a_store_without_filings_gives_an_empty_table(tmp_path) -> None:
    for market in _markets(Store(tmp_path), CLOSE):
        assert list(market.filings(["S00"], date(2017, 3, 1), ON).columns) == COLUMNS


def test_a_locked_candidate_reads_the_same_filings_and_nothing_newer(store) -> None:
    source = _source(
        "seen = market.filings(tickers=names, start=on - timedelta(days=30), end=on + timedelta(days=30))",
        "assert seen['title'].tolist() == ['late at night', 'first version', 'an hour old'], seen['title'].tolist()",
        "names = [t for t in names if t in set(seen['ticker'])]",
    )
    assert source != SHELL
    candidate = climb.load_candidate(source)
    for market in _markets(store, CLOSE):
        assert set(candidate.target_weights(market, ON, candidate.DEFAULTS).index) == {"S00", "S02", "S03"}


@pytest.mark.parametrize("line", [
    "os.open('trials.tsv', 0)", "os.sys.modules['socket'].socket()", "import pandas.tests", "market._ask('view', (), {})",
], ids=["file", "network", "import", "other-read"])
def test_reading_filings_opens_no_other_door(store, line) -> None:
    candidate = climb.LockedCandidate(_source("market.filings(names, on, on)", line), "probe")
    with pytest.raises(ValueError, match="not allowed|KeyError"):
        candidate.target_weights(_markets(store, CLOSE)[0], ON, candidate.DEFAULTS)


def test_upcom_filings_are_read_after_their_own_delay(tmp_path) -> None:
    store = Store(tmp_path)
    store.ingest("filings", pd.DataFrame([_row("S05", _at(9, 0), "upcom notice", exchange="UPCOM")]))
    ready, day = _at(10, 0), ON
    assert known_filings(store.as_of(ready - timedelta(seconds=1)), ["S05"], day, day).empty
    assert list(known_filings(store.as_of(ready), ["S05"], day, day)["exchange"]) == ["UPCOM"]


def _reads(tmp_path, *copies: tuple[int, str, str]):
    """Store copies of one filing as (days after printing, ticker, title); returns a reader by day."""
    store, printed = Store(tmp_path), _at(9, 0, day=1)
    for days, ticker, title in copies:
        row = {**_row(ticker, printed, title, url="u/1"), "fetched_at": printed + timedelta(days=days)}
        store.ingest("filings", pd.DataFrame([row]))

    def read(days: int) -> list[tuple]:
        on = printed + timedelta(days=days)
        seen = known_filings(store.as_of(on), ["S00", "S01"], date(2017, 1, 1), on.date())
        return list(zip(seen["ticker"], seen["title"], seen["date"], strict=True))

    return read


def test_a_title_edited_and_restored_reads_as_it_stood_on_each_day(tmp_path) -> None:
    read = _reads(tmp_path, (1, "S00", "first"), (5, "S00", "edited"), (6, "S00", "edited"), (9, "S00", "first"), (12, "S00", "first"))
    assert read(4) == [("S00", "first", date(2017, 3, 1))]
    assert read(8) == [("S00", "edited", date(2017, 3, 6))]
    assert read(11) == read(20) == [("S00", "first", date(2017, 3, 10))]


def test_a_ticker_changed_later_does_not_hide_the_filing_under_the_first(tmp_path) -> None:
    read = _reads(tmp_path, (1, "S00", "notice"), (5, "S01", "notice"), (9, "S00", "notice"))
    first = ("S00", "notice", date(2017, 3, 1))
    assert read(4) == [first]
    assert read(8) == read(20) == [first, ("S01", "notice", date(2017, 3, 6))]
