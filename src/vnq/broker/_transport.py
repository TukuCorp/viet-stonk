"""HTTP transport seam for broker adapters: stdlib urllib only.

`httpx`/`requests` are forbidden outside `vnq.sources._http` (import-linter),
so live broker calls go through `urllib.request` behind the injectable
`Transport` protocol. Tests inject `RecordedTransport` instead: no network.
"""

import threading
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Protocol, runtime_checkable

DEFAULT_MAX_RPS = 8.0  # safely under TCBS iFlash's < 10 req/s guidance


class TransportError(RuntimeError):
    """Network-level transport failure (DNS, connect, timeout, ...)."""


@runtime_checkable
class Transport(Protocol):
    """One HTTP round-trip: returns (status_code, body_bytes)."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout: float = 10.0,
    ) -> tuple[int, bytes]: ...


class UrllibTransport:
    """`urllib.request` transport with a simple minimum-interval rate limiter."""

    def __init__(self, max_rps: float = DEFAULT_MAX_RPS):
        if max_rps <= 0:
            raise ValueError("max_rps must be positive")
        self.max_rps = float(max_rps)
        self._min_interval = 1.0 / self.max_rps
        self._lock = threading.Lock()
        self._last_call_at = 0.0

    def _throttle(self) -> None:
        with self._lock:
            now = time.monotonic()
            wait = (self._last_call_at + self._min_interval) - now
            if wait > 0:
                time.sleep(wait)
                now = time.monotonic()
            self._last_call_at = now

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout: float = 10.0,
    ) -> tuple[int, bytes]:
        self._throttle()
        req = urllib.request.Request(
            url, data=body, headers=dict(headers), method=method.upper()
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return int(resp.status), resp.read()
        except urllib.error.HTTPError as exc:  # non-2xx: surface status+body, no raise
            return int(exc.code), exc.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise TransportError(f"transport failed for {method.upper()} {url}: {exc}") from exc

    def __repr__(self) -> str:
        return f"UrllibTransport(max_rps={self.max_rps})"


@dataclass(frozen=True)
class RecordedRequest:
    """One outbound request captured by RecordedTransport."""

    method: str
    url: str
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes | None = None


class RecordedTransport:
    """In-memory test double: records requests, replays scripted responses.

    Responses are consumed in order; once the queue is empty `default` is
    returned (tests assert on `requests`, so unexpected calls stay visible).
    """

    def __init__(
        self,
        responses: Iterable[tuple[int, bytes]] | None = None,
        default: tuple[int, bytes] = (200, b"{}"),
        handler: Callable[[str, str, Mapping[str, str], bytes | None], tuple[int, bytes]]
        | None = None,
    ):
        self._queue: list[tuple[int, bytes]] = list(responses or [])
        self.default = default
        self.handler = handler
        self.requests: list[RecordedRequest] = []

    @property
    def responses(self) -> list[tuple[int, bytes]]:
        return self._queue

    @responses.setter
    def responses(self, value: Iterable[tuple[int, bytes]]) -> None:
        self._queue = list(value)

    @property
    def calls(self) -> list[RecordedRequest]:
        return self.requests

    @property
    def recorded(self) -> list[RecordedRequest]:
        return self.requests

    def add_response(self, status: int, body: bytes) -> None:
        self._queue.append((status, body))

    enqueue = add_response
    push = add_response

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout: float = 10.0,
    ) -> tuple[int, bytes]:
        self.requests.append(
            RecordedRequest(method=method, url=url, headers=dict(headers), body=body)
        )
        if self.handler is not None:
            return self.handler(method, url, headers, body)
        if self._queue:
            return self._queue.pop(0)
        return self.default
