"""The forward-only agent arena, on made-up prices in 2031 with recorded answers and a fake clock."""

import json
import os
import re
import shutil
import sys
from datetime import date, datetime, time, timedelta
from pathlib import Path

import pandas as pd
import pytest
from made_up_market import ICT, random_walks

from vnq import cli, climb, trials
from vnq.agents import ask
from vnq.climb import arena
from vnq.market import panel_market_factory
from vnq.store import Store

FETCHED = datetime(2031, 12, 31, 9, tzinfo=ICT)
START = "2031-01-06"  # a Monday
MODELS = [m["name"] for m in arena.MODELS]
FIRST = MODELS[0]


def _bars_until(store: Store, day: str) -> pd.DataFrame:
    return store.as_of(FETCHED).read("bars_daily", start=date(2029, 1, 1), end=date.fromisoformat(day))


@pytest.fixture(scope="module")
def full(tmp_path_factory) -> Store:
    return random_walks(tmp_path_factory.mktemp("full"), "2029-10-01", "2031-03-31", FETCHED)


class Contest:
    """The arena as Tung runs it: a clock, the store as refreshed by then, and stub models."""

    def __init__(self, full: Store, root: Path, monkeypatch, capsys):
        self.full, self.state, self.store_root, self.capsys = full, root / "state", root / "store", capsys
        self.asked: list[tuple[str, str]] = []
        self.answers = lambda name, on: json.dumps({"weights": {"S01": 0.5, "S02": 0.3}, "reason": "momentum"})
        self.monkeypatch = monkeypatch
        monkeypatch.setattr(arena, "ask", self._ask)
        monkeypatch.setattr(trials, "_git_info", lambda cwd: ("made-up", False))  # three slow git calls a run
        assert self.run("2031-01-04 10:00", "start", "--on", START) == 0

    def _ask(self, cli_name: str, model: str, rules: str, text: str) -> str:
        on = re.search(r"\d{4}-\d\d-\d\d", text).group()
        name = MODELS[len([a for a in self.asked if a[1] == on]) % len(MODELS)]
        self.asked.append((name, on))
        self.text = text
        answer = self.answers(name, on)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def run(self, clock: str, *argv: str, refreshed: bool = True) -> int:
        now = datetime.fromisoformat(clock).replace(tzinfo=ICT)
        self.monkeypatch.setattr(arena, "_now", lambda: now)
        if refreshed:
            shutil.rmtree(self.store_root, ignore_errors=True)
            closed = now.date() if now.time() >= time(15) else now.date() - timedelta(days=1)
            Store(self.store_root).ingest("bars_daily", _bars_until(self.full, closed.isoformat()))
        return cli.main(["arena", *argv, "--root", str(self.store_root), "--state-dir", str(self.state)])

    def rows(self, name: str) -> list[dict]:
        path = self.state / name
        return [json.loads(line) for line in path.read_text("utf-8").splitlines()] if path.is_file() else []

    def last(self) -> dict:
        return self.rows("standings.jsonl")[-1]


@pytest.fixture
def contest(full, tmp_path, monkeypatch, capsys) -> Contest:
    return Contest(full, tmp_path, monkeypatch, capsys)


def test_three_weeks_score_the_recorded_weights_with_the_paper_run_judge(contest, full, tmp_path) -> None:
    for week in range(3):
        monday = date(2031, 1, 6) + timedelta(weeks=week)
        assert contest.run(f"{monday} 18:00", "step") == 0
        assert contest.run(f"{monday + timedelta(days=1)} 18:00", "step") == 0  # nobody is asked twice
    assert len(contest.asked) == 3 * len(MODELS)

    class Same:
        name, rebalance, DEFAULTS = "same_weights", "W", {}

        def target_weights(self, market, on, params):
            return pd.Series({"S01": 0.5, "S02": 0.3})

    begin, end = date(2031, 1, 6), date(2031, 1, 21)
    with climb.registered(Same()):
        direct = trials.run(trials.TrialConfig("same_weights", {}, begin, end, cost="ssi"), full,
                            trials_path=tmp_path / "t.tsv", market_factory=panel_market_factory(full, end))
    row = contest.last()
    assert row["as_of"] == "2031-01-21" and set(row["missed"].values()) == {0}
    assert set(row["index"]) == {*MODELS, "agent-37", "etf", "equal-weight"}
    for name in MODELS:
        assert row["index"][name] == pytest.approx(100 * direct.nav.iloc[-1] / direct.nav.iloc[0], abs=1e-3)
    assert len({row["index"][n] for n in (FIRST, "agent-37", "etf", "equal-weight")}) == 4
    assert min(row["index"].values()) > 50 and row["index"]["etf"] != 100


