"""C4 ablation: deterministic baseline vs agent-filtered overlay (IS only).

Both legs run through ``vnq.trials.run`` (invariant I3) on in-sample dates
only; any window with ``end >= 2025-01-01`` is rejected (DEC-007). The
overlay is either a strategy-like object (``name``/``rebalance``/
``target_weights``) or a callable applied to the baseline weights:

- ``overlay_fn(market, on, weights) -> weights`` transforms target weights
  (e.g. scale to cash when a ``MacroBrief`` built from ``market.view`` says
  risk-off), or ``overlay_fn(weights) -> weights`` for a weights-only filter,
  or
- ``overlay_fn(market, on) -> scale`` multiplies baseline weights by a
  cash scale (values are clipped to keep weights long-only, sum <= 1).

``vnq.trials``/``vnq.strategies`` are imported lazily so this module stays
cycle-free at import time; temporary registry entries are always restored.
"""

import inspect
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

from vnq.agents._types import AblationResult
from vnq.agents.researcher import check_is_window, registered_strategy, strategy_name

if TYPE_CHECKING:  # pragma: no cover - typing only
    from vnq.store import Store
    from vnq.strategies import Strategy


def _is_strategy_like(obj: Any) -> bool:
    return hasattr(obj, "target_weights") and hasattr(obj, "name")


def _resolve_baseline(baseline_strategy: Any) -> Any:
    if _is_strategy_like(baseline_strategy):
        return baseline_strategy
    if isinstance(baseline_strategy, str):
        from vnq.strategies import STRATEGIES

        if baseline_strategy not in STRATEGIES:
            raise ValueError(
                f"unknown baseline strategy {baseline_strategy!r}: "
                f"expected one of {sorted(STRATEGIES)}"
            )
        return STRATEGIES[baseline_strategy]
    raise ValueError(
        "baseline_strategy must be a registered strategy name or a strategy "
        f"object with name/rebalance/target_weights, got {baseline_strategy!r}"
    )


def _overlay_arity(overlay_fn: Callable) -> int:
    """Positional arity: 1 = (weights), 2 = (market, on) scale, >=3 = full."""
    try:
        signature = inspect.signature(overlay_fn)
    except (TypeError, ValueError):
        return 3
    params = [
        p
        for p in signature.parameters.values()
        if p.kind
        in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    ]
    if any(p.kind == inspect.Parameter.VAR_POSITIONAL for p in signature.parameters.values()):
        return 3
    return len(params)


class _OverlayStrategy:
    """Baseline weights filtered through an agent overlay callable."""

    def __init__(self, baseline: Any, overlay_fn: Callable, name: str):
        self._baseline = baseline
        self._overlay_fn = overlay_fn
        self._arity = _overlay_arity(overlay_fn)
        self.name = name
        self.rebalance = getattr(baseline, "rebalance", "M")

    def target_weights(self, market, on: date, params: Mapping[str, Any]) -> pd.Series:
        weights = self._baseline.target_weights(market, on, params)
        if weights is None:
            weights = pd.Series(dtype=float)
        weights = pd.Series(weights, dtype=float).fillna(0.0).clip(lower=0.0)
        if self._arity == 1:
            out = self._overlay_fn(weights)
            out = pd.Series(out, dtype=float).fillna(0.0).clip(lower=0.0)
        elif self._arity >= 3:
            out = self._overlay_fn(market, on, weights)
            out = pd.Series(out, dtype=float).fillna(0.0).clip(lower=0.0)
        else:
            scale = float(self._overlay_fn(market, on))
            if scale != scale or abs(scale) == float("inf"):
                raise ValueError(f"overlay scale must be finite, got {scale!r}")
            out = (weights * max(0.0, scale)).clip(lower=0.0)
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        return out.astype(float)


