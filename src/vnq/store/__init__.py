"""vnq.store: the point-in-time store (owns invariant I1).

`View.as_of(t)` is the only read path. Every row carries timezone-aware `known_at`
(when it could first have been known) and `fetched_at` (audit trail). DuckDB is
imported only inside `vnq.store._internal`.
"""

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Literal

import pandas as pd

from vnq.store._internal import duck

write_whole = duck.write_whole  # a crash never leaves half a file

TABLES: tuple[str, ...] = (
    "bars_daily",
    "adj_factors",
    "fund_nav",
    "listings",
    "delistings",
    "news",
    "filings",
)

TableName = Literal[
    "bars_daily", "adj_factors", "fund_nav", "listings", "delistings", "news", "filings"
]


@dataclass(frozen=True)
class RawRef:
    """Reference to one immutable raw payload written by Store.put_raw."""

    source: str
    sha256: str
    size: int
    rel_path: str


def _aware_utc(series: pd.Series, field: str) -> pd.Series:
    """Coerce a timestamp column to tz-aware UTC, rejecting naive values by field name."""
    try:
        ts = pd.to_datetime(series)
    except (ValueError, TypeError) as exc:
        raise ValueError(f"{field} is not parseable as timestamps: {exc}") from exc
    if isinstance(ts.dtype, pd.DatetimeTZDtype):
        ts = ts.dt.tz_convert("UTC")
    elif pd.api.types.is_datetime64_any_dtype(ts):
        if ts.dt.tz is None:
            raise ValueError(f"{field} must be timezone-aware (got naive timestamps)")
        ts = ts.dt.tz_convert("UTC")
    else:  # object dtype (e.g. ISO strings): parse as UTC-aware, then verify awareness
        ts = pd.to_datetime(series, utc=True)
    if ts.isna().any():
        raise ValueError(f"{field} contains missing timestamps")
    return ts


@dataclass
class View:
    """Read-only, PIT-fixed view of the store at time t."""

    _store: "Store"
    t: datetime

    def read(
        self,
        table: TableName,
        *,
        tickers: list[str] | None = None,
        start=None,
        end=None,
    ) -> pd.DataFrame:
        if table not in TABLES:
            raise ValueError(f"unknown table {table!r}: expected one of {TABLES}")
        return duck.query_read(
            self._store.root / "tables" / table,
            table,
            self.t,
            tickers=tickers,
            start=start,
            end=end,
        )

    def read_all(self, table: TableName) -> pd.DataFrame:
        """Every stored version knowable at t (no natural-key dedup).

        Used by panel_market_factory to detect restated natural keys before
        building a single-pass snapshot; ordinary reads must use `read`.
        """
        if table not in TABLES:
            raise ValueError(f"unknown table {table!r}: expected one of {TABLES}")
        return duck.query_read(
            self._store.root / "tables" / table,
            table,
            self.t,
            all_versions=True,
        )


class Store:
    """DuckDB-over-Parquet store: immutable raw payloads + normalized PIT tables."""

    def __init__(self, root: Path):
        self.root = Path(root)

    # -- raw ---------------------------------------------------------------

    def put_raw(self, raw) -> RawRef:
        """Write raw bytes immutably under raw/<source>/<sha256>.bin (+ .json sidecar).

        Repeating a put of identical content is a no-op returning the existing ref.
        `raw` is duck-typed (vnq.sources.Raw): content, source, url, fetched_at, status, meta.
        """
        content: bytes = bytes(raw.content)
        source = Path(str(raw.source)).name or "unknown"
        digest = hashlib.sha256(content).hexdigest()
        rel = f"raw/{source}/{digest}.bin"
        dest = self.root / rel
        sidecar = dest.with_suffix(".json")
        ref = RawRef(source=source, sha256=digest, size=len(content), rel_path=rel)
        if dest.is_file():
            if not sidecar.is_file():
                self._write_sidecar(sidecar, raw, ref)
            return ref
        dest.parent.mkdir(parents=True, exist_ok=True)
        duck.write_whole(dest, lambda part: part.write_bytes(content))
        self._write_sidecar(sidecar, raw, ref)
        return ref

    @staticmethod
    def _write_sidecar(sidecar: Path, raw, ref: RawRef) -> None:
        fetched = getattr(raw, "fetched_at", None)
        meta = {
            "source": ref.source,
            "sha256": ref.sha256,
            "size": ref.size,
            "url": str(getattr(raw, "url", "")),
            "status": int(getattr(raw, "status", 200) or 200),
            "fetched_at": fetched.isoformat() if hasattr(fetched, "isoformat") else str(fetched),
            "meta": {str(k): str(v) for k, v in dict(getattr(raw, "meta", {}) or {}).items()},
        }
        text = json.dumps(meta, ensure_ascii=False, indent=1)
        duck.write_whole(sidecar, lambda part: part.write_text(text, encoding="utf-8"))

    # -- normalized tables ---------------------------------------------------

    def ingest(self, table: TableName, rows: pd.DataFrame, src: RawRef | None = None) -> int:
        """Validate and append rows to a normalized table. Returns the row count ingested."""
        if table not in TABLES:
            raise ValueError(f"unknown table {table!r}: expected one of {TABLES}")
        if "known_at" not in rows.columns:
            raise ValueError("rows are missing required column 'known_at'")
        if "fetched_at" not in rows.columns:
            raise ValueError("rows are missing required column 'fetched_at'")
        if len(rows) == 0:
            return 0
        df = rows.copy()
        df["known_at"] = _aware_utc(df["known_at"], "known_at")
        df["fetched_at"] = _aware_utc(df["fetched_at"], "fetched_at")
        bad = df["known_at"] > df["fetched_at"]
        if bad.any():
            first = int(bad.idxmax()) if bad.idxmax() in df.index else int(bad.to_numpy().argmax())
            raise ValueError(
                f"known_at must be <= fetched_at (violated at row index {first}); "
                "a row cannot be known before it was fetched"
            )
        if src is not None:
            df["src_sha256"] = src.sha256
            df["src_source"] = src.source
        out = self.root / "tables" / table / f"part-{uuid.uuid4().hex}.parquet"
        duck.write_parquet(df, out)
        return len(df)

    # -- PIT reads -------------------------------------------------------------

    def as_of(self, t: datetime) -> View:
        if not isinstance(t, datetime) or t.tzinfo is None or t.utcoffset() is None:
            raise ValueError("as_of(t) requires a timezone-aware datetime t")
        return View(_store=self, t=t)
