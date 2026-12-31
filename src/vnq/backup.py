"""Weekly zips of the store, and the way back from them.

Each zip holds the files added since the one before it and names that one in its zip comment,
so a restore can tell when a week is missing. Both raw/ and tables/ are kept: raw pages alone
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
    """Zip the store files added since the newest backup in `dest`; None when there are none.

    A backup is named after the moment its scan began, so a file written while it was being
    zipped falls into the next one. The zip gets its final name only once it is complete.
    """
    if not (root / "raw").is_dir():
        raise FileNotFoundError(f"nothing to back up: {root / 'raw'} does not exist")
    dest.mkdir(parents=True, exist_ok=True)
    before = max((p.name for p in dest.glob(PATTERN)), default="")
    since = datetime.strptime(before, STAMP).replace(tzinfo=timezone.utc).timestamp() if before else 0.0
    files = [p for part in ("raw", "tables") for p in sorted((root / part).rglob("*"))
             if p.is_file() and p.stat().st_mtime >= since]
    if not files:
        return None
    path = dest / f"{now.astimezone(timezone.utc):{STAMP}}"
    part = path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(part, "w", zipfile.ZIP_DEFLATED) as archive_zip:
        archive_zip.comment = before.encode("ascii")
        for file in files:
            archive_zip.write(file, file.relative_to(root).as_posix())
    os.replace(part, path)
    return path


def restore(source: Path, root: Path) -> dict[str, int]:
    """Rebuild a store in `root` from every zip in `source`; returns the rows per table.

    `root` must be new or empty, and only appears once every file has been read back.
    """
    zips = sorted(source.glob(PATTERN))
    if not zips:
        raise ValueError(f"no vnq-raw-*.zip in {source}")
    if root.exists() and any(root.iterdir()):
        raise ValueError(f"{root} is not empty: restore into a new folder")
    root.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f"{root.name}-restoring-", dir=root.parent))
    try:
        for i, path in enumerate(zips):
            _unpack(path, zips[i - 1].name if i else "", staging)
        store, now = Store(staging), datetime.now(timezone.utc)
        rows = {table: len(store.as_of(now).read_all(table)) for table in TABLES}
        if root.exists():
            root.rmdir()
        staging.rename(root)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return rows


def _unpack(path: Path, previous: str, into: Path) -> None:
    try:
        with zipfile.ZipFile(path) as archive_zip:
            strange = [name for name in archive_zip.namelist() if not _MEMBER.fullmatch(name)]
            if strange:
                raise ValueError(f"{path.name} holds an unexpected file: {strange[0]} "
                                 "(backups made before 2027 hold raw pages only and cannot be restored)")
            needs = archive_zip.comment.decode("ascii", "replace")
            if needs not in ("", previous):  # "" starts a new full series
                raise ValueError(f"{path.name} follows {needs}, which is missing")
            archive_zip.extractall(into)
    except (zipfile.BadZipFile, OSError, zlib.error) as exc:
        raise ValueError(f"cannot read {path.name}: {exc}") from exc