def test_every_decision_is_recorded_with_what_the_model_saw(contest) -> None:
    assert contest.run("2031-01-06 18:00", "step") == 0
    row = contest.rows("decisions.jsonl")[0]
    frozen = json.loads((contest.state / "arena.json").read_text("utf-8"))
    assert row["entrant"] == FIRST and row["model"] == arena.MODELS[0]["model"] and row["as_of"] == START
    assert row["prompt_sha256"] == arena.sha256(frozen["rules"]) and row["input_sha256"] == arena.sha256(row["input"])
    assert row["weights"] == {"S01": 0.5, "S02": 0.3} and row["reason"] == "momentum" and row["error"] is None
    assert json.loads(row["answer"])["reason"] == "momentum" and row["decided_at"].startswith("2031-01-06T18:00")
    assert len(contest.rows("decisions.jsonl")) == len(MODELS)
    shown = contest.capsys.readouterr().out
    assert FIRST in shown and not re.search(r"\bS\d\d\b", shown), "the screen must never show holdings"


@pytest.mark.parametrize("answer", [
    "I would hold.",
    '["S01"]',
    '{"reason": "x"}',
    '{"weights": {"AAPL": 0.5}}',
    '{"weights": {"E1VFVN30": 1.0}}',  # the benchmark is not on the list
    '{"weights": {"S01": 0.7, "S02": 0.4}}',  # borrowing
    '{"weights": {"S01": -0.1}}',
    '{"weights": {"S01": NaN}}',
    '{"weights": {"S01": "half"}}',
    '{"weights": {"S01": true}}',
    '{"weights": {"S01": 0.5000004, "S02": 0.5}}',  # more than the simulator accepts, so it could never be replayed
    '{"weights": {"S01": 1' + "0" * 400 + "}}",
])
def test_an_answer_that_breaks_a_rule_is_not_repaired(answer) -> None:
    with pytest.raises(ValueError):
        arena.parse(answer, ["S01", "S02"])


def test_bad_and_missing_answers_keep_last_weeks_weights_and_are_counted(contest) -> None:
    good, second = contest.answers, MODELS[1]
    bad = {FIRST: '{"weights": {"S01": 0.7, "S02": 0.4}}', second: ask.AskFailed("timed out")}
    contest.answers = lambda name, on: bad[name] if name in bad and on == "2031-01-13" else good(name, on)
    for day in ("2031-01-06", "2031-01-13", "2031-01-17"):
        assert contest.run(f"{day} 18:00", "step") == 0
    row = contest.last()
    assert row["missed"] == {FIRST: 1, second: 1, MODELS[2]: 0, MODELS[3]: 0}
    # The others repeated the same weights, so keeping them must give the same index.
    assert row["index"][FIRST] == row["index"][second] == row["index"][MODELS[2]] != 100
    failed = [r for r in contest.rows("decisions.jsonl") if r["error"]]
    assert [(r["entrant"], r["weights"], r["answer"]) for r in failed] == [(FIRST, None, bad[FIRST]), (second, None, None)]


