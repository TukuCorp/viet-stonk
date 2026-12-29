"""P7 broker tests: risk guard, kill switch, executor, adapters, reconciliation, G2 gate."""

import json
from datetime import date, datetime, timezone

import pytest

from vnq.broker import (
    AccountSnapshot,
    ApprovalProof,
    BrokerError,
    G2Gate,
    KillSwitch,
    LiveNotArmedError,
    MockBroker,
    OrderRequest,
    RecordedTransport,
    RiskGuard,
    RiskLimits,
    RiskViolationError,
    SafeExecutor,
    SsiBroker,
    TcbsBroker,
    UrllibTransport,
    order_payload_sha256,
    reconcile_daily,
)

NOW = datetime(2026, 12, 8, 2, 0, tzinfo=timezone.utc)
TODAY = date(2026, 12, 8)


def make_order(**kw):
    base = {
        "order_id": "ord-1",
        "ticker": "E1VFVN30",
        "side": "BUY",
        "shares": 1000,
        "limit_price_vnd": 10_000,
    }
    base.update(kw)
    return OrderRequest(**base)


def approval_for(order, approver="approver@example.com"):
    return ApprovalProof(
        order_id=order.order_id,
        approver=approver,
        timestamp_utc=NOW,
        payload_sha256=order_payload_sha256(order),
    )


def g2_limits(**kw):
    base = {
        "allowed_tickers": ("E1VFVN30", "FUEVFVND"),
        "max_order_notional_vnd": 20_000_000,
        "max_position_weight": 0.25,
        "daily_loss_cap_pct": 1.0,
        "lot_size": 100,
    }
    base.update(kw)
    return RiskLimits(**base)


def account(**kw):
    base = {
        "cash_vnd": 100_000_000,
        "equity_vnd": 100_000_000,
        "daily_pnl_pct": 0.0,
        "positions": {},
        "open_order_ids": (),
    }
    base.update(kw)
    return AccountSnapshot(**base)


def guard(tmp_path, limits=None):
    return RiskGuard(limits or g2_limits(), KillSwitch(tmp_path / "kill_switch.flag"))


# --- types / hashing -------------------------------------------------------


def test_order_payload_sha256_binds_core_fields():
    order = make_order()
    digest = order_payload_sha256(order)
    assert digest == order_payload_sha256(make_order())
    assert len(digest) == 64
    assert digest != order_payload_sha256(make_order(shares=1100))
    assert digest != order_payload_sha256(make_order(limit_price_vnd=10_100))
    assert digest != order_payload_sha256(make_order(side="SELL"))


def test_g2_default_limits():
    limits = RiskLimits.g2_defaults() if hasattr(RiskLimits, "g2_defaults") else RiskLimits()
    assert limits.allowed_tickers == ("E1VFVN30", "FUEVFVND")
    assert limits.max_order_notional_vnd == 20_000_000
    assert limits.daily_loss_cap_pct == 1.0
    assert limits.lot_size == 100


# --- RiskGuard -------------------------------------------------------------


def test_risk_guard_accepts_valid_g2_order(tmp_path):
    order = make_order()
    guard(tmp_path).validate(order, approval_for(order), account())  # no raise


def test_risk_guard_rejects_missing_approval(tmp_path):
    with pytest.raises(RiskViolationError, match="approval"):
        guard(tmp_path).validate(make_order(), None, account())


def test_risk_guard_rejects_wrong_order_approval(tmp_path):
    order = make_order()
    bad = ApprovalProof(
        order_id="ord-other", approver="a", timestamp_utc=NOW, payload_sha256="x" * 64
    )
    with pytest.raises(RiskViolationError, match="approval"):
        guard(tmp_path).validate(order, bad, account())


def test_risk_guard_rejects_tampered_order_hash(tmp_path):
    order = make_order()
    proof = approval_for(order)
    tampered = make_order(shares=2000)  # changed after approval
    with pytest.raises(RiskViolationError, match="payload|hash|approval"):
        guard(tmp_path).validate(tampered, proof, account())


