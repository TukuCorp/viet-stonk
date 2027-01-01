"""Macro/regime agent: deterministic PIT brief from news, filings and VNINDEX.

Reads go through the caller's PIT ``View`` (``known_at <= view.t`` is already
enforced by the store, and re-checked here against ``view.t``) and through
``Market.series("VNINDEX", ...)`` for trend/volatility. Nothing here imports
the store at runtime: ``view``/``market`` are duck-typed, so the module is
safe to load from any registration path and trivially testable with fakes.

Regime rule (deterministic, trailing ``lookback_days`` calendar window):
risk-off when the trailing index return is <= -3% or annualized realized
volatility is >= 35%; risk-on when the trailing return is >= +3% and
annualized vol is <= 30%; otherwise neutral.
"""

from datetime import date, datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

import pandas as pd

from vnq.agents._types import MacroBrief

if TYPE_CHECKING:  # pragma: no cover - typing only
    from vnq.market import Market
    from vnq.store import View

RISK_OFF_RETURN = -0.03
RISK_ON_RETURN = 0.03
RISK_OFF_VOL = 0.35
RISK_ON_MAX_VOL = 0.30
MAX_HEADLINES = 5


def _as_date(value: Any) -> date | None:
    if value is None:
        return None
    try:
        stamp = pd.Timestamp(value)
    except (ValueError, TypeError):
        return None
    if pd.isna(stamp):
        return None
    return stamp.date()


def _as_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    try:
        stamp = pd.Timestamp(value)
    except (ValueError, TypeError):
        return None
    if pd.isna(stamp):
        return None
    result = stamp.to_pydatetime()
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)
    return result


def _row_stamp(row: pd.Series) -> datetime | None:
    for column in ("published_at", "known_at"):
        if column in row.index:
            stamp = _as_datetime(row[column])
            if stamp is not None:
                return stamp
    return None


def _pit_window_rows(
    frame: Any, view_t: datetime | None, start: date, end: date
) -> pd.DataFrame:
    """Rows whose known/published stamp is <= view.t and inside (start, end]."""
    if frame is None:
        return pd.DataFrame()
    try:
        df = frame if isinstance(frame, pd.DataFrame) else pd.DataFrame(frame)
    except (ValueError, TypeError):
        return pd.DataFrame()
    if len(df) == 0:
        return df
    keep: list[bool] = []
    for _, row in df.iterrows():
        stamp = _row_stamp(row)
        if stamp is None:
            keep.append(True)
            continue
        if view_t is not None and stamp > view_t:
            keep.append(False)
            continue
        day = stamp.date()
        keep.append(start < day <= end)
    return df.loc[keep].reset_index(drop=True)


def _read_table(view: Any, table: str, how: str = "read") -> pd.DataFrame:
    try:
        frame = getattr(view, how)(table)
    except Exception:  # a view without the table must not kill the brief
        return pd.DataFrame()
    if frame is None or not isinstance(frame, pd.DataFrame):
        return pd.DataFrame()
    return frame


def _index_stats(market: Any, on: date, lookback_days: int) -> tuple[float, float]:
    start = on - timedelta(days=lookback_days)
    try:
        series = market.series("VNINDEX", start, on)
    except Exception:
        return 0.0, 0.0
    if series is None or len(series) == 0:
        return 0.0, 0.0
    values = pd.to_numeric(pd.Series(series), errors="coerce").dropna()
    values = values[values > 0]
    if len(values) < 2:
        return 0.0, 0.0
    trailing = float(values.iloc[-1] / values.iloc[0] - 1.0)
    daily = values.pct_change().dropna()
    vol = float(daily.std(ddof=1) * (252.0**0.5)) if len(daily) >= 2 else 0.0
    if vol != vol or abs(vol) == float("inf"):
        vol = 0.0
    return trailing, vol


def _headlines(news: pd.DataFrame) -> tuple[str, ...]:
    if len(news) == 0:
        return ()
    dated: list[tuple[datetime | None, str]] = []
    for _, row in news.iterrows():
        title = str(row.get("title", "") or row.get("summary", "") or "").strip()
        if not title:
            title = str(row.get("summary", "") or "").strip()
        stamp = _row_stamp(row)
        label = f"{stamp.date().isoformat()}: {title}" if stamp is not None else title
        if title:
            dated.append((stamp, label))
    dated.sort(key=lambda item: item[0] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return tuple(label for _, label in dated[:MAX_HEADLINES])


def build_macro_brief(
    view: "View",
    market: "Market",
    on: date,
    *,
    lookback_days: int = 30,
) -> MacroBrief:
    """Build the PIT macro brief as of ``on`` from ``view`` + ``market``."""
    if lookback_days < 1:
        raise ValueError(f"lookback_days must be >= 1, got {lookback_days}")
    view_t: datetime | None = _as_datetime(getattr(view, "t", None))
    as_of = view_t or datetime(on.year, on.month, on.day, 15, tzinfo=timezone.utc)
    start = on - timedelta(days=lookback_days)

    news = _pit_window_rows(_read_table(view, "news"), view_t, start, on)
    filings = _read_table(view, "filings", "read_all")  # read() would drop the ticker a filing had before a change
    if len(filings):  # through the market, which waits an hour after the printed time
        filings = market.filings(filings["ticker"].dropna().unique(), start + timedelta(days=1), on)
    trailing, vol = _index_stats(market, on, lookback_days)

    if trailing <= RISK_OFF_RETURN or vol >= RISK_OFF_VOL:
        regime = "risk_off"
    elif trailing >= RISK_ON_RETURN and vol <= RISK_ON_MAX_VOL:
        regime = "risk_on"
    else:
        regime = "neutral"

    filing_tickers: tuple[str, ...] = ()
    if len(filings) and "ticker" in filings.columns:
        filing_tickers = tuple(
            sorted({str(t).upper() for t in filings["ticker"].dropna() if str(t).strip()})
        )

    summary = (
        f"regime={regime}; VNINDEX trailing {lookback_days}d return {trailing:.1%}, "
        f"annualized vol {vol:.1%}; {len(news)} news and {len(filings)} filings "
        f"known in the window"
    )
    return MacroBrief(
        as_of=as_of,
        regime=regime,  # type: ignore[arg-type]
        trailing_return=float(trailing),
        realized_vol=float(vol),
        lookback_days=int(lookback_days),
        news_count=int(len(news)),
        filings_count=int(len(filings)),
        headlines=_headlines(news),
        filing_tickers=filing_tickers,
        summary=summary,
    )
