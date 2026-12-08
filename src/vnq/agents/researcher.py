"""Factor researcher agent: multi-seed runs through ``vnq.trials.run`` only.

Every configuration runs via ``vnq.trials.run`` (invariant I3) so each one
appends exactly one ``trials.tsv`` row. Windows touching the locked
out-of-sample period (``end >= 2025-01-01``) are hard-rejected with a
DEC-007 error before any trial is launched. ``vnq.trials``/``vnq.strategies``
are imported lazily inside functions so importing this package never pulls
the simulator or strategy registry in at module load time.
"""

import statistics
from collections.abc import Mapping, Sequence
from itertools import product
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

from vnq.agents._types import FactorProposal, SeedRunSummary

if TYPE_CHECKING:  # pragma: no cover - typing only, never executed at runtime
    from vnq.store import Store
    from vnq.strategies import Strategy

DEC007_END = date(2025, 1, 1)


def check_is_window(start: date, end: date) -> None:
    """Reject OOS-touching or inverted windows (DEC-007 hard rule)."""
    if end >= DEC007_END:
        raise ValueError(
            f"end {end.isoformat()} >= 2025-01-01 touches the locked out-of-sample "
            "window (DEC-007): agent-layer backtests are in-sample only"
        )
    if start >= end:
        raise ValueError(f"start {start.isoformat()} must be before end {end.isoformat()}")


@contextmanager
def registered_strategy(strategy_obj: Any):
    """Temporarily register a strategy object under its ``.name`` in STRATEGIES.

    ``vnq.trials.run`` only accepts names present in the registry. When the
    researcher/ablation is handed a live strategy object that is not (yet)
    the registered instance, this context manager swaps it in for the run
    and restores the previous registry entry afterwards, even on failure.
    """
    from vnq.strategies import STRATEGIES

    name = str(getattr(strategy_obj, "name", "") or "")
    if not name:
        raise ValueError("strategy object has no usable .name attribute")
    missing = name not in STRATEGIES
    previous = STRATEGIES.get(name)
    if missing or previous is not strategy_obj:
        STRATEGIES[name] = strategy_obj
    try:
        yield name
    finally:
        if missing:
            STRATEGIES.pop(name, None)
        elif previous is not strategy_obj:
            STRATEGIES[name] = previous


def strategy_name(strategy: str | "Strategy") -> str:
    if isinstance(strategy, str):
        if not strategy:
            raise ValueError("strategy name must be non-empty")
        return strategy
    name = str(getattr(strategy, "name", "") or "")
    if not name:
        raise ValueError("strategy object has no usable .name attribute")
    return name


def _normalize_grid(
    param_grid: Sequence[Mapping[str, Any]] | Mapping[str, Any],
) -> list[dict[str, Any]]:
    """Accept a list of config dicts or a {param: [values]} grid mapping."""
    if isinstance(param_grid, Mapping):
        keys = list(param_grid.keys())
        value_lists: list[list[Any]] = []
        for key in keys:
            value = param_grid[key]
            if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
                value_lists.append([value])
            else:
                value_lists.append(list(value))
        if not keys:
            return [{}]
        if any(len(values) == 0 for values in value_lists):
            return []
        return [dict(zip(keys, combo, strict=True)) for combo in product(*value_lists)]
    return [dict(p or {}) for p in param_grid]


