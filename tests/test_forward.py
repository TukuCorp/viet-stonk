"""The 12-month paper run of the frozen champion, on a made-up market (2015-07 to 2017-06)."""

import json
import re
import shutil
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from made_up_market import ICT, random_walks

from vnq import cli, climb
from vnq.climb import forward
from vnq.store import Store
from vnq.trials import history

REPO = Path(__file__).parents[1]
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
DRIVER = "import sys; from vnq.cli import main; sys.exit(main(sys.argv[1:]))"


@pytest.fixture(scope="module")
def market(tmp_path_factory) -> Store:
    """S00 also splits 2:1, so the replay crosses a corporate action."""
    return random_walks(tmp_path_factory.mktemp("market"), "2015-07-01", "2017-06-30", FETCHED, split=date(2017, 2, 15))


def _paper(store: Store, state: Path, *argv: str) -> int:
    return cli.main(["paper", *argv, "--root", str(store.root), "--state-dir", str(state)])


def _index(state: Path) -> list[tuple]:
    return [(r["as_of"], r["strategy"], r["etf"], r["drawdown"]) for r in forward.weekly_rows(state)]


def test_weekly_steps_in_separate_processes_equal_one_replay(market, tmp_path) -> None:
    weekly, late = tmp_path / "weekly", tmp_path / "late"
    for state in (weekly, late):
        assert _paper(market, state, "start", "--on", "2017-01-03", "--dry-run") == 0
    for on in ("2017-01-13", "2017-02-03", "2017-03-10"):  # crosses two month ends and the split
        argv = ["paper", "step", "--on", on, "--root", str(market.root), "--state-dir", str(weekly)]
        done = subprocess.run([sys.executable, "-c", DRIVER, *argv], capture_output=True, text=True, cwd=REPO)
        assert done.returncode == 0, done.stdout + done.stderr
        assert not re.search(r"\bS\d\d\b", done.stdout), "a step must never print holdings"
    assert _paper(market, late, "step", "--on", "2017-03-10") == 0  # the weeks before were missed
    assert len(_index(weekly)) == 3 and _index(weekly)[-1] == _index(late)[0]
    assert _index(late)[0][1] != 100.0, "the strategy never traded"
    assert _paper(market, weekly, "step", "--on", "2017-03-10") == 0
    assert len(_index(weekly)) == 3, "the same session was recorded twice"
    assert len(history(weekly / "paper_trials.tsv")) == 3
    assert forward.paper_months(weekly) == 0, "a dry run must not count towards the paper months"
    run = json.loads((weekly / "run.json").read_text("utf-8"))
    assert run["sha256"] == climb.CHAMPION_SHA256 and run["label"] == "unproven" and len(run["params"]) == 13
    assert (run["start"], run["end"]) == ("2017-01-03", "2018-01-02")


def test_drawdown_is_the_worst_since_the_start_not_just_today(market, tmp_path) -> None:
    assert _paper(market, tmp_path, "start", "--on", "2017-01-03", "--dry-run") == 0
    for on in ("2017-02-03", "2017-03-10", "2017-04-28", "2017-05-31", "2017-06-30"):
        assert _paper(market, tmp_path, "step", "--on", on) == 0
    worst = [row[3] for row in _index(tmp_path)]
    assert worst == sorted(worst, reverse=True) and worst[-1] < 0


def test_each_step_says_where_the_return_came_from(market, tmp_path, capsys) -> None:
    assert _paper(market, tmp_path, "start", "--on", "2017-01-03", "--dry-run") == 0
    assert _paper(market, tmp_path, "step", "--on", "2017-02-03") == 0
    assert forward.weekly_rows(tmp_path)[-1]["exposure"] is None and "too short" in capsys.readouterr().out
    assert _paper(market, tmp_path, "step", "--on", "2017-06-30") == 0
    printed, found = capsys.readouterr().out, forward.weekly_rows(tmp_path)[-1]["exposure"]
    assert set(found["points"]) == {"market", "momentum", "small", "calm", "other"} and found["betas"]["market"] > 0.2
    assert "market" in printed and "other" in printed and not re.search(r"\bS\d\d\b", printed)


