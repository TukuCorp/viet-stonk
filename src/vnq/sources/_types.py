"""Shared source wire types (Request / Raw). Kept store-free: sources never import vnq.store."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Mapping

TableName = str  # table names are validated against vnq.store.TABLES at ingest time


@dataclass(frozen=True)
class Request:
    """One planned fetch. Pure: plan() builds these, _http executes them."""

    source: str
    url: str
    method: str = "GET"
    body: bytes | None = None
    params: Mapping[str, str] | None = None
    headers: Mapping[str, str] = field(default_factory=dict)
    fixture: str = ""  # golden fixture filename under tests/golden/<source>/ for RecordedFetcher
    meta: Mapping[str, object] = field(default_factory=dict)
    optional: bool = False  # a guessed address: NotFound means "not published", not a failure


class NotFound(RuntimeError):
    """The server answered that this address does not exist."""


@dataclass
class Raw:
    """One fetched payload: immutable bytes plus audit metadata."""

    source: str
    url: str
    content: bytes
    fetched_at: datetime
    status: int = 200
    meta: dict = field(default_factory=dict)
