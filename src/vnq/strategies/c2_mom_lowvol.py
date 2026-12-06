"""C2 systematic strategy: liquid-universe momentum + low-volatility tilt.

Monthly (by default) over the ADTV-ranked liquid universe
(`market.universe`), C2 scores each eligible ticker by a cross-sectional
blend of cumulative momentum and low realized volatility, holds the top
`n_hold` names, and returns long-only target weights (rest is cash).

Scoring, per ticker, from daily total returns (`market.returns`) ending at
`on` (optionally skipping the most recent `skip_window` returns):

- momentum = compounded return over the last `mom_window` non-NaN returns
- volatility = sample std over the last `vol_window` non-NaN returns
- score = (1 - vol_weight) * momentum_rank_pct
        + vol_weight * low_volatility_rank_pct   (pct ranks in [0, 1])

Tickers with fewer than `min_history` non-NaN returns are ineligible.
Ties break deterministically by higher momentum, then lower volatility,
then ticker name. NaN volatility is filled with the median positive
volatility (1.0 if none exists); zero volatility is a genuine lowest
volatility for ranking but falls back to that same median for
inverse-vol weighting, so weights are always finite.

Weighting: `"inverse_vol"` (default) weights selected names in inverse
proportion to filled volatility; `"equal"` weights them equally. Raw
weights are normalized to sum to 1 under the per-name `max_weight` cap
with iterative redistribution to uncapped names; if every selected name
is capped, the unallocated remainder stays in cash. Final weights are
always finite, >= 0, capped at `max_weight`, and sum to <= 1.

Params (defaults from research/2026-12-04_vn-agentic-beat-funds.md §5):
    top_n=50, n_hold=20, mom_window=20, skip_window=0, vol_window=20,
    vol_weight=0.5, min_history=15, max_weight=0.10,
    weighting="inverse_vol".

Rebalance cadence is an instance attribute (`rebalance`, default "M")
because the simulator reads it from the strategy object; override via
`C2MomLowVol(rebalance="W")`. A `rebalance` entry in `params` is
validated ("W"/"M") but does not change the simulator's cadence mid-run.

Strategies receive a `Market`, never a `Store` or `View` (D-4), and return
target weights — never orders. This module must never import `vnq.store`
or `vnq.sim` (import-linter contract); it uses only `market.universe`
and `market.returns`.
"""

from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import pandas as pd

_VALID_REBALANCE = ("W", "M")
_VALID_WEIGHTING = ("equal", "inverse_vol")


