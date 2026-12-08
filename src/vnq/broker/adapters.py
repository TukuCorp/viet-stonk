"""Broker adapters: protocol, deterministic MockBroker, TCBS iFlash, SSI FastConnect.

Live adapters format JSON payloads over the injectable `Transport` seam and
never print or `repr` their credentials. Tests drive them with
`RecordedTransport`; no live network call is ever made in tests.
"""

import json
from collections.abc import Callable, Iterable, Mapping
from datetime import date, datetime, timezone
from typing import Protocol, runtime_checkable
from urllib.parse import urlencode

from vnq.broker._transport import DEFAULT_MAX_RPS, Transport, UrllibTransport
from vnq.broker._types import AccountSnapshot, BrokerFill, BrokerOrderAck, OrderRequest

TCBS_DEFAULT_BASE_URL = "https://openapi.tcbs.com.vn"
SSI_UAT_BASE_URL = "https://uat-fastconnect.ssi.com.vn"
SSI_LIVE_BASE_URL = "https://fastconnect.ssi.com.vn"


class BrokerError(RuntimeError):
    """Broker call failed (bad status, malformed payload, missing OTP, ...)."""


@runtime_checkable
class BrokerAdapter(Protocol):
    name: str

    def place_order(self, order: OrderRequest, otp: str | None = None) -> BrokerOrderAck: ...

    def cancel_order(self, broker_order_id: str) -> bool: ...

    def list_open_orders(self) -> list[BrokerOrderAck]: ...

    def list_fills(self, on: date) -> list[BrokerFill]: ...

    def account_snapshot(self) -> AccountSnapshot: ...


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _decode(body: bytes) -> object:
    try:
        return json.loads(body.decode("utf-8")) if body else {}
    except (ValueError, UnicodeDecodeError) as exc:
        raise BrokerError(f"broker returned non-JSON payload: {exc}") from exc


def _extract_list(data: object) -> list[Mapping[str, object]]:
    if isinstance(data, list):
        return [r for r in data if isinstance(r, Mapping)]
    if isinstance(data, Mapping):
        for key in ("data", "orders", "fills", "result", "items"):
            rows = data.get(key)
            if isinstance(rows, list):
                return [r for r in rows if isinstance(r, Mapping)]
    return []


def _as_int(value: object, default: int = 0) -> int:
    try:
        return int(float(value))  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _as_float(value: object, default: float = 0.0) -> float:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _pick(row: Mapping[str, object], *keys: str, default: object = "") -> object:
    for key in keys:
        if key in row and row[key] not in (None, ""):
            return row[key]
    return default


def _ack_from_row(broker: str, row: Mapping[str, object], order_id: str = "") -> BrokerOrderAck:
    broker_order_id = str(_pick(row, "brokerOrderId", "broker_order_id", "orderId", "id"))
    if not broker_order_id:
        raise BrokerError(f"{broker} response missing broker order id: {dict(row)!r}")
    return BrokerOrderAck(
        broker=broker,
        broker_order_id=broker_order_id,
        order_id=str(_pick(row, "clientOrderId", "order_id", default=order_id) or order_id),
        status=str(_pick(row, "status", default="SUBMITTED")),
        submitted_at_utc=_now(),
        raw_response=dict(row),
    )


def _ensure_ok(broker: str, status: int, body: bytes) -> Mapping[str, object]:
    data = _decode(body)
    if status < 200 or status >= 300:
        detail = ""
        if isinstance(data, Mapping):
            detail = str(data.get("message") or data.get("error") or "")
        raise BrokerError(f"{broker} request failed with HTTP {status}: {detail or body[:200]}")
    return data if isinstance(data, Mapping) else {"data": data}


def _fill_from_row(row: Mapping[str, object]) -> BrokerFill:
    return BrokerFill(
        broker_order_id=str(_pick(row, "brokerOrderId", "broker_order_id")),
        order_id=str(_pick(row, "clientOrderId", "orderId", "order_id")),
        ticker=str(_pick(row, "symbol", "ticker")),
        side=str(_pick(row, "side", default="BUY")),  # type: ignore[arg-type]
        filled_shares=_as_int(_pick(row, "filledQuantity", "filledShares", "quantity", "shares")),
        avg_price_vnd=_as_int(_pick(row, "avgPrice", "averagePrice", "price")),
        fee_vnd=_as_int(_pick(row, "fee", "feeVnd")),
        tax_vnd=_as_int(_pick(row, "tax", "taxVnd")),
        filled_at_utc=_now(),
    )