def test_risk_guard_rejects_non_etf_ticker(tmp_path):
    order = make_order(ticker="HPG")
    with pytest.raises(RiskViolationError, match="allowed|ticker"):
        guard(tmp_path).validate(order, approval_for(order), account())


def test_risk_guard_rejects_odd_lot(tmp_path):
    order = make_order(shares=50)
    with pytest.raises(RiskViolationError, match="lot"):
        guard(tmp_path).validate(order, approval_for(order), account())


def test_risk_guard_rejects_zero_shares(tmp_path):
    order = make_order(shares=0)
    with pytest.raises(RiskViolationError, match="shares|lot"):
        guard(tmp_path).validate(order, approval_for(order), account())


def test_risk_guard_rejects_notional_over_cap(tmp_path):
    order = make_order(shares=10_000)  # VND 100m > 20m
    with pytest.raises(RiskViolationError, match="notional"):
        guard(tmp_path).validate(order, approval_for(order), account())


def test_risk_guard_rejects_daily_loss_cap(tmp_path):
    order = make_order()
    with pytest.raises(RiskViolationError, match="daily.*loss|loss cap"):
        guard(tmp_path).validate(order, approval_for(order), account(daily_pnl_pct=-1.0))


def test_risk_guard_rejects_when_kill_switch_engaged(tmp_path):
    ks = KillSwitch(tmp_path / "kill_switch.flag")
    ks.engage("operator halt")
    order = make_order()
    with pytest.raises(RiskViolationError, match="kill"):
        RiskGuard(g2_limits(), ks).validate(order, approval_for(order), account())


def test_risk_guard_rejects_projected_weight_over_cap(tmp_path):
    order = make_order(shares=1000)  # VND 10m on VND 20m equity = 50% > 25%
    with pytest.raises(RiskViolationError, match="weight|position"):
        guard(tmp_path).validate(
            order, approval_for(order), account(cash_vnd=20_000_000, equity_vnd=20_000_000)
        )


# --- KillSwitch ------------------------------------------------------------


def test_kill_switch_engage_reset_and_append_only_log(tmp_path):
    ks = KillSwitch(tmp_path / "kill_switch.flag")
    assert ks.is_halted() is False
    ks.engage("test halt")
    assert ks.is_halted() is True
    ks.reset("tah")
    assert ks.is_halted() is False
    lines = (tmp_path / "kill_switch.jsonl").read_text(encoding="utf-8").splitlines()
    events = [json.loads(line) for line in lines]
    assert [e["event"] for e in events] == ["ENGAGED", "RESET"]
    assert events[0]["reason"] == "test halt"
    assert events[1]["operator"] == "tah"


def test_emergency_halt_cancels_all_open_mock_orders(tmp_path):
    broker = MockBroker()
    a = broker.place_order(make_order(order_id="o1"))
    b = broker.place_order(make_order(order_id="o2"))
    ks = KillSwitch(tmp_path / "kill_switch.flag")
    cancelled = ks.emergency_halt(broker, "panic")
    assert set(cancelled) == {a.broker_order_id, b.broker_order_id}
    assert ks.is_halted() is True
    assert broker.list_open_orders() == []


# --- MockBroker ------------------------------------------------------------


def test_mock_broker_place_cancel_fills_snapshot():
    broker = MockBroker()
    ack = broker.place_order(make_order())
    assert ack.broker_order_id
    assert [o.broker_order_id for o in broker.list_open_orders()] == [ack.broker_order_id]
    broker.simulate_fill(ack.broker_order_id, filled_at_utc=NOW)
    fills = broker.list_fills(TODAY)
    assert len(fills) == 1 and fills[0].order_id == "ord-1"
    assert broker.list_fills(date(2026, 12, 7)) == []
    snap = broker.account_snapshot()
    assert snap.open_order_ids == ()  # fully filled, no longer open
    assert broker.cancel_order("nope") is False


# --- SafeExecutor ----------------------------------------------------------


