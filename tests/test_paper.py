"""P6 tests: paper ledger (T+2, lots, costs), proposals, approve-list UI, G1 health.

All tests use synthetic / in-sample data on ``tmp_path`` only (DEC-007):
no wall-clock market data and no backtest window is touched.
"""

import http.client
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd
import pytest

from vnq.market import Market
from vnq.paper import (
    ApproveStore,
    PaperLedger,
    ProposedOrder,
   check_g1_health,
    propose_orders,
    render_approve_html,
    serve_approve_ui,
)
from vnq.paper.proposals import order_payload_sha256
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
TUE = date(2024, 1, 2)  # Tuesday
WED = date(2024, 1, 3)
THU = date(2024, 1, 4)  # T+2 business days after TUE
FRI = date(2024, 1, 5)
MON = date(2024, 1, 8)
TUE2 = date(2024, 1, 9)  # T+2 business days after FRI
TICKER = "E1VFVN30"
PRICE = 10_000.0


def _order(
    order_id: str = "ORD1",
    *,
    ticker: str = TICKER,
    side: str = "BUY",
    shares: int = 1000,
    price: float = PRICE,
    on: date = TUE,
) -> ProposedOrder:
    notional = shares * price
    return ProposedOrder(
        order_id=order_id,
        trade_date=on,
        ticker=ticker,
        side=side,  # type: ignore[arg-type]
        shares=shares,
        limit_price_vnd=price,
        est_notional_vnd=notional,
        est_fee_vnd=notional * 0.0015,
        reason="test order",
        band_low=price * 0.93,
        band_high=price * 1.07,
        adtv_pct=0.5,
    )


def _buy(ledger: PaperLedger, shares: int = 1000, price: float = PRICE, on: date = TUE):
    return ledger.apply_fill(_order(shares=shares, price=price, on=on), price, on)


# ---------------------------------------------------------------------------
# PaperLedger: T+2 settlement, lots, locked limit, costs, dividends
# ---------------------------------------------------------------------------


def test_buy_settles_t_plus_2_and_cannot_sell_t_plus_1(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger)
    assert ledger.positions[TICKER].total_shares == 1000
    assert ledger.positions[TICKER].settled_shares == 0

    ledger.settle(WED)  # T+1: still unsettled
    assert ledger.positions[TICKER].settled_shares == 0
    sell = _order("SELL1", side="SELL", on=WED)
    with pytest.raises(ValueError, match="settled"):
        ledger.apply_fill(sell, PRICE, WED)

    ledger.settle(THU)  # T+2: matures
    assert ledger.positions[TICKER].settled_shares == 1000
    fill = ledger.apply_fill(_order("SELL2", side="SELL", on=THU), PRICE, THU)
    assert fill.side == "SELL"
    assert ledger.positions[TICKER].total_shares == 0


def test_weekend_settlement_skips_weekend(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger, on=FRI)
    ledger.settle(MON)  # T+1 business day
    assert ledger.positions[TICKER].settled_shares == 0
    ledger.settle(TUE2)  # T+2 business day
    assert ledger.positions[TICKER].settled_shares == 1000


