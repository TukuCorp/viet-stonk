"""vnq.climb: the frozen judge for proposed strategies.

A proposer writes one Python file with a `Candidate` class. The judge guards it,
simulates it once through `vnq.trials.run` (so it is always logged) and scores it
against the harder of the VN30 ETF and the fund blend. Proposers see the climb
window only. The confirm window has a hard budget of looks, kept on disk.
"""

import hashlib
import json
import math
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from vnq import bench, trials
from vnq.climb._guard import violations
from vnq.costs import COSTS
from vnq.g0 import deflated_sharpe
from vnq.market import panel_market_factory
from vnq.store import Store
from vnq.strategies import STRATEGIES

ICT = timezone(timedelta(hours=7), "ICT")
CLIMB = (date(2016, 1, 1), date(2021, 12, 31))
CONFIRM = (date(2022, 1, 1), date(2024, 12, 31))
MAX_CONFIRM_LOOKS = 3
MIN_GAIN = 0.005
FREE_TURNOVER = 4.0
# 24 exact runs and 538 screens from the 2026-12-13 lanes that trials.tsv never saw.
UNLOGGED_TRIALS = 562
MIN_RANDOM_PCT = 0.95
MIN_DSR = 0.95
# Agent try 37, frozen for the paper run. Hash of the text with LF newlines, as the judge logged it.
CHAMPION_PATH = Path("climb/agent/champion.py")
CHAMPION_SHA256 = "7900a027e817ed0970655abffb958a56d8e5e5c7f504bc31fc69da7e31793a90"
MIN_NEIGHBOURS_OK = 0.75  # share of neighbouring settings that must still beat the hurdle


class Rejected(ValueError):
    """The candidate broke a rule; nothing was simulated."""


@dataclass(frozen=True)
class Score:
    name: str
    score: float
    cagr: float
    sharpe: float
    mdd: float
    turnover: float
    hurdle: str
    hurdle_cagr: float
    hurdle_mdd: float
    yearly_excess: dict[int, float]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_candidate(source: str):
    """Guard and instantiate the `Candidate` in `source`; its name is its content hash."""
    broken = violations(source)
    if broken:
        raise Rejected("; ".join(broken[:8]))
    namespace: dict[str, Any] = {"__name__": "climb_candidate"}
    exec(compile(source, "<candidate>", "exec"), namespace)  # noqa: S102 - guarded above
    cls = namespace.get("Candidate")
    if cls is None:
        raise Rejected("no class named Candidate")
    candidate = cls()
    if getattr(candidate, "rebalance", None) not in ("W", "M"):
        raise Rejected("Candidate.rebalance must be 'W' or 'M'")
    if not isinstance(getattr(candidate, "DEFAULTS", None), dict):
        raise Rejected("Candidate.DEFAULTS must be a dict of parameters")
    candidate.name = "climb_" + hashlib.sha256(source.encode("utf-8")).hexdigest()[:12]
    return candidate


def load_pinned(path: Path, sha256: str):
    """Load a frozen candidate, refusing any change to its text since it was judged."""
    try:
        source = Path(path).read_text(encoding="utf-8")  # newline-normalised, so CRLF checkouts match
    except OSError as exc:
        raise Rejected(f"cannot read {path}, run this from the repo folder: {exc}") from exc
    found = hashlib.sha256(source.encode("utf-8")).hexdigest()
    if found != sha256:
        raise Rejected(f"{path} changed: expected sha256 {sha256}, found {found}")
    return load_candidate(source)


@contextmanager
def registered(candidate):
    """Make a candidate runnable by name for the length of one simulation."""
    STRATEGIES[candidate.name] = candidate
    try:
        yield
    finally:
        STRATEGIES.pop(candidate.name, None)


def _yearly(nav: pd.Series) -> dict[int, float]:
    nav = nav.dropna()
    years = pd.Index([d.year for d in nav.index])
    ends = nav.groupby(years).last()
    starts = ends.shift(1).fillna(float(nav.iloc[0]))
    return {int(y): float(math.log(e / s)) for y, e, s in zip(ends.index, ends, starts, strict=True)}