def _int_param(params: Mapping[str, Any], name: str, default: int) -> int:
    try:
        return int(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer, got {params.get(name)!r}") from exc


def _float_param(params: Mapping[str, Any], name: str, default: float) -> float:
    try:
        return float(params.get(name, default))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a number, got {params.get(name)!r}") from exc


def _capped_weights(tickers: list[str], raw: list[float], cap: float) -> dict[str, float]:
    """Normalize `raw` to sum <= 1 respecting the per-name cap.

    Excess over the cap is redistributed to uncapped names in proportion
    to their raw weights; if every name caps out, the remainder is cash.
    """
    weights: dict[str, float] = {}
    active = [i for i, r in enumerate(raw) if r > 0]
    remaining = 1.0
    while active and remaining > 1e-12:
        total_raw = sum(raw[i] for i in active)
        if total_raw <= 0:
            break
        shares = {i: remaining * raw[i] / total_raw for i in active}
        over = [i for i in active if shares[i] > cap + 1e-12]
        if not over:
            for i in active:
                weights[tickers[i]] = shares[i]
            break
        for i in over:
            weights[tickers[i]] = cap
            remaining -= cap
            active.remove(i)
    return weights


class C2MomLowVol:
    """Liquid-universe momentum with a low-volatility tilt (monthly)."""

    name: str = "c2_mom_lowvol"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in _VALID_REBALANCE:
            raise ValueError(f"rebalance must be one of {_VALID_REBALANCE}, got {rebalance!r}")
        self.rebalance = rebalance

    def target_weights(
        self, market, on: date, params: Mapping[str, Any]
    ) -> pd.Series:
        params = dict(params or {})
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 20)
        mom_window = _int_param(params, "mom_window", 20)
        skip_window = _int_param(params, "skip_window", 0)
        vol_window = _int_param(params, "vol_window", 20)
        vol_weight = _float_param(params, "vol_weight", 0.5)
        min_history = _int_param(params, "min_history", 15)
        max_weight = _float_param(params, "max_weight", 0.10)
        weighting = str(params.get("weighting", "inverse_vol")).strip().lower()
        rebalance_param = str(params.get("rebalance", self.rebalance))

        if top_n < 1:
            raise ValueError(f"top_n must be >= 1, got {top_n}")
        if n_hold < 1:
            raise ValueError(f"n_hold must be >= 1, got {n_hold}")
        if mom_window < 1:
            raise ValueError(f"mom_window must be >= 1, got {mom_window}")
        if skip_window < 0:
            raise ValueError(f"skip_window must be >= 0, got {skip_window}")
        if vol_window < 1:
            raise ValueError(f"vol_window must be >= 1, got {vol_window}")
        if not 0.0 <= vol_weight <= 1.0:
            raise ValueError(f"vol_weight must be in [0, 1], got {vol_weight}")
        if min_history < 1:
            raise ValueError(f"min_history must be >= 1, got {min_history}")
        if not 0.0 < max_weight <= 1.0:
            raise ValueError(f"max_weight must be in (0, 1], got {max_weight}")
        if weighting not in _VALID_WEIGHTING:
            raise ValueError(
                f"weighting must be one of {_VALID_WEIGHTING}, got {weighting!r}"
            )
        if rebalance_param not in _VALID_REBALANCE:
            raise ValueError(
                f"rebalance must be one of {_VALID_REBALANCE}, got {rebalance_param!r}"
            )

        tickers = [str(t) for t in market.universe(on, top_n)]
        if not tickers:
            return pd.Series(dtype=float)

        # Calendar lookback generously covers the needed trading-day rows.
        needed = max(
            mom_window + skip_window, vol_window + skip_window, min_history + skip_window
        )
        start = on - timedelta(days=(needed + 2) * 3 + 30)
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0 or len(rets.columns) == 0:
            return pd.Series(dtype=float)
        rets = rets.sort_index().apply(pd.to_numeric, errors="coerce")
        if skip_window:
            if skip_window >= len(rets):
                return pd.Series(dtype=float)
            rets = rets.iloc[:-skip_window]

        records: list[dict[str, Any]] = []
        for ticker in tickers:
            if ticker not in rets.columns:
                continue
            series = rets[ticker].dropna()
            if len(series) < min_history:
                continue
            momentum = float((1.0 + series.tail(mom_window)).prod() - 1.0)
            if not pd.notna(momentum) or momentum in (float("inf"), float("-inf")):
                continue
            vol_series = series.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            if pd.notna(vol) and vol < 1e-12:
                # Constant returns: snap float-noise std to a true zero so
                # all zero-volatility names tie (and use the fallback below).
                vol = 0.0
            records.append({"ticker": ticker, "momentum": momentum, "vol": vol})
        if not records:
            return pd.Series(dtype=float)

        scored = pd.DataFrame(records)
        positive_vols = scored.loc[
            scored["vol"].notna() & (scored["vol"] > 0), "vol"
        ]
        fill_vol = float(positive_vols.median()) if len(positive_vols) else 1.0
        if not pd.notna(fill_vol) or fill_vol <= 0:
            fill_vol = 1.0
        scored["vol_filled"] = [
            float(v) if pd.notna(v) and v >= 0 else fill_vol for v in scored["vol"]
        ]
        scored["mom_rank"] = scored["momentum"].rank(pct=True, method="average")
        scored["lowvol_rank"] = (-scored["vol_filled"]).rank(pct=True, method="average")
        scored["score"] = (
            (1.0 - vol_weight) * scored["mom_rank"]
            + vol_weight * scored["lowvol_rank"]
        )
        scored = scored.sort_values(
            by=["score", "momentum", "vol_filled", "ticker"],
            ascending=[False, False, True, True],
            kind="stable",
        )
        selected = scored.head(n_hold)

        if weighting == "equal":
            raw = [1.0] * len(selected)
        else:
            raw = [
                (1.0 / float(v)) if float(v) > 0 else (1.0 / fill_vol)
                for v in selected["vol_filled"]
            ]
            if not raw or sum(raw) <= 0:
                raw = [1.0] * len(selected)

        weights = _capped_weights(
            [str(t) for t in selected["ticker"]], raw, max_weight
        )
        out = pd.Series(weights, dtype=float)
        out = out[out > 0].sort_index()
        out = out.clip(lower=0.0, upper=max_weight)
        out = out[[bool(pd.notna(v)) and v not in (float("inf"),) for v in out]]
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        return out.astype(float)
