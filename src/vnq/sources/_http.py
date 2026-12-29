"""The single HTTP seam for all sources (the only module allowed to import httpx).

Two adapters: `live_fetch` over the network, and `RecordedFetcher` serving checked-in
golden fixtures from tests/golden/<source>/ for tests and offline runs.
"""

import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

from vnq.sources._types import NotFound, Raw, Request

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126 Safari/537.36"
)


def live_fetch(req: Request, *, timeout: float = 30.0, retries: int = 2) -> Raw:
    """Fetch one Request over the network with retries. Raises NotFound at once on a 404."""
    headers = {"User-Agent": USER_AGENT, "Accept-Language": "vi,en;q=0.8", **dict(req.headers)}
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with httpx.Client(timeout=timeout, headers=headers, follow_redirects=True) as client:
                resp = client.request(
                    req.method,
                    req.url,
                    content=req.body if req.method.upper() != "GET" else None,
                    params=dict(req.params) if req.params else None,
                )
                if resp.status_code == 404:  # retrying cannot help
                    raise NotFound(f"404 Not Found: {req.url}")
                resp.raise_for_status()
            return Raw(
                source=req.source,
                url=req.url,
                content=resp.content,
                fetched_at=datetime.now(timezone.utc),
                status=resp.status_code,
                meta=dict(req.meta),
            )
        except httpx.HTTPError as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f"live_fetch failed for {req.url} after {retries + 1} attempts: {last_error}")


class RecordedFetcher:
    """Serves golden fixtures: fixtures_root/<req.source>/<req.fixture>."""

    def __init__(self, fixtures_root: Path, fetched_at: datetime | None = None):
        self.fixtures_root = Path(fixtures_root)
        self.fetched_at = fetched_at

    def __call__(self, req: Request) -> Raw:
        if not req.fixture:
            raise ValueError(f"request for {req.source} has no fixture name (plan() must set it)")
        path = self.fixtures_root / req.source / req.fixture
        if not path.is_file():
            raise FileNotFoundError(f"no golden fixture at {path}")
        return Raw(
            source=req.source,
            url=req.url,
            content=path.read_bytes(),
            fetched_at=self.fetched_at or datetime.now(timezone.utc),
            status=200,
            meta=dict(req.meta),
        )
