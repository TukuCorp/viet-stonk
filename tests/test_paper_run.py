"""The frozen paper run: the champion is pinned by content, real orders need readiness."""

import hashlib
from datetime import date
from pathlib import Path

import pytest

from vnq import cli, climb
from vnq.broker import MockBroker
from vnq.paper import ApproveStore, ProposedOrder, order_payload_sha256

CHAMPION = Path(__file__).parents[1] / "climb" / "agent" / "champion.py"


def test_champion_is_the_judged_one_whatever_the_line_endings(tmp_path) -> None:
    text = CHAMPION.read_text("utf-8")
    for newline in ("\n", "\r\n"):
        copy = tmp_path / "champion.py"
        copy.write_bytes(text.replace("\n", newline).encode("utf-8"))
        candidate = climb.load_pinned(copy, climb.CHAMPION_SHA256)
        assert candidate.name == "climb_7900a027e817"  # the id in climb/agent/ledger.jsonl, try 37
        assert len(candidate.DEFAULTS) == 13


def test_champion_changed_by_one_byte_is_refused(tmp_path) -> None:
    source = CHAMPION.read_text("utf-8")
    changed = tmp_path / "champion.py"
    changed.write_text(source.replace('"n_hold": 12', '"n_hold": 13'), encoding="utf-8")
    assert hashlib.sha256(changed.read_bytes()).hexdigest() != climb.CHAMPION_SHA256
    with pytest.raises(climb.Rejected, match="changed"):
        climb.load_pinned(changed, climb.CHAMPION_SHA256)


def test_missing_champion_is_a_refusal_not_a_crash(tmp_path) -> None:
    with pytest.raises(climb.Rejected, match="cannot read"):
        climb.load_pinned(tmp_path / "gone.py", climb.CHAMPION_SHA256)


def _approved_batch(state_dir: Path, on: date) -> None:
    order = ProposedOrder(
        order_id="20190628-E1VFVN30-BUY-100", trade_date=on, ticker="E1VFVN30", side="BUY",
        shares=100, limit_price_vnd=15000.0, est_notional_vnd=1_500_000.0, est_fee_vnd=2250.0,
        reason="rebalance", band_low=13950.0, band_high=16050.0, adtv_pct=0.2,
    )
    order.payload_sha256 = order_payload_sha256(order)
    approve = ApproveStore(state_dir)
    approve.save_batch(on, [order])
    approve.record_decision(order.order_id, "approved", approver="owner")


def test_live_submit_refuses_without_readiness(tmp_path, monkeypatch, capsys) -> None:
    placed = []
    monkeypatch.setattr(MockBroker, "place_order", lambda self, order: placed.append(order))
    monkeypatch.setenv("LIVE_TRADING_ARMED", "1")
    _approved_batch(tmp_path / "paper", date(2019, 6, 28))
    argv = ["live", "submit", "--live", "--broker", "mock", "--state-dir", str(tmp_path / "paper"),
            "--audit-dir", str(tmp_path / "live"), "--date", "2019-06-28"]
    assert cli.main(argv) == 1
    out = capsys.readouterr().out
    assert "BLOCKED" in out and "lawyer_signoff: FAIL" in out and "g1_paper_soak: FAIL" in out
    assert placed == []
    assert not (tmp_path / "live").exists()
