"""Monthly post-mortem agent: deterministic NAV-vs-benchmark attribution.

``generate_postmortem`` aligns the strategy and benchmark NAVs on their
common dates, then computes total/active return, tracking error, the worst
drawdown window (peak date, trough date, negative depth), annualized
turnover/cost drag from the simulator trade frame, and rule-based action
items. ``format_postmortem_md`` renders the report as concise markdown.
"""

from datetime import date
from typing import Any

import pandas as pd

from vnq.agents._types import PostMortemReport

_TRADING_DAYS_YEAR = 252.0
_DAYS_YEAR = 365.25


def _to_series(nav: Any, label: str) -> pd.Series:
    if nav is None:
        raise ValueError(f"{label} NAV series is required")
    series = nav if isinstance(nav, pd.Series) else pd.Series(nav)
    series = pd.to_numeric(series, errors="coerce")
    series = series.dropna()
    if len(series) == 0:
        raise ValueError(f"{label} NAV series is empty after dropping missing values")
    dates = pd.to_datetime(series.index, errors="coerce")
    if dates.isna().any():
        raise ValueError(f"{label} NAV index must be dates")
    series.index = pd.Index([d.date() for d in dates])
    series = series.sort_index()
    series = series[~series.index.duplicated(keep="last")]
    return series.astype(float)


def _cagr(values: pd.Series) -> float:
    if len(values) < 2:
        return 0.0
    days = (values.index[-1] - values.index[0]).days
    if days <= 0 or float(values.iloc[0]) <= 0 or float(values.iloc[-1]) <= 0:
        return 0.0
    years = days / _DAYS_YEAR
    return float((float(values.iloc[-1]) / float(values.iloc[0])) ** (1.0 / years) - 1.0)


def _annualized_vol(daily: pd.Series) -> float:
    if len(daily) < 2:
        return 0.0
    vol = float(daily.std(ddof=1) * (_TRADING_DAYS_YEAR**0.5))
    return vol if vol == vol and abs(vol) != float("inf") else 0.0


def _worst_drawdown(nav: pd.Series) -> tuple[date | None, date | None, float]:
    if len(nav) == 0:
        return None, None, 0.0
    running_max = nav.cummax()
    drawdown = nav / running_max - 1.0
    trough_pos = int(drawdown.to_numpy().argmin())
    depth = float(drawdown.iloc[trough_pos])
    peak_pos = int(nav.iloc[: trough_pos + 1].to_numpy().argmax())
    return nav.index[peak_pos], nav.index[trough_pos], depth


def _trade_summary(trades: Any, nav: pd.Series) -> tuple[float, float, float, int]:
    if trades is None:
        return 0.0, 0.0, 0.0, 0
    frame = trades if isinstance(trades, pd.DataFrame) else pd.DataFrame(trades)
    n_trades = int(len(frame))
    if n_trades == 0:
        return 0.0, 0.0, 0.0, 0
    total_cost = 0.0
    if "cost" in frame.columns:
        total_cost = float(pd.to_numeric(frame["cost"], errors="coerce").fillna(0.0).sum())
    mean_nav = float(nav.mean()) if len(nav) else 0.0
    cost_drag = float(total_cost / mean_nav) if mean_nav > 0 else 0.0
    turnover = 0.0
    if "notional" in frame.columns and len(nav) >= 2:
        years = max((nav.index[-1] - nav.index[0]).days, 0) / _DAYS_YEAR
        notional = float(pd.to_numeric(frame["notional"], errors="coerce").fillna(0.0).sum())
        if years > 0 and mean_nav > 0:
            turnover = float(0.5 * notional / mean_nav / years)
    return turnover, total_cost, cost_drag, n_trades


def _action_items(report_fields: dict[str, Any]) -> tuple[str, ...]:
    items: list[str] = []
    if report_fields["dd_depth"] <= -0.20:
        items.append(
            "Investigate the worst drawdown window and state whether its cause "
            "would have been visible point-in-time before the trough."
        )
    if report_fields["active_return"] < 0:
        items.append(
            "Review the underperformance versus benchmark: attribute it to "
            "beta, selection and costs before proposing any change."
        )
    if report_fields["tracking_error"] > 0.15:
        items.append(
            "Tracking error exceeds 15% annualized: check concentration and "
            "whether position caps still bind."
        )
    if report_fields["turnover"] > 2.0:
        items.append(
            "Turnover exceeds 2.0x per year: confirm the gross edge clears "
            "the modelled friction drag."
        )
    if report_fields["cost_drag"] > 0.02:
        items.append(
            "Cost drag exceeds 2% of mean NAV: re-check the broker cost "
            "preset against realized commissions."
        )
    if not items:
        items.append("No breach thresholds hit this period; retain current rules unchanged.")
    items.append(
        "Pre-register any rule change from this review and count it as a "
        "new trial in trials.tsv via vnq.trials.run."
    )
    return tuple(items)