def _snapshot_from_row(data: Mapping[str, object]) -> AccountSnapshot:
    positions: dict[str, int] = {}
    raw = data.get("positions")
    if isinstance(raw, Mapping):
        positions = {str(k): _as_int(v) for k, v in raw.items()}
    elif isinstance(raw, Iterable) and not isinstance(raw, (str, bytes)):
        for row in raw:
            if isinstance(row, Mapping):
                ticker = str(_pick(row, "symbol", "ticker"))
                if ticker:
                    positions[ticker] = _as_int(_pick(row, "quantity", "shares", "volume"))
    open_ids = data.get("openOrderIds") or data.get("open_order_ids") or ()
    return AccountSnapshot(
        cash_vnd=_as_int(_pick(data, "cashVnd", "cash", "cash_vnd")),
        equity_vnd=_as_int(_pick(data, "equityVnd", "equity", "equity_vnd", "totalEquity")),
        daily_pnl_pct=_as_float(_pick(data, "dailyPnlPct", "daily_pnl_pct")),
        positions=positions,
        open_order_ids=(
            tuple(str(x) for x in open_ids)
            if isinstance(open_ids, Iterable) and not isinstance(open_ids, (str, bytes))
            else ()
        ),
    )


def _order_payload(account_no: str, order: OrderRequest) -> dict[str, object]:
    return {
        "accountNo": account_no,
        "orderId": order.order_id,
        "symbol": order.ticker,
        "side": order.side,
        "quantity": order.shares,
        "price": order.limit_price_vnd,
        "exchange": order.exchange,
        "orderType": "LO",
    }


class MockBroker:
    """Deterministic in-memory broker for E2E/integration tests (no network)."""

    name = "mock"

    def __init__(
        self,
        *,
        cash_vnd: int = 100_000_000,
        equity_vnd: int = 100_000_000,
        daily_pnl_pct: float = 0.0,
        positions: Mapping[str, int] | None = None,
        fee_rate: float = 0.0003,
        sale_tax_rate: float = 0.001,
        auto_fill: bool = False,
        name: str = "mock",
    ):
        self.name = name
        self.cash_vnd = cash_vnd
        self.equity_vnd = equity_vnd
        self.daily_pnl_pct = daily_pnl_pct
        self.positions: dict[str, int] = dict(positions or {})
        self.fee_rate = fee_rate
        self.sale_tax_rate = sale_tax_rate
        self.auto_fill = auto_fill
        self.placed_orders: list[OrderRequest] = []
        self._orders: dict[str, BrokerOrderAck] = {}
        self._requests: dict[str, OrderRequest] = {}
        self._fills: list[BrokerFill] = []
        self._counter = 0

    def place_order(self, order: OrderRequest, otp: str | None = None) -> BrokerOrderAck:
        self._counter += 1
        bid = f"MOCK-{self._counter}"
        ack = BrokerOrderAck(self.name, bid, order.order_id, "OPEN", _now(), {"brokerOrderId": bid})
        self._orders[bid] = ack
        self._requests[bid] = order
        self.placed_orders.append(order)
        if self.auto_fill:
            self.simulate_fill(bid)
            ack = self._orders[bid]
        return ack

    def simulate_fill(
        self,
        broker_order_id: str,
        *,
        filled_shares: int | None = None,
        avg_price_vnd: int | None = None,
        filled_at_utc: datetime | None = None,
    ) -> BrokerFill:
        order = self._requests[broker_order_id]
        shares = order.shares if filled_shares is None else filled_shares
        price = order.limit_price_vnd if avg_price_vnd is None else avg_price_vnd
        notional = shares * price
        fee = round(notional * self.fee_rate)
        tax = round(notional * self.sale_tax_rate) if order.side == "SELL" else 0
        fill = BrokerFill(
            broker_order_id, order.order_id, order.ticker, order.side,
            shares, price, fee, tax, filled_at_utc or _now(),
        )
        self._fills.append(fill)
        if order.side == "BUY":
            self.cash_vnd -= notional + fee
            self.positions[order.ticker] = self.positions.get(order.ticker, 0) + shares
        else:
            self.cash_vnd += notional - fee - tax
            self.positions[order.ticker] = self.positions.get(order.ticker, 0) - shares
        status = "FILLED" if shares >= order.shares else "PARTIALLY_FILLED"
        old = self._orders[broker_order_id]
        self._orders[broker_order_id] = BrokerOrderAck(
            self.name, broker_order_id, order.order_id, status, old.submitted_at_utc,
            {"brokerOrderId": broker_order_id, "status": status},
        )
        return fill

    def cancel_order(self, broker_order_id: str) -> bool:
        ack = self._orders.get(broker_order_id)
        if ack is None or ack.status in {"CANCELLED", "FILLED"}:
            return False
        self._orders[broker_order_id] = BrokerOrderAck(
            ack.broker, ack.broker_order_id, ack.order_id, "CANCELLED",
            ack.submitted_at_utc, {"brokerOrderId": broker_order_id, "status": "CANCELLED"},
        )
        return True

    def list_open_orders(self) -> list[BrokerOrderAck]:
        return [a for a in self._orders.values() if a.status in {"OPEN", "PARTIALLY_FILLED", "SUBMITTED"}]

    def list_fills(self, on: date) -> list[BrokerFill]:
        return [f for f in self._fills if f.filled_at_utc.date() == on]

    def account_snapshot(self) -> AccountSnapshot:
        return AccountSnapshot(
            self.cash_vnd, self.equity_vnd, self.daily_pnl_pct, dict(self.positions),
            tuple(a.broker_order_id for a in self.list_open_orders()),
        )

    def __repr__(self) -> str:
        return f"MockBroker(name={self.name!r}, orders={len(self._orders)})"


