"""vnq.g0: the strict all-must-hold G0 verdict gate (DEC-012, DEC-013, D-5).

``verdict`` compares one OOS trial against the fund blends (with and
without DCDE), the VN30 ETF, and Monte Carlo random portfolios, and also
requires the edge to exist in-sample. ``passed`` is ``all(criteria)`` —
any single failure flips the verdict.

Sign convention (checked in ``vnq.sim._internal.engine._metrics``): ``mdd``
is stored *signed*, ``<= 0`` (0 = no drawdown, -0.20 = a 20% peak-to-trough
loss). "No worse than the blend" therefore means
``oos.mdd >= blend_mdd`` (e.g. -0.05 passes against -0.20), even though the
criterion is named ``mdd_le_blend_*`` after the "MDD <= blend" wording in
the research brief, where MDD was a positive magnitude.

DSR is Bailey & Lopez de Prado (2014): ``deflated_sharpe`` takes the
*per-observation* Sharpe (daily Sharpe in ``verdict``, i.e. the annualised
trial Sharpe divided by ``sqrt(252)``) and ``n_obs`` daily observations,
and uses ``math.erf`` for the normal CDF (no extra dependencies).

PBO: the true CSCV probability of backtest overfitting needs a
per-fold performance matrix, which the append-only trial log does not
store. ``probability_of_backtest_overfitting`` is therefore a documented
summary proxy over the logged trial Sharpes (the share of trials with a
non-positive Sharpe), returning ``nan`` for ``n_trials <= 1`` where no
distribution exists. It is reported, never gated on (DEC-012 gates on the
nine criteria below).

D-5 / Q-001: every trial row with ``touches_oos`` truthy or
``end >= 2025-01-01`` is listed FIRST in ``summary_markdown`` under
``## OOS Touch Audit (touches_oos)``, before any criteria table.

This module may import vnq.bench, vnq.trials, vnq.market and vnq.costs:
never vnq.sim, duckdb or httpx.
"""

import math
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING

import pandas as pd

from vnq import trials as _trials
from vnq.bench import blend, covers, part_covered, random_control

if TYPE_CHECKING:
    from vnq.market import Market
    from vnq.trials import TrialResult

_OOS_START = pd.Timestamp("2025-01-01")
_EULER_GAMMA = 0.5772156649015329


@dataclass(frozen=True)
class Criterion:
    name: str
    value: float
    threshold: float
    passed: bool
    detail: str = ""


@dataclass(frozen=True)
class Verdict:
    passed: bool
    criteria: tuple[Criterion, ...]
    touches_oos_rows: pd.DataFrame
    dsr: float
    pbo: float
    n_trials: int
    summary_markdown: str


# --------------------------------------------------------------------------
# statistics helpers
# --------------------------------------------------------------------------


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Inverse normal CDF (Acklam's rational approximation, stdlib only)."""
    p = min(max(float(p), 1e-12), 1.0 - 1e-12)
    a = (-3.969683028665376e01, 2.209460984245205e02, -2.759285984469534e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00)
    b = (-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00)
    plow, phigh = 0.02425, 1.0 - 0.02425
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
        ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
    )


def deflated_sharpe(
    sharpe: float, n_trials: int, n_obs: int, *, skew: float = 0.0, kurt: float = 3.0
) -> float:
    """Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio, a probability in [0, 1].

    ``sharpe`` is the per-observation Sharpe (e.g. daily); ``n_obs`` is the
    number of return observations behind it; ``skew``/``kurt`` are the
    return skewness and (non-excess) kurtosis. More trials deflate the
    observed Sharpe by the expected maximum Sharpe under the null.
    Degenerate inputs (``n_obs < 2``, non-finite Sharpe) return ``0.0``.
    With ``n_trials <= 1`` there is no selection to deflate against, so the
    benchmark max-Sharpe term is 0.
    """
    try:
        sr = float(sharpe)
        trials = int(n_trials)
        obs = int(n_obs)
    except (TypeError, ValueError):
        return 0.0
    if obs < 2 or not math.isfinite(sr):
        return 0.0
    trials = max(trials, 1)
    comp = 1.0 - float(skew) * sr + (float(kurt) - 1.0) / 4.0 * sr * sr
    if comp <= 0 or not math.isfinite(comp):
        comp = 1e-12
    if trials <= 1:
        benchmark = 0.0
    else:
        expected_max = (1.0 - _EULER_GAMMA) * _norm_ppf(1.0 - 1.0 / trials) + _EULER_GAMMA * _norm_ppf(
            1.0 - 1.0 / (trials * math.e)
        )
        benchmark = math.sqrt(comp / (obs - 1)) * expected_max
    dsr = _phi((sr - benchmark) * math.sqrt(obs - 1) / math.sqrt(comp))
    return min(max(dsr, 0.0), 1.0)