def test_an_edited_or_late_record_is_not_scored(contest) -> None:
    assert contest.run("2031-01-06 18:00", "step") == 0
    log = contest.state / "decisions.jsonl"
    log.write_text(log.read_text("utf-8").replace("2031-01-06T18:00", "2031-01-08T09:00", 1), encoding="utf-8")
    assert contest.run("2031-01-10 18:00", "step") == 0
    assert contest.last()["missed"] == {FIRST: 1, **dict.fromkeys(MODELS[1:], 0)}
    assert contest.last()["index"][FIRST] == 100


def test_an_answer_may_come_in_a_code_fence_and_may_be_all_cash(contest) -> None:
    contest.answers = lambda name, on: '```json\n{"weights": {}, "reason": "wait"}\n```'
    assert contest.run("2031-01-06 18:00", "step") == 0
    assert contest.run("2031-01-10 18:00", "step") == 0
    assert contest.last()["missed"][FIRST] == 0 and contest.last()["index"][FIRST] == 100


def test_odd_characters_in_an_answer_do_not_break_the_record(contest) -> None:
    contest.answers = lambda name, on: '{"weights": {"S01": 0.5}, "reason": "one\u2028two\x85 \\ud83d"}'
    assert contest.run("2031-01-06 18:00", "step") == 0
    assert contest.run("2031-01-07 18:00", "step") == 0
    assert len(contest.asked) == len(MODELS) and contest.last()["missed"][FIRST] == 0
    log = contest.state / "decisions.jsonl"
    log.write_bytes(log.read_bytes()[:-300])  # the power went off during a write
    assert contest.run("2031-01-08 18:00", "step") == 1
    assert "decisions.jsonl line 4" in contest.capsys.readouterr().out


def test_nobody_is_asked_on_half_refreshed_prices(contest, full) -> None:
    rows = _bars_until(full, "2031-01-06")
    late = rows["ticker"].isin([f"S{k:02d}" for k in range(10)]) & (pd.to_datetime(rows["date"]) == START)
    shutil.rmtree(contest.store_root)
    Store(contest.store_root).ingest("bars_daily", rows[~late])
    assert contest.run("2031-01-06 18:00", "step", refreshed=False) == 1
    assert "incomplete" in contest.capsys.readouterr().out and not contest.asked
    assert contest.run("2031-01-07 18:00", "step") == 0  # the next evening's refresh got the rest
    assert {on for _, on in contest.asked} == {START}


def test_a_missed_week_is_counted_and_never_filled_in_later(contest) -> None:
    assert contest.run("2031-01-06 18:00", "step") == 0
    # The machine was off from Tuesday 7 to Wednesday 15 January, after the first fill could be known.
    assert contest.run("2031-01-15 09:00", "step") == 0
    assert {on for _, on in contest.asked} == {START}
    assert contest.last()["missed"] == dict.fromkeys(MODELS, 1)
    assert contest.run("2031-01-21 08:59", "step") == 0  # Monday's decision, taken before the fill
    assert contest.rows("decisions.jsonl")[-1]["as_of"] == "2031-01-20"


def test_the_input_holds_nothing_from_after_the_decision_day(contest, full) -> None:
    contest.run("2031-01-06 18:00", "step")
    on_the_day = contest.text
    contest.run("2031-01-14 18:00", "step")
    assert re.findall(r"2031-01-\d\d", contest.text)[0] == "2031-01-13"
    late = arena.brief(full, panel_market_factory(full, date(2031, 3, 31)), date(2031, 1, 6), {})[0]
    assert late == on_the_day, "later prices in the store changed the input"
    assert 'S01": 0.5' in contest.text, "a model must see its own last weights"


@pytest.mark.parametrize(("clock", "on", "why"), [
    ("2031-01-07 10:00", START, "past"),
    ("2031-01-06 10:00", "2031-01-08", "Monday"),
])
def test_start_refuses_the_past_and_half_weeks(contest, tmp_path, clock, on, why) -> None:
    contest.state = tmp_path / "other"
    contest.capsys.readouterr()
    assert contest.run(clock, "start", "--on", on) == 1
    assert why in contest.capsys.readouterr().out and not contest.state.exists()


