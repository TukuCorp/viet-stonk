"""Golden tests: pure plan()/parse() for the four P1 equity sources against tests/golden fixtures."""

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

BARS_COLS = {
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "exchange", "source", "known_at", "fetched_at",
}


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


def assert_common(parsed, expected_tables) -> dict:
    assert set(parsed) <= set(TABLES), f"output table not in TABLES: {sorted(parsed)}"
    for table in expected_tables:
        assert table in parsed
        df = parsed[table]
        assert "known_at" in df.columns and "fetched_at" in df.columns
        assert (df["known_at"] <= df["fetched_at"]).all(), f"{table}: known_at must be <= fetched_at"
    return parsed


def test_registry_has_p1_sources() -> None:
    names = {s.name for s in SOURCES}
    assert {"vietstock", "cafef", "cafef_delisted", "vndirect"} <= names


# --- vietstock ---------------------------------------------------------------

def test_vietstock_plan_monthly_slices() -> None:
    src = get_source("vietstock")
    reqs = src.plan(date(2026, 11, 15), datetime(2026, 12, 6, 12, tzinfo=ICT))
    assert len(reqs) == 10, "5 symbols x Nov/Dec 2026 monthly slices"
    assert all(r.source == "vietstock" and r.method == "GET" for r in reqs)
    assert all("api-demo.vietstock.vn/demo/stocktradinghistory" in r.url for r in reqs)
    assert {r.meta["ticker"] for r in reqs} == {"VNM", "HPG", "VCB", "FPT", "E1VFVN30"}
    windows = {(r.meta["fromDate"], r.meta["toDate"]) for r in reqs}
    assert ("2026-11-15", "2026-11-30") in windows
    assert ("2026-12-01", "2026-12-06") in windows
    assert all(r.fixture.endswith(".json") for r in reqs)