def test_executor_dry_run_never_calls_place_order(tmp_path):
    broker = MockBroker()
    order = make_order()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=True)
    ack = executor.submit(order, approval_for(order), env={})
    assert ack.status == "DRY_RUN"
    assert broker.placed_orders == []
    assert broker.list_open_orders() == []
    records = [
        json.loads(line)
        for line in (tmp_path / "audit" / "live_audit.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert records[0]["event"] == "DRY_RUN"
    assert records[0]["order_id"] == "ord-1"


def test_executor_live_fails_closed_without_armed(tmp_path):
    broker = MockBroker()
    order = make_order()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    with pytest.raises(LiveNotArmedError):
        executor.submit(order, approval_for(order), env={})
    assert broker.placed_orders == []


def test_executor_live_submits_and_writes_circular121_audit(tmp_path):
    broker = MockBroker()
    order = make_order()
    proof = approval_for(order)
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    ack = executor.submit(order, proof, env={"LIVE_TRADING_ARMED": "1"})
    assert ack.status != "DRY_RUN"
    assert len(broker.placed_orders) == 1
    records = [
        json.loads(line)
        for line in (tmp_path / "audit" / "live_audit.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    rec = records[-1]
    assert rec["approver"] == proof.approver
    assert rec["approval_timestamp_utc"] == proof.timestamp_utc.isoformat()
    assert rec["payload_sha256"] == order_payload_sha256(order)
    assert rec["broker_order_id"] == ack.broker_order_id
    assert rec["status"] == ack.status


def test_executor_live_rejected_approval_never_submits(tmp_path):
    broker = MockBroker()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    with pytest.raises(RiskViolationError):
        executor.submit(make_order(), None, env={"LIVE_TRADING_ARMED": "1"})
    assert broker.placed_orders == []


# --- Transport -------------------------------------------------------------


def test_recorded_transport_records_and_replays(tmp_path):
    transport = RecordedTransport(responses=[(200, b'{"ok": true}')])
    status, body = transport.request("POST", "https://x.test/y", {"A": "1"}, b"hi")
    assert status == 200 and body == b'{"ok": true}'
    assert transport.requests[0].method == "POST"
    assert transport.requests[0].body == b"hi"
    # queue exhausted -> documented default, still recorded
    status2, _ = transport.request("GET", "https://x.test/z", {})
    assert status2 == 200
    assert len(transport.requests) == 2


def test_urllib_transport_construction_and_rate_limit_config():
    transport = UrllibTransport(max_rps=8.0)
    assert transport.max_rps == 8.0


# --- TCBS adapter ----------------------------------------------------------

TCBS_KEY = "tcbs-secret-key-12345"


def _tcbs(responses):
    transport = RecordedTransport(responses=responses)
    broker = TcbsBroker(api_key=TCBS_KEY, account_no="0123456789", transport=transport)
    return broker, transport


def test_tcbs_place_order_formatting_and_secret_hygiene():
    broker, transport = _tcbs([(200, b'{"brokerOrderId": "TCBS-9", "status": "OPEN"}')])
    order = make_order()
    ack = broker.place_order(order)
    assert ack.broker == "tcbs"
    assert ack.broker_order_id == "TCBS-9"
    assert ack.order_id == "ord-1"
    req = transport.requests[0]
    assert req.method == "POST"
    assert req.url.startswith("https://openapi.tcbs.com.vn")
    payload = json.loads(req.body.decode("utf-8"))
    assert payload["accountNo"] == "0123456789"
    assert payload["symbol"] == "E1VFVN30"
    assert payload["quantity"] == 1000
    assert payload["side"] == "BUY"
    assert TCBS_KEY not in repr(broker)
    assert TCBS_KEY not in json.dumps(dict(ack.raw_response))


def test_tcbs_cancel_account_and_open_orders():
    broker, transport = _tcbs(
        [
            (200, b'{"brokerOrderId": "TCBS-9", "status": "CANCELLED"}'),
            (200, b'[{"brokerOrderId": "TCBS-10", "orderId": "ord-2", "status": "OPEN"}]'),
            (200, b'{"cashVnd": 50000000, "equityVnd": 90000000, "dailyPnlPct": 0.5, '
            b'"positions": [{"symbol": "E1VFVN30", "quantity": 2000}]}'),
        ]
    )
    assert broker.cancel_order("TCBS-9") is True
    opens = broker.list_open_orders()
    assert [o.broker_order_id for o in opens] == ["TCBS-10"]
    snap = broker.account_snapshot()
    assert snap.cash_vnd == 50_000_000
    assert snap.equity_vnd == 90_000_000
    assert snap.daily_pnl_pct == 0.5
    assert snap.positions["E1VFVN30"] == 2000
    assert TCBS_KEY not in repr(broker)


def test_tcbs_http_error_does_not_leak_key():
    broker, _ = _tcbs([(500, b'{"error": "boom"}')])
    with pytest.raises(BrokerError) as exc:
        broker.place_order(make_order())
    assert TCBS_KEY not in str(exc.value)


# --- SSI adapter -----------------------------------------------------------

SSI_SECRET = "ssi-secret-67890"


def _ssi(responses, **kw):
    transport = RecordedTransport(responses=responses)
    broker = SsiBroker(
        consumer_id="cons-1",
        consumer_secret=SSI_SECRET,
        account_no="0123456789",
        transport=transport,
        **kw,
    )
    return broker, transport


def test_ssi_requires_otp():
    broker, transport = _ssi([(200, b'{}')])
    with pytest.raises(BrokerError, match="OTP|PIN"):
        broker.place_order(make_order(), otp=None)
    assert transport.requests == []


def test_ssi_place_order_with_explicit_otp_defaults_to_uat():
    broker, transport = _ssi([(200, b'{"brokerOrderId": "SSI-7", "status": "OPEN"}')])
    ack = broker.place_order(make_order(), otp="123456")
    assert ack.broker_order_id == "SSI-7"
    req = transport.requests[0]
    assert "uat" in req.url
    payload = json.loads(req.body.decode("utf-8"))
    assert payload["symbol"] == "E1VFVN30"
    assert payload.get("otp") == "123456" or req.headers.get("X-SSI-OTP") == "123456"
    assert SSI_SECRET not in repr(broker)


def test_ssi_place_order_with_otp_provider():
    seen = []

    def provider(order):
        seen.append(order.order_id)
        return "654321"

    broker, _ = _ssi([(200, b'{"brokerOrderId": "SSI-8", "status": "OPEN"}')], otp_provider=provider)
    ack = broker.place_order(make_order())
    assert ack.broker_order_id == "SSI-8"
    assert seen == ["ord-1"]


# --- Reconciliation --------------------------------------------------------


def test_reconcile_daily_matched_and_ok(tmp_path):
    broker = MockBroker()
    order = make_order()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    ack = executor.submit(order, approval_for(order), env={"LIVE_TRADING_ARMED": "1"})
    broker.simulate_fill(ack.broker_order_id, filled_at_utc=NOW)
    report = reconcile_daily(tmp_path / "audit", broker, TODAY)
    assert report.ok is True
    assert "ord-1" in report.matched
    assert report.unexpected_broker_orders == ()
    assert report.unmatched_approvals == ()
    assert report.reconcile_date == TODAY


def test_reconcile_daily_flags_unexpected_unapproved_broker_order(tmp_path):
    broker = MockBroker()
    order = make_order()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    ack = executor.submit(order, approval_for(order), env={"LIVE_TRADING_ARMED": "1"})
    rogue = broker.place_order(make_order(order_id="rogue-1"))  # bypasses executor/audit
    report = reconcile_daily(tmp_path / "audit", broker, TODAY)
    assert report.ok is False
    assert rogue.broker_order_id in report.unexpected_broker_orders
    assert ack.broker_order_id not in report.unexpected_broker_orders


def test_reconcile_daily_flags_unmatched_approval(tmp_path):
    broker = MockBroker()
    order = make_order()
    executor = SafeExecutor(broker, guard(tmp_path), tmp_path / "audit", dry_run=False)
    executor.submit(order, approval_for(order), env={"LIVE_TRADING_ARMED": "1"})
    fresh = MockBroker()  # broker knows nothing of the audited order
    report = reconcile_daily(tmp_path / "audit", fresh, TODAY)
    assert report.ok is False
    assert "ord-1" in report.unmatched_approvals


# --- G2 readiness gate -----------------------------------------------------


def _lawyer(tmp_path):
    path = tmp_path / "lawyer_signoff.txt"
    path.write_text("signed off", encoding="utf-8")
    return path


def _gate_kwargs(tmp_path, **over):
    kw = {
        "broker_name": "tcbs",
        "env": {"LIVE_TRADING_ARMED": "1", "TCBS_API_KEY": "k"},
        "state_dir": tmp_path,
        "g1_paper_months": 6,
        "lawyer_signoff_path": _lawyer(tmp_path),
    }
    kw.update(over)
    return kw


def _check(report, name):
    return dict((n, ok) for n, ok, _ in report.checks)[name]


def test_g2_gate_callable_on_class_and_instance(tmp_path):
    kwargs = _gate_kwargs(tmp_path)
    assert G2Gate.check_readiness(**kwargs).ready is True
    assert G2Gate().check_readiness(**kwargs).ready is True


def test_recorded_transport_handler_mode():
    transport = RecordedTransport(
        handler=lambda method, url, headers, body: (201, b'{"brokerOrderId": "H-1"}')
    )
    broker = TcbsBroker(api_key="k", account_no="1", transport=transport)
    assert broker.place_order(make_order()).broker_order_id == "H-1"
    assert transport.calls == transport.requests


def test_g2_gate_passes_when_all_prerequisites_met(tmp_path):
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path))
    assert report.ready is True
    assert all(ok for _, ok, _ in report.checks)


def test_g2_gate_ssi_passes_with_otp_configured(tmp_path):
    env = {
        "LIVE_TRADING_ARMED": "1",
        "SSI_CONSUMER_ID": "cid",
        "SSI_CONSUMER_SECRET": "csecret",
        "SSI_OTP_PROVIDER": "totp-device-1",
    }
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, broker_name="ssi", env=env))
    assert report.ready is True