def run_c4_ablation(
    baseline_strategy: str | "Strategy",
    overlay_fn: Callable | Any,
    start: date,
    end: date,
    store: "Store",
    trials_path: Path,
    *,
    params: Mapping[str, Any] | None = None,
    overlay_params: Mapping[str, Any] | None = None,
    cost: str = "ssi",
    market_factory=None,
    windows: Sequence[tuple[date, date]] | None = None,
) -> AblationResult:
    """Compare baseline vs overlay on IS dates via ``vnq.trials.run``.

    The primary window is (``start``, ``end``); ``windows`` may add extra
    (start, end) windows whose per-window deltas feed the ``*_spread``
    fields. Deltas are overlay minus baseline on the primary window.
    """
    check_is_window(start, end)
    extra_windows = [(s, e) for s, e in (windows or [])]
    for win_start, win_end in extra_windows:
        check_is_window(win_start, win_end)

    baseline = _resolve_baseline(baseline_strategy)
    baseline_name = strategy_name(baseline)
    base_params = dict(params or {})
    over_params = dict(base_params if overlay_params is None else overlay_params)

    if _is_strategy_like(overlay_fn):
        overlay = overlay_fn
        overlay_name = strategy_name(overlay)
    elif callable(overlay_fn):
        overlay_name = f"{baseline_name}__agent_overlay"
        overlay = _OverlayStrategy(baseline, overlay_fn, overlay_name)
    else:
        raise ValueError(
            "overlay_fn must be a callable or a strategy-like object, "
            f"got {overlay_fn!r}"
        )

    from vnq.trials import TrialConfig, run as trial_run

    trials_path = Path(trials_path)

    def _run(name: str, run_params: Mapping[str, Any], win_start: date, win_end: date):
        return trial_run(
            TrialConfig(
                strategy=name, params=dict(run_params), start=win_start, end=win_end, cost=cost
            ),
            store,
            trials_path=trials_path,
            market_factory=market_factory,
        )

    def _run_window(win_start: date, win_end: date):
        base_res = _run(baseline_name, base_params, win_start, win_end)
        over_res = _run(overlay_name, over_params, win_start, win_end)
        return base_res, over_res

    with registered_strategy(baseline), registered_strategy(overlay):
        primary_base, primary_over = _run_window(start, end)
        deltas: list[tuple[float, float, float]] = [
            (
                float(primary_over.cagr) - float(primary_base.cagr),
                float(primary_over.sharpe) - float(primary_base.sharpe),
                float(primary_over.mdd) - float(primary_base.mdd),
            )
        ]
        for win_start, win_end in extra_windows:
            base_res, over_res = _run_window(win_start, win_end)
            deltas.append(
                (
                    float(over_res.cagr) - float(base_res.cagr),
                    float(over_res.sharpe) - float(base_res.sharpe),
                    float(over_res.mdd) - float(base_res.mdd),
                )
            )

    def _spread(index: int) -> float:
        values = [d[index] for d in deltas]
        return float(max(values) - min(values)) if values else 0.0

    return AblationResult(
        baseline_strategy=baseline_name,
        overlay_strategy=overlay_name,
        start=start,
        end=end,
        cost=cost,
        baseline_cagr=float(primary_base.cagr),
        overlay_cagr=float(primary_over.cagr),
        delta_cagr=float(primary_over.cagr) - float(primary_base.cagr),
        baseline_sharpe=float(primary_base.sharpe),
        overlay_sharpe=float(primary_over.sharpe),
        delta_sharpe=float(primary_over.sharpe) - float(primary_base.sharpe),
        baseline_mdd=float(primary_base.mdd),
        overlay_mdd=float(primary_over.mdd),
        delta_mdd=float(primary_over.mdd) - float(primary_base.mdd),
        baseline_turnover=float(primary_base.turnover),
        overlay_turnover=float(primary_over.turnover),
        delta_turnover=float(primary_over.turnover) - float(primary_base.turnover),
        baseline_config_hash=str(primary_base.config_hash),
        overlay_config_hash=str(primary_over.config_hash),
        n_windows=len(deltas),
        delta_cagr_spread=_spread(0),
        delta_sharpe_spread=_spread(1),
        delta_mdd_spread=_spread(2),
    )
