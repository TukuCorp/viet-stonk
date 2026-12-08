"""C3 quality/value composite strategy (forward-test track).

Implements the ``vnq.strategies.Strategy`` protocol duck-typically (``name``
+ ``rebalance`` + ``target_weights``) while importing nothing from
``vnq.store``/``vnq.sim``/``vnq.trials``/``vnq.strategies`` (D-4 and the
import-linter contracts), so the registry can import it without a cycle.
The strategy uses ONLY ``Market.universe``, ``Market.returns`` and (when the
market object provides it) ``Market.bars`` for traded-value stability, plus
optional pre-extracted point-in-time filing scores in
``params["filing_scores"]`` (ticker -> score). It never reads the store.

Composite (percentile ranks in [0, 1], missing components renormalized out):
steadiness (mean daily return / realized vol) 0.30, low volatility 0.30,
liquidity stability (1 / coefficient of variation of daily traded value)
0.20, filing score 0.20. Tickers with fewer than ``min_history`` returns are
ineligible; ties break by steadiness, then lower volatility, then ticker.
Free statements are restated and undated, so C3 is archive-first and
forward-only: filing scores must be extracted point-in-time by the caller.
"""

from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import pandas as pd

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


def _filing_score_map(raw: Any) -> dict[str, float]:
    if raw is None:
        return {}
    if isinstance(raw, pd.Series):
        items = raw.to_dict().items()
    elif isinstance(raw, Mapping):
        items = raw.items()
    else:
        return {}
    out: dict[str, float] = {}
    for ticker, value in items:
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if number == number and abs(number) != float("inf"):
            out[str(ticker).upper()] = number
    return out


def _liquidity_stability(
    market: Any, tickers: list[str], start: date, on: date
) -> dict[str, float]:
    bars_fn = getattr(market, "bars", None)
    if not callable(bars_fn):
        return {}
    try:
        bars = bars_fn(list(tickers), start, on)
    except Exception:
        return {}
    if bars is None or len(bars) == 0 or "ticker" not in getattr(bars, "columns", []):
        return {}
    value_col = "value_vnd" if "value_vnd" in bars.columns else None
    if value_col is None and "close" in bars.columns and "volume" in bars.columns:
        bars = bars.assign(value_vnd=pd.to_numeric(bars["close"], errors="coerce")
                           * pd.to_numeric(bars["volume"], errors="coerce"))
        value_col = "value_vnd"
    if value_col is None:
        return {}
    out: dict[str, float] = {}
    for ticker, group in bars.groupby("ticker", sort=False):
        values = pd.to_numeric(group[value_col], errors="coerce").dropna()
        values = values[values > 0]
        if len(values) < 2:
            continue
        mean = float(values.mean())
        if mean <= 0:
            continue
        cv = float(values.std(ddof=1) / mean)
        if cv == cv and abs(cv) != float("inf"):
            out[str(ticker).upper()] = 1.0 / (1.0 + cv)
    return out