def test_vietstock_parse_golden_with_tar_step() -> None:
    src = get_source("vietstock")
    raw = golden_raw("vietstock", "vnm_2019-06.json", {"ticker": "VNM", "exchange": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily", "adj_factors"])
    bars = parsed["bars_daily"]
    assert BARS_COLS <= set(bars.columns)
    assert len(bars) == 5
    assert set(bars["ticker"]) == {"VNM"}
    assert set(bars["source"]) == {"vietstock"}
    assert list(bars["close"]) == [128000.0, 128600.0, 127500.0, 126500.0, 126600.0]
    # bars_daily known_at = 15:00 ICT on the trade date
    jun5 = bars[bars["date"] == date(2019, 6, 5)].iloc[0]
    assert jun5["known_at"] == pd.Timestamp("2019-06-05 15:00", tz=ICT)
    assert jun5["value_vnd"] > 0
    # TotalAdjustRate steps 0.547408 -> 0.553868 at 2019-06-05: one adj event,
    # factor = TAR_before / TAR_after; known_at = ex-date 09:00 ICT.
    adj = parsed["adj_factors"]
    assert {"ticker", "ex_date", "adj_factor"} <= set(adj.columns)
    assert len(adj) == 1
    ev = adj.iloc[0]
    assert ev["ticker"] == "VNM"
    assert ev["ex_date"] == date(2019, 6, 5)
    assert ev["adj_factor"] == pytest.approx(0.547408 / 0.553868)
    assert ev["known_at"] == pd.Timestamp("2019-06-05 09:00", tz=ICT)


def test_vietstock_parse_no_tar_step_no_events() -> None:
    src = get_source("vietstock")
    raw = golden_raw("vietstock", "vnm_2016-01.json", {"ticker": "VNM", "exchange": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily", "adj_factors"])
    assert len(parsed["bars_daily"]) == 5
    assert len(parsed["adj_factors"]) == 0


# --- cafef -------------------------------------------------------------------

def test_cafef_plan_monthly_slices_with_index() -> None:
    src = get_source("cafef")
    reqs = src.plan(date(2026, 12, 1), datetime(2026, 12, 6, 12, tzinfo=ICT))
    assert len(reqs) == 4, "VNINDEX + 3 symbols, one monthly slice"
    assert all(r.source == "cafef" and "PriceHistory.ashx" in r.url for r in reqs)
    assert {r.meta["ticker"] for r in reqs} == {"VNINDEX", "VNM", "HPG", "E1VFVN30"}
    # Live-verified 2026-12-06: host is cafef.vn (NOT s.cafef.vn, which answers
    # "symbol is null or empty"), dates must be US MM/DD/YYYY or they are ignored,
    # and the server caps PageSize at 30 (a monthly slice fits in one page).
    assert all(r.url.startswith(
        "https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx") for r in reqs)
    for r in reqs:
        assert r.params["StartDate"] == "12/01/2026"
        assert r.params["EndDate"] == "12/06/2026"
        assert r.params["PageIndex"] == "1"
        assert r.params["PageSize"] == "30"
        assert r.params["Symbol"] == r.meta["ticker"]


def test_cafef_parse_golden_prices_in_thousand_vnd() -> None:
    # Real live-captured payload (2026-12-06): nested Data.Data dict rows,
    # Ngay DD/MM/YYYY, Gia* in 1000 VND, GiaTriKhopLenh in BILLION VND.
    src = get_source("cafef")
    raw = golden_raw("cafef", "vnm_2016-01.json", {"ticker": "VNM", "exchange": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily"])
    bars = parsed["bars_daily"]
    assert BARS_COLS <= set(bars.columns)
    assert len(bars) == 20
    # CafeF prices are in 1000 VND -> normalized to VND (chronological order)
    assert list(bars["close"])[:5] == [126000.0, 125000.0, 126000.0, 124000.0, 122000.0]
    first = bars.iloc[0]
    assert first["date"] == date(2016, 1, 4)
    assert first["known_at"] == pd.Timestamp("2016-01-04 15:00", tz=ICT)
    assert first["volume"] == pytest.approx(469320.0)
    assert first["value_vnd"] == pytest.approx(59.38e9)
    last = bars.iloc[-1]
    assert last["date"] == date(2016, 1, 29)
    assert last["close"] == pytest.approx(116000.0)


def test_cafef_parse_vnindex_not_scaled() -> None:
    src = get_source("cafef")
    raw = golden_raw("cafef", "vnindex_2016-01.json", {"ticker": "VNINDEX"})
    parsed = assert_common(src.parse(raw), ["bars_daily"])
    bars = parsed["bars_daily"]
    assert len(bars) == 20
    assert list(bars["close"])[:2] == [574.41, 569.94]
    assert set(bars["exchange"]) == {"HOSE"}
    assert bars.iloc[0]["value_vnd"] == pytest.approx(1582.39e9)


# --- cafef_delisted ----------------------------------------------------------

def test_cafef_delisted_plan_seed_symbols() -> None:
    src = get_source("cafef_delisted")
    reqs = src.plan(date(2026, 12, 1), datetime(2026, 12, 6, 12, tzinfo=ICT))
    assert {r.meta["ticker"] for r in reqs} == {"BCG", "TCD", "ROS"}
    assert all(r.source == "cafef_delisted" and "PriceHistory.ashx" in r.url for r in reqs)
    assert all(r.url.startswith("https://cafef.vn/du-lieu/") for r in reqs)
    assert all(r.params["StartDate"] == "12/01/2026" for r in reqs)
    assert all(r.params["PageSize"] == "30" for r in reqs)
    assert all(r.fixture.endswith(".json") for r in reqs)


def test_cafef_delisted_parse_golden_and_delisting() -> None:
    # Real live-captured BCG Jul 2026: suspended tail, flat 2.5 (=2500 VND), 0 volume.
    src = get_source("cafef_delisted")
    meta = {"ticker": "BCG", "exchange": "HOSE", "delisting_date": "2026-07-15"}
    raw = golden_raw("cafef_delisted", "bcg_2026-07.json", meta)
    parsed = assert_common(src.parse(raw), ["bars_daily", "delistings"])
    bars = parsed["bars_daily"]
    assert BARS_COLS <= set(bars.columns)
    assert len(bars) == 6
    assert list(bars["close"]) == [2500.0] * 6
    assert bars.iloc[0]["date"] == date(2026, 7, 24)
    assert bars.iloc[0]["known_at"] == pd.Timestamp("2026-07-24 15:00", tz=ICT)
    assert bars.iloc[0]["volume"] == pytest.approx(0.0)
    dels = parsed["delistings"]
    assert {"ticker", "effective_date"} <= set(dels.columns)
    assert len(dels) == 1
    row = dels.iloc[0]
    assert row["ticker"] == "BCG"
    assert row["effective_date"] == date(2026, 7, 15)
    # listings/delistings known_at = effective date (00:00 ICT for a date-only stamp)
    assert row["known_at"] == pd.Timestamp("2026-07-15 00:00", tz=ICT)


def test_cafef_delisted_parse_ros_golden() -> None:
    # Real live-captured ROS Jan 2022 (HOSE-delisted 2022): date-filtered endpoint
    # returns its final-month history even though the no-date query returns 0 rows.
    src = get_source("cafef_delisted")
    raw = golden_raw("cafef_delisted", "ros_2022-01.json", {"ticker": "ROS", "exchange": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily", "delistings"])
    bars = parsed["bars_daily"]
    assert len(bars) == 19
    assert bars.iloc[0]["date"] == date(2022, 1, 4)
    assert bars.iloc[0]["close"] == pytest.approx(13950.0)
    assert bars.iloc[0]["value_vnd"] == pytest.approx(314.23e9)
    assert bars.iloc[-1]["date"] == date(2022, 1, 28)
    assert bars.iloc[-1]["close"] == pytest.approx(7090.0)
    assert len(parsed["delistings"]) == 0, "no delisting date in meta/payload -> no row"


# --- vndirect ----------------------------------------------------------------

def test_vndirect_plan_by_date_and_floor() -> None:
    src = get_source("vndirect")
    # 2026-12-01 (Tue) .. 2026-12-06 (Sun): weekdays Dec 1-4 x 3 floors = 12
    reqs = src.plan(date(2026, 12, 1), FETCHED)
    assert len(reqs) == 12
    assert all(r.source == "vndirect" and r.method == "GET" for r in reqs)
    assert all("api-finfo.vndirect.com.vn/v4/stock_prices" in r.url for r in reqs)
    qs = {r.params["q"] for r in reqs}
    assert "date:2026-12-01~floor:HOSE" in qs
    assert "date:2026-12-04~floor:UPCOM" in qs
    assert all(r.fixture.endswith(".json") for r in reqs)


def test_vndirect_parse_golden_thousand_vnd_scaled() -> None:
    src = get_source("vndirect")
    raw = golden_raw("vndirect", "2025-10-31_hose.json", {"date": "2025-10-31", "floor": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily"])
    bars = parsed["bars_daily"]
    assert BARS_COLS <= set(bars.columns)
    assert len(bars) == 3
    assert set(bars["ticker"]) == {"VCA", "NHH", "DRH"}
    assert set(bars["exchange"]) == {"HOSE"}
    # finfo prices are in 1000 VND -> normalized to VND; nmValue already VND
    vca = bars[bars["ticker"] == "VCA"].iloc[0]
    assert vca["close"] == pytest.approx(9000.0)
    assert vca["volume"] == pytest.approx(11500.0)
    assert vca["value_vnd"] == pytest.approx(103340000.0)
    assert vca["known_at"] == pd.Timestamp("2025-10-31 15:00", tz=ICT)
    payload = json.loads(raw.content)
    assert len(bars) == len(payload["data"])


def test_vndirect_parse_golden_split_event_from_adclose() -> None:
    # MWG went ex a ~2:1 stock dividend on 2017-05-22 (raw 181.5 -> 91.2).
    src = get_source("vndirect")
    raw = golden_raw("vndirect", "mwg_2017-05_split.json", {"ticker": "MWG", "floor": "HOSE"})
    parsed = assert_common(src.parse(raw), ["bars_daily", "adj_factors"])
    events = parsed["adj_factors"]
    assert len(events) == 1, "rounding noise in adClose must not create events"
    event = events.iloc[0]
    assert (event["ticker"], event["ex_date"]) == ("MWG", date(2017, 5, 22))
    assert event["adj_factor"] == pytest.approx(0.4959, abs=2e-4)
    assert event["known_at"] == pd.Timestamp("2017-05-22 09:00", tz=ICT)


def test_vndirect_whole_market_day_payload_has_no_events() -> None:
    src = get_source("vndirect")
    raw = golden_raw("vndirect", "2025-10-31_hose.json", {"date": "2025-10-31", "floor": "HOSE"})
    events = src.parse(raw).get("adj_factors")
    assert events is None or len(events) == 0
