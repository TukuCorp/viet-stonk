"""The public paper page: made-up numbers in, one checked page out, and never a stock code."""

import json
from pathlib import Path

import pytest

from vnq import cli
from vnq.climb import forward
from vnq.report import paper

GOLDEN = Path(__file__).parent / "golden" / "paper_page"  # made-up numbers, not a result
RUN = json.loads((GOLDEN / "run.json").read_text("utf-8"))
ROWS = forward.weekly_rows(GOLDEN)


def _page(tmp_path: Path, state_dir: Path) -> str:
    out = tmp_path / "out" / "paper.html"
    assert cli.main(["paper", "page", "--state-dir", str(state_dir), "--out", str(out)]) == 0
    return out.read_text("utf-8")


def test_page_matches_the_golden_file(tmp_path) -> None:
    assert _page(tmp_path, GOLDEN) == (GOLDEN / "expected.html").read_text("utf-8")


def test_page_says_what_the_brief_asks_for() -> None:
    page = paper.render(RUN, ROWS)
    for text in ("3.3 points behind the ETF after 16 weeks", "16 of 52", "Past-year winners", "Stop, and hold the ETF instead."):
        assert text in page


def test_page_is_ready_before_the_run_starts(tmp_path) -> None:
    page = _page(tmp_path, tmp_path / "nothing-here")
    assert "The paper run has not started" in page
    assert "0 of 52" in page


def test_page_before_the_first_weekly_step() -> None:
    page = paper.render(RUN, [])
    assert "No week recorded yet" in page
    assert "Weekly results will appear here" in page


def test_one_week_draws_and_counts_as_one() -> None:
    page = paper.render(RUN, ROWS[:1])
    assert "after 1 week<" in page
    assert "nan" not in page.lower().replace("finance", "")


def test_two_steps_in_one_week_count_once() -> None:
    again = {**ROWS[0], "as_of": "2017-01-05"}
    assert "1 of 52" in paper.render(RUN, [again, ROWS[0]])


def test_a_rehearsal_is_not_shown_as_a_result() -> None:
    assert "Rehearsal on past dates" in paper.render({**RUN, "dry_run": True}, ROWS)
    assert "Rehearsal" not in paper.render({**RUN, "dry_run": False}, ROWS)


@pytest.mark.parametrize("spoil", [
    lambda run, rows: rows[-1].update(holdings={"FPT": 0.1}),
    lambda run, rows: rows[0].update(note="sold HPG today"),
    lambda run, rows: rows[-1]["exposure"]["points"].update(VNM=1.0),
    lambda run, rows: run.update(champion="FUEVFVND"),
    lambda run, rows: run["params"].update(names=["S99"]),
    lambda run, rows: rows[0].update(VNM_weight=0.1),
    lambda run, rows: rows[0].update(note="2017-01-06T00:00:00+00:00/VNM"),
], ids=["holdings", "note", "split", "fund-code", "settings", "joined", "after-a-time"])
def test_a_stock_code_anywhere_in_the_records_stops_the_page(tmp_path, capsys, spoil) -> None:
    run, rows = json.loads(json.dumps([RUN, ROWS]))
    spoil(run, rows)
    with pytest.raises(ValueError, match="may not name a stock"):
        paper.render(run, rows)
    (tmp_path / "run.json").write_text(json.dumps(run), "utf-8")
    (tmp_path / "weekly.jsonl").write_text("\n".join(map(json.dumps, rows)), "utf-8")
    out = tmp_path / "paper.html"
    assert cli.main(["paper", "page", "--state-dir", str(tmp_path), "--out", str(out)]) == 1
    assert not out.exists()
    assert "may not name a stock" in capsys.readouterr().out


def test_a_refused_page_leaves_the_last_good_one_alone(tmp_path) -> None:
    out = tmp_path / "paper.html"
    page = ["paper", "page", "--state-dir", str(tmp_path), "--out", str(out)]
    (tmp_path / "run.json").write_text(json.dumps(RUN), "utf-8")
    (tmp_path / "weekly.jsonl").write_text(json.dumps(ROWS[0]), "utf-8")
    assert cli.main(page) == 0
    good = out.read_bytes()
    (tmp_path / "weekly.jsonl").write_text(json.dumps({**ROWS[0], "note": "sold HPG"}), "utf-8")
    assert cli.main(page) == 1 and out.read_bytes() == good


def test_an_extra_field_never_reaches_the_page() -> None:
    rows = [*ROWS[:-1], {**ROWS[-1], "cash": 123454321}]
    assert paper.render(RUN, rows) == paper.render(RUN, ROWS)