class C3QualityValue:
    """Quality / low-volatility composite with optional PIT filing scores."""

    name: str = "c3_quality_value"
    rebalance: Literal["W", "M"] = "M"

    def __init__(self, rebalance: Literal["W", "M"] = "M"):
        if rebalance not in ("W", "M"):
            raise ValueError(f"rebalance must be one of ('W', 'M'), got {rebalance!r}")
        self.rebalance = rebalance

    def target_weights(
        self, market, on: date, params: Mapping[str, Any]
    ) -> pd.Series:
        params = dict(params or {})
        top_n = _int_param(params, "top_n", 50)
        n_hold = _int_param(params, "n_hold", 20)
        window = _int_param(params, "window", 60)
        vol_window = _int_param(params, "vol_window", 60)
        min_history = _int_param(params, "min_history", 20)
        max_weight = _float_param(params, "max_weight", 0.10)
        weighting = str(params.get("weighting", "inverse_vol")).strip().lower()
        filing_scores = _filing_score_map(params.get("filing_scores"))

        if top_n < 1:
            raise ValueError(f"top_n must be >= 1, got {top_n}")
        if n_hold < 1:
            raise ValueError(f"n_hold must be >= 1, got {n_hold}")
        if window < 1:
            raise ValueError(f"window must be >= 1, got {window}")
        if vol_window < 1:
            raise ValueError(f"vol_window must be >= 1, got {vol_window}")
        if min_history < 1:
            raise ValueError(f"min_history must be >= 1, got {min_history}")
        if not 0.0 < max_weight <= 1.0:
            raise ValueError(f"max_weight must be in (0, 1], got {max_weight}")
        if weighting not in _VALID_WEIGHTING:
            raise ValueError(f"weighting must be one of {_VALID_WEIGHTING}, got {weighting!r}")

        tickers = [str(t).upper() for t in market.universe(on, top_n)]
        if not tickers:
            return pd.Series(dtype=float)

        needed = max(window, vol_window, min_history)
        start = on - timedelta(days=(needed + 2) * 3 + 30)
        rets = market.returns(tickers, start, on)
        if rets is None or len(rets) == 0 or len(rets.columns) == 0:
            return pd.Series(dtype=float)
        rets = rets.sort_index().apply(pd.to_numeric, errors="coerce")

        records: list[dict[str, Any]] = []
        for ticker in tickers:
            if ticker not in rets.columns:
                continue
            series = rets[ticker].dropna()
            if len(series) < min_history:
                continue
            tail = series.tail(window)
            vol_series = series.tail(vol_window)
            vol = float(vol_series.std(ddof=1)) if len(vol_series) >= 2 else float("nan")
            if pd.notna(vol) and vol < 1e-12:
                vol = 0.0
            mean_ret = float(tail.mean()) if len(tail) else float("nan")
            if not pd.notna(mean_ret):
                continue
            # Steadiness: reward positive drift per unit of realized vol.
            if pd.notna(vol) and vol > 0:
                steadiness = mean_ret / vol
            else:
                steadiness = mean_ret * 100.0 if mean_ret > 0 else mean_ret
            records.append(
                {
                    "ticker": ticker,
                    "vol": vol,
                    "steadiness": float(steadiness),
                    "mean_return": mean_ret,
                    "filing": filing_scores.get(ticker, float("nan")),
                }
            )
        if not records:
            return pd.Series(dtype=float)

        scored = pd.DataFrame(records)
        positive_vols = scored.loc[scored["vol"].notna() & (scored["vol"] > 0), "vol"]
        fill_vol = float(positive_vols.median()) if len(positive_vols) else 1.0
        if not pd.notna(fill_vol) or fill_vol <= 0:
            fill_vol = 1.0
        scored["vol_filled"] = [
            float(v) if pd.notna(v) and v >= 0 else fill_vol for v in scored["vol"]
        ]
        liquidity = _liquidity_stability(market, tickers, start, on)
        scored["liquidity"] = [liquidity.get(str(t), float("nan")) for t in scored["ticker"]]

        components: list[tuple[str, float, pd.Series]] = [
            ("steadiness", 0.30, scored["steadiness"].rank(pct=True, method="average")),
            ("low_vol", 0.30, (-scored["vol_filled"]).rank(pct=True, method="average")),
        ]
        if scored["liquidity"].notna().any():
            components.append(
                ("liquidity", 0.20, scored["liquidity"].rank(pct=True, method="average"))
            )
        if filing_scores and scored["filing"].notna().any():
            filing_filled = scored["filing"].fillna(scored["filing"].median())
            components.append(
                ("filing", 0.20, filing_filled.rank(pct=True, method="average"))
            )
        total_weight = sum(w for _, w, _ in components)
        score = pd.Series(0.0, index=scored.index)
        for _, weight, ranks in components:
            score = score + (weight / total_weight) * ranks.fillna(0.5)
        scored["score"] = score
        scored = scored.sort_values(
            by=["score", "steadiness", "vol_filled", "ticker"],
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

        weights = _capped_weights([str(t) for t in selected["ticker"]], raw, max_weight)
        out = pd.Series(weights, dtype=float)
        out = out[out > 0].sort_index()
        out = out.clip(lower=0.0, upper=max_weight)
        total = float(out.sum()) if len(out) else 0.0
        if total > 1.0:
            out = out * (1.0 / total)
        return out.astype(float)
