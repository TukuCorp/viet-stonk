"""A rehearsal of the 12-month paper run: 53 Mondays on made-up prices with a stand-in strategy, and
everything likely to go wrong. Each fault must end in the right row or in a loud refusal."""

import functools
import hashlib
import os
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest
from made_up_market import ICT, random_walks

from vnq import cli, climb
from vnq.climb import forward
from vnq.store import Store

STAND_IN = '''"""Stand-in for the champion: hold the five best of the last quarter."""
from datetime import timedelta
import pandas as pd

class Candidate:
    rebalance = "M"
    DEFAULTS = {"top_n": 20, "n_hold": 5}

    def target_weights(self, market, on, params):
        names = [t for t in market.universe(on, params["top_n"]) if t not in ("E1VFVN30", "VNINDEX")]
        past = market.returns(names, on - timedelta(days=90), on).sum()
        return pd.Series(0.95 / params["n_hold"], index=past.nlargest(params["n_hold"]).index)
'''
START = date(2017, 1, 3)
MONDAYS = [d.date() for d in pd.date_range("2017-01-09", "2018-01-08", freq="W-MON")]
TET = pd.bdate_range("2017-01-26", "2017-02-03").date


@pytest.fixture(scope="module")
def prices(tmp_path_factory) -> pd.DataFrame:
    """The year as it will happen; the store only ever gets the part that is already past."""
    whole = random_walks(tmp_path_factory.mktemp("prices"), "2016-06-01", "2018-01-31", _morning(MONDAYS[-1], 31), stocks=40)
    bars = whole.as_of(_morning(MONDAYS[-1], 31)).read("bars_daily").assign(date=lambda b: pd.to_datetime(b["date"]).dt.date)
    return bars[~bars["date"].isin(TET)].sort_values(["date", "ticker"], ignore_index=True)


def _morning(day: date, later: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, 7, 30, tzinfo=ICT) + timedelta(days=later)


class Paper:
    """One paper run with its own clock, store and price feed."""

    def __init__(self, folder: Path, prices: pd.DataFrame, monkeypatch):
        self.prices, self.state, self.store, self.today = prices, folder / "paper", Store(folder / "store"), START
        self.stored, self.trades, paper, real = set(), None, self, forward.trials.run
        self.champion = folder / "champion.py"
        folder.mkdir(exist_ok=True)
        self.champion.write_text(STAND_IN, encoding="utf-8")
        monkeypatch.setattr(climb, "CHAMPION_PATH", self.champion)
        monkeypatch.setattr(climb, "CHAMPION_SHA256", hashlib.sha256(STAND_IN.encode()).hexdigest())

        # Starting the locked process takes seconds; the stand-in keeps no state, so one process can serve every week.
        monkeypatch.setattr(climb, "load_candidate", functools.cache(climb.load_candidate))

        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return _morning(paper.today).astimezone(tz)

        def watched(*args, **kwargs):
            result = real(*args, **kwargs)
            paper.trades = result.trades
            return result

        monkeypatch.setattr(forward, "datetime", Clock)
        monkeypatch.setattr(forward.trials, "run", watched)
        self.refresh(START)
        assert self.cli("start", "--on", str(START)) == 0

    def cli(self, *argv: str) -> int:
        return cli.main(["paper", *argv, "--root", str(self.store.root), "--state-dir", str(self.state)])

    def refresh(self, day: date, lost=None) -> None:
        """Fetch every past session not stored yet; `lost` picks the rows a failed batch leaves out."""
        new = self.prices[self.prices["date"] < day]
        new = new[[key not in self.stored for key in zip(new["ticker"], new["date"], strict=True)]]
        if lost is not None:
            new = new[~lost(new)]
        if len(new):
            self.store.ingest("bars_daily", new.assign(fetched_at=_morning(day)))
            self.stored |= set(zip(new["ticker"], new["date"], strict=True))

    def monday(self, day: date, lost=None) -> int:
        self.today = day
        self.refresh(day, lost)
        return self.cli("step", "--on", str(day))

    @property
    def rows(self) -> list[dict]:
        return forward.weekly_rows(self.state)

    def held(self) -> str:
        sign = self.trades["side"].map({"buy": 1, "sell": -1})
        shares = (self.trades["shares"] * sign).groupby(self.trades["ticker"]).sum()
        return shares.idxmax()


