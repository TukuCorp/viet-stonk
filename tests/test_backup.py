"""The weekly backup zips can rebuild the store: same rows, same times, same raw bytes."""

import os
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import archive, cli
from vnq.backup import backup
from vnq.sources import RecordedFetcher, get_source
from vnq.store import TABLES, Store

GOLDEN = Path(__file__).parent / "golden"
WEEKS = [datetime(2026, 12, 7, 2, tzinfo=timezone.utc) + timedelta(days=7 * i) for i in range(3)]


@pytest.fixture
def drill(tmp_path) -> tuple[Store, Path]:
    """Three weekly jobs on recorded pages, each followed by its backup, and a price refresh in between."""
    store, zips, dated = Store(tmp_path / "live"), tmp_path / "zips", set()
    sources = [get_source(name) for name in ("vndirect_filings", "vnexpress_rss", "dragon")]
    for week, now in enumerate(WEEKS):
        # the same pages come back every week: raw bytes are stored once, rows get a new fetched_at
        archive.run(store, sources, now, fetch=RecordedFetcher(GOLDEN, fetched_at=now), since=date(2026, 12, 1))
        store.ingest("bars_daily", pd.DataFrame([{
            "date": date(2026, 12, 4), "ticker": "S00", "close": 1e4 + week, "source": "vndirect",
            "known_at": now - timedelta(hours=1), "fetched_at": now,
        }]))
        new = set(store.root.rglob("*.*")) - dated
        for file in new:  # the backup goes by file time, so give each file the time of its week
            os.utime(file, (now.timestamp() - 60,) * 2)
        dated |= new
        assert backup(store.root, zips, now)
    return store, zips


def _restore(zips: Path, root: Path) -> int:
    return cli.main(["restore", "--from", str(zips), "--to", str(root)])


def _everything(store: Store, table: str) -> pd.DataFrame:
    rows = store.as_of(WEEKS[-1] + timedelta(days=1)).read_all(table)
    return rows.sort_values(list(rows.columns), ignore_index=True) if len(rows) else rows


def test_a_restored_store_equals_the_original(drill, tmp_path, capsys) -> None:
    store, zips = drill
    assert _restore(zips, tmp_path / "back") == 0
    back = Store(tmp_path / "back")
    held = [table for table in TABLES if len(_everything(store, table))]
    assert held == ["bars_daily", "fund_nav", "news", "filings"]
    for table in TABLES:
        pd.testing.assert_frame_equal(_everything(back, table), _everything(store, table))
    assert _everything(back, "filings")["fetched_at"].nunique() == len(WEEKS), "every weekly fetched_at came back"
    raw = [{p.relative_to(s.root): p.read_bytes() for p in (s.root / "raw").rglob("*.*")} for s in (store, back)]
    assert raw[0] == raw[1] and raw[0]
    assert f"filings: {len(_everything(store, 'filings'))} row(s)" in capsys.readouterr().out


def _refused(drill, tmp_path, capsys, why: str, root: str = "back") -> None:
    assert _restore(drill[1], tmp_path / root) == 1
    assert why in capsys.readouterr().out
    assert not list(tmp_path.glob("back*")), "a refused restore leaves nothing behind"


def test_a_missing_week_is_noticed(drill, tmp_path, capsys) -> None:
    sorted(drill[1].glob("*.zip"))[1].unlink()
    _refused(drill, tmp_path, capsys, "is missing")


def test_a_missing_first_backup_is_noticed(drill, tmp_path, capsys) -> None:
    sorted(drill[1].glob("*.zip"))[0].unlink()
    _refused(drill, tmp_path, capsys, "is missing")


def _old_zip(folder: Path) -> None:
    """A backup as made before 2027: raw pages only, named without raw/."""
    folder.mkdir(exist_ok=True)
    path = folder / "vnq-raw-20261130-000000.zip"
    with zipfile.ZipFile(path, "w") as old:
        old.writestr("cafef/a.bin", b"x")


def test_the_first_backup_after_the_old_kind_holds_everything(tmp_path) -> None:
    _old_zip(tmp_path / "zips")
    page = tmp_path / "live" / "raw" / "src" / "a.bin"
    page.parent.mkdir(parents=True)
    page.write_bytes(b"x")
    os.utime(page, (0, 10**9))  # far older than the old zip, which cannot be restored
    assert backup(tmp_path / "live", tmp_path / "zips", WEEKS[0])
    assert _restore(tmp_path / "zips", tmp_path / "back") == 0
    assert (tmp_path / "back" / "raw" / "src" / "a.bin").read_bytes() == b"x"


