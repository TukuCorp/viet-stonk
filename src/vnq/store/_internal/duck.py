"""DuckDB-over-Parquet read/write behind the store public interface (owns invariant I1).

This is the only module in the codebase allowed to import duckdb.
"""

import os
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path

import duckdb
import pandas as pd

NATURAL_KEYS: dict[str, tuple[str, ...]] = {
    "bars_daily": ("ticker", "date", "source"),
    "adj_factors": ("ticker", "ex_date"),
    "fund_nav": ("fund", "nav_date"),
    "listings": ("ticker", "effective_date"),
    "delistings": ("ticker", "effective_date"),
    "news": ("url",),
    "filings": ("url",),
}

_DATE_FILTER_CANDIDATES = ("date", "nav_date", "trade_date", "ex_date", "effective_date")
_DATE_COLUMNS = set(_DATE_FILTER_CANDIDATES)
_AUDIT_COLUMNS = {"known_at", "fetched_at", "src_sha256", "src_source"}


def write_whole(path: Path, write: Callable[[Path], object]) -> None:
    """Write beside `path` and rename, so a crash never leaves half a file under its final name."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f".{path.name}.{os.getpid()}.tmp")  # the leading dot keeps it out of reads and backups
    write(part)
    os.replace(part, path)


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    write_whole(path, lambda part: df.to_parquet(part, index=False))


def _glob(table_dir: Path) -> str:
    return (table_dir / "*.parquet").as_posix().replace("'", "''")


# Pure read-path caches (results identical; keyed by the exact parquet file
# set, so ingesting a new part can never serve stale columns). The simulator
# issues thousands of PIT reads over a static store, where reconnecting and
# re-DESCRIBing every glob dominated runtime.
_CONNECTION: duckdb.DuckDBPyConnection | None = None
_COLUMNS_CACHE: dict[tuple[str, ...], list[str]] = {}


def _connection() -> duckdb.DuckDBPyConnection:
    global _CONNECTION
    if _CONNECTION is None:
        _CONNECTION = duckdb.connect(":memory:")
    return _CONNECTION


def _columns(con: duckdb.DuckDBPyConnection, glob: str, files: list) -> list[str]:
    key = tuple(p.as_posix() for p in files)
    if key not in _COLUMNS_CACHE:
        rows = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{glob}', union_by_name=true)").fetchall()
        _COLUMNS_CACHE[key] = [r[0] for r in rows]
    return _COLUMNS_CACHE[key]


def query_read(
    table_dir: Path,
    table: str,
    t: datetime,
    *,
    tickers: list[str] | None = None,
    start: date | None = None,
    end: date | None = None,
    all_versions: bool = False,
) -> pd.DataFrame:
    files = sorted(table_dir.glob("*.parquet")) if table_dir.is_dir() else []
    if not files:
        return pd.DataFrame()
    glob = _glob(table_dir)
    con = _connection()
    try:
        cols = _columns(con, glob, files)
        filters: list[str] = ["known_at <= ?::TIMESTAMPTZ"]
        params: list[object] = [t.isoformat()]

        ticker_col = "ticker" if "ticker" in cols else ("fund" if "fund" in cols else None)
        if tickers and ticker_col:
            marks = ", ".join("?" for _ in tickers)
            filters.append(f"{ticker_col} IN ({marks})")
            params.extend(tickers)

        date_col = next((c for c in _DATE_FILTER_CANDIDATES if c in cols), None)
        if date_col and start is not None:
            filters.append(f"{date_col} >= ?::DATE")
            params.append(start.isoformat())
        if date_col and end is not None:
            filters.append(f"{date_col} <= ?::DATE")
            params.append(end.isoformat())

        keys = NATURAL_KEYS.get(table, ())
        partition_cols = [c for c in keys if c in cols]
        if not partition_cols:
            partition_cols = [c for c in cols if c not in _AUDIT_COLUMNS]
        partition = ", ".join(partition_cols) if partition_cols else "known_at"

        if all_versions:
            sql = f"""
                SELECT * FROM read_parquet('{glob}', union_by_name=true)
                WHERE {" AND ".join(filters)}
            """
        else:
            sql = f"""
                WITH ranked AS (
                    SELECT *,
                           ROW_NUMBER() OVER (
                               PARTITION BY {partition}
                               ORDER BY known_at DESC, fetched_at DESC
                           ) AS _rn
                    FROM read_parquet('{glob}', union_by_name=true)
                    WHERE {" AND ".join(filters)}
                )
                SELECT * EXCLUDE (_rn) FROM ranked WHERE _rn = 1
            """
        df = con.execute(sql, params).fetchdf()
    finally:
        pass  # cached connection stays open; queries are fully parameterized

    for col in ("known_at", "fetched_at"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], utc=True)
    for col in _DATE_COLUMNS:
        if col in df.columns and pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].dt.date
    sort_col = next((c for c in _DATE_FILTER_CANDIDATES if c in df.columns), None)
    if sort_col is not None:
        df = df.sort_values(by=[sort_col], kind="stable").reset_index(drop=True)
    return df
