"""vnq.paper.approve: human approval gate (Circular 121, Art. 16(3)).

``ApproveStore`` persists each weekly batch as
``approve_list_<YYYYMMDD>.json`` and every decision as an append-only
``approvals.jsonl`` audit line (approver, UTC timestamp, payload hash,
status) — lines are never rewritten. ``render_approve_html`` (in
``_html``, re-exported here) builds a self-contained approve list, and
``serve_approve_ui`` serves it on 127.0.0.1 via the stdlib
``http.server``: ``GET /`` renders, ``POST /decide`` records a decision.
Any web page open in the same browser can post to 127.0.0.1, so a decision counts only
with the token printed into the served page, and only a localhost Host header is answered.
"""

import json
import secrets
from collections.abc import Sequence
from datetime import date, datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Any
from urllib.parse import parse_qs, urlsplit

from vnq.paper._html import render_approve_html
from vnq.paper._types import (
    ApprovalRecord,
    DecisionStatus,
    ProposedOrder,
    order_from_dict,
    order_payload_sha256,
    order_to_dict,
    payload_sha256,
)

_DECISIONS = ("approved", "rejected", "edited")


def _parse_ts(raw: str) -> datetime:
    text = str(raw)
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=timezone.utc)


class ApproveStore:
    """Batch files + append-only decision log under one state directory."""

    def __init__(self, state_dir: Path) -> None:
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self._orders: dict[str, ProposedOrder] = {}

    # -- batches -----------------------------------------------------------

    def _batch_path(self, batch_date: date) -> Path:
        return self.state_dir / f"approve_list_{batch_date:%Y%m%d}.json"

    def save_batch(self, batch_date: date, orders: Sequence[ProposedOrder]) -> Path:
        """Write ``approve_list_<YYYYMMDD>.json``; returns its path."""
        serialised = []
        for order in orders:
            if not order.payload_sha256:
                order.payload_sha256 = order_payload_sha256(order)
            self._orders[order.order_id] = order
            serialised.append(order_to_dict(order))
        path = self._batch_path(batch_date)
        payload = {
            "batch_date": batch_date.isoformat(),
            "created_utc": datetime.now(timezone.utc).isoformat(),
            "orders": serialised,
        }
        path.write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        return path

    def load_batch(self, batch_date: date) -> list[ProposedOrder]:
        """Orders saved for ``batch_date`` ([] when no batch was saved)."""
        path = self._batch_path(batch_date)
        if not path.is_file():
            return []
        data = json.loads(path.read_text(encoding="utf-8"))
        orders = [order_from_dict(o) for o in data.get("orders", [])]
        for order in orders:
            self._orders[order.order_id] = order
        return orders

    def _find_order(self, order_id: str) -> ProposedOrder | None:
        if order_id in self._orders:
            return self._orders[order_id]
        for path in sorted(self.state_dir.glob("approve_list_*.json"), reverse=True):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for raw in data.get("orders", []):
                if str(raw.get("order_id")) == order_id:
                    order = order_from_dict(raw)
                    self._orders[order_id] = order
                    return order
        return None

    # -- decisions -----------------------------------------------------------

    def _read_approvals(self) -> list[ApprovalRecord]:
        path = self.state_dir / "approvals.jsonl"
        if not path.is_file():
            return []
        records = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            records.append(
                ApprovalRecord(
                    order_id=str(row["order_id"]),
                    status=str(row["status"]),  # type: ignore[arg-type]
                    approver=str(row.get("approver", "")),
                    timestamp_utc=_parse_ts(str(row.get("timestamp_utc", ""))),
                    approved_shares=int(row.get("approved_shares", 0)),
                    approved_price_vnd=float(row.get("approved_price_vnd", 0.0)),
                    payload_sha256=str(row.get("payload_sha256", "")),
                    note=str(row.get("note", "")),
                )
            )
        return records

    def record_decision(
        self,
        order_id: str,
        status: DecisionStatus,
        approver: str,
        *,
        shares: int | None = None,
        price_vnd: float | None = None,
        note: str = "",
    ) -> ApprovalRecord:
        """Append one immutable decision (Circular 121 audit record).

        ``payload_sha256`` binds the *effective* approved payload: the
        canonical order hash with approved shares/price substituted, so
        an unedited approval hashes exactly like the proposed order and
        an edit hashes like the edited order. Rejections record
        ``approved_shares=0``. Edits must keep the 100-share board lot.
        """
        if status not in _DECISIONS:
            raise ValueError(f"status must be one of {_DECISIONS}, got {status!r}")
        approver = str(approver).strip()
        if not approver:
            raise ValueError("approver is required for every decision (Circular 121)")
        if shares is not None and (shares <= 0 or shares % 100 != 0):
            raise ValueError(
                f"edited shares must be a positive 100-share board lot, got {shares}"
            )
        if price_vnd is not None and price_vnd <= 0:
            raise ValueError(f"price_vnd must be > 0, got {price_vnd}")

        original = self._find_order(order_id)
        if shares is not None:
            approved_shares = int(shares)
        elif status == "rejected":
            approved_shares = 0
        elif original is not None:
            approved_shares = original.shares
        else:
            approved_shares = 0
        if price_vnd is not None:
            approved_price = float(price_vnd)
        elif original is not None:
            approved_price = float(original.limit_price_vnd)
        else:
            approved_price = 0.0

        if original is not None:
            digest = order_payload_sha256(
                original, shares=approved_shares, limit_price_vnd=approved_price
            )
        else:
            # No batch order on file: hash the decision payload itself.
            digest = payload_sha256(
                {
                    "order_id": order_id,
                    "status": status,
                    "approved_shares": approved_shares,
                    "approved_price_vnd": round(approved_price, 2),
                }
            )

        record = ApprovalRecord(
            order_id=order_id,
            status=status,
            approver=approver,
            timestamp_utc=datetime.now(timezone.utc),
            approved_shares=approved_shares,
            approved_price_vnd=approved_price,
            payload_sha256=digest,
            note=str(note),
        )
        with (self.state_dir / "approvals.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "order_id": record.order_id,
                        "status": record.status,
                        "approver": record.approver,
                        "timestamp_utc": record.timestamp_utc.isoformat(),
                        "approved_shares": record.approved_shares,
                        "approved_price_vnd": record.approved_price_vnd,
                        "payload_sha256": record.payload_sha256,
                        "note": record.note,
                    },
                    sort_keys=True,
                    ensure_ascii=False,
                )
                + "\n"
            )
        return record

    def latest_decisions(self, batch_date: date) -> dict[str, ApprovalRecord]:
        """Latest decision per order. When the batch file exists, only its
        orders are returned; otherwise every recorded order counts."""
        batch_path = self._batch_path(batch_date)
        allowed: set[str] | None = None
        if batch_path.is_file():
            data = json.loads(batch_path.read_text(encoding="utf-8"))
            allowed = {str(o.get("order_id")) for o in data.get("orders", [])}
        latest: dict[str, ApprovalRecord] = {}
        for record in self._read_approvals():
            if allowed is None or record.order_id in allowed:
                latest[record.order_id] = record
        return latest


