"""ADTV universe ranking for vnq.market (DEC-009).

Candidates: HOSE/HNX tickers with bars in (on - lookback_days, on], ranked by
mean daily traded value over that window (value_vnd, falling back to
close * volume). Delisted tickers stay eligible while their delisting
effective_date is after `on` and drop out once effective_date <= on. The
VNINDEX pseudo-ticker and UPCoM names are never universe members.
"""

from datetime import date, timedelta

import pandas as pd

from vnq.market._internal.precedence import normalize_exchange

INDEX_TICKERS = {"VNINDEX"}
_UNIVERSE_EXCHANGES = {"HOSE", "HNX"}


def _to_dates(values) -> list[date]:
    out: list[date] = []
    for v in values:
        if isinstance(v, date) and not isinstance(v, pd.Timestamp):
            out.append(v)
        else:
            out.append(pd.to_datetime(v).date())
    return out


def rank_universe(
    bars: pd.DataFrame,
    delistings: pd.DataFrame | None,
    on: date,
    top_n: int,
    *,
    lookback_days: int = 60,
) -> list[str]:
    if top_n is None or int(top_n) <= 0 or bars is None or len(bars) == 0:
        return []
    df = bars.copy()
    if "ticker" not in df.columns or "date" not in df.columns:
        return []
    df["_d"] = _to_dates(df["date"])
    window_start = on - timedelta(days=lookback_days)
    df = df[(df["_d"] > window_start) & (df["_d"] <= on)]
    if len(df) == 0:
        return []
    if "exchange" in df.columns:
        exchanges = df["exchange"].map(normalize_exchange)
        df = df[exchanges.isin(_UNIVERSE_EXCHANGES)]
    df = df[~df["ticker"].astype(str).str.upper().isin(INDEX_TICKERS)]
    if len(df) == 0:
        return []
    if delistings is not None and len(delistings) and "ticker" in delistings.columns and "effective_date" in delistings.columns:
        eff_dates = _to_dates(delistings["effective_date"])
        delisted_by = on  # effective_date <= on means gone at `on`
        gone = {
            str(t).upper()
            for t, eff in zip(delistings["ticker"], eff_dates, strict=False)
            if eff <= delisted_by
        }
        df = df[~df["ticker"].astype(str).str.upper().isin(gone)]
        if len(df) == 0:
            return []
    if "value_vnd" in df.columns:
        value = pd.to_numeric(df["value_vnd"], errors="coerce")
    else:
        value = pd.Series(index=df.index, dtype=float)
    close = pd.to_numeric(df["close"], errors="coerce") if "close" in df.columns else pd.Series(index=df.index, dtype=float)
    volume = pd.to_numeric(df["volume"], errors="coerce") if "volume" in df.columns else pd.Series(index=df.index, dtype=float)
    fallback = close * volume
    df = df.assign(_value=value.fillna(fallback).fillna(fallback.where(fallback > 0, 0.0)))
    df = df[df["_value"] > 0]
    if len(df) == 0:
        return []
    adtv = df.groupby(df["ticker"].astype(str).str.upper())["_value"].mean()
    ranked = sorted(adtv.items(), key=lambda kv: (-kv[1], kv[0]))
    return [ticker for ticker, _ in ranked[: int(top_n)]]