@pytest.fixture
def paper(tmp_path, prices, monkeypatch) -> Paper:
    return Paper(tmp_path, prices, monkeypatch)


def _a_third(new: pd.DataFrame) -> pd.Series:
    return new["ticker"].isin([f"S{k:02d}" for k in range(0, 40, 3)])


def _friday(day: date) -> str:
    return str(day - timedelta(days=3))


def test_a_whole_year_of_mondays_with_faults_equals_one_clean_replay(paper, prices, tmp_path, monkeypatch, capsys) -> None:
    missed, quiet = {10, 11, 12}, {5}  # the laptop was off; Tet
    half, no_index, edited, crashed = 16, 20, 24, 28
    recorded, split = [], forward.exposure.split
    monkeypatch.setattr(forward.exposure, "split", lambda nav, *rest: split(nav, *rest) if len(nav) > 235 else None)  # slow
    for week, day in enumerate(MONDAYS, start=1):
        before = paper.rows
        if week in missed:
            continue
        if week in (half, no_index):
            assert paper.monday(day, _a_third if week == half else lambda new: new["ticker"] == "VNINDEX") == 1
            assert "incomplete" in capsys.readouterr().out
        elif week == edited:
            paper.champion.write_text(STAND_IN.replace('"n_hold": 5', '"n_hold": 6'), encoding="utf-8")
            assert paper.monday(day) == 1 and "changed" in capsys.readouterr().out
            paper.champion.write_text(STAND_IN, encoding="utf-8")
        elif week == crashed:
            paper.refresh(day)
            with monkeypatch.context() as broken:
                broken.setattr(os, "replace", lambda *_: (_ for _ in ()).throw(OSError("power cut")))
                with pytest.raises(OSError, match="power cut"):
                    paper.cli("step", "--on", str(day))
        else:
            assert paper.monday(day) == 0
            if week % 9 == 0:
                assert paper.cli("step", "--on", str(day)) == 0, "a second run on the same day is harmless"
            if week not in quiet:
                recorded.append({4: "2017-01-25", len(MONDAYS): "2018-01-02"}.get(week, _friday(day)))
        if recorded and len(paper.rows) > len(before):
            assert paper.rows[:-1] == before, "an earlier row changed"
        assert [r["as_of"] for r in paper.rows] == recorded
    assert len(recorded) == len(MONDAYS) - len(missed | quiet) - 4 == 45
    gaps = {r["as_of"]: r["missed_weeks"] for r in paper.rows if r["missed_weeks"]}
    assert gaps == {_friday(MONDAYS[week - 1]): n for week, n in ((13, 3), (17, 1), (21, 1), (25, 1), (29, 1))}
    assert sum(gaps.values()) + len(recorded) == len({forward._monday(d) for d in prices["date"] if START <= d <= date(2018, 1, 2)})
    assert all(r["restated"] == 0 for r in paper.rows)

    clean = Paper(tmp_path / "clean", prices, monkeypatch)
    assert clean.monday(MONDAYS[-1]) == 0
    same = ("as_of", "strategy", "etf", "drawdown", "exposure")
    assert {k: clean.rows[0][k] for k in same} == {k: paper.rows[-1][k] for k in same}
    assert paper.monday(MONDAYS[-1] + timedelta(days=7)) == 0 and len(paper.rows) == 45, "the year is over"


@pytest.mark.parametrize("lost", [
    lambda new: _a_third(new) & (new["date"] == date(2017, 1, 11)),
    lambda new: (new["ticker"] == "E1VFVN30") & (new["date"] == START),
], ids=["a-third-on-wednesday", "etf-on-the-first-day"])
def test_a_hole_before_the_newest_session_is_refused_until_it_is_filled(paper, prices, tmp_path, monkeypatch, capsys, lost) -> None:
    assert paper.monday(MONDAYS[1], lost) == 1
    assert "incomplete" in capsys.readouterr().out and not paper.rows
    assert paper.monday(MONDAYS[1]) == 0
    clean = Paper(tmp_path / "clean", prices, monkeypatch)
    assert clean.monday(MONDAYS[1]) == 0
    assert [r["strategy"] for r in paper.rows] == [r["strategy"] for r in clean.rows]


WEDNESDAY, FRIDAY = date(2017, 1, 11), MONDAYS[1] - timedelta(days=3)