class _RestBroker:
    """Shared JSON-over-Transport plumbing for the live adapters."""

    name = "rest"
    account_no = ""
    base_url = ""
    transport: Transport

    def _headers(self, otp: str | None = None) -> dict[str, str]:
        return {"Content-Type": "application/json", "Accept": "application/json"}

    def _call(
        self, method: str, path: str, payload: Mapping[str, object] | None = None,
        otp: str | None = None,
    ) -> Mapping[str, object]:
        url = f"{self.base_url}{path}"
        body = json.dumps(dict(payload), sort_keys=True).encode("utf-8") if payload else None
        status, raw = self.transport.request(method, url, self._headers(otp), body)
        return _ensure_ok(self.name, status, raw)

    def cancel_order(self, broker_order_id: str) -> bool:
        self._call(
            "POST", f"/v1/order/{broker_order_id}/cancel",
            {"accountNo": self.account_no, "brokerOrderId": broker_order_id},
        )
        return True

    def list_open_orders(self) -> list[BrokerOrderAck]:
        data = self._call("GET", f"/v1/order?{urlencode({'accountNo': self.account_no, 'status': 'OPEN'})}")
        return [_ack_from_row(self.name, row) for row in _extract_list(data)]

    def list_fills(self, on: date) -> list[BrokerFill]:
        query = urlencode({"accountNo": self.account_no, "date": on.isoformat()})
        return [_fill_from_row(r) for r in _extract_list(self._call("GET", f"/v1/order/fill?{query}"))]

    def account_snapshot(self) -> AccountSnapshot:
        query = urlencode({"accountNo": self.account_no})
        return _snapshot_from_row(self._call("GET", f"/v1/account?{query}"))


class TcbsBroker(_RestBroker):
    """TCBS iFlash OpenAPI adapter (default transport capped at 8 req/s)."""

    name = "tcbs"

    def __init__(
        self, api_key: str, account_no: str, transport: Transport | None = None,
        base_url: str = TCBS_DEFAULT_BASE_URL,
    ):
        self._api_key = api_key
        self.account_no = account_no
        self.base_url = base_url.rstrip("/")
        self.transport: Transport = transport or UrllibTransport(max_rps=8.0)

    def _headers(self, otp: str | None = None) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def place_order(self, order: OrderRequest, otp: str | None = None) -> BrokerOrderAck:
        data = self._call("POST", "/v1/order", _order_payload(self.account_no, order))
        return _ack_from_row(self.name, data, order_id=order.order_id)

    def __repr__(self) -> str:
        return f"TcbsBroker(account_no=***{self.account_no[-4:]}, base_url={self.base_url!r})"


class SsiBroker(_RestBroker):
    """SSI FastConnect adapter. UAT by default; per-order PIN/OTP required."""

    name = "ssi"

    def __init__(
        self, consumer_id: str, consumer_secret: str, account_no: str, *, uat: bool = True,
        otp_provider: Callable[[OrderRequest], str] | None = None,
        transport: Transport | None = None, base_url: str | None = None,
    ):
        self._consumer_id = consumer_id
        self._consumer_secret = consumer_secret
        self.account_no = account_no
        self.uat = uat
        self.otp_provider = otp_provider
        self.base_url = (base_url or (SSI_UAT_BASE_URL if uat else SSI_LIVE_BASE_URL)).rstrip("/")
        self.transport: Transport = transport or UrllibTransport(max_rps=DEFAULT_MAX_RPS)

    def _headers(self, otp: str | None = None) -> dict[str, str]:
        headers = {
            "X-SSI-Consumer-Id": self._consumer_id,
            "X-SSI-Consumer-Secret": self._consumer_secret,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if otp:
            headers["X-SSI-OTP"] = otp
        return headers

    def _resolve_otp(self, order: OrderRequest, otp: str | None) -> str:
        effective = otp or (self.otp_provider(order) if self.otp_provider else None)
        if not effective:
            raise BrokerError("SSI requires a per-order PIN/OTP: pass otp= or configure otp_provider")
        return effective

    def place_order(self, order: OrderRequest, otp: str | None = None) -> BrokerOrderAck:
        effective = self._resolve_otp(order, otp)
        payload = _order_payload(self.account_no, order)
        payload["otp"] = effective
        payload["clientOrderId"] = order.order_id
        data = self._call("POST", "/v1/order", payload, otp=effective)
        return _ack_from_row(self.name, data, order_id=order.order_id)

    def __repr__(self) -> str:
        return (
            f"SsiBroker(consumer_id={self._consumer_id!r}, "
            f"account_no=***{self.account_no[-4:]}, uat={self.uat}, base_url={self.base_url!r})"
        )
