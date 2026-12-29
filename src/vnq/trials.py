"""vnq.trials: the only public way to run a simulation (owns invariant I3).

`run()` executes the sim engine, appends exactly one row to `trials.tsv`
before returning (no opt-out), and only then hands back the result. The log
is append-only: rows are never edited, deleted or reordered.
"""

import csv
import hashlib
import json
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

from vnq.costs import COSTS
from vnq.sim._internal.engine import simulate
from vnq.strategies import STRATEGIES

if TYPE_CHECKING:
    from vnq.store import Store

TRIAL_COLUMNS: tuple[str, ...] = (
    "ts",
    "git_sha",
    "dirty",
    "config_hash",
    "strategy",
    "params_json",
    "start",
    "end",
    "cost",
    "cagr",
    "sharpe",
    "mdd",
    "turnover",
    "touches_oos",
)

OOS_START = date(2025, 1, 1)
# 24 exact runs and 538 screens from the 2026-12-13 lanes that trials.tsv never saw.
UNLOGGED_TRIALS = 562


@dataclass(frozen=True)
class TrialConfig:
    strategy: str
    params: Mapping[str, Any]
    start: date
    end: date
    cost: str = "ssi"


@dataclass(frozen=True)
class TrialResult:
    config: TrialConfig
    config_hash: str
    nav: pd.Series
    trades: pd.DataFrame
    cagr: float
    sharpe: float
    mdd: float
    turnover: float
    touches_oos: bool


def _params_json(params: Mapping[str, Any]) -> str:
    return json.dumps(dict(params or {}), sort_keys=True, separators=(",", ":"), default=str)


def _config_hash(config: TrialConfig) -> str:
    payload = json.dumps(
        {
            "strategy": config.strategy,
            "params_json": _params_json(config.params),
            "start": config.start.isoformat(),
            "end": config.end.isoformat(),
            "cost": config.cost,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _git_info(cwd: Path) -> tuple[str, bool]:
    """(HEAD sha, dirty) for the repo containing `cwd`; ("unknown", False)
    when git is unavailable there (e.g. a tmp_path outside any repo)."""
    for base in (cwd, None):
        try:
            sha = subprocess.run(
                ["git", "rev-parse", "HEAD"],
                cwd=str(base) if base else None,
                capture_output=True, text=True, timeout=10, check=True,
            ).stdout.strip()
            status = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=str(base) if base else None,
                capture_output=True, text=True, timeout=10, check=True,
            ).stdout
            return (sha or "unknown"), bool(status.strip())
        except (OSError, subprocess.SubprocessError):
            continue
    return "unknown", False


def _append_row(trials_path: Path, row: dict[str, Any]) -> None:
    trials_path = Path(trials_path)
    trials_path.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not trials_path.is_file() or trials_path.stat().st_size == 0
    with trials_path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=list(TRIAL_COLUMNS), delimiter="\t", lineterminator="\n"
        )
        if needs_header:
            writer.writeheader()
        writer.writerow(row)


def run(
    config: TrialConfig,
    store: "Store",
    *,
    trials_path: Path = Path("trials.tsv"),
    market_factory=None,
) -> TrialResult:
    """Run one trial: simulate, append its `trials.tsv` row, then return.

    Raises ValueError for an unknown strategy/cost or invalid target
    weights; a failed run appends nothing (it produced no result to log).
    """
    if config.strategy not in STRATEGIES:
        raise ValueError(
            f"unknown strategy {config.strategy!r}: expected one of {sorted(STRATEGIES)}"
        )
    if config.cost not in COSTS:
        raise ValueError(
            f"unknown cost preset {config.cost!r}: expected one of {sorted(COSTS)}"
        )
    strategy = STRATEGIES[config.strategy]
    result = simulate(
        strategy,
        dict(config.params or {}),
        config.start,
        config.end,
        COSTS[config.cost],
        store,
        market_factory=market_factory,
    )
    touches_oos = config.end >= OOS_START
    config_hash = _config_hash(config)
    git_sha, dirty = _git_info(Path(trials_path).resolve().parent)
    _append_row(
        Path(trials_path),
        {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "git_sha": git_sha,
            "dirty": dirty,
            "config_hash": config_hash,
            "strategy": config.strategy,
            "params_json": _params_json(config.params),
            "start": config.start.isoformat(),
            "end": config.end.isoformat(),
            "cost": config.cost,
            "cagr": result.cagr,
            "sharpe": result.sharpe,
            "mdd": result.mdd,
            "turnover": result.turnover,
            "touches_oos": touches_oos,
        },
    )
    return TrialResult(
        config=config,
        config_hash=config_hash,
        nav=result.nav,
        trades=result.trades,
        cagr=result.cagr,
        sharpe=result.sharpe,
        mdd=result.mdd,
        turnover=result.turnover,
        touches_oos=touches_oos,
    )


def history(trials_path: Path = Path("trials.tsv")) -> pd.DataFrame:
    """Every logged trial row. A missing log yields an empty frame with the
    trial columns."""
    path = Path(trials_path)
    if not path.is_file() or path.stat().st_size == 0:
        return pd.DataFrame(columns=list(TRIAL_COLUMNS))
    return pd.read_csv(path, sep="\t")


def count(log: pd.DataFrame) -> int:
    """Distinct configurations ever tried, including those the log never saw.
    Every gate that corrects for luck uses this one number."""
    return UNLOGGED_TRIALS + (int(log["config_hash"].nunique()) if len(log) else 0)