@pytest.mark.parametrize(("day", "what", "as_of"), [
    (WEDNESDAY, "stocks", FRIDAY),
    (START, "E1VFVN30", FRIDAY),
    (WEDNESDAY, "E1VFVN30", FRIDAY),
    (FRIDAY, "stocks", FRIDAY - timedelta(days=1)),  # an accepted day never closes a week
    (FRIDAY, "VNINDEX", FRIDAY - timedelta(days=1)),
], ids=["stocks", "etf-first-day", "etf", "stocks-friday", "index-friday"])
def test_a_hole_the_owner_accepts_is_passed_and_named(paper, capsys, day, what, as_of) -> None:
    hole = lambda new: (_a_third(new) if what == "stocks" else new["ticker"] == what) & (new["date"] == day)  # noqa: E731
    assert paper.monday(MONDAYS[1], hole) == 1 and not paper.rows
    wrong = day + timedelta(days=1 if day != FRIDAY else -1)
    assert paper.cli("accept", "--day", str(wrong), "--reason", "wrong day") == 1
    assert paper.monday(MONDAYS[1], hole) == 1 and not paper.rows
    capsys.readouterr()
    assert paper.cli("accept", "--day", str(day), "--reason", "the source lost it") == 0
    assert what in capsys.readouterr().out
    assert paper.monday(MONDAYS[1], hole) == 0 and paper.rows[0]["as_of"] == str(as_of)
    assert [a["day"] for a in paper.rows[0]["accepted"]] == [str(day)], "named in the week of the hole, also when it is the last"
    for monday in MONDAYS[2:4]:
        assert paper.monday(monday, hole) == 0
    named = [a for r in paper.rows for a in r["accepted"]]
    assert [(a["day"], a["reason"]) for a in named] == [(str(day), "the source lost it")] and what in named[0]["missing"]
    assert "the source lost it" in capsys.readouterr().out
    assert all(r["restated"] == 0 and r["strategy"] > 50 and r["etf"] > 50 for r in paper.rows)
    second = lambda new: hole(new) | _a_third(new) & (new["date"] == MONDAYS[4])  # noqa: E731
    assert paper.monday(MONDAYS[5], second) == 1, "an accepted day must not open the door for another"


def test_accept_refuses_what_it_should(paper, tmp_path, capsys) -> None:
    hole = lambda new: _a_third(new) & (new["date"] == WEDNESDAY)  # noqa: E731
    assert paper.monday(MONDAYS[1], hole) == 1
    accept = lambda day, reason: paper.cli("accept", "--day", str(day), "--reason", reason)  # noqa: E731
    for day, reason, why in (
        (START, "x", "nothing to accept"), (date(2017, 1, 14), "x", "nothing to accept"), (MONDAYS[1] + timedelta(days=1), "x", "only"),
        (START - timedelta(days=3), "x", "only"), (WEDNESDAY, "  ", "reason"), (WEDNESDAY, "HPG was halted", "HPG"),
    ):
        capsys.readouterr()
        assert accept(day, reason) == 1 and why in capsys.readouterr().out
    assert not (paper.state / "accepted.jsonl").exists()
    assert accept(WEDNESDAY, "HNX sent nothing") == 0 and accept(WEDNESDAY, "again") == 1
    assert cli.main(["paper", "accept", "--day", "2017-01-11", "--reason", "x", "--state-dir", str(tmp_path / "none"),
                     "--root", str(paper.store.root)]) == 1


def test_a_weekday_with_no_prices_at_all_is_named_in_the_row(paper, capsys) -> None:
    assert paper.monday(MONDAYS[1], lambda new: new["date"] == date(2017, 1, 11)) == 0
    assert paper.rows[-1]["no_prices"] == ["2017-01-11"]
    assert "no prices on 2017-01-11" in capsys.readouterr().out


def test_an_index_hole_that_no_refresh_can_fill_does_not_block_the_run(paper) -> None:
    assert paper.monday(MONDAYS[1], lambda new: (new["ticker"] == "VNINDEX") & (new["date"] == date(2017, 1, 11))) == 0
    assert paper.rows[-1]["as_of"] == _friday(MONDAYS[1])


def test_a_day_when_hose_is_shut_does_not_block_the_run(paper, prices) -> None:
    """As on 23 and 24 January 2018: HNX traded, HOSE did not."""
    hnx = prices["ticker"].isin([f"S{k:02d}" for k in range(10)])
    shut = prices["date"] == date(2017, 1, 11)
    paper.prices = prices.assign(exchange=prices["exchange"].mask(hnx, "HNX"))[~shut | hnx]
    assert paper.monday(MONDAYS[1]) == 0
    assert paper.rows[-1]["as_of"] == _friday(MONDAYS[1])


