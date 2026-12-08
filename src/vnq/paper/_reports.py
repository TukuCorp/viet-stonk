"""vnq.paper._reports: monthly NAV reporting frame for the paper ledger."""

from collections.abc import Sequence

import pandas as pd

from vnq.paper._types import NavSnapshot

COLUMNS = [
    "month",
    "cash_vnd",
    "equity_vnd",
    "total_nav_vnd",
    "drawdown",
    "benchmark_nav_vnd",
    "nav_return",
    "benchmark_return",
]


def monthly_frame(history: Sequence[NavSnapshot], market: object | None = None) -> pd.DataFrame:
    """Month-end NAV table (later marks win within a month).

    ``benchmark_nav_vnd`` comes from the snapshots; when a ``Market`` is
    supplied and snapshots lack it, the market's VNINDEX series fills
    month-end values. Returns an empty frame with COLUMNS when unmarked.
    """
    if not history:
        return pd.DataFrame(columns=COLUMNS)
    by_month: dict[str, NavSnapshot] = {}
    for snap in history:
        by_month[snap.as_of_date.strftime("%Y-%m")] = snap
    months = sorted(by_month)
    frame = pd.DataFrame(
        [
            {
                "month": m,
                "cash_vnd": by_month[m].cash_vnd,
                "equity_vnd": by_month[m].equity_vnd,
                "total_nav_vnd": by_month[m].total_nav_vnd,
                "drawdown": by_month[m].drawdown,
                "benchmark_nav_vnd": by_month[m].benchmark_nav_vnd,
            }
            for m in months
        ]
    )
    frame["nav_return"] = frame["total_nav_vnd"].pct_change(fill_method=None)
    if market is not None and bool(frame["benchmark_nav_vnd"].isna().any()):
        try:
            series = market.series("VNINDEX", history[0].as_of_date, history[-1].as_of_date)  # type: ignore[attr-defined]
            month_end = {}
            for day, value in series.items():
                month_end[pd.Timestamp(day).strftime("%Y-%m")] = float(value)
            for idx, month in enumerate(months):
                if pd.isna(frame.at[idx, "benchmark_nav_vnd"]) and month in month_end:
                    frame.at[idx, "benchmark_nav_vnd"] = month_end[month]
        except (AttributeError, TypeError, ValueError, KeyError):
            pass  # a market without a usable series: leave benchmark blank
    frame["benchmark_return"] = pd.to_numeric(
        frame["benchmark_nav_vnd"], errors="coerce"
    ).pct_change(fill_method=None)
    return frame[COLUMNS]
