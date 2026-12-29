"""Archive integration: recorded fetch + injected clock + failing-source fault isolation."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytest

from vnq import archive
from vnq.sources import NotFound, Raw, RecordedFetcher, Request, _http, get_source
from vnq.store import Store

ROOT = Path(__file__).resolve().parents[1]
ICT = timezone(timedelta(hours=7), "ICT")
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=ICT)
FRESH = datetime(2026, 4, 9, 9, 0, tzinfo=ICT)  # 14 days after the Dragon sample's NAVs were published


class FailingSource:
    name = "failing_source"

    def plan(self, since, now):
        return [Request(source=self.name, url="https://fixture.invalid/x", fixture="x.json")]

    def parse(self, raw):
        raise RuntimeError("boom-parse")


def test_archive_end_to_end_with_failing_source(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    recorded = RecordedFetcher(ROOT / "tests" / "golden", fetched_at=NOW)

    def fetch(req):
        if req.source == "failing_source":
            return Raw(source=req.source, url=req.url, content=b"{}", fetched_at=NOW)
        return recorded(req)
    sources = [get_source("dragon"), FailingSource(), get_source("vnexpress_rss")]
    report = archive.run(store, sources, NOW, fetch=fetch, since=date(2026, 12, 1))

    assert set(report.failures) == {"failing_source", "dragon"}
    assert "newest row is from 2026-03-26" in report.failures["dragon"], "the feed froze in March"
    assert "boom-parse" in report.failures["failing_source"]
    assert report.rows_per_source["dragon"] >= 3
    assert report.rows_per_source["vnexpress_rss"] >= 2
    assert report.rows_per_source["failing_source"] == 0
    assert report.total_rows == sum(report.rows_per_source.values())

    view = store.as_of(NOW)
    navs = view.read("fund_nav")
    assert set(navs["fund"]) == {"DCBF", "DCDE", "DCDS"}
    news = view.read("news")
    assert len(news) >= 2
    # raw bytes were archived immutably for the recorded fetches
    assert list((tmp_path / "data" / "raw").rglob("*.bin"))


def test_archive_fetch_failure_isolated_per_source(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    recorded = RecordedFetcher(ROOT / "tests" / "golden", fetched_at=NOW)

    def flaky_fetch(req):
        if req.source == "dragon":
            raise ConnectionError("net down")
        return recorded(req)

    sources = [get_source("dragon"), get_source("vnexpress_rss")]
    report = archive.run(store, sources, NOW, fetch=flaky_fetch, since=date(2026, 12, 1))
    assert "dragon" in report.failures and "net down" in report.failures["dragon"]
    assert report.rows_per_source["vnexpress_rss"] >= 2
    assert len(store.as_of(NOW).read("news")) >= 2


def test_archive_plan_failure_isolated(tmp_path: Path) -> None:
    class BadPlan:
        name = "bad_plan"

        def plan(self, since, now):
            raise ValueError("no-plan")

        def parse(self, raw):  # pragma: no cover
            return {}

    store = Store(tmp_path / "data")
    fetch = RecordedFetcher(ROOT / "tests" / "golden", fetched_at=NOW)
    report = archive.run(
        store, [BadPlan(), get_source("dragon")], NOW, fetch=fetch, since=date(2026, 12, 1)
    )
    assert "no-plan" in report.failures["bad_plan"]
    assert report.rows_per_source["dragon"] >= 3
    assert report.rows_per_source.get("bad_plan", 0) == 0


class GuessedFiles:
    name = "guessed"

    def plan(self, since, now):
        return [Request(source=self.name, url=f"https://fixture.invalid/{n}", optional=True) for n in ("missing", "there")]

    def parse(self, raw):
        return get_source("dragon").parse(raw)


def _guessed(published: set[str]):
    body = (ROOT / "tests" / "golden" / "dragon" / "latest.json").read_bytes()

    def fetch(req):
        if req.url.rsplit("/", 1)[-1] not in published:
            raise NotFound(req.url)
        return Raw(source=req.source, url=req.url, content=body, fetched_at=NOW)

    return fetch


def test_a_guessed_file_that_was_never_published_is_not_a_failure(tmp_path: Path) -> None:
    report = archive.run(Store(tmp_path / "data"), [GuessedFiles()], FRESH, fetch=_guessed({"there"}))
    assert report.ok and report.rows_per_source["guessed"] >= 3


def test_a_source_that_stores_nothing_is_a_failure(tmp_path: Path) -> None:
    # Fmarket answered "success" with an empty list for four weeks and nobody noticed.
    report = archive.run(Store(tmp_path / "data"), [GuessedFiles()], NOW, fetch=_guessed(set()))
    assert "no rows" in report.failures["guessed"]


def test_live_fetch_does_not_retry_a_missing_page(monkeypatch) -> None:
    calls = []

    class Client(httpx.Client):
        def __init__(self, **kw):
            super().__init__(transport=httpx.MockTransport(lambda r: calls.append(r) or httpx.Response(404)), **kw)

    monkeypatch.setattr(_http.httpx, "Client", Client)
    with pytest.raises(NotFound):
        _http.live_fetch(Request(source="x", url="https://fixture.invalid/x"))
    assert len(calls) == 1
