"""Store integration tests on tmp_path: I1 PIT reads, raw idempotency, ingest validation."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.sources import Raw
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")


def at(y, m, d, h=9):
    return datetime(y, m, d, h, tzinfo=ICT)


def make_raw(content: bytes = b"hello", source: str = "fmarket", fetched=None) -> Raw:
    return Raw(
        source=source,
        url="https://example.invalid/x",
        content=content,
        fetched_at=fetched or at(2026, 1, 6, 12),
        status=200,
        meta={"fund": "VEOF"},
    )


def nav_rows(nav_value: float, known, fetched, fund: str = "VEOF") -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "fund": fund,
                "nav_date": date(2026, 1, 5),
                "nav": nav_value,
                "known_at": known,
                "fetched_at": fetched,
            }
        ]
    )


def test_put_raw_idempotent(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref1 = store.put_raw(make_raw(b"same-bytes"))
    path = tmp_path / "data" / "raw" / "fmarket" / f"{ref1.sha256}.bin"
    assert path.is_file()
    assert (tmp_path / "data" / "raw" / "fmarket" / f"{ref1.sha256}.json").is_file()
    mtime = path.stat().st_mtime_ns
    ref2 = store.put_raw(make_raw(b"same-bytes"))
    assert ref2 == ref1
    assert path.stat().st_mtime_ns == mtime, "repeat put of identical content rewrote the file"
    ref3 = store.put_raw(make_raw(b"different-bytes"))
    assert ref3.sha256 != ref1.sha256
    assert ref3.source == "fmarket"


def test_a_crash_while_writing_leaves_no_half_file_behind(tmp_path: Path, monkeypatch) -> None:
    store, rows = Store(tmp_path), nav_rows(10.0, at(2026, 1, 6), at(2026, 1, 6))

    def half(path, *args, **kwargs):
        with open(path, "wb") as out:
            out.write(b"ha")
        raise OSError("power cut")

    with monkeypatch.context() as broken:
        broken.setattr(Path, "write_bytes", half)
        broken.setattr(pd.DataFrame, "to_parquet", lambda df, path, **kwargs: half(path))
        with pytest.raises(OSError):
            store.put_raw(make_raw(b"whole page"))
        with pytest.raises(OSError):
            store.ingest("fund_nav", rows)
    ref = store.put_raw(make_raw(b"whole page"))
    assert (tmp_path / ref.rel_path).read_bytes() == b"whole page", "half a page was taken for a stored one"
    assert store.ingest("fund_nav", rows) == 1
    assert len(store.as_of(at(2026, 1, 7)).read("fund_nav")) == 1


def test_ingest_and_read_roundtrip(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    df = nav_rows(100.0, at(2026, 1, 6), at(2026, 1, 6, 12))
    assert store.ingest("fund_nav", df, ref) == 1
    out = store.as_of(at(2026, 1, 7)).read("fund_nav")
    assert len(out) == 1
    assert out.iloc[0]["nav"] == 100.0
    assert str(out["known_at"].dtype) == "datetime64[ns, UTC]"
    assert str(out["fetched_at"].dtype) == "datetime64[ns, UTC]"


def test_ingest_rejects_unknown_table(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    with pytest.raises(ValueError, match="no_such_table"):
        store.ingest("no_such_table", nav_rows(1.0, at(2026, 1, 6), at(2026, 1, 6, 12)), ref)


def test_ingest_rejects_missing_known_at(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    df = nav_rows(1.0, at(2026, 1, 6), at(2026, 1, 6, 12)).drop(columns=["known_at"])
    with pytest.raises(ValueError, match="known_at"):
        store.ingest("fund_nav", df, ref)


def test_ingest_rejects_missing_fetched_at(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    df = nav_rows(1.0, at(2026, 1, 6), at(2026, 1, 6, 12)).drop(columns=["fetched_at"])
    with pytest.raises(ValueError, match="fetched_at"):
        store.ingest("fund_nav", df, ref)


def test_ingest_rejects_known_at_after_fetched_at(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    df = nav_rows(1.0, at(2026, 1, 10), at(2026, 1, 6, 12))
    with pytest.raises(ValueError, match="known_at"):
        store.ingest("fund_nav", df, ref)


def test_ingest_rejects_naive_timestamps(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    df = nav_rows(1.0, datetime(2026, 1, 6, 9), datetime(2026, 1, 6, 12))
    with pytest.raises(ValueError, match="known_at"):
        store.ingest("fund_nav", df, ref)


def test_pit_restated_row_before_and_after(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref1 = store.put_raw(make_raw(b"v1"))
    ref2 = store.put_raw(make_raw(b"v2"))
    store.ingest("fund_nav", nav_rows(100.0, at(2026, 1, 6), at(2026, 1, 6, 12)), ref1)
    store.ingest("fund_nav", nav_rows(101.5, at(2026, 1, 20), at(2026, 1, 20, 12)), ref2)

    before = store.as_of(at(2026, 1, 5)).read("fund_nav")
    assert len(before) == 0, "row visible before its known_at"

    between = store.as_of(at(2026, 1, 10)).read("fund_nav")
    assert len(between) == 1
    assert between.iloc[0]["nav"] == 100.0, "restated value leaked before its known_at"

    after = store.as_of(at(2026, 1, 25)).read("fund_nav")
    assert len(after) == 1, "restated row must dedup to the latest version as of t"
    assert after.iloc[0]["nav"] == 101.5


def test_view_read_filters_tickers_and_dates(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    ref = store.put_raw(make_raw())
    rows = pd.DataFrame(
        [
            {"fund": "VEOF", "nav_date": date(2026, 1, 5), "nav": 1.0,
             "known_at": at(2026, 1, 6), "fetched_at": at(2026, 1, 6, 12)},
            {"fund": "DCDE", "nav_date": date(2026, 1, 5), "nav": 2.0,
             "known_at": at(2026, 1, 6), "fetched_at": at(2026, 1, 6, 12)},
            {"fund": "VEOF", "nav_date": date(2026, 2, 5), "nav": 3.0,
             "known_at": at(2026, 2, 6), "fetched_at": at(2026, 2, 6, 12)},
        ]
    )
    assert store.ingest("fund_nav", rows, ref) == 3
    view = store.as_of(at(2026, 3, 1))
    only_veof = view.read("fund_nav", tickers=["VEOF"])
    assert set(only_veof["fund"]) == {"VEOF"} and len(only_veof) == 2
    january = view.read("fund_nav", start=date(2026, 1, 1), end=date(2026, 1, 31))
    assert len(january) == 2
    assert set(january["nav_date"]) == {date(2026, 1, 5)}


def test_read_empty_table_returns_empty_frame(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    out = store.as_of(at(2026, 1, 7)).read("news")
    assert isinstance(out, pd.DataFrame) and len(out) == 0


def test_as_of_rejects_naive_t(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    with pytest.raises(ValueError, match="timezone-aware"):
        store.as_of(datetime(2026, 1, 7, 9))