def test_no_decision_before_the_start_and_no_second_start(contest) -> None:
    assert contest.run("2031-01-05 18:00", "step") == 0
    assert not contest.asked and not contest.rows("standings.jsonl")
    assert contest.run("2031-01-05 18:00", "start", "--on", START) == 1
    assert contest.run("2031-02-10 18:00", "step", refreshed=False) == 1  # prices stop on 3 January
    assert "stale" in contest.capsys.readouterr().out and not contest.asked


def test_a_changed_agent_37_is_refused(contest, tmp_path, monkeypatch) -> None:
    changed = tmp_path / "champion.py"
    changed.write_text(climb.CHAMPION_PATH.read_text("utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(climb, "CHAMPION_PATH", changed)
    assert contest.run("2031-01-06 18:00", "step") == 1
    assert "changed" in contest.capsys.readouterr().out and not contest.asked


def test_a_model_gets_the_text_an_empty_folder_and_no_api_key(monkeypatch) -> None:
    child = ("import json, os, sys; print(json.dumps({'text': sys.stdin.buffer.read().decode(), 'files': os.listdir(), "
             "'keys': [k for k in os.environ if k.endswith(('_API_KEY', '_AUTH_TOKEN'))]}))")
    monkeypatch.setattr(ask, "_program", lambda cli: sys.executable)
    monkeypatch.setitem(ask.CLIS, "claude", (lambda model, rules, folder: (["-c", child], {}), str))
    for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "SOME_API_KEY", ask.PLAN_LOGIN):
        monkeypatch.setenv(key, "x")
    seen = json.loads(ask.ask("claude", "m", "rules", "giá\nđóng cửa"))
    assert seen == {"text": "giá\nđóng cửa", "files": [], "keys": [ask.PLAN_LOGIN]}


@pytest.mark.parametrize(("cli_name", "out", "text"), [  # shapes recorded from the two CLIs on 2026-12-26
    ("claude", '{"type":"result","is_error":false,"result":"{\\"weights\\": {}}"}', '{"weights": {}}'),
    ("opencode", '{"type":"step_start","part":{}}\n{"type":"text","part":{"text":"{\\"weights\\": {}}"}}\n'
                 '{"type":"step_finish","part":{"cost":0}}\n', '{"weights": {}}'),
    ("claude", '{"type":"result","is_error":true,"result":"limit reached"}', None),
    ("opencode", '{"type":"error","error":{"message":"Model unavailable"}}\n', None),
    ("claude", "not json", None),
])
def test_answers_are_read_from_each_cli_and_a_failure_is_not_an_answer(monkeypatch, cli_name, out, text) -> None:
    monkeypatch.setattr(ask, "_program", lambda cli: sys.executable)
    print_it = (lambda model, rules, folder: (["-c", f"print({out!r})"], {}), ask.CLIS[cli_name][1])
    monkeypatch.setitem(ask.CLIS, cli_name, print_it)
    if text is None:
        with pytest.raises(ask.AskFailed):
            ask.ask(cli_name, "m", "rules", "text")
    else:
        assert ask.ask(cli_name, "m", "rules", "text") == text


@pytest.mark.skipif(not os.environ.get("VNQ_LIVE_MODELS"), reason="asks the real models: set VNQ_LIVE_MODELS=1")
@pytest.mark.parametrize("entrant", {m["model"]: m for m in arena.MODELS}.values(), ids=lambda m: m["name"])
def test_live_each_model_answers_on_made_up_prices(full, entrant) -> None:
    on = date(2031, 1, 6)
    text, names = arena.brief(full, panel_market_factory(full, on), on, {})
    answer = ask.ask(entrant["cli"], entrant["model"], arena.RULES, text)
    weights, reason = arena.parse(answer, names)
    print(f"\n{entrant['name']}: {len(weights)} names, {sum(weights.values()):.0%} invested. {reason}")
    assert reason