def _flip_a_byte(path: Path) -> None:
    data = bytearray(path.read_bytes())
    data[len(data) // 2] ^= 0xFF
    path.write_bytes(data)


@pytest.mark.parametrize("spoil", [_flip_a_byte, lambda path: path.write_bytes(b"not a zip")])
def test_a_broken_newest_backup_is_followed_by_a_full_one(drill, tmp_path, spoil) -> None:
    store, zips = drill
    spoil(max(zips.glob("*.zip")))
    assert backup(store.root, zips, WEEKS[-1] + timedelta(days=7))
    assert _restore(zips, tmp_path / "back") == 0
    assert len(_everything(Store(tmp_path / "back"), "filings")) == len(_everything(store, "filings"))


def test_older_backups_of_another_series_do_not_stop_a_restore(drill, tmp_path) -> None:
    _old_zip(drill[1])  # everything on Drive sits in one folder
    assert _restore(drill[1], tmp_path / "back") == 0
    assert len(_everything(Store(tmp_path / "back"), "filings")) == len(_everything(drill[0], "filings"))


@pytest.mark.parametrize("spoil", [_flip_a_byte, Path.unlink], ids=["damaged", "missing"])
def test_a_series_that_cannot_be_restored_is_not_built_on(drill, tmp_path, spoil) -> None:
    store, zips = drill
    spoil(sorted(zips.glob("*.zip"))[1])
    assert backup(store.root, zips, WEEKS[-1] + timedelta(days=7))
    assert _restore(zips, tmp_path / "back") == 0
    assert len(_everything(Store(tmp_path / "back"), "filings")) == len(_everything(store, "filings"))


def test_a_file_that_arrives_with_an_old_time_is_still_backed_up(drill, tmp_path) -> None:
    store, zips = drill
    late = store.root / "raw" / "src" / "copied.bin"
    late.parent.mkdir(parents=True)
    late.write_bytes(b"x")
    os.utime(late, (0, 10**9))  # copied from elsewhere with its old time
    assert backup(store.root, zips, WEEKS[-1] + timedelta(days=7))
    assert backup(store.root, zips, WEEKS[-1] + timedelta(days=14)) is None, "nothing new"
    assert _restore(zips, tmp_path / "back") == 0
    assert (tmp_path / "back" / "raw" / "src" / "copied.bin").is_file()


def test_a_zip_with_a_file_a_restore_refuses_is_not_built_on(drill, tmp_path) -> None:
    store, zips = drill
    with zipfile.ZipFile(max(zips.glob("*.zip")), "a") as last:
        last.writestr("raw/src/deeper/a.bin", b"x")
    assert backup(store.root, zips, WEEKS[-1] + timedelta(days=7))
    assert _restore(zips, tmp_path / "back") == 0


@pytest.mark.parametrize("now", [WEEKS[-1], WEEKS[-1] - timedelta(days=1)], ids=["same-second", "clock-set-back"])
def test_a_backup_never_replaces_or_hides_behind_an_earlier_one(drill, now) -> None:
    store, zips = drill
    before = {p.name: p.read_bytes() for p in zips.iterdir()}
    (store.root / "raw" / "cafef").mkdir(parents=True)
    (store.root / "raw" / "cafef" / "new.bin").write_bytes(b"new")
    with pytest.raises(ValueError, match="clock"):
        backup(store.root, zips, now)
    assert {p.name: p.read_bytes() for p in zips.iterdir()} == before


def test_a_damaged_zip_is_refused(drill, tmp_path, capsys) -> None:
    last = sorted(drill[1].glob("*.zip"))[-1]
    _flip_a_byte(last)
    _refused(drill, tmp_path, capsys, last.name)


@pytest.mark.parametrize("follows", ["../vnq-raw-20261130-000000.zip", "vnq-raw-20991231-000000.zip"])
def test_a_zip_may_only_follow_an_older_backup_in_the_same_folder(drill, tmp_path, capsys, follows) -> None:
    with zipfile.ZipFile(max(drill[1].glob("*.zip")), "a") as last:
        last.comment = follows.encode()
    _refused(drill, tmp_path, capsys, "is not an older backup")


@pytest.mark.parametrize("name", ["src/a.bin", "raw/../../evil.bin", "raw/src/../evil.bin", "raw/c:/evil.bin", "tables/x.parquet"])
def test_a_file_that_does_not_belong_is_refused(drill, tmp_path, capsys, name) -> None:
    with zipfile.ZipFile(sorted(drill[1].glob("*.zip"))[-1], "a") as last:
        last.writestr(name, b"x")
    _refused(drill, tmp_path, capsys, "unexpected file")


def test_an_empty_backup_folder_is_refused(tmp_path, capsys) -> None:
    (tmp_path / "zips").mkdir()
    _refused((None, tmp_path / "zips"), tmp_path, capsys, "no vnq-raw-*.zip")


def test_restore_never_writes_over_a_store(drill, tmp_path, capsys) -> None:
    store, zips = drill
    before = {p: p.read_bytes() for p in store.root.rglob("*.*")}
    assert _restore(zips, store.root) == 1
    assert "is not empty" in capsys.readouterr().out
    assert {p: p.read_bytes() for p in store.root.rglob("*.*")} == before


def test_restore_into_an_empty_folder_works(drill, tmp_path) -> None:
    (tmp_path / "back").mkdir()
    assert _restore(drill[1], tmp_path / "back") == 0
    assert len(_everything(Store(tmp_path / "back"), "filings"))