def test_etf_index_pays_one_buying_commission(market, tmp_path) -> None:
    assert _paper(market, tmp_path, "start", "--on", "2017-01-03", "--dry-run") == 0
    assert _paper(market, tmp_path, "step", "--on", "2017-01-03") == 0
    assert _index(tmp_path) == [("2017-01-03", 100.0, 99.85, 0.0)]


def test_restated_prices_are_reported_not_hidden(market, tmp_path, capsys) -> None:
    store, state = Store(tmp_path / "store"), tmp_path / "state"
    shutil.copytree(market.root, store.root)
    assert _paper(store, state, "start", "--on", "2017-01-03", "--dry-run") == 0
    assert _paper(store, state, "step", "--on", "2017-02-03") == 0
    before = _index(state)[0]
    bars = store.as_of(FETCHED).read("bars_daily", start=date(2017, 1, 20), end=date(2017, 2, 3))
    bars = bars[bars["ticker"].str.startswith("S")].copy()
    bars["close"] *= 1.02
    bars["fetched_at"] = FETCHED + timedelta(days=1)
    store.ingest("bars_daily", bars)
    capsys.readouterr()
    assert _paper(store, state, "step", "--on", "2017-02-10") == 0
    assert forward.weekly_rows(state)[1]["restated"] > 0.5 and "restated" in capsys.readouterr().out
    assert _index(state)[0] == before, "a recorded row must never be rewritten"


@pytest.mark.parametrize(("argv", "why"), [
    (("--on", "2017-01-03"), "past"),
    (("--on", "2025-01-02", "--dry-run"), "2024-12-31"),
])
def test_start_refuses_back_dated_and_out_of_sample_dates(market, tmp_path, capsys, argv, why) -> None:
    assert _paper(market, tmp_path / "s", "start", *argv) == 1
    assert why in capsys.readouterr().out
    assert not (tmp_path / "s" / "run.json").exists()


def test_run_cannot_be_restarted_swapped_or_fed_stale_data(market, tmp_path, capsys, monkeypatch) -> None:
    assert _paper(market, tmp_path, "step") == 1  # nothing started yet
    assert _paper(market, tmp_path, "start", "--on", "2017-05-02", "--dry-run") == 0
    assert _paper(market, tmp_path, "start", "--on", "2017-05-02", "--dry-run") == 1
    assert _paper(market, tmp_path, "step", "--on", "2025-01-02") == 1  # a dry run stays in sample
    assert _paper(market, tmp_path, "step", "--on", "2017-07-14") == 0  # 14 days behind: a Tet-length gap
    capsys.readouterr()
    assert _paper(market, tmp_path, "step", "--on", "2017-07-15") == 1
    assert "2017-06-30" in capsys.readouterr().out
    changed = tmp_path / "champion.py"
    changed.write_text(climb.CHAMPION_PATH.read_text("utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(climb, "CHAMPION_PATH", changed)
    assert _paper(market, tmp_path, "step", "--on", "2017-07-14") == 1
    assert "changed" in capsys.readouterr().out
    assert len(forward.weekly_rows(tmp_path)) == 1


def test_health_reads_the_weekly_record(tmp_path, capsys) -> None:
    health = ["paper", "health", "--state-dir", str(tmp_path)]
    assert cli.main(health) == 1 and "nothing to check" in capsys.readouterr().out
    today = datetime.now(ICT).date()
    run = {"dry_run": False, "start": str(today - timedelta(days=60)), "end": str(today + timedelta(days=300))}
    (tmp_path / "run.json").write_text(json.dumps(run), encoding="utf-8")
    good = [{"as_of": str(today - timedelta(days=d)), "drawdown": w} for d, w in ((40, 0.0), (3, -0.1))]
    log = tmp_path / "weekly.jsonl"
    log.write_text("".join(json.dumps(r) + "\n" for r in good), encoding="utf-8")
    assert cli.main(health) == 0 and forward.paper_months(tmp_path) == 2
    log.write_text(json.dumps({**good[1], "drawdown": -0.3}) + "\n", encoding="utf-8")
    assert cli.main(health) == 1 and "drawdown" in capsys.readouterr().out
    log.write_text(json.dumps(good[0]) + "\n", encoding="utf-8")  # the Monday job stopped 40 days ago
    assert cli.main(health) == 1 and "no step recorded since" in capsys.readouterr().out