def probability_of_backtest_overfitting(trials: pd.DataFrame) -> float:
    """PBO estimate in [0, 1] from logged trial summaries (documented proxy).

    The trial log stores one summary row per trial, not the per-fold
    performance matrix a true CSCV PBO needs, so this estimates overfitting
    risk as the share of trials with a non-positive Sharpe (falling back to
    ``cagr`` when no ``sharpe`` column exists): a search whose typical
    trial loses money is likely selecting luck. Returns ``float("nan")``
    when fewer than two finite trial values exist (including
    ``n_trials <= 1``), where no distribution can be estimated.
    """
    if trials is None or len(trials) == 0:
        return float("nan")
    frame = trials if isinstance(trials, pd.DataFrame) else pd.DataFrame(trials)
    columns = {str(c).strip().lower(): c for c in frame.columns}
    source = next((columns[name] for name in ("sharpe", "cagr") if name in columns), None)
    if source is None:
        return float("nan")
    values = pd.to_numeric(frame[source], errors="coerce").dropna()
    values = values[float("inf") != values]
    if len(values) <= 1:
        return float("nan")
    return float((values <= 0).mean())


def _metrics(nav) -> tuple[float, float, float]:
    """(cagr, sharpe, signed mdd) of a NAV series, engine conventions."""
    if nav is None or len(nav) < 2:
        return 0.0, 0.0, 0.0
    series = pd.to_numeric(nav, errors="coerce").dropna()
    if len(series) < 2:
        return 0.0, 0.0, 0.0
    days = (_as_date(series.index[-1]) - _as_date(series.index[0])).days
    years = days / 365.25
    cagr = 0.0
    if years > 0 and float(series.iloc[0]) > 0 and float(series.iloc[-1]) > 0:
        cagr = (float(series.iloc[-1]) / float(series.iloc[0])) ** (1.0 / years) - 1.0
    returns = series.pct_change().dropna()
    sharpe = 0.0
    if len(returns) >= 2:
        std = float(returns.std(ddof=1))
        if std > 0:
            sharpe = float(returns.mean()) / std * math.sqrt(252.0)
    drawdown = series / series.cummax() - 1.0
    mdd = float(drawdown.min()) if len(drawdown) else 0.0
    return float(cagr), float(sharpe), mdd


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _trial_window(result: "TrialResult") -> tuple[date, date]:
    config = getattr(result, "config", None)
    start = getattr(config, "start", None)
    end = getattr(config, "end", None)
    if start is None or end is None:
        nav = getattr(result, "nav", None)
        if nav is not None and len(nav):
            start = nav.index[0] if start is None else start
            end = nav.index[-1] if end is None else end
    if start is None or end is None:
        raise ValueError("trial result carries no window (config.start/end or nav)")
    return _as_date(start), _as_date(end)


def _is_truthy(value) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return value
    try:
        if pd.isna(value):
            return False
    except (TypeError, ValueError):
        pass
    if isinstance(value, (int, float)):
        return value != 0
    return str(value).strip().lower() in ("true", "1", "yes", "y", "t")


def _touches_oos_rows(trials: pd.DataFrame) -> pd.DataFrame:
    if trials is None or len(trials) == 0:
        return pd.DataFrame(columns=list(getattr(trials, "columns", [])))
    mask = pd.Series(False, index=trials.index)
    columns = {str(c).strip().lower(): c for c in trials.columns}
    if "touches_oos" in columns:
        mask |= trials[columns["touches_oos"]].map(_is_truthy)
    if "end" in columns:
        parsed = pd.to_datetime(trials[columns["end"]], errors="coerce", utc=False)
        mask |= (parsed >= _OOS_START).fillna(False)
    return trials[mask.fillna(False)].copy()


def _fmt(value: float) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return str(value)
    if math.isnan(number):
        return "nan"
    if math.isinf(number):
        return "inf" if number > 0 else "-inf"
    return f"{number:.6g}"


def _md_cell(value) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


_PREFERRED_AUDIT_COLUMNS = (
    "strategy", "start", "end", "cost", "cagr", "sharpe", "mdd",
    "turnover", "touches_oos", "config_hash",
)