def run_multi_seed(
    strategy: str | "Strategy",
    param_grid: Sequence[Mapping[str, Any]] | Mapping[str, Any],
    start: date,
    end: date,
    store: "Store",
    trials_path: Path,
    cost: str = "ssi",
    *,
    market_factory=None,
) -> list[SeedRunSummary]:
    """Run every param config through ``vnq.trials.run``; return ranked summaries.

    ``param_grid`` is either a sequence of config mappings or a
    ``{param: [values]}`` mapping expanded by cartesian product.

    Ranking is Sharpe descending, then CAGR descending, then config hash for
    a deterministic tiebreak. Each summary carries the batch spread
    (``cagr_min``/``cagr_median``/``cagr_max``, sample ``sharpe_std`` with
    ddof=1, and ``mdd_worst`` = the minimum MDD across the batch).
    """
    check_is_window(start, end)
    grid = _normalize_grid(param_grid)
    if not grid:
        raise ValueError("param_grid must contain at least one configuration")
    name = strategy_name(strategy)

    from vnq.trials import TrialConfig, run as trial_run

    def _run_all() -> list[Any]:
        results = []
        for params in grid:
            config = TrialConfig(
                strategy=name, params=dict(params), start=start, end=end, cost=cost
            )
            results.append(
                trial_run(
                    config, store, trials_path=Path(trials_path), market_factory=market_factory
                )
            )
        return results

    if isinstance(strategy, str):
        results = _run_all()
    else:
        with registered_strategy(strategy):
            results = _run_all()

    cagrs = [float(r.cagr) for r in results]
    sharpes = [float(r.sharpe) for r in results]
    spread = {
        "cagr_min": min(cagrs),
        "cagr_median": float(statistics.median(cagrs)),
        "cagr_max": max(cagrs),
        "sharpe_std": float(statistics.stdev(sharpes)) if len(sharpes) > 1 else 0.0,
        "mdd_worst": min(float(r.mdd) for r in results),
    }
    ranked = sorted(
        results, key=lambda r: (-float(r.sharpe), -float(r.cagr), str(r.config_hash))
    )
    return [
        SeedRunSummary(
            strategy=name,
            params=dict(r.config.params or {}),
            start=start,
            end=end,
            cost=cost,
            cagr=float(r.cagr),
            sharpe=float(r.sharpe),
            mdd=float(r.mdd),
            turnover=float(r.turnover),
            config_hash=str(r.config_hash),
            rank=index + 1,
            **spread,
        )
        for index, r in enumerate(ranked)
    ]


def propose_candidates(
    summaries: Sequence[SeedRunSummary], *, top_n: int = 3, min_sharpe: float | None = None
) -> list[FactorProposal]:
    """Convert the top ranked IS summaries into structured factor proposals."""
    if top_n < 1:
        raise ValueError(f"top_n must be >= 1, got {top_n}")
    ordered = sorted(
        summaries,
        key=lambda s: (s.rank if s.rank else 10**9, -float(s.sharpe), -float(s.cagr)),
    )
    if min_sharpe is not None:
        ordered = [s for s in ordered if float(s.sharpe) >= float(min_sharpe)]
    proposals: list[FactorProposal] = []
    for summary in ordered[:top_n]:
        evidence = {
            "cagr": float(summary.cagr),
            "sharpe": float(summary.sharpe),
            "mdd": float(summary.mdd),
            "turnover": float(summary.turnover),
            "cagr_min": float(summary.cagr_min),
            "cagr_median": float(summary.cagr_median),
            "cagr_max": float(summary.cagr_max),
            "sharpe_std": float(summary.sharpe_std),
            "mdd_worst": float(summary.mdd_worst),
        }
        start_txt = summary.start.isoformat() if summary.start else "?"
        end_txt = summary.end.isoformat() if summary.end else "?"
        hypothesis = (
            f"Top-ranked {summary.strategy} configuration (rank {summary.rank}) with "
            f"params {dict(summary.params)} sustains Sharpe {summary.sharpe:.2f} and "
            f"CAGR {summary.cagr:.1%} at worst drawdown {summary.mdd:.1%} over "
            f"{start_txt}..{end_txt}; promote to the critic panel before any forward test."
        )
        proposals.append(
            FactorProposal(
                strategy=summary.strategy,
                params=dict(summary.params),
                hypothesis=hypothesis,
                rationale=(
                    f"rank {summary.rank}; sharpe={summary.sharpe:.2f}; "
                    f"cagr={summary.cagr:.1%}; mdd={summary.mdd:.1%}; "
                    f"batch cagr median={summary.cagr_median:.1%}, "
                    f"sharpe spread={summary.sharpe_std:.2f}"
                ),
                evidence=evidence,
                config_hash=summary.config_hash,
                rank=summary.rank,
                start=summary.start,
                end=summary.end,
                cost=summary.cost,
            )
        )
    return proposals
