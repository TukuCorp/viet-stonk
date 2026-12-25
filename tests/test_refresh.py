"""Weekly store refresh: splits, new names, delistings and repeat runs on a made-up VNDirect feed."""

import importlib.util
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import cli
from vnq.sources import ARCHIVE_SOURCES, Raw
from vnq.store import Store

ROOT = Path(__file__).resolve().parents[1]
ICT = timezone(timedelta(hours=7), "ICT")
DAYS = [d.date() for d in pd.bdate_range("2024-01-01", "2024-06-28")]
SPLIT = date(2024, 5, 15)


def _script():
    spec = importlib.util.spec_from_file_location("backfill_universe", ROOT / "scripts" / "backfill_universe.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Feed:
    """Answers the finfo and CafeF queries the refresh makes, as of `today`."""

    def __init__(self, today: date, last_bar: dict[str, date] | None = None, first_bar: dict[str, date] | None = None):
        self.today, self.last, self.first, self.queries = today, last_bar or {}, first_bar or {}, []

    def _row(self, code: str, day: date) -> dict:
        close = 20.0 if code == "AAA" and day < SPLIT else 10.0
        return {
            "code": code, "date": day.isoformat(), "floor": "HOSE", "type": "ETF" if code[0] in "EF" else "STOCK",
            "open": close, "high": close, "low": close, "close": close, "adClose": 10.0,
            "nmVolume": 1e6, "nmValue": close * 1e9,
        }

    def __call__(self, req) -> Raw:
        now = datetime(self.today.year, self.today.month, self.today.day, 18, tzinfo=ICT)
        if req.source == "cafef":
            lo, hi = (date.fromisoformat(req.meta[k]) for k in ("fromDate", "toDate"))
            rows = [[int(datetime(d.year, d.month, d.day, tzinfo=ICT).timestamp() * 1000), 1, 1, 1, 1200, 1e8, 1e12]
                    for d in DAYS if lo <= d <= min(hi, self.today)]
            return Raw(source="cafef", url=req.url, content=json.dumps(rows).encode(), fetched_at=now, meta=req.meta)
        q = req.params["q"]
        self.queries.append(q)
        names = ["AAA", "BBB", "GONE", "NEW", "E1VFVN30", "FUND"]
        if codes := re.search(r"code:([^~]+)", q):
            names = [n for n in names if n in codes[1].split(",")]
        if day := re.search(r"date:(\d{4}-\d\d-\d\d)", q):
            lo = hi = date.fromisoformat(day[1])
        else:
            lo, hi = (date.fromisoformat(re.search(op + r":(\S{10})", q)[1]) for op in ("gte", "lte"))
        rows = [self._row(n, d) for n in names for d in DAYS
                if max(lo, self.first.get(n, DAYS[0])) <= d <= min(hi, self.today, self.last.get(n, self.today))]
        return Raw(source="vndirect", url=req.url, content=json.dumps({"data": rows}).encode(), fetched_at=now, meta=req.meta)


@pytest.fixture
def refreshed(tmp_path, monkeypatch):
    """A store backfilled to 29 March; call it to refresh as of a later day."""
    script = _script()

    def go(feed: Feed, codes: list[str] | None = None) -> dict:
        monkeypatch.setattr(script, "live_fetch", feed)
        now = datetime(feed.today.year, feed.today.month, feed.today.day, 18, tzinfo=ICT)
        if codes:
            return script.run_backfill(tmp_path, codes, date(2024, 1, 1), now=now)
        return script.run_refresh(tmp_path, now=now)

    go(Feed(date(2024, 3, 29)), ["AAA", "BBB", "GONE"])
    return go


def _read(root: Path, table: str, on: date = date(2024, 6, 28)) -> pd.DataFrame:
    return Store(root).as_of(datetime(on.year, on.month, on.day, 19, tzinfo=ICT)).read(table)


def test_refresh_catches_up_splits_and_new_names_after_missed_weeks(refreshed, tmp_path) -> None:
    feed = Feed(date(2024, 6, 14), first_bar={"NEW": date(2024, 2, 1)})
    assert refreshed(feed)["failures"] == []
    bars = _read(tmp_path, "bars_daily")
    want = [d for d in DAYS if d <= feed.today]
    for ticker in ("AAA", "BBB", "E1VFVN30"):  # eleven missed weeks leave no hole
        assert sorted(bars[bars["ticker"] == ticker]["date"]) == want, ticker
    assert set(want[want.index(date(2024, 4, 1)):]) <= set(bars[bars["ticker"] == "VNINDEX"]["date"])
    assert min(bars[bars["ticker"] == "NEW"]["date"]) == date(2024, 2, 1)  # full history, not only the window
    assert "FUND" not in set(bars["ticker"])  # other ETFs are not stocks
    events = _read(tmp_path, "adj_factors")
    assert events[["ticker", "ex_date"]].values.tolist() == [["AAA", SPLIT]]
    assert events["adj_factor"].iloc[0] == pytest.approx(0.5)


def test_second_refresh_writes_only_new_rows(refreshed) -> None:
    refreshed(Feed(date(2024, 6, 14)))
    assert refreshed(Feed(date(2024, 6, 14)))["counts"] == {"bars_daily": 0, "adj_factors": 0, "delistings": 0}
    again = refreshed(Feed(date(2024, 6, 21)))["counts"]
    assert again == {"bars_daily": 5 * 6, "adj_factors": 0, "delistings": 0}  # 4 stocks, the ETF and VNINDEX


def test_new_delisting_is_known_only_from_the_day_it_is_seen(refreshed, tmp_path) -> None:
    left = {"GONE": date(2024, 4, 30)}
    refreshed(Feed(date(2024, 5, 24), left))
    assert _read(tmp_path, "delistings").empty  # 24 quiet days is not yet a delisting
    refreshed(Feed(date(2024, 6, 14), left))
    assert _read(tmp_path, "delistings", date(2024, 6, 13)).empty
    seen = _read(tmp_path, "delistings")
    assert seen[["ticker", "effective_date"]].values.tolist() == [["GONE", date(2024, 6, 14)]]
    refreshed(Feed(date(2024, 6, 21), left))
    assert len(_read(tmp_path, "delistings")) == 1


def test_failed_batch_is_reported_and_never_read_as_a_delisting(refreshed, tmp_path) -> None:
    class Broken(Feed):
        def __call__(self, req):
            if req.source == "vndirect" and "code:" in req.params["q"]:
                raise ConnectionError("net down")
            return super().__call__(req)

    assert "net down" in refreshed(Broken(date(2024, 6, 14)))["failures"][0]
    assert _read(tmp_path, "delistings").empty


def test_weekly_archive_does_not_fetch_share_prices() -> None:
    # Shares come only from the refresh: CafeF and Vietstock outrank VNDirect and have gaps.
    assert {s.name for s in ARCHIVE_SOURCES} == {"fmarket", "vinacapital", "dragon", "vnexpress_rss", "ssc_filings"}


def test_every_default_points_at_the_clean_store() -> None:
    parser = cli.build_parser()
    subparsers = [parser]
    for sub in subparsers:
        for action in sub._actions:
            if isinstance(getattr(action, "choices", None), dict):
                subparsers += list(action.choices.values())
            if action.dest in ("root", "state_dir", "audit_dir"):
                assert str(action.default).startswith("data/honest"), f"{sub.prog} {action.option_strings}"
    for script in (ROOT / "scripts").glob("*.ps1"):
        for line in script.read_text(encoding="utf-8").splitlines():
            assert not re.search(r"viet-stonk/data(?!/honest)", line), f"{script.name}: {line.strip()}"
