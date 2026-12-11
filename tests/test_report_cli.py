"""Tests for the `vnq report` CLI subcommand.

`vnq.report.html` is built by the parallel btviz lane and may not exist in
this worktree, so render is stubbed through sys.modules (the CLI imports it
inside the command). Data is synthetic on tmp_path only.
"""

import json
import math
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

import vnq.report as report_pkg
from vnq import cli
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
START = "2019-01-02"
END = "2019-06-28"


def _seed_store(root: Path) -> Path:
    store = Store(root)
    days = [d.date() for d in pd.bdate_range("2019-01-02", "2019-06-28")]
    rows = []
    tickers = ["E1VFVN30"] + [f"STK{i:02d}" for i in range(8)] + ["VNINDEX"]
    for ticker in tickers:
        for i, d in enumerate(days):
            if ticker == "E1VFVN30":
                close = 10000.0 * (1.002**i) * (1.0 + 0.01 * math.sin(i / 7.0))
            elif ticker == "VNINDEX":
                close = 1000.0 * (1.0015**i) * (1.0 + 0.008 * math.sin(i / 9.0))
            else:
                j = int(ticker[3:])
                close = (
                    10000.0
                    * ((1.0003 + j * 0.0004) ** i)
                    * (1.0 + 0.01 * math.sin(i / 5.0 + j))
                )
            rows.append(
                {
                    "date": d,
                    "ticker": ticker,
                    "open": close * 0.999,
                    "high": close * 1.001,
                    "low": close * 0.999,
                    "close": close,
                    "volume": 1_000_000.0,
                    "value_vnd": close * 1_000_000.0,
                    "exchange": "HOSE",
                    "band_limit": 7.0,
                    "known_at": datetime(d.year, d.month, d.day, 15, 0, tzinfo=ICT),
                    "fetched_at": FETCHED,
                }
            )
    assert store.ingest("bars_daily", pd.DataFrame(rows)) == len(rows)
    nav_rows = []
    for f_idx, fund in enumerate(("VEOF", "VESAF", "VMEEF", "DCDS", "DCDE")):
        for i, d in enumerate(days):
            known = datetime(d.year, d.month, d.day, 9, 0, tzinfo=ICT) + timedelta(days=1)
            nav_rows.append(
                {
                    "fund": fund,
                    "nav_date": d,
                    "nav": 10000.0 * ((1.0004 + f_idx * 0.0002) ** i),
                    "known_at": known,
                    "fetched_at": known + timedelta(hours=2),
                }
            )
    assert store.ingest("fund_nav", pd.DataFrame(nav_rows)) == len(nav_rows)
    return root


@pytest.fixture
def stub_render(monkeypatch):
    captured: dict = {}
    module = types.ModuleType("vnq.report.html")

    def render(data):
        captured["data"] = data
        return f"<html>stub series={len(data.get('series', []))}</html>"

    module.render = render
    monkeypatch.setitem(sys.modules, "vnq.report.html", module)
    monkeypatch.setattr(report_pkg, "html", module, raising=False)
    return captured


def test_cli_report_collects_saves_json_and_renders(
    tmp_path: Path, stub_render, capsys
) -> None:
    root = _seed_store(tmp_path / "data")
    out_html = tmp_path / "reports" / "backtest.html"
    out_json = tmp_path / "reports" / "backtest.json"
    trials_path = tmp_path / "trials.tsv"

    rc = cli.main(
        [
            "report",
            "--root",
            str(root),
            "--trials-path",
            str(trials_path),
            "--reports-dir",
            str(tmp_path / "reports"),
            "--start",
            START,
            "--end",
            END,
            "--out",
            str(out_html),
            "--json",
            str(out_json),
        ]
    )

    assert rc == 0
    assert out_html.is_file()
    assert "stub series=" in out_html.read_text(encoding="utf-8")
    saved = json.loads(out_json.read_text(encoding="utf-8"))
    assert saved == stub_render["data"]
    assert saved["meta"]["start"] == START
    assert saved["meta"]["end"] == END
    assert any(s["id"] == "c1_etf_trend" for s in saved["series"])
    # Trials were appended through vnq.trials.run (header + up to 3 strategies).
    lines = trials_path.read_text(encoding="utf-8").splitlines()
    assert 1 < len(lines) <= 4
    assert trials_path.read_text(encoding="utf-8").count("c1_etf_trend") >= 1


def test_cli_report_from_json_skips_collect(tmp_path: Path, stub_render, capsys) -> None:
    payload = {
        "meta": {"start": "2019-01-02", "end": "2019-06-28", "cost": "ssi"},
        "dates": ["2019-01-04"],
        "series": [],
        "costs": [],
        "gate": [],
        "skipped": [],
    }
    src = tmp_path / "in.json"
    src.write_text(json.dumps(payload), encoding="utf-8")
    out_html = tmp_path / "backtest.html"
    trials_path = tmp_path / "trials.tsv"

    rc = cli.main(
        [
            "report",
            "--from-json",
            str(src),
            "--out",
            str(out_html),
            "--root",
            str(tmp_path / "no-such-data-dir"),
            "--trials-path",
            str(trials_path),
        ]
    )

    assert rc == 0
    assert "<html>stub series=0</html>" == out_html.read_text(encoding="utf-8")
    assert stub_render["data"] == payload
    # --from-json must not run any trial.
    assert not trials_path.exists()


def test_cli_report_rejects_oos_end(tmp_path: Path, stub_render, capsys) -> None:
    root = _seed_store(tmp_path / "data")
    trials_path = tmp_path / "trials.tsv"
    rc = cli.main(
        [
            "report",
            "--root",
            str(root),
            "--trials-path",
            str(trials_path),
            "--start",
            START,
            "--end",
            "2025-01-01",
            "--out",
            str(tmp_path / "backtest.html"),
            "--json",
            str(tmp_path / "backtest.json"),
        ]
    )
    assert rc == 2
    assert "2025" in capsys.readouterr().out
    assert not trials_path.exists()
    assert not (tmp_path / "backtest.html").exists()


def test_cli_report_from_json_missing_file(tmp_path: Path, stub_render, capsys) -> None:
    rc = cli.main(
        [
            "report",
            "--from-json",
            str(tmp_path / "missing.json"),
            "--out",
            str(tmp_path / "backtest.html"),
        ]
    )
    assert rc == 2
