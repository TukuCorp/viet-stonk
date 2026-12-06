"""Archive integration: recorded fetch + injected clock + failing-source fault isolation."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from vnq import archive
from vnq.sources import Raw, RecordedFetcher, Request, get_source
from vnq.store import Store

ROOT = Path(__file__).resolve().parents[1]
ICT = timezone(timedelta(hours=7), "ICT")
NOW = datetime(2026, 12, 6, 12, 0, tzinfo=ICT)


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

    assert set(report.failures) == {"failing_source"}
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
