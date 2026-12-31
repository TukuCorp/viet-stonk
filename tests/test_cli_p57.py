"""Integration tests for P5-P7 CLI wiring and the P6 -> P7 Circular 121 bridge."""

import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq import cli
from vnq.paper import ApproveStore, PaperLedger, ProposedOrder, order_payload_sha256
from vnq.strategies import STRATEGIES
from vnq.store import Store


def _seed_store(root: Path) -> Store:
    store = Store(root)
    dates = pd.bdate_range("2019-01-02", "2019-06-28")
    rows = []
    for i, d in enumerate(dates):
        ts = datetime(d.year, d.month, d.day, 8, 0, tzinfo=timezone.utc)
        price = 14000.0 + i * 30.0
        rows.append(
            {
                "date": d.date(),
                "ticker": "E1VFVN30",
                "open": price,
                "high": price * 1.01,
                "low": price * 0.99,
                "close": price,
                "volume": 500_000,
                "value_vnd": price * 500_000,
                "exchange": "HOSE",
                "source": "vietstock",
                "known_at": ts,
                "fetched_at": ts,
            }
        )
    store.ingest("bars_daily", pd.DataFrame(rows))
    return store


def _propose(root: Path, state_dir: Path) -> int:
    return cli.main([
        "paper", "propose", "--root", str(root), "--state-dir", str(state_dir), "--strategy", "c1_etf_trend",
        "--params", '{"ma_window": 20, "weight": 0.5}', "--date", "2019-06-28",
    ])


def test_c3_registered_in_strategies() -> None:
    assert "c3_quality_value" in STRATEGIES


def test_cli_agents_research_rejects_oos_dec007(tmp_path: Path, capsys) -> None:
    _seed_store(tmp_path / "data")
    rc = cli.main(
        [
            "agents",
            "research",
            "--strategy",
            "c1_etf_trend",
            "--start",
            "2019-01-02",
            "--end",
            "2025-02-01",
            "--grid",
            "[{}]",
            "--root",
            str(tmp_path / "data"),
            "--trials-path",
            str(tmp_path / "trials.tsv"),
        ]
    )
    assert rc == 2
    assert "DEC-007" in capsys.readouterr().out


def test_cli_agents_macro_and_paper_propose_and_approve_list(tmp_path: Path, capsys) -> None:
    root = tmp_path / "data"
    state_dir = tmp_path / "paper"
    _seed_store(root)

    rc_macro = cli.main(["agents", "macro", "--root", str(root), "--date", "2019-06-28"])
    assert rc_macro == 0
    assert "regime:" in capsys.readouterr().out

    ledger = PaperLedger(state_dir)
    bought = ProposedOrder("seed", date(2019, 6, 3), "E1VFVN30", "BUY", 1000, 17_000.0, 17_000_000.0, 0.0)
    ledger.apply_fill(bought, 17_000.0, date(2019, 6, 3))
    rc_prop = _propose(root, state_dir)
    assert rc_prop == 0
    assert (state_dir / "approve_list_20190628.json").is_file()
    assert (state_dir / "approve_list_20190628.html").is_file()
    orders = ApproveStore(state_dir).load_batch(date(2019, 6, 28))
    assert [(o.side, o.ticker) for o in orders] == [("SELL", "E1VFVN30")], "an empty book could only buy"

    rc_list = cli.main(["approve", "list", "--state-dir", str(state_dir), "--date", "2019-06-28"])
    assert rc_list == 0
    assert "total:" in capsys.readouterr().out


@pytest.mark.parametrize("paper_run", [False, True], ids=["nothing-there", "weekly-paper-run"])
def test_propose_refuses_when_no_paper_book_is_recorded(tmp_path: Path, capsys, paper_run) -> None:
    root, state_dir = tmp_path / "data", tmp_path / "paper"
    _seed_store(root)
    if paper_run:  # the 12-month run keeps index numbers only, never holdings
        state_dir.mkdir()
        (state_dir / "run.json").write_text("{}", encoding="utf-8")
        (state_dir / "weekly.jsonl").write_text("", encoding="utf-8")
    before = sorted(tmp_path.rglob("*"))
    assert _propose(root, state_dir) == 2
    assert "no recorded paper book" in capsys.readouterr().out
    assert sorted(tmp_path.rglob("*")) == before


def test_cli_live_bridge_dry_run_and_tamper_rejection(tmp_path: Path, capsys) -> None:
    state_dir = tmp_path / "paper"
    audit_dir = tmp_path / "live"
    batch_date = date(2019, 6, 28)

    order = ProposedOrder(
        order_id="20190628-E1VFVN30-BUY-100",
        trade_date=batch_date,
        ticker="E1VFVN30",
        side="BUY",
        shares=100,
        limit_price_vnd=15000.0,
        est_notional_vnd=1_500_000.0,
        est_fee_vnd=2250.0,
        reason="rebalance",
        band_low=13950.0,
        band_high=16050.0,
        adtv_pct=0.2,
    )
    order.payload_sha256 = order_payload_sha256(order)
    approve = ApproveStore(state_dir)
    approve.save_batch(batch_date, [order])
    approve.record_decision(order.order_id, "approved", approver="owner")

    # Dry-run submit succeeds and writes Circular 121 audit line
    rc = cli.main(
        [
            "live",
            "submit",
            "--broker",
            "mock",
            "--state-dir",
            str(state_dir),
            "--audit-dir",
            str(audit_dir),
            "--date",
            "2019-06-28",
        ]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "DRY_RUN" in out
    assert (audit_dir / "live_audit.jsonl").is_file()

    # Tamper with approval hash -> CLI bridge MUST reject
    approvals_path = state_dir / "approvals.jsonl"
    rec = json.loads(approvals_path.read_text(encoding="utf-8").splitlines()[-1])
    rec["payload_sha256"] = "0" * 64
    approvals_path.write_text(json.dumps(rec) + "\n", encoding="utf-8")

    rc_bad = cli.main(
        [
            "live",
            "submit",
            "--broker",
            "mock",
            "--state-dir",
            str(state_dir),
            "--audit-dir",
            str(audit_dir),
            "--date",
            "2019-06-28",
        ]
    )
    assert rc_bad == 1
    assert "tampered" in capsys.readouterr().out


def test_cli_live_readiness_fails_closed_and_halt_engages_switch(tmp_path: Path, capsys) -> None:
    state_dir = tmp_path / "paper"
    rc = cli.main(["live", "readiness", "--broker", "tcbs", "--state-dir", str(state_dir)])
    assert rc == 1
    assert "BLOCKED" in capsys.readouterr().out

    rc_halt = cli.main(
        ["live", "halt", "--state-dir", str(state_dir), "--reason", "manual test halt"]
    )
    assert rc_halt == 0
    assert (state_dir / "kill_switch.flag").is_file()