def _touches_section(rows: pd.DataFrame) -> str:
    lines = ["## OOS Touch Audit (touches_oos)", ""]
    if rows is None or len(rows) == 0:
        lines.append(
            "No trials touch 2025-01-01 or later (`touches_oos` is empty, D-5/Q-001)."
        )
        return "\n".join(lines)
    preferred = [c for c in _PREFERRED_AUDIT_COLUMNS if c in rows.columns]
    columns = preferred if preferred else list(rows.columns[:8])
    lines.append(f"{len(rows)} trial row(s) touch out-of-sample data (end >= 2025-01-01):")
    lines.append("")
    lines.append("| " + " | ".join(str(c) for c in columns) + " |")
    lines.append("| " + " | ".join("---" for _ in columns) + " |")
    for _, row in rows.iterrows():
        lines.append("| " + " | ".join(_md_cell(row[c]) for c in columns) + " |")
    return "\n".join(lines)


def _criteria_section(criteria: tuple[Criterion, ...]) -> str:
    lines = [
        "## Criteria",
        "",
        "| Criterion | Value | Threshold | Passed | Detail |",
        "| --- | --- | --- | --- | --- |",
    ]
    for c in criteria:
        lines.append(
            f"| {_md_cell(c.name)} | {_fmt(c.value)} | {_fmt(c.threshold)} | "
            f"{'yes' if c.passed else 'no'} | {_md_cell(c.detail)} |"
        )
    return "\n".join(lines)


# --------------------------------------------------------------------------
# verdict
# --------------------------------------------------------------------------


