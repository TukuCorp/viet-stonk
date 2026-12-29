"""Candidates run in their own process: they get market data, they give weights, nothing else."""

import gc
import subprocess
import sys
from datetime import date, datetime

import pandas as pd
import pytest
from made_up_market import ICT, random_walks

from vnq import climb
from vnq.climb._guard import violations
from vnq.market import Market

FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
ON = date(2017, 3, 31)

SHELL = '''
import math
from datetime import timedelta
import numpy as np
import pandas as pd

class Candidate:
    rebalance = "M"
    DEFAULTS = {"top_n": 10}

    def __init__(self):
        self.calls = 0

    def target_weights(self, market, on, params):
        self.calls += 1
        names = [t for t in market.universe(on, params["top_n"]) if t not in ("E1VFVN30", "VNINDEX")]
        os = pd.io.common.os
        BODY
        return pd.Series(1.0 / len(names), index=names)
'''


def _source(*lines: str) -> str:
    return SHELL.replace("BODY", "\n        ".join(lines))


@pytest.fixture(scope="module")
def market(tmp_path_factory) -> Market:
    store = random_walks(tmp_path_factory.mktemp("market"), "2015-07-01", "2017-06-30", FETCHED)
    return Market(store.as_of(datetime(2017, 3, 31, 15, tzinfo=ICT)))


def _weights(source: str, market: Market) -> pd.Series:
    assert violations(source) == [], "the text check must pass, so that the process is what stops it"
    candidate = climb.load_candidate(source)
    return candidate.target_weights(market, ON, candidate.DEFAULTS)


