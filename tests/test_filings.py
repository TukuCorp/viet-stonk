"""Company filings from VNDirect's disclosure feed: a real Sunday (three UPCOM notices) checked in."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import archive, cli
from vnq.market._internal.filings import known_filings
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


def test_a_title_edited_later_does_not_rewrite_what_was_known(tmp_path) -> None:
    store = Store(tmp_path)
    printed = datetime(2024, 3, 4, 9, tzinfo=ICT)
    for fetched, title in ((printed + timedelta(days=1), "first"), (printed + timedelta(days=8), "first"), (printed + timedelta(days=30), "edited")):
        store.ingest("filings", pd.DataFrame([{
            "ticker": "AAA", "exchange": "HOSE", "title": title, "org": "AAA", "excerpt": "other", "url": "u1",
            "published_at": printed, "known_at": printed, "fetched_at": fetched}]))

    def read(on: datetime):
        rows = known_filings(store.as_of(on), ["AAA"], date(2024, 1, 1), on.date())
        return list(zip(rows["date"], rows["title"], strict=True))

    assert read(printed + timedelta(minutes=59)) == []
    assert read(printed + timedelta(days=29)) == [(date(2024, 3, 4), "first")]
    assert read(printed + timedelta(days=31)) == [(date(2024, 4, 3), "edited")]


def test_loading_a_past_year_twice_adds_nothing_and_fills_failed_days(tmp_path, monkeypatch, capsys) -> None:
    sunday = json.loads((GOLDEN / "vndirect_filings" / "2026-12-06.json").read_text("utf-8"))
    down = {"2024-02-28"}

    def feed(req):
        day = req.params["q"][-10:]
        if day in down:
            raise OSError("no answer")
        data = [{**n, "newsDate": day, "dstockUrl": f"{n['dstockUrl']}/{day}"} for n in sunday["data"]]
        data[0]["newsTime"] = "00:00:00"
        return Raw(source="vndirect_filings", url="u", content=json.dumps({"data": data, "totalElements": 3}).encode(), fetched_at=NEXT_MORNING)

    real = archive.load_filings
    monkeypatch.setattr(archive, "load_filings", lambda *args: real(*args, fetch=feed))
    load = ["filings", "--since", "2024-01-31", "--until", "2024-03-01", "--root", str(tmp_path)]
    assert cli.main(load) == 1
    assert "FAILED 2024-02-28" in (out := capsys.readouterr().out) and "added 90 filing(s)" in out
    down.clear()
    assert cli.main(load) == 0 and "added 3 filing(s)" in capsys.readouterr().out
    files = sorted(tmp_path.rglob("*"))
    assert cli.main(load) == 0 and "added 0 filing(s)" in (out := capsys.readouterr().out)
    assert sorted(tmp_path.rglob("*")) == files and "no time given (known at the end of the day): 31" in out
    rows = Store(tmp_path).as_of(datetime(2024, 2, 1, 12, tzinfo=ICT)).read_all("filings")
    assert set(pd.to_datetime(rows["published_at"], utc=True).dt.tz_convert(ICT).dt.date) == {date(2024, 1, 31)}
    assert cli.main([*load[:3], "--until", "2099-01-01", "--root", str(tmp_path)]) == 2


def test_a_cut_off_day_is_an_error_not_a_short_day() -> None:
    with pytest.raises(ValueError, match="3 of 9"):
        _filings(_raw(lambda payload: payload.update(totalElements=9)))


def test_an_empty_day_is_fine() -> None:
    assert _filings(_raw(lambda payload: payload.update(data=[], totalElements=0))).empty