def verdict(
    oos: "TrialResult",
    is_: "TrialResult",
    trials: pd.DataFrame,
    market: "Market",
    *,
    random_n: int = 1000,
    random_seed: int = 0,
) -> Verdict:
    """Strict all-must-hold G0 verdict (DEC-012). See module docstring."""
    trials_frame = trials if isinstance(trials, pd.DataFrame) else pd.DataFrame(trials)
    n_trials = _trials.count(trials_frame)
    oos_start, oos_end = _trial_window(oos)
    is_start, is_end = _trial_window(is_)

    blend_with_s = blend(market, oos_start, oos_end, include_dcde=True)
    blend_no_s = blend(market, oos_start, oos_end, include_dcde=False)
    etf_s = market.series("E1VFVN30", oos_start, oos_end)
    is_blend_with_s = blend(market, is_start, is_end, include_dcde=True)
    is_blend_no_s = blend(market, is_start, is_end, include_dcde=False)

    # A benchmark that stops part way is missing too: comparing with what is left of it would flatter the strategy.
    lost_with = part_covered(market, oos_start, oos_end, include_dcde=True)
    lost_no = [name for name in lost_with if name != "DCDE"]
    lost_is = part_covered(market, is_start, is_end, include_dcde=True)
    has_bw = not lost_with
    has_bn = not lost_no
    has_etf = covers(etf_s, oos_start, oos_end)
    has_is_bw = not lost_is
    has_is_bn = lost_is in ([], ["DCDE"])
    no_bw = f"benchmark blend (with DCDE) unavailable: no full prices for {', '.join(lost_with)}"
    no_bn = f"benchmark blend (no DCDE) unavailable: no full prices for {', '.join(lost_no)}"

    blend_with = _metrics(blend_with_s) if has_bw else (float("nan"), float("nan"), float("nan"))
    blend_no = _metrics(blend_no_s) if has_bn else (float("nan"), float("nan"), float("nan"))
    etf = _metrics(etf_s) if has_etf else (float("nan"), float("nan"), float("nan"))
    is_blend_with = (
        _metrics(is_blend_with_s) if has_is_bw else (float("nan"), float("nan"), float("nan"))
    )
    is_blend_no = (
        _metrics(is_blend_no_s) if has_is_bn else (float("nan"), float("nan"), float("nan"))
    )

    oos_cost = getattr(getattr(oos, "config", None), "cost", "ssi") or "ssi"
    if random_n and int(random_n) > 0:
        try:
            randoms = random_control(
                market, oos, n=int(random_n), seed=int(random_seed), cost=str(oos_cost)
            )
            beats = float((randoms["cagr"] < float(oos.cagr)).mean()) if len(randoms) else 0.0
            random_detail = f"OOS CAGR beats {beats:.1%} of {len(randoms)} random portfolios"
        except Exception as exc:  # a broken benchmark must fail closed, not crash
            beats = 0.0
            random_detail = f"random control unavailable: {exc}"
    else:
        beats = 0.0
        random_detail = "no random portfolios were run (random_n <= 0)"

    def crit(name, value, threshold, passed, detail=""):
        return Criterion(
            name=name,
            value=float(value),
            threshold=float(threshold),
            passed=bool(passed),
            detail=detail,
        )

    # mdd is signed (<= 0): "no worse" is >= against the blend's signed mdd.
    # Missing benchmark series always fail closed.
    is_threshold = (
        max(is_blend_with[0], is_blend_no[0]) if (has_is_bw and has_is_bn) else float("nan")
    )
    criteria = (
        crit(
            "cagr_gt_blend_with_dcde", oos.cagr, blend_with[0],
            has_bw and oos.cagr > blend_with[0],
            "" if has_bw else no_bw,
        ),
        crit(
            "cagr_gt_blend_no_dcde", oos.cagr, blend_no[0],
            has_bn and oos.cagr > blend_no[0],
            "" if has_bn else no_bn,
        ),
        crit(
            "cagr_gt_vn30_etf", oos.cagr, etf[0],
            has_etf and oos.cagr > etf[0],
            "" if has_etf else "E1VFVN30 benchmark series unavailable: no full prices",
        ),
        crit(
            "sharpe_gt_blend_with_dcde", oos.sharpe, blend_with[1],
            has_bw and oos.sharpe > blend_with[1],
            "" if has_bw else no_bw,
        ),
        crit(
            "sharpe_gt_blend_no_dcde", oos.sharpe, blend_no[1],
            has_bn and oos.sharpe > blend_no[1],
            "" if has_bn else no_bn,
        ),
        crit(
            "mdd_le_blend_with_dcde", oos.mdd, blend_with[2],
            has_bw and oos.mdd >= blend_with[2],
            "signed mdd (<=0): higher (closer to 0) is better"
            if has_bw else no_bw,
        ),
        crit(
            "mdd_le_blend_no_dcde", oos.mdd, blend_no[2],
            has_bn and oos.mdd >= blend_no[2],
            "signed mdd (<=0): higher (closer to 0) is better"
            if has_bn else no_bn,
        ),
        crit("beats_random_95pct", beats, 0.95, beats >= 0.95, random_detail),
        crit(
            "edge_not_only_oos",
            is_.cagr,
            is_threshold,
            has_is_bw and has_is_bn and is_.cagr > is_blend_with[0] and is_.cagr > is_blend_no[0],
            "IS CAGR must beat both IS blends (with and without DCDE)"
            if (has_is_bw and has_is_bn) else f"IS benchmark blend unavailable: no full prices for {', '.join(lost_is)}",
        ),
    )
    passed = all(c.passed for c in criteria)

    daily = pd.Series(dtype=float)
    nav = getattr(oos, "nav", None)
    if nav is not None and len(nav) >= 2:
        daily = pd.to_numeric(nav, errors="coerce").pct_change().dropna()
    if len(daily) >= 3 and float(daily.std(ddof=1) or 0.0) > 0:
        skew = float(daily.skew())
        kurt = float(daily.kurt()) + 3.0
    else:
        skew, kurt = 0.0, 3.0
    dsr = deflated_sharpe(
        float(oos.sharpe) / math.sqrt(252.0), n_trials, max(len(daily), 2), skew=skew, kurt=kurt
    )
    pbo = probability_of_backtest_overfitting(trials_frame)
    touches = _touches_oos_rows(trials_frame).reset_index(drop=True)

    lines = [
        _touches_section(touches),
        "",
        "## Verdict",
        "",
        f"- Passed (all criteria must hold): {'YES' if passed else 'NO'}",
        f"- OOS window: {oos_start.isoformat()} to {oos_end.isoformat()}",
        f"- IS window: {is_start.isoformat()} to {is_end.isoformat()}",
        f"- n_trials: {n_trials}",
        f"- DSR: {_fmt(dsr)}",
        f"- PBO: {_fmt(pbo)}",
        "",
        _criteria_section(criteria),
        "",
    ]
    return Verdict(
        passed=passed,
        criteria=criteria,
        touches_oos_rows=touches,
        dsr=float(dsr),
        pbo=float(pbo),
        n_trials=n_trials,
        summary_markdown="\n".join(lines),
    )


def format_report(v: Verdict, *, title: str = "G0 Verdict Report") -> str:
    """Full markdown report: title, OOS audit first, then the verdict body."""
    audit = _touches_section(v.touches_oos_rows)
    body = (v.summary_markdown or "").strip()
    header = "## OOS Touch Audit (touches_oos)"
    if body.startswith(header):
        rest = body[len(header):]
        next_section = rest.find("\n## ")
        body = rest[next_section + 1:].strip() if next_section >= 0 else ""
    parts = [f"# {title}", "", audit, ""]
    if body:
        parts.extend([body, ""])
    if v.criteria and any(c.name not in body for c in v.criteria):
        parts.extend([_criteria_section(tuple(v.criteria)), ""])
    if "DSR" not in body:
        parts.extend(
            [
                "## Statistics",
                "",
                f"- n_trials: {v.n_trials}",
                f"- DSR: {_fmt(v.dsr)}",
                f"- PBO: {_fmt(v.pbo)}",
                "",
            ]
        )
    return "\n".join(parts)
