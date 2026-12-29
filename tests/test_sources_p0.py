"""Golden tests: pure plan()/parse() for the five P0 sources against tests/golden fixtures."""

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.sources import SOURCES, Raw, get_source
from vnq.store import TABLES

ROOT = Path(__file__).resolve().parents[1]
ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 6, 12, 0, tzinfo=ICT)


def golden_raw(source: str, fixture: str, meta=None) -> Raw:
    path = ROOT / "tests" / "golden" / source / fixture
    return Raw(
        source=source,
        url=f"https://fixture.invalid/{source}/{fixture}",
        content=path.read_bytes(),
        fetched_at=FETCHED,
        status=200,
        meta=meta or {},
    )


def assert_common(parsed, expected_table: str) -> pd.DataFrame:
    assert set(parsed) <= set(TABLES), f"output table not in TABLES: {sorted(parsed)}"
    assert expected_table in parsed
    df = parsed[expected_table]
    assert "known_at" in df.columns and "fetched_at" in df.columns
    assert (df["known_at"] <= df["fetched_at"]).all(), "known_at must be <= fetched_at"
    return df


def test_registry_has_five_p0_sources() -> None:
    names = {s.name for s in SOURCES}
    assert {"fmarket", "vinacapital", "dragon", "vnexpress_rss", "ssc_filings"} <= names


def test_get_source_unknown_raises() -> None:
    with pytest.raises(KeyError, match="nope"):
        get_source("nope")


# --- fmarket ---------------------------------------------------------------

def test_fmarket_plan_monthly_slices() -> None:
    src = get_source("fmarket")
    reqs = src.plan(date(2026, 10, 15), datetime(2026, 12, 6, 12, tzinfo=ICT))
    assert len(reqs) == 15, "5 funds x Oct/Nov/Dec 2026 monthly slices"
    assert all(r.source == "fmarket" and r.method == "POST" for r in reqs)
    bodies = [json.loads(r.body) for r in reqs]
    assert {b["productId"] for b in bodies} == {20, 23, 68, 28, 25}
    slices = {(b["fromDate"], b["toDate"]) for b in bodies}
    # Compact dates only: with dashes the API answers "success" and an empty list.
    assert slices == {("20261015", "20261031"), ("20261101", "20261130"), ("20261201", "20261206")}
    assert all(r.fixture.endswith(".json") for r in reqs)


def test_nav_published_before_it_counts_as_known_waits_for_the_next_run() -> None:
    # Fmarket shows tonight's NAV tonight; the store only knows it from 09:00 the next business day.
    body = b'{"data": [{"navDate": "2026-12-03", "nav": 1.0}, {"navDate": "2026-12-04", "nav": 2.0}]}'
    raw = Raw(source="fmarket", url="u", content=body, fetched_at=datetime(2026, 12, 4, 21, tzinfo=ICT), meta={"fund": "DCDS"})
    assert list(get_source("fmarket").parse(raw)["fund_nav"]["nav"]) == [1.0]


def test_fmarket_parse_golden() -> None:
    src = get_source("fmarket")
    raw = golden_raw("fmarket", "veof_2025-10.json", {"fund": "VEOF", "productId": 20})
    df = assert_common(src.parse(raw), "fund_nav")
    payload = json.loads(raw.content)
    assert len(df) == len(payload["data"])
    assert set(df["fund"]) == {"VEOF"}
    # 2025-10-31 is a Friday -> known_at is next business day (Mon 2025-11-03) 09:00 ICT
    last = df[df["nav_date"] == date(2025, 10, 31)].iloc[0]
    assert last["known_at"] == pd.Timestamp("2025-11-03 09:00", tz=ICT)
    assert (df["fetched_at"] == pd.Timestamp(FETCHED)).all()


# --- vinacapital -----------------------------------------------------------

def test_vinacapital_plan_daily_xlsx_candidates() -> None:
    src = get_source("vinacapital")
    reqs = src.plan(date(2026, 12, 1), FETCHED)  # FETCHED = 2026-12-06 12:00 ICT
    # Daily XLSX candidates: nav dates 2026-12-01..12-05 (filing = nav+1 day) x 3 funds.
    # Publication is irregular (e.g. no Saturday files), so a missing one is no failure.
    xlsx = [r for r in reqs if r.fixture.endswith(".xlsx") and r.optional]
    assert len(xlsx) == len(reqs) == 15
    by_fixture = {r.fixture: r for r in xlsx}
    assert by_fixture["veof_2026-12-03.xlsx"].url == (
        "https://vinacapital.com/wp-content/uploads/2026/12/"
        "20261204_VEOF_BC_Ngay_Ky-so_20261203.xlsx"
    )
    assert by_fixture["vesaf_2026-12-03.xlsx"].url.endswith("_VESAF_BC_Daily_20261203.xlsx")
    assert by_fixture["vmeef_2026-12-03.xlsx"].url.endswith("_VMEEF_BC_Daily_20261203.xlsx")
    assert by_fixture["veof_2026-12-03.xlsx"].meta["nav_date"] == "2026-12-03"