# ---------------------------------------------------------------------------
# Stdlib HTTP server (binds 127.0.0.1 only)
# ---------------------------------------------------------------------------


def _ledger_nav_vnd(state_dir: Path) -> float:
    """Last marked NAV from nav.jsonl, else cash from state.json, else 0."""
    try:
        nav_rows = [
            line for line in (state_dir / "nav.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if nav_rows:
            return float(json.loads(nav_rows[-1])["total_nav_vnd"])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    try:
        state = json.loads((state_dir / "state.json").read_text(encoding="utf-8"))
        return float(state.get("cash_vnd", 0.0))
    except (OSError, ValueError, TypeError):
        return 0.0


def create_approve_server(
    state_dir: Path,
    batch_date: date,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    """Build (but do not start) the approve UI server. Localhost only."""
    if host not in ("127.0.0.1", "localhost"):
        raise ValueError(
            f"approve UI binds 127.0.0.1 only (localhost); got host={host!r}"
        )
    store = ApproveStore(Path(state_dir))
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def _local_host(self) -> bool:
            """False (and answered 403) when the browser was sent here under another site's name."""
            if self.headers.get("Host", "").rsplit(":", 1)[0] in ("127.0.0.1", "localhost"):
                return True
            self._send(403, "open this page as http://127.0.0.1")
            return False

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - stdlib name
            pass

        def _send(self, code: int, body: str, content_type: str = "text/plain; charset=utf-8",
                  extra: dict[str, str] | None = None) -> None:
            payload = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("X-Frame-Options", "DENY")  # no hidden frame to click through
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:
            if not self._local_host():
                return
            path = urlsplit(self.path).path
            if path == "/healthz":
                self._send(200, "ok")
                return
            if path != "/":
                self._send(404, "not found")
                return
            page = render_approve_html(
                store.load_batch(batch_date),
                store.latest_decisions(batch_date),
                batch_date=batch_date,
                ledger_nav_vnd=_ledger_nav_vnd(store.state_dir),
                token=token,
            )
            self._send(200, page, content_type="text/html; charset=utf-8")

        def do_POST(self) -> None:
            if not self._local_host():
                return
            if urlsplit(self.path).path != "/decide":
                self._send(404, "not found")
                return
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                self._send(400, "bad Content-Length")
                return
            form = parse_qs(self.rfile.read(max(length, 0)).decode("utf-8", "replace"))

            def first(name: str, default: str = "") -> str:
                values = form.get(name)
                return values[0] if values else default

            if not secrets.compare_digest(first("token").encode(), token.encode()):
                self._send(403, "reload the approve page and decide again")
                return
            status = first("status").strip()
            if status not in _DECISIONS:
                self._send(400, f"status must be one of {_DECISIONS}")
                return
            shares_raw, price_raw = first("shares").strip(), first("price_vnd").strip()
            try:
                shares = int(shares_raw) if shares_raw else None
                price = float(price_raw) if price_raw else None
                store.record_decision(
                    first("order_id").strip(),
                    status,  # type: ignore[arg-type]
                    first("approver").strip() or "web-ui",
                    shares=shares,
                    price_vnd=price,
                    note=first("note"),
                )
            except ValueError as exc:
                self._send(400, str(exc))
                return
            self._send(303, "", extra={"Location": "/"})

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    return server


def serve_approve_ui(
    state_dir: Path,
    batch_date: date,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
) -> ThreadingHTTPServer:
    """Start the approve UI in a background thread; returns the server.

    The caller owns the lifecycle: read the bound port from
    ``server.server_address[1]`` (``port=0`` picks an ephemeral port),
    then ``server.shutdown()`` + ``server.server_close()`` to stop.
    """
    server = create_approve_server(state_dir, batch_date, host=host, port=port)
    thread = Thread(
        target=server.serve_forever, name="vnq-approve-ui", daemon=True
    )
    thread.start()
    server._p6_thread = thread  # type: ignore[attr-defined]
    return server