def _stats(nav: pd.Series) -> tuple[float, float]:
    years = (nav.index[-1] - nav.index[0]).days / 365.25
    return float((nav.iloc[-1] / nav.iloc[0]) ** (1 / years) - 1), float((nav / nav.cummax() - 1).min())


class Judge:
    """Loads one window of the store once and scores candidates on it."""

    def __init__(self, store: Store, window: tuple[date, date], trials_path: Path):
        self.store, self.window, self.trials_path = store, window, Path(trials_path)
        self.factory = panel_market_factory(store, window[1])
        view = store.as_of(datetime.combine(window[1], time(15), tzinfo=ICT))
        self.market = self.factory(view)
        hurdles = {
            "E1VFVN30": self.market.series("E1VFVN30", *window),
            "fund_blend": bench.blend(self.market, *window, include_dcde=False),
        }
        if any(len(nav) < 200 for nav in hurdles.values()):
            raise ValueError(f"benchmark history missing in {window}")
        self.hurdles = {name: (nav, *_stats(nav)) for name, nav in hurdles.items()}
        self.hurdle = max(self.hurdles, key=lambda name: self.hurdles[name][1])

    def run(self, source: str, params: Mapping[str, Any] | None = None) -> tuple[Score, trials.TrialResult]:
        candidate = load_candidate(source)
        config = trials.TrialConfig(
            candidate.name, {**candidate.DEFAULTS, **(params or {})}, *self.window, cost="ssi"
        )
        with registered(candidate):
            result = trials.run(
                config, self.store, trials_path=self.trials_path, market_factory=self.factory
            )
        return self._score(result), result

    def _score(self, result: trials.TrialResult) -> Score:
        nav, cagr, mdd = self.hurdles[self.hurdle]
        ours, theirs = _yearly(result.nav), _yearly(nav)
        excess = {y: round(ours[y] - theirs[y], 4) for y in ours if y in theirs}
        score = float(np.mean(list(excess.values())))
        score -= 0.5 * max(0.0, abs(result.mdd) - abs(mdd))
        score -= 0.005 * max(0.0, result.turnover - FREE_TURNOVER)
        return Score(
            result.config.strategy, round(score, 5), round(result.cagr, 5), round(result.sharpe, 3),
            round(result.mdd, 4), round(result.turnover, 2), self.hurdle, round(cagr, 5), round(mdd, 4), excess,
        )

    def random_percentile(self, result: trials.TrialResult, *, n: int = 1000, top_n: int = 100, seed: int = 0) -> float:
        """Share of random same-size, same-turnover monthly portfolios the result beats on CAGR.

        Picks come from each month's point-in-time universe, so the control
        carries the same delisting and survivorship exposure as the candidate.
        """
        buys = result.trades[result.trades["side"] == "buy"]
        held = max(5, int(buys.groupby("signal_date")["ticker"].nunique().max())) if len(buys) else 20
        cost = COSTS[result.config.cost]
        round_trip = cost.buy_comm + cost.sell_comm + cost.sale_tax + 2 * 0.0010
        days = sorted(result.nav.index)
        firsts = [d for i, d in enumerate(days) if i == 0 or d.month != days[i - 1].month]
        swap = min(1.0, result.turnover / 12)  # one-way annual turnover, spread over months
        rng = np.random.default_rng(seed)
        growth = np.ones(n) * (1 - round_trip / 2)
        books: list[list[str]] = [[] for _ in range(n)]
        for start, end in zip(firsts, [*firsts[1:], days[-1]], strict=True):
            names = [t for t in self.market.universe(start, top_n) if t not in ("VNINDEX", "E1VFVN30")]
            size = min(held, len(names))
            wide = sorted({t for book in books for t in book} | set(names))
            total = (1 + self.market.returns(wide, start, end).fillna(0.0)).prod()
            for i in range(n):
                keep = [t for t in books[i] if rng.random() > swap][:size]
                fresh = [t for t in rng.permutation(names) if t not in keep][: size - len(keep)]
                traded = len(fresh) / size if books[i] else 0.0
                books[i] = keep + fresh
                growth[i] *= float(np.mean([total[t] for t in books[i]])) * (1 - round_trip * traded)
        ours = float(result.nav.iloc[-1] / result.nav.iloc[0])
        return float((growth < ours).mean())

    def deflated_sharpe(self, result: trials.TrialResult) -> float:
        """Chance the Sharpe is real, given every configuration tried so far."""
        daily = result.nav.pct_change().dropna()
        return deflated_sharpe(
            result.sharpe / math.sqrt(252), trial_count(self.trials_path), len(daily),
            skew=float(daily.skew()), kurt=float(daily.kurt()) + 3.0,
        )

    def gate(self, source: str, params: Mapping[str, Any] | None = None, *, n: int = 1000, top_n: int = 100) -> dict[str, Any]:
        """Every proof a champion needs before a confirm look. Neighbours cost a
        run each, so they are only tried once the cheap checks pass."""
        score, result = self.run(source, params)
        out: dict[str, Any] = {
            "score": score.as_dict(), "trials": trial_count(self.trials_path),
            "random_pct": self.random_percentile(result, n=n, top_n=top_n),
            "dsr": self.deflated_sharpe(result), "neighbours": [], "neighbours_ok": None, "passed": False,
        }
        if score.score <= 0 or out["random_pct"] < MIN_RANDOM_PCT or out["dsr"] < MIN_DSR:
            return out
        base = {**load_candidate(source).DEFAULTS, **(params or {})}
        for change in neighbours(base):
            near, _ = self.run(source, {**base, **change})
            out["neighbours"].append({"change": change, "score": near.score})
        out["neighbours_ok"] = float(np.mean([row["score"] > 0 for row in out["neighbours"]])) if out["neighbours"] else 1.0
        out["passed"] = out["neighbours_ok"] >= MIN_NEIGHBOURS_OK
        return out