def test_vinacapital_html_page_yields_no_stale_nav() -> None:
    # Live fund pages still carry a stale "NAV/Unit as of 13/6/2022" block (VMEEF's
    # copy even shows VESAF values from before VMEEF existed) -> ingest nothing.
    src = get_source("vinacapital")
    raw = golden_raw("vinacapital", "veof.html", {"fund": "VEOF"})
    df = assert_common(src.parse(raw), "fund_nav")
    assert len(df) == 0


def test_vinacapital_parse_daily_xlsx_golden() -> None:
    # Real daily NAV report XLSX (as at 2026-12-03, filed 2026-12-04) per fund:
    # row 1.3 "per Fund Certificate" = NAV/unit this period.
    src = get_source("vinacapital")
    expected = {"VEOF": 30567.22, "VESAF": 29217.75, "VMEEF": 14199.08}
    for fund, nav in expected.items():
        raw = golden_raw(
            "vinacapital", f"{fund.lower()}_2026-12-03.xlsx", {"fund": fund}
        )
        df = assert_common(src.parse(raw), "fund_nav")
        assert len(df) == 1, fund
        row = df.iloc[0]
        assert row["fund"] == fund
        assert row["nav_date"] == date(2026, 12, 3)
        assert row["nav"] == pytest.approx(nav)
        # Thu 2026-12-03 -> known_at Fri 2026-12-04 09:00 ICT (filing day)
        assert row["known_at"] == pd.Timestamp("2026-12-04 09:00", tz=ICT)


# --- dragon ----------------------------------------------------------------

def test_dragon_plan_and_parse_golden() -> None:
    src = get_source("dragon")
    reqs = src.plan(date(2026, 12, 1), FETCHED)
    assert len(reqs) == 1
    assert reqs[0].url == "https://api.dragoncapital.com.vn/nav/getAllLatestNav.php"
    raw = golden_raw("dragon", "latest.json")
    df = assert_common(src.parse(raw), "fund_nav")
    assert set(df["fund"]) == {"DCBF", "DCDE", "DCDS"}, "DCBA empty entry must be skipped"
    dcds = df[df["fund"] == "DCDS"].iloc[0]
    assert dcds["nav"] == pytest.approx(100237.48)
    assert dcds["nav_date"] == date(2026, 3, 25)
    # 2026-03-25 is a Wednesday -> known_at Thu 2026-03-26 09:00 ICT
    assert dcds["known_at"] == pd.Timestamp("2026-03-26 09:00", tz=ICT)


# --- vnexpress_rss ---------------------------------------------------------

def test_vnexpress_plan_and_parse_golden() -> None:
    src = get_source("vnexpress_rss")
    reqs = src.plan(date(2026, 12, 1), FETCHED)
    assert len(reqs) == 1 and reqs[0].url == "https://vnexpress.net/rss/kinh-doanh.rss"
    raw = golden_raw("vnexpress_rss", "kinh-doanh.rss")
    df = assert_common(src.parse(raw), "news")
    assert len(df) >= 2
    assert df["url"].str.startswith("https://vnexpress.net/").all()
    first = df.iloc[0]
    assert first["known_at"] == first["published_at"], "known_at = RSS pubDate"
    assert first["known_at"].tzinfo is not None


# --- ssc_filings -----------------------------------------------------------

def test_ssc_plan_and_parse_golden() -> None:
    src = get_source("ssc_filings")
    reqs = src.plan(date(2026, 12, 1), FETCHED)
    assert len(reqs) == 1 and "congbothongtin.ssc.gov.vn" in reqs[0].url
    raw = golden_raw("ssc_filings", "list.html")
    df = assert_common(src.parse(raw), "filings")
    assert len(df) == 3
    assert set(df["ticker"]) == {"NCG", "HPG", "AST"}
    # date-only publish stamps become 00:00 ICT that day; known_at = publish stamp
    ncg = df[df["ticker"] == "NCG"].iloc[0]
    assert ncg["known_at"] == pd.Timestamp("2026-10-03 00:00", tz=ICT)
    ast = df[df["ticker"] == "AST"].iloc[0]
    assert ast["known_at"] == pd.Timestamp("2026-09-10 08:30", tz=ICT)
    assert df["url"].str.contains("congbothongtin.ssc.gov.vn").all()
