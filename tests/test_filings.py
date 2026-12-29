"""Company filings from VNDirect's disclosure feed: a real Sunday (three UPCOM notices) checked in."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import archive
from vnq.sources import Raw, RecordedFetcher, get_source
from vnq.store import Store

GOLDEN = Path(__file__).parent / "golden"
ICT = timezone(timedelta(hours=7), "ICT")
DAY = date(2026, 12, 6)
NEXT_MORNING = datetime(2026, 12, 7, 8, tzinfo=ICT)


def _raw(change=None, fetched: datetime = NEXT_MORNING) -> Raw:
    payload = json.loads((GOLDEN / "vndirect_filings" / "2026-12-06.json").read_text("utf-8"))
    if change:
        change(payload)
    return Raw(source="vndirect_filings", url="u", content=json.dumps(payload).encode(), fetched_at=fetched)


def _filings(raw: Raw) -> pd.DataFrame:
    return get_source("vndirect_filings").parse(raw)["filings"]


def test_one_request_per_day_weekends_included() -> None:
    reqs = get_source("vndirect_filings").plan(date(2026, 12, 4), NEXT_MORNING)
    assert [r.params["q"][-10:] for r in reqs] == ["2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07"]


def test_filings_reach_the_store_and_are_known_only_once_published(tmp_path) -> None:
    store, fetch = Store(tmp_path), RecordedFetcher(GOLDEN, fetched_at=NEXT_MORNING)
    source = get_source("vndirect_filings")

    class Sunday:
        name, parse = source.name, source.parse

        def plan(self, since, now):
            return [r for r in source.plan(since, now) if r.fixture == "2026-12-06.json"]

    assert archive.run(store, [Sunday()], NEXT_MORNING, fetch=fetch).ok
    seen = store.as_of(NEXT_MORNING).read("filings").sort_values("published_at")
    assert seen["ticker"].tolist() == ["SSH", "SZG", "PVL"] and set(seen["exchange"]) == {"UPCOM"}
    assert seen["title"].str.len().min() > 5 and seen["url"].nunique() == 3
    before = store.as_of(datetime(2026, 12, 6, 22, 45, tzinfo=ICT)).read("filings")
    assert before["ticker"].tolist() == ["SSH"], "a notice was visible before it was published"


def test_a_notice_without_a_time_is_known_at_the_end_of_its_day() -> None:
    def midnight(payload):
        payload["data"][0]["newsTime"] = "00:00:00"

    assert _filings(_raw(midnight))["known_at"].max() == pd.Timestamp("2026-12-06 23:59:59", tz=ICT)
    assert len(_filings(_raw(midnight, datetime(2026, 12, 6, 23, 30, tzinfo=ICT)))) == 2, "it waits for the next run"


def test_a_cut_off_day_is_an_error_not_a_short_day() -> None:
    with pytest.raises(ValueError, match="3 of 9"):
        _filings(_raw(lambda payload: payload.update(totalElements=9)))


def test_an_empty_day_is_fine() -> None:
    assert _filings(_raw(lambda payload: payload.update(data=[], totalElements=0))).empty