def trial_count(trials_path: Path) -> int:
    """Distinct configurations ever tried, including those the log never saw."""
    return UNLOGGED_TRIALS + int(trials.history(trials_path)["config_hash"].nunique())


def confirm_judge(store: Store, trials_path: Path, looks_path: Path, reason: str) -> Judge:
    """A judge on the confirm window. Spends one of the three looks, on disk, first."""
    looks_path = Path(looks_path)
    looks = json.loads(looks_path.read_text("utf-8")) if looks_path.is_file() else []
    if len(looks) >= MAX_CONFIRM_LOOKS:
        raise Rejected(f"confirm window already used {len(looks)} times (limit {MAX_CONFIRM_LOOKS})")
    looks.append({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "reason": reason})
    looks_path.parent.mkdir(parents=True, exist_ok=True)
    looks_path.write_text(json.dumps(looks, indent=1), encoding="utf-8")
    return Judge(store, CONFIRM, trials_path)


def neighbours(defaults: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Each numeric parameter moved down 20% and up 25%, one at a time."""
    out = []
    for key, value in defaults.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value == 0:
            continue
        for scale in (0.8, 1.25):
            moved = type(value)(round(value * scale)) if isinstance(value, int) else value * scale
            if moved != value:
                out.append({key: moved})
    return out


def judge_fingerprint(root: Path = Path("src/vnq")) -> str:
    """Hash of the whole package: a run stops if this changes under it."""
    digest = hashlib.sha256()
    for path in sorted(Path(root).rglob("*.py")):
        digest.update(path.as_posix().encode() + path.read_bytes())
    return digest.hexdigest()


__all__ = [
    "CHAMPION_PATH", "CHAMPION_SHA256", "CLIMB", "CONFIRM", "MAX_CONFIRM_LOOKS", "MIN_DSR", "MIN_GAIN", "MIN_NEIGHBOURS_OK", "MIN_RANDOM_PCT",
    "UNLOGGED_TRIALS", "Judge", "Rejected", "Score", "confirm_judge", "judge_fingerprint",
    "load_candidate", "load_pinned", "neighbours", "registered", "trial_count",
]