@pytest.mark.parametrize("line", [
    "os.listdir('.')", "os.open('trials.tsv', 0)", "os.system('echo hi')", "os.mkdir('MADE')", "os.putenv('a', 'b')",
    "os.sys.modules['vnq.store']", "os.sys.modules['duckdb']", "os.environ['VNQ_TEST_SECRET']",
    "os.sys.modules['socket'].socket()", "os.sys.modules['subprocess'].Popen(['git'])",
], ids=["list", "read", "command", "write", "env-write", "store", "duckdb", "secret", "network", "program"])
def test_a_line_the_text_check_misses_still_gets_nowhere(line, market, tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("VNQ_TEST_SECRET", "x")
    made = tmp_path / "made"
    with pytest.raises(ValueError, match="not allowed|KeyError"):
        _weights(_source(line.replace("MADE", made.as_posix())), market)
    assert not made.exists()


def test_a_blocked_import_is_named(market) -> None:
    with pytest.raises(ValueError, match="not allowed: import"):
        _weights(_source("import pandas.tests"), market)


def test_ordinary_pandas_work_is_not_blocked(market) -> None:
    got = _weights(_source(
        "start = on - timedelta(days=200)",
        "r = market.returns(names, start, on).fillna(0.0)",
        "b = market.bars(tickers=names, start=start, end=on)",
        "x = market.series('VNINDEX', pd.Timestamp(start), on).pct_change().fillna(0.0)",
        "gone = market.delisted(on)",
        "r.rolling(20).std(), r.ewm(span=10).mean(), r.corr(), r.cov(), r.corr(method='spearman'), r.rank(axis=1, pct=True)",
        "r.expanding().sum(), r.rolling(10).apply(np.mean, raw=True), r.quantile([0.1, 0.9]), r.skew(), r.kurt(), r.describe()",
        "p = b.pivot_table(index='date', columns='ticker', values='value_vnd', aggfunc='sum')",
        "w = p.set_axis(pd.to_datetime(p.index)).resample('W').last()",
        "b.groupby('ticker')['close'].agg(['mean', 'std']), b.merge(b[['date', 'ticker']], on=['date', 'ticker'])",
        "pd.qcut(r.iloc[-1], 3, labels=False, duplicates='drop'), pd.cut(r.iloc[-1], 3), pd.get_dummies(b['exchange'])",
        "b['ticker'].str.lower(), b.sort_values(['ticker', 'date']).drop_duplicates('ticker'), r.stack(), r.melt()",
        "np.linalg.lstsq(np.column_stack([np.ones(len(x)), x]), r.iloc[:, 0], rcond=None), np.linalg.pinv(r.cov())",
        "np.random.default_rng(0).normal(size=3), np.polyfit(range(5), range(5), 1), np.fft.fft(x.to_numpy())",
        "np.rec.array([(1, 2.0)]), np.char.upper(np.array(['a'])), r.to_records(), b.to_numpy(), r.iloc[:, 0].autocorr()",
        "print(r, b.dtypes), r.to_string(), repr(w), math.sqrt(2.0)",
        "r.iloc[0:0].mean(), r.div(0.0).replace([np.inf], np.nan), r.interpolate(), r.clip(0, 1).idxmax()",
        "assert self.calls == 1 and gone == set() and len(p) == len(r) and x.index[0] >= start",
    ), market)
    assert len(got) >= 8 and got.sum() == pytest.approx(1.0)


def test_state_is_kept_between_calls_and_bad_answers_are_refused(market) -> None:
    candidate = climb.load_candidate(_source("if self.calls == 2: return {'a': 1.0}"))
    assert len(candidate.target_weights(market, ON, candidate.DEFAULTS)) >= 8
    with pytest.raises(ValueError, match="pd.Series, got dict"):
        candidate.target_weights(market, ON, candidate.DEFAULTS)


def test_settings_are_plain_values(market) -> None:
    source = _source("assert params['top_n'] == 10").replace('{"top_n": 10}', '{"top_n": np.int64(10)}')
    assert climb.load_candidate(source).DEFAULTS == {"top_n": 10}
    with pytest.raises(climb.Rejected, match="DEFAULTS"):  # a tuple would come back as a list
        climb.load_candidate(source.replace("np.int64(10)", "(1, 2)"))


def test_a_wrong_read_fails_as_it_would_in_process(market) -> None:
    got = _weights(_source(
        "try: market.universe(on)",
        "except TypeError: self.calls = 5",
        "x = market.series('E1VFVN30', np.datetime64(on - timedelta(days=60)), on)",
        "assert self.calls == 5 and len(x) > 30",
    ), market)
    assert len(got) >= 8


def test_a_broken_exchange_ends_the_process(market) -> None:
    class Odd:
        def universe(self, *_):
            return lambda: None  # cannot be sent

    candidate = climb.load_candidate(_source("pass"))
    with pytest.raises(Exception, match="pickle|local object"):
        candidate.target_weights(Odd(), ON, candidate.DEFAULTS)
    with pytest.raises(ValueError, match="its process ended"):  # never an answer to the older question
        candidate.target_weights(market, ON, candidate.DEFAULTS)


def test_the_champion_gives_the_same_weights_as_in_process(market) -> None:
    source = climb.CHAMPION_PATH.read_text("utf-8")
    here: dict = {"__name__": "in_process"}
    exec(compile(source, "champion", "exec"), here)
    plain, locked = here["Candidate"](), climb.load_pinned(climb.CHAMPION_PATH, climb.CHAMPION_SHA256)
    assert locked.DEFAULTS == plain.DEFAULTS and locked.rebalance == plain.rebalance
    for on in (date(2017, 1, 31), date(2017, 2, 28), ON):  # the second and third depend on what was held
        want = plain.target_weights(market, on, plain.DEFAULTS)
        got = locked.target_weights(market, on, plain.DEFAULTS)
        assert len(want) and list(got.items()) == [(t, float(w)) for t, w in want.items()]


def test_a_candidate_that_never_answers_is_stopped(market, monkeypatch) -> None:
    from vnq.climb import _process
    candidate = climb.load_candidate(_source("while True: pass"))
    monkeypatch.setattr(_process, "ANSWER_SECONDS", 1)
    with pytest.raises(ValueError, match="no answer within 1 seconds"):
        candidate.target_weights(market, ON, candidate.DEFAULTS)


def test_the_process_ends_with_its_candidate() -> None:
    candidate = climb.load_candidate(_source("pass"))
    process = candidate.process
    assert process.poll() is None
    del candidate
    gc.collect()
    assert process.poll() is not None


def test_nothing_from_vnq_is_loaded_beside_a_candidate() -> None:
    code = "import runpy, sys; runpy.run_path('src/vnq/climb/_locked.py'); print([m for m in sys.modules if m.startswith('vnq')])"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=climb.CHAMPION_PATH.resolve().parents[2])
    assert done.stdout.strip() == "[]", done.stdout + done.stderr