def generate_postmortem(
    strategy: str,
    nav: pd.Series,
    benchmark_nav: pd.Series,
    trades: pd.DataFrame | None = None,
    *,
    period_label: str = "",
) -> PostMortemReport:
    """Compute the structured post-mortem for one NAV vs benchmark window."""
    left = _to_series(nav, "strategy")
    right = _to_series(benchmark_nav, "benchmark")
    aligned = pd.concat([left.rename("nav"), right.rename("bench")], axis=1, join="inner").dropna()
    if len(aligned) == 0:
        raise ValueError("strategy and benchmark NAVs share no common dates")
    nav_a = aligned["nav"].astype(float)
    bench_a = aligned["bench"].astype(float)

    total_return = float(nav_a.iloc[-1] / nav_a.iloc[0] - 1.0) if float(nav_a.iloc[0]) else 0.0
    bench_return = (
        float(bench_a.iloc[-1] / bench_a.iloc[0] - 1.0) if float(bench_a.iloc[0]) else 0.0
    )
    nav_daily = nav_a.pct_change().dropna()
    bench_daily = bench_a.pct_change().dropna()
    active_daily = (nav_daily - bench_daily).dropna()
    tracking_error = _annualized_vol(active_daily)
    volatility = _annualized_vol(nav_daily)
    sharpe = 0.0
    if len(nav_daily) >= 2 and float(nav_daily.std(ddof=1)) > 0:
        sharpe = float(nav_daily.mean() / nav_daily.std(ddof=1) * (_TRADING_DAYS_YEAR**0.5))

    dd_start, dd_trough, dd_depth = _worst_drawdown(nav_a)
    turnover, total_cost, cost_drag, n_trades = _trade_summary(trades, nav_a)

    fields: dict[str, Any] = {
        "strategy": str(strategy),
        "period_label": str(period_label or ""),
        "period_start": nav_a.index[0],
        "period_end": nav_a.index[-1],
        "total_return": total_return,
        "benchmark_return": bench_return,
        "active_return": float(total_return - bench_return),
        "tracking_error": float(tracking_error),
        "volatility": float(volatility),
        "sharpe": float(sharpe),
        "cagr": _cagr(nav_a),
        "benchmark_cagr": _cagr(bench_a),
        "dd_start": dd_start,
        "dd_trough": dd_trough,
        "dd_depth": float(dd_depth),
        "turnover": float(turnover),
        "total_cost": float(total_cost),
        "cost_drag": float(cost_drag),
        "n_trades": int(n_trades),
    }
    fields["action_items"] = _action_items(fields)
    return PostMortemReport(**fields)


def _pct(value: float) -> str:
    return f"{float(value):.1%}"


def _day(value: date | None) -> str:
    return value.isoformat() if value is not None else "n/a"


def format_postmortem_md(report: PostMortemReport) -> str:
    """Render a post-mortem report as concise markdown."""
    heading = f"# Post-mortem: {report.strategy}"
    if report.period_label:
        heading += f" ({report.period_label})"
    lines = [
        heading,
        "",
        f"Period: {_day(report.period_start)} to {_day(report.period_end)}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Total return | {_pct(report.total_return)} |",
        f"| Benchmark return | {_pct(report.benchmark_return)} |",
        f"| Active return | {_pct(report.active_return)} |",
        f"| CAGR (benchmark) | {_pct(report.cagr)} ({_pct(report.benchmark_cagr)}) |",
        f"| Sharpe | {report.sharpe:.2f} |",
        f"| Volatility | {_pct(report.volatility)} |",
        f"| Tracking error | {_pct(report.tracking_error)} |",
        f"| Turnover | {report.turnover:.2f}x |",
        f"| Trades / total cost | {report.n_trades} / {report.total_cost:,.2f} |",
        f"| Cost drag | {_pct(report.cost_drag)} |",
        "",
        "## Worst drawdown",
        "",
        f"- Start (peak): {_day(report.dd_start)}",
        f"- Trough: {_day(report.dd_trough)}",
        f"- Depth: {_pct(report.dd_depth)}",
        "",
        "## Action items",
        "",
        *[f"- {item}" for item in report.action_items],
        "",
    ]
    return "\n".join(lines)