def test_board_lot_enforced(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    with pytest.raises(ValueError, match="board lot|100"):
        _buy(ledger, shares=150)
    assert TICKER not in ledger.positions

    _buy(ledger, shares=200)
    ledger.settle(THU)
    with pytest.raises(ValueError, match="board lot|100"):
        ledger.apply_fill(_order("S", side="SELL", shares=150, on=THU), PRICE, THU)


def test_locked_limit_rejected_and_logged_unfillable(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    with pytest.raises(ValueError, match="locked"):
        ledger.apply_fill(_order(), PRICE, TUE, locked_limit=True)
    assert TICKER not in ledger.positions
    assert ledger.unfillable_count == 1
    lines = (tmp_path / "paper" / "incidents.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert "locked" in lines[0]


def test_out_of_band_fill_rejected(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    with pytest.raises(ValueError, match="band"):
        ledger.apply_fill(_order(), 11_000.0, TUE, prev_close=10_000.0, band_limit=0.07)
    assert ledger.unfillable_count == 1


def test_sell_exceeding_settled_refused(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger, shares=1000)
    ledger.settle(THU)
    with pytest.raises(ValueError, match="settled"):
        ledger.apply_fill(_order("S", side="SELL", shares=2000, on=THU), PRICE, THU)
    assert ledger.positions[TICKER].total_shares == 1000


def test_insufficient_cash_buy_refused(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper", initial_cash_vnd=1_000_000.0)
    with pytest.raises(ValueError, match="cash"):
        _buy(ledger, shares=1000)  # 10m notional >> 1m cash
    assert ledger.unfillable_count == 1


def test_ssi_costs_sale_tax_and_sell_settlement(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper", cost_name="ssi")
    fill = _buy(ledger)
    assert fill.fee_vnd == pytest.approx(10_000_000 * 0.0015)
    assert fill.tax_vnd == 0.0
    assert ledger.cash_vnd == pytest.approx(20_000_000 - 10_000_000 - 15_000)

    ledger.settle(THU)
    sell = ledger.apply_fill(_order("S", side="SELL", on=THU), PRICE, THU)
    assert sell.fee_vnd == pytest.approx(10_000_000 * 0.0015)
    assert sell.tax_vnd == pytest.approx(10_000_000 * 0.0010)  # 0.1% sale tax
    # Sell cash is pending until T+2 (Mon 2024-01-08): cash unchanged today.
    assert ledger.cash_vnd == pytest.approx(9_985_000)
    ledger.settle(MON)
    # 20m - buy 10,015,000 - sell fee/tax 25,000 + sell 10m.
    assert ledger.cash_vnd == pytest.approx(19_960_000)


@pytest.mark.parametrize(
    "cost_name,rate",
    [("ssi", 0.0015), ("tcbs", 0.0003), ("retail", 0.0025)],
)
def test_cost_presets_charge_per_side_commission(
    tmp_path: Path, cost_name: str, rate: float
) -> None:
    ledger = PaperLedger(tmp_path / "paper", cost_name=cost_name)
    fill = _buy(ledger)
    assert fill.fee_vnd == pytest.approx(10_000_000 * rate)


def test_cash_dividend_applies_5pct_tax(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper", cost_name="ssi")
    _buy(ledger)
    ledger.settle(THU)
    net = ledger.apply_cash_dividend(TICKER, 1_000.0, THU)
    # Gross 1000/sh * 1000sh = 1,000,000; net after 5% tax = 950,000.
    assert net == pytest.approx(950_000)
    assert ledger.cash_vnd == pytest.approx(9_985_000 + 950_000)


def test_persistence_reload_from_state_dir(tmp_path: Path) -> None:
    state = tmp_path / "paper"
    ledger = PaperLedger(state)
    _buy(ledger)  # leaves a pending T+2 settlement
    snap = ledger.mark_to_market(TUE, {TICKER: PRICE})
    assert snap.total_nav_vnd == pytest.approx(19_985_000)

    reloaded = PaperLedger(state)
    assert reloaded.cash_vnd == pytest.approx(ledger.cash_vnd)
    assert reloaded.positions[TICKER].total_shares == 1000
    assert reloaded.positions[TICKER].settled_shares == 0
    assert len(reloaded.pending_settlements) == 1
    assert len(reloaded.fills) == 1
    assert len(reloaded.nav_history) == 1

    reloaded.settle(THU)
    assert reloaded.positions[TICKER].settled_shares == 1000
    assert (state / "state.json").is_file()
    assert (state / "fills.jsonl").is_file()
    assert (state / "nav.jsonl").is_file()


def test_mark_to_market_drawdown_and_monthly_report(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger)
    ledger.settle(THU)
    jan = ledger.mark_to_market(date(2024, 1, 31), {TICKER: PRICE})
    assert jan.equity_vnd == pytest.approx(10_000_000)
    assert jan.total_nav_vnd == pytest.approx(19_985_000)
    assert jan.drawdown == pytest.approx(19_985_000 / 20_000_000 - 1)

    ledger.mark_to_market(date(2024, 2, 29), {TICKER: 9_000.0})
    ledger.mark_to_market(date(2024, 3, 28), {TICKER: 9_500.0})
    report = ledger.monthly_report()
    assert len(report) == 3
    for col in ("month", "total_nav_vnd"):
        assert col in report.columns
    assert report.iloc[1]["total_nav_vnd"] == pytest.approx(9_985_000 + 9_000_000)


# ---------------------------------------------------------------------------
# propose_orders on a synthetic Market (real Store + Market, in-sample 2019)
# ---------------------------------------------------------------------------


def _bar(day, ticker, close, *, volume=2_000_000):
    return {
        "date": day,
        "ticker": ticker,
        "open": float(close),
        "high": float(close),
        "low": float(close),
        "close": float(close),
        "volume": float(volume),
        "value_vnd": float(close) * float(volume),
        "exchange": "HOSE",
        "source": "vietstock",
        "known_at": datetime(day.year, day.month, day.day, 15, tzinfo=ICT),
        "fetched_at": datetime(2026, 12, 1, 9, tzinfo=ICT),
    }


def _synthetic_market(tmp_path: Path, *, rising: bool):
    store = Store(tmp_path / "data")
    days = [d.date() for d in pd.bdate_range("2019-01-02", "2019-03-29")]
    rows = []
    for i, d in enumerate(days):
        price = 10_000.0 * (1.005**i) if rising else 20_000.0 * (0.995**i)
        rows.append(_bar(d, TICKER, price))
    assert store.ingest("bars_daily", pd.DataFrame(rows), None) == len(rows)
    on = days[-1]
    market = Market(store.as_of(datetime(on.year, on.month, on.day, 15, tzinfo=ICT)))
    return market, on, rows[-1]["close"]


def test_propose_orders_c1_etf_trend_respects_lots_bands_adtv(tmp_path: Path) -> None:
    market, on, last_close = _synthetic_market(tmp_path, rising=True)
    ledger = PaperLedger(tmp_path / "paper")
    params = {"ma_window": 10, "weight": 1.0}
    orders = propose_orders("c1_etf_trend", market, ledger, on, params=params)
    assert len(orders) == 1
    order = orders[0]
    assert order.ticker == TICKER
    assert order.side == "BUY"
    assert order.shares > 0 and order.shares % 100 == 0
    assert order.limit_price_vnd == pytest.approx(last_close)
    assert order.band_low == pytest.approx(last_close * 0.93)
    assert order.band_high == pytest.approx(last_close * 1.07)
    assert 0.0 < order.adtv_pct <= 10.0  # percent of ADTV, capped at 10%
    assert order.est_notional_vnd == pytest.approx(order.shares * order.limit_price_vnd)
    assert order.payload_sha256

    again = propose_orders("c1_etf_trend", market, ledger, on, params=params)
    assert [o.order_id for o in again] == [order.order_id]
    assert again[0].payload_sha256 == order.payload_sha256


def test_propose_orders_sells_before_buying_capped_at_settled(tmp_path: Path) -> None:
    market, on, last_close = _synthetic_market(tmp_path, rising=False)
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger, shares=1000, price=19_000.0, on=date(2019, 3, 25))
    ledger.settle(date(2019, 3, 27))  # settled before `on`
    orders = propose_orders(
        "c1_etf_trend", market, ledger, on, params={"ma_window": 10, "weight": 1.0}
    )
    # Falling trend -> target is cash: sell the whole settled holding.
    assert len(orders) == 1
    assert orders[0].side == "SELL"
    assert orders[0].shares == 1000
    assert orders[0].limit_price_vnd == pytest.approx(last_close)


def test_payload_hash_determinism() -> None:
    a = _order()
    b = _order()
    assert order_payload_sha256(a) == order_payload_sha256(b)
    assert len(order_payload_sha256(a)) == 64
    assert order_payload_sha256(_order(shares=200)) != order_payload_sha256(a)


# ---------------------------------------------------------------------------
# ApproveStore + HTML UI + server
# ---------------------------------------------------------------------------


def test_approve_store_immutable_log_and_hash_determinism(tmp_path: Path) -> None:
    store = ApproveStore(tmp_path / "paper")
    order = _order()
    path = store.save_batch(TUE, [order])
    assert path.name == "approve_list_20240102.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["orders"][0]["order_id"] == "ORD1"

    rec1 = store.record_decision("ORD1", "approved", "alice")
    assert rec1.status == "approved"
    assert rec1.approver == "alice"
    assert rec1.approved_shares == 1000
    assert rec1.payload_sha256

    log = tmp_path / "paper" / "approvals.jsonl"
    first_line = log.read_text(encoding="utf-8").splitlines()[0]
    rec2 = store.record_decision("ORD1", "approved", "alice")
    assert rec2.payload_sha256 == rec1.payload_sha256  # deterministic payload hash
    lines = log.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2  # appended, never rewritten
    assert lines[0] == first_line


def test_approve_store_edit_lot_validation_and_latest_decision(tmp_path: Path) -> None:
    store = ApproveStore(tmp_path / "paper")
    store.save_batch(TUE, [_order()])
    with pytest.raises(ValueError, match="board lot|100"):
        store.record_decision("ORD1", "edited", "bob", shares=150)
    with pytest.raises(ValueError, match="approver"):
        store.record_decision("ORD1", "approved", "  ")

    edited = store.record_decision("ORD1", "edited", "bob", shares=500, price_vnd=9900.0)
    assert edited.approved_shares == 500
    assert edited.approved_price_vnd == pytest.approx(9900.0)

    store.record_decision("ORD1", "rejected", "carol")
    latest = store.latest_decisions(TUE)
    assert latest["ORD1"].status == "rejected"
    assert latest["ORD1"].approved_shares == 0


def test_render_approve_html_responsive_self_contained_and_complete() -> None:
    order = _order()
    html = render_approve_html(
        [order], {}, batch_date=TUE, ledger_nav_vnd=20_000_000.0
    )
    assert '<meta name="viewport"' in html
    assert "http://" not in html and "https://" not in html  # zero external deps
    assert TICKER in html
    assert "BUY" in html
    assert "1,000" in html  # shares
    assert "10,000" in html  # limit price
    assert "9,300" in html and "10,700" in html  # price band
    assert "0.5" in html  # ADTV %
    assert "Pending" in html  # status badge with no decision yet
    assert 'action="/decide"' in html
    assert 'name="status"' in html
    assert 'name="approver"' in html
    assert "20,000,000" in html  # NAV summary


def _token(page: str) -> str:
    return re.search(r'name="token" value="([^"]{20,})"', page).group(1)


def test_serve_approve_ui_get_and_post_decide(tmp_path: Path) -> None:
    state = tmp_path / "paper"
    store = ApproveStore(state)
    store.save_batch(TUE, [_order()])
    server = serve_approve_ui(state, TUE, port=0)
    try:
        port = server.server_address[1]
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/")
        resp = conn.getresponse()
        body = resp.read().decode("utf-8")
        assert resp.status == 200 and resp.getheader("X-Frame-Options") == "DENY"
        assert '<meta name="viewport"' in body
        assert TICKER in body

        form = urlencode(
            {
                "order_id": "ORD1",
                "status": "approved",
                "approver": "Tester",
                "shares": "",
                "price_vnd": "",
                "note": "ok",
                "token": _token(body),
            }
        )
        conn.request(
            "POST",
            "/decide",
            body=form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        resp = conn.getresponse()
        resp.read()
        assert resp.status in (200, 303)
        conn.close()
    finally:
        server.shutdown()
        server.server_close()

    latest = ApproveStore(state).latest_decisions(TUE)
    assert latest["ORD1"].status == "approved"
    assert latest["ORD1"].approver == "Tester"


def test_approve_ui_refuses_decisions_posted_by_another_site(tmp_path: Path) -> None:
    state = tmp_path / "paper"
    ApproveStore(state).save_batch(TUE, [_order()])
    server = serve_approve_ui(state, TUE, port=0)
    port = server.server_address[1]

    def call(method: str, path: str, body: str | None = None, host: str = f"127.0.0.1:{port}") -> tuple[int, str]:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request(method, path, body=body, headers={"Host": host, "Content-Type": "application/x-www-form-urlencoded"})
        resp = conn.getresponse()
        return resp.status, resp.read().decode("utf-8")

    try:
        token = _token(call("GET", "/")[1])
        form = {"order_id": "ORD1", "status": "approved", "approver": "Tester"}
        assert call("POST", "/decide", urlencode(form))[0] == 403
        assert call("POST", "/decide", urlencode({**form, "token": "x" * len(token)}))[0] == 403
        assert call("POST", "/decide", urlencode({**form, "token": "é"}))[0] == 403
        # A name the attacker owns, pointed at 127.0.0.1, must not be able to read the token.
        status, body = call("GET", "/", host=f"evil.example:{port}")
        assert status == 403 and token not in body
        assert call("POST", "/decide", urlencode({**form, "token": token}), host="evil.example")[0] == 403
        assert ApproveStore(state).latest_decisions(TUE) == {}
        assert call("POST", "/decide", urlencode({**form, "token": token}), host=f"localhost:{port}")[0] == 303
    finally:
        server.shutdown()
        server.server_close()
    assert ApproveStore(state).latest_decisions(TUE)["ORD1"].status == "approved"


def test_serve_approve_ui_refuses_non_localhost_bind(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="127.0.0.1"):
        serve_approve_ui(tmp_path, TUE, host="0.0.0.0", port=0)


# ---------------------------------------------------------------------------
# G1 health monitor
# ---------------------------------------------------------------------------


def test_g1_health_healthy_by_default(tmp_path: Path) -> None:
    report = check_g1_health(PaperLedger(tmp_path / "paper"))
    assert report.healthy is True
    assert report.alerts == ()
    assert report.unfillable_count == 0
    assert report.data_incidents == 0


def test_g1_health_mdd_breach_alert(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    _buy(ledger)
    ledger.settle(THU)
    ledger.mark_to_market(THU, {TICKER: 4_000.0})  # NAV ~14m vs 20m peak: -30%
    report = check_g1_health(ledger)  # default backtest worst MDD -25%
    assert report.healthy is False
    assert report.max_drawdown < -0.25
    assert any("drawdown" in a.lower() for a in report.alerts)


def test_g1_health_unfillable_alert(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    with pytest.raises(ValueError):
        ledger.apply_fill(_order(), PRICE, TUE, locked_limit=True)
    report = check_g1_health(ledger)
    assert report.healthy is False
    assert report.unfillable_count == 1
    assert any("unfillable" in a.lower() for a in report.alerts)


def test_g1_health_data_incident_alert(tmp_path: Path) -> None:
    ledger = PaperLedger(tmp_path / "paper")
    ledger.record_incident("data_incident", "missing bars for E1VFVN30 on 2024-01-03")
    report = check_g1_health(ledger)
    assert report.healthy is False
    assert report.data_incidents == 1
    assert any("data" in a.lower() for a in report.alerts)

    # Incidents persist: a reloaded ledger still reports the open incident.
    reloaded = PaperLedger(tmp_path / "paper")
    assert check_g1_health(reloaded).data_incidents == 1