def test_g2_gate_fails_closed_without_armed_flag(tmp_path):
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, env={"TCBS_API_KEY": "k"}))
    assert report.ready is False
    assert _check(report, "live_trading_armed") is False


def test_g2_gate_fails_without_credentials_and_does_not_leak(tmp_path):
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, env={"LIVE_TRADING_ARMED": "1"}))
    assert report.ready is False
    assert _check(report, "broker_credentials") is False


def test_g2_gate_fails_for_ssi_without_otp(tmp_path):
    env = {"LIVE_TRADING_ARMED": "1", "SSI_CONSUMER_ID": "c", "SSI_CONSUMER_SECRET": "s"}
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, broker_name="ssi", env=env))
    assert report.ready is False
    assert _check(report, "otp_configured") is False
    assert "csecret" not in str(report)


def test_g2_gate_fails_without_lawyer_signoff(tmp_path):
    missing = tmp_path / "nope.txt"
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, lawyer_signoff_path=missing))
    assert report.ready is False
    assert _check(report, "lawyer_signoff") is False
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    report2 = G2Gate().check_readiness(**_gate_kwargs(tmp_path, lawyer_signoff_path=empty))
    assert report2.ready is False


def test_g2_gate_fails_with_short_g1_soak(tmp_path):
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, g1_paper_months=3))
    assert report.ready is False
    assert _check(report, "g1_paper_soak") is False


def test_g2_gate_fails_when_kill_switch_engaged(tmp_path):
    KillSwitch(tmp_path / "kill_switch.flag").engage("halted")
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path))
    assert report.ready is False
    assert _check(report, "kill_switch_not_engaged") is False


def test_g2_gate_does_not_leak_credential_values(tmp_path):
    env = {"LIVE_TRADING_ARMED": "1", "TCBS_API_KEY": "super-secret-value"}
    report = G2Gate().check_readiness(**_gate_kwargs(tmp_path, env=env))
    assert "super-secret-value" not in str(report)
    assert report.ready is True
