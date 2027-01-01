"""Weekly zips of the store, and the way back from them.

Each zip holds the files added since the one before it and names that one in its zip comment.
A full backup names none. A restore follows the names back from the newest zip to the last full one,
so it notices a missing week and ignores any older series in the same folder. Both raw/ and tables/ are kept: raw pages alone
cannot give the rows back, because identical bytes are stored once and price rows only when they change.
"""

import os
import re
import shutil
import tempfile
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

from vnq.store import TABLES, Store

STAMP = "vnq-raw-%Y%m%d-%H%M%S.zip"  # the weekly upload script looks for this name
PATTERN = "vnq-raw-????????-??????.zip"
_MEMBER = re.compile(r"(raw|tables)/\w[\w-]*/\w[\w.-]*")


def backup(root: Path, dest: Path, now: datetime) -> Path | None:
    """Zip the store files that the backups in `dest` do not hold yet; None when there are none.

    It builds on those backups only if they can all be restored, and is a full backup otherwise.
    A backup is named after the moment its scan began, so a file written while it was being
    zipped falls into the next one. The zip gets its final name only once it is complete.
    """
    if not (root / "raw").is_dir():
        raise FileNotFoundError(f"nothing to back up: {root / 'raw'} does not exist")
    dest.mkdir(parents=True, exist_ok=True)
    newest = max(dest.glob(PATTERN), default=None)
    path = dest / f"{now.astimezone(timezone.utc):{STAMP}}"
    if newest and path.name <= newest.name:
        raise ValueError(f"{newest.name} is not older than this backup ({path.name}): check the clock")
    held = _held(dest)
    before = newest.name if newest and held else ""
    since = datetime.strptime(before, STAMP).replace(tzinfo=timezone.utc).timestamp() if before else 0.0
    files = {p.relative_to(root).as_posix(): p for part in ("raw", "tables") for p in sorted((root / part).rglob("*"))
             if p.is_file()}
    # By name as well as by time: a copied file keeps its old time.
    files = {name: p for name, p in files.items()
             if _MEMBER.fullmatch(name) and (name not in held or p.stat().st_mtime >= since)}
    if not files:
        return None
    part = path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(part, "w", zipfile.ZIP_DEFLATED) as archive_zip:
        archive_zip.comment = before.encode("ascii")
        for name, file in files.items():
            archive_zip.write(file, name)
    os.replace(part, path)
    return path


def restore(source: Path, root: Path) -> dict[str, int]:
    """Rebuild a store in `root` from the newest series of zips in `source`; returns the rows per table.

    `root` must be new or empty, and only appears once every file has been read back.
    """
    zips = _series(source)
    if root.exists() and any(root.iterdir()):
        raise ValueError(f"{root} is not empty: restore into a new folder")
    root.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f"{root.name}-restoring-", dir=root.parent))
    try:
        for path in zips:
            _unpack(path, staging)
        store, now = Store(staging), datetime.now(timezone.utc)
        rows = {table: len(store.as_of(now).read_all(table)) for table in TABLES}
        if root.exists():
            root.rmdir()
        staging.rename(root)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return rows


def _held(dest: Path) -> set[str]:
    """Names of the files a restore from `dest` would bring back; empty when a restore would fail."""
    try:
        series = _series(dest)
    except ValueError:
        return set()
    names: set[str] = set()
    for path in series:
        if not _restorable(path):
            return set()
        with zipfile.ZipFile(path) as archive_zip:
            names.update(archive_zip.namelist())
    return names


def _restorable(path: Path) -> bool:
    """False for a broken zip, and for those made before 2027, which hold raw pages only."""
    try:
        with zipfile.ZipFile(path) as archive_zip:
            ours = all(name.startswith(("raw/", "tables/")) for name in archive_zip.namelist())
            return ours and archive_zip.testzip() is None
    except (zipfile.BadZipFile, OSError, zlib.error):
        return False


def _series(source: Path) -> list[Path]:
    """The last full backup in `source` and every one after it, oldest first."""
    path = max(source.glob(PATTERN), default=None)
    if path is None:
        raise ValueError(f"no vnq-raw-*.zip in {source}")
    series = [path]
    while needs := _follows(path):
        if not re.fullmatch(r"vnq-raw-\d{8}-\d{6}\.zip", needs) or needs >= path.name:
            raise ValueError(f"{path.name} follows {needs!r}, which is not an older backup")
        path = source / needs
        if not path.is_file():
            raise ValueError(f"{series[0].name} follows {needs}, which is missing")
        series.insert(0, path)
    return series


def _follows(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive_zip:
            return archive_zip.comment.decode("ascii", "replace")
    except (zipfile.BadZipFile, OSError) as exc:
        raise ValueError(f"cannot read {path.name}: {exc}") from exc


def _unpack(path: Path, into: Path) -> None:
    try:
        with zipfile.ZipFile(path) as archive_zip:
            strange = [name for name in archive_zip.namelist() if not _MEMBER.fullmatch(name)]
            if strange:
                raise ValueError(f"{path.name} holds an unexpected file: {strange[0]} "
                                 "(backups made before 2027 hold raw pages only and cannot be restored)")
            archive_zip.extractall(into)
    except (zipfile.BadZipFile, OSError, zlib.error) as exc:
        raise ValueError(f"cannot read {path.name}: {exc}") from exc