def test_prices_that_stop_are_refused_within_two_weeks(paper, capsys) -> None:
    assert paper.monday(MONDAYS[9]) == 0
    frozen = len(paper.rows)
    everything = lambda new: new["date"] > date(1900, 1, 1)  # noqa: E731
    assert [paper.monday(day, everything) for day in MONDAYS[10:13]] == [0, 1, 1]
    assert "stale" in capsys.readouterr().out and len(paper.rows) == frozen
    assert paper.monday(MONDAYS[13]) == 0 and paper.rows[-1]["missed_weeks"] == 3


def test_restated_prices_move_no_recorded_row_and_are_named(paper, prices, capsys) -> None:
    for day in MONDAYS[6:9]:
        assert paper.monday(day) == 0
    before = paper.rows
    for ticker in ("S", "E1VFVN30"):
        changed = prices[prices["ticker"].str.startswith(ticker) & prices["date"].between(MONDAYS[7], MONDAYS[8] - timedelta(days=1))]
        paper.store.ingest("bars_daily", changed.assign(close=changed["close"] * 1.03, fetched_at=_morning(MONDAYS[9])))
        day = MONDAYS[9 if ticker == "S" else 10]
        capsys.readouterr()
        assert paper.monday(day) == 0 and "restated" in capsys.readouterr().out
    assert paper.rows[:3] == before and paper.rows[3]["restated"] > 1


def test_a_split_of_a_held_share_is_not_a_loss(paper, prices, tmp_path, monkeypatch) -> None:
    assert paper.monday(MONDAYS[8]) == 0
    share, day = paper.held(), MONDAYS[9] + timedelta(days=2)
    after = (prices["ticker"] == share) & (prices["date"] >= day)
    split = prices.copy()
    split.loc[after, ["open", "high", "low", "close"]] /= 2
    paper.prices = split
    paper.store.ingest("adj_factors", pd.DataFrame([{
        "ticker": share, "ex_date": day, "adj_factor": 0.5, "source": "vndirect",
        "known_at": _morning(day), "fetched_at": _morning(day),
    }]))
    assert paper.monday(MONDAYS[10]) == 0
    plain = Paper(tmp_path / "plain", prices, monkeypatch)
    assert plain.monday(MONDAYS[10]) == 0
    assert paper.rows[-1]["strategy"] == pytest.approx(plain.rows[-1]["strategy"], abs=0.02)
    assert paper.rows[-1]["restated"] == 0


def test_a_held_share_that_is_delisted_is_sold_once_at_a_loss(paper) -> None:
    assert paper.monday(MONDAYS[8]) == 0
    share, stop = paper.held(), MONDAYS[8]
    gone = lambda new: (new["ticker"] == share) & (new["date"] >= stop)  # noqa: E731
    for day in MONDAYS[9:14]:
        assert paper.monday(day, gone) == 0
    seen = MONDAYS[14]  # silent for over 30 days: the refresh records it from the day it is seen
    paper.store.ingest("delistings", pd.DataFrame([{
        "ticker": share, "effective_date": seen - timedelta(days=3), "exchange": "HOSE", "source": "vndirect",
        "known_at": _morning(seen), "fetched_at": _morning(seen),
    }]))
    before = paper.rows
    for day in MONDAYS[14:17]:
        assert paper.monday(day, gone) == 0
    assert paper.rows[: len(before)] == before and all(r["restated"] == 0 for r in paper.rows)
    sales = paper.trades[(paper.trades["ticker"] == share) & (paper.trades["side"] == "sell")]
    forced = sales[sales["exec_price"] == sales["price"] / 2]
    assert len(forced) == 1 and forced["date"].iloc[0] >= seen


def test_two_jobs_at_once_record_the_week_once(paper, monkeypatch) -> None:
    real, inner = forward.trials.run, []

    def slow(*args, **kwargs):
        result = real(*args, **kwargs)
        if not inner:
            inner.append("started")
            assert paper.cli("step", "--on", str(MONDAYS[5])) == 0  # the second job starts and ends meanwhile
        return result

    monkeypatch.setattr(forward.trials, "run", slow)
    assert paper.monday(MONDAYS[5]) == 0
    assert len(paper.rows) == 1
