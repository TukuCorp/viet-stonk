"""The judge: hindsight guard, look budget, and a score a known edge must win."""

from datetime import date, datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest

from vnq import climb, trials
from vnq.climb._guard import violations
from vnq.store import Store
from vnq.trials import history

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
WINDOW = (date(2016, 1, 1), date(2017, 6, 30))

PICK = '''
import pandas as pd
from datetime import timedelta

class Candidate:
    """Hold the names with the strongest trailing return."""
    rebalance = "M"
    DEFAULTS = {"n_hold": 3, "top_n": 30}

    def target_weights(self, market, on, params):
        names = [t for t in market.universe(on, params["top_n"]) if t != "E1VFVN30"]
        past = market.returns(names, on - timedelta(days=120), on)
        total = (1 + past.fillna(0)).prod().sort_values(ascending=%s)
        best = total.index[: params["n_hold"]]
        return pd.Series(1.0 / len(best), index=best) if len(best) else pd.Series(dtype=float)
'''


@pytest.mark.parametrize("code", [
    "import os", "from vnq.store import Store", "open('x')", "x = market.view", "x = 'HPG'",
    "if on.year == y: pass", "d = date(2020, 3, 1)", "x = pd.read_csv('a')", "x = '2020-03-01'",
    "x = getattr(m, 'view')", "x = m.__class__", "x = market._data",
])
def test_guard_blocks_hindsight_and_io(code) -> None:
    assert violations(code), code


def test_guard_allows_ordinary_strategy() -> None:
    assert violations(PICK % "False") == []


def _make_store(root, edge: float) -> Store:
    # 30 stocks with persistent drifts: following winners must beat chasing losers.
    rng = np.random.default_rng(1)
    days = [d.date() for d in pd.bdate_range("2015-07-01", WINDOW[1])]
    rows = []
    for k in range(32):
        ticker = {30: "E1VFVN30", 31: "VNINDEX"}.get(k, f"S{k:02d}")
        drift = 0.0003 if k >= 30 else (k - 15) * edge
        close = 20_000 * np.cumprod(1 + drift + rng.normal(0, 0.008, len(days)))
        rows += [{
            "date": d, "ticker": ticker, "open": c, "high": c * 1.005, "low": c * 0.995, "close": c,
            "volume": 5e6, "value_vnd": c * 5e6, "exchange": "HOSE", "source": "vndirect",
            "known_at": datetime(d.year, d.month, d.day, 15, tzinfo=ICT), "fetched_at": FETCHED,
        } for d, c in zip(days, close, strict=True)]
    out = Store(root)
    out.ingest("bars_daily", pd.DataFrame(rows))
    navs = [{
        "fund": f, "nav_date": d, "nav": 10_000 * 1.0002 ** i,
        "known_at": datetime(d.year, d.month, d.day, 9, tzinfo=ICT) + timedelta(days=1), "fetched_at": FETCHED,
    } for f in ("VEOF", "DCDS", "VESAF") for i, d in enumerate(days)]
    out.ingest("fund_nav", pd.DataFrame(navs))
    return out


@pytest.fixture(scope="module")
def store(tmp_path_factory) -> Store:
    return _make_store(tmp_path_factory.mktemp("climb"), 0.0001)


def test_judge_prefers_real_edge_and_logs_every_run(store, tmp_path) -> None:
    log = tmp_path / "trials.tsv"
    judge = climb.Judge(store, WINDOW, log)
    good, good_run = judge.run(PICK % "False")
    bad, bad_run = judge.run(PICK % "True")
    assert good.score > bad.score + climb.MIN_GAIN
    assert set(good.yearly_excess) == {2016, 2017}
    assert list(history(log)["strategy"]) == [good.name, bad.name]
    top, bottom = (judge.random_percentile(r, n=100, top_n=30) for r in (good_run, bad_run))
    assert top > 0.95 and bottom < 0.05


def test_rejected_candidate_is_never_simulated(store, tmp_path) -> None:
    judge = climb.Judge(store, WINDOW, tmp_path / "trials.tsv")
    with pytest.raises(climb.Rejected):
        judge.run("import os\n" + PICK % "False")
    assert not (tmp_path / "trials.tsv").exists()


def test_confirm_looks_are_spent_before_loading(store, tmp_path) -> None:
    looks = tmp_path / "looks.json"
    for _ in range(climb.MAX_CONFIRM_LOOKS):
        with pytest.raises(ValueError):  # this store has no confirm-window history
            climb.confirm_judge(store, tmp_path / "t.tsv", looks, "test")
    with pytest.raises(climb.Rejected, match="already used"):
        climb.confirm_judge(store, tmp_path / "t.tsv", looks, "test")


def test_gate_passes_a_strong_edge_and_fails_its_mirror(tmp_path) -> None:
    # Strong on purpose: 18 months against 562 earlier trials needs a Sharpe near 4.
    judge = climb.Judge(_make_store(tmp_path / "data", 0.0004), WINDOW, tmp_path / "trials.tsv")
    good = judge.gate(PICK % "False", n=100, top_n=30)
    assert good["passed"] and good["random_pct"] >= 0.95 and good["dsr"] >= 0.95
    assert good["neighbours_ok"] == 1.0 and len(good["neighbours"]) == 4
    bad = judge.gate(PICK % "True", n=100, top_n=30)
    assert not bad["passed"] and bad["neighbours"] == []  # fails early, no runs wasted on neighbours


def test_trial_count_has_unlogged_screens_and_ignores_reruns(store, tmp_path) -> None:
    log = tmp_path / "trials.tsv"
    judge = climb.Judge(store, WINDOW, log)
    for source in ("False", "False", "True"):
        judge.run(PICK % source)
    assert climb.trial_count(log) == trials.UNLOGGED_TRIALS + 2


def test_neighbours_move_one_number_at_a_time() -> None:
    assert climb.neighbours({"n": 10, "w": 0.5, "flag": True, "mode": "a"}) == [
        {"n": 8}, {"n": 12}, {"w": 0.4}, {"w": 0.625},
    ]
