"""Shared pure helpers for sources (no http, no store imports)."""

import calendar
from datetime import date, datetime, time, timedelta, timezone

import pandas as pd

ICT = timezone(timedelta(hours=7), "ICT")

BARS_COLUMNS = [
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "exchange", "source", "known_at", "fetched_at",
]
ADJ_COLUMNS = ["ticker", "ex_date", "adj_factor", "source", "known_at", "fetched_at"]
DELISTING_COLUMNS = ["ticker", "effective_date", "exchange", "source", "known_at", "fetched_at"]

_EXCHANGE_ALIASES = {
    "HOSE": "HOSE", "HSX": "HOSE",
    "HNX": "HNX", "HASTC": "HNX",
    "UPCOM": "UPCOM",
}


def normalize_exchange(raw) -> str:
    """Normalize an exchange/floor label to HOSE/HNX/UPCOM ('' when unknown)."""
    if raw is None:
        return ""
    key = str(raw).strip().upper().replace(" ", "")
    return _EXCHANGE_ALIASES.get(key, "" if key else "")


def ict_at(d: date, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(d, time(hour, minute), tzinfo=ICT)


def next_business_day_9am(d: date) -> datetime:
    """09:00 ICT on the next business day (Mon-Fri) after date d.

    Fund NAV rule (design section 4): NAV date + 1 business day, 09:00 ICT.
    """
    cur = d + timedelta(days=1)
    while cur.weekday() >= 5:  # Saturday=5, Sunday=6
        cur += timedelta(days=1)
    return datetime.combine(cur, time(9, 0), tzinfo=ICT)


def month_slices(since: date, now: datetime) -> list[tuple[date, date]]:
    """Monthly [from, to] slices covering [since, now] (fmarket-style slicing)."""
    slices: list[tuple[date, date]] = []
    cursor = date(since.year, since.month, 1)
    last_month = date(now.year, now.month, 1)
    while cursor <= last_month:
        month_end = date(cursor.year, cursor.month, calendar.monthrange(cursor.year, cursor.month)[1])
        slices.append((max(since, cursor), min(now.date(), month_end)))
        cursor = date(cursor.year + (cursor.month == 12), cursor.month % 12 + 1, 1)
    return slices


def bars_frame(records: list[dict], fetched_at: datetime) -> pd.DataFrame:
    """Build a bars_daily frame. Records carry raw VND prices; known_at = trade date 15:00 ICT."""
    rows = []
    for r in records:
        d = r["date"]
        rows.append(
            {
                "date": d,
                "ticker": str(r["ticker"]).upper(),
                "open": float(r["open"]),
                "high": float(r["high"]),
                "low": float(r["low"]),
                "close": float(r["close"]),
                "volume": float(r["volume"]),
                "value_vnd": float(r["value_vnd"]),
                "exchange": normalize_exchange(r.get("exchange", "")),
                "source": str(r["source"]),
                "known_at": ict_at(d, 15),
                "fetched_at": fetched_at,
            }
        )
    df = pd.DataFrame(rows, columns=BARS_COLUMNS)
    if len(df):
        df = df.drop_duplicates(subset=["ticker", "date"], keep="first")
        df = df.sort_values(by=["ticker", "date"], kind="stable").reset_index(drop=True)
    return df


def adj_frame(records: list[dict], fetched_at: datetime) -> pd.DataFrame:
    """Build an adj_factors frame. known_at = ex-date 09:00 ICT (design section 4)."""
    rows = [
        {
            "ticker": str(r["ticker"]).upper(),
            "ex_date": r["ex_date"],
            "adj_factor": float(r["adj_factor"]),
            "source": str(r["source"]),
            "known_at": ict_at(r["ex_date"], 9),
            "fetched_at": fetched_at,
        }
        for r in records
        if float(r["adj_factor"]) > 0
    ]
    df = pd.DataFrame(rows, columns=ADJ_COLUMNS)
    if len(df):
        df = df.drop_duplicates(subset=["ticker", "ex_date"], keep="first")
        df = df.sort_values(by=["ticker", "ex_date"], kind="stable").reset_index(drop=True)
    return df


def delistings_frame(records: list[dict], fetched_at: datetime) -> pd.DataFrame:
    """Build a delistings frame. known_at = effective date (00:00 ICT for date-only stamps)."""
    rows = [
        {
            "ticker": str(r["ticker"]).upper(),
            "effective_date": r["effective_date"],
            "exchange": normalize_exchange(r.get("exchange", "")),
            "source": str(r["source"]),
            "known_at": ict_at(r["effective_date"], 0),
            "fetched_at": fetched_at,
        }
        for r in records
    ]
    df = pd.DataFrame(rows, columns=DELISTING_COLUMNS)
    if len(df):
        df = df.drop_duplicates(subset=["ticker", "effective_date"], keep="first")
        df = df.sort_values(by=["ticker", "effective_date"], kind="stable").reset_index(drop=True)
    return df


def fund_nav_frame(rows: list[tuple[str, date, float]], fetched_at: datetime) -> pd.DataFrame:
    """Build a fund_nav frame: fund, nav_date, nav, known_at, fetched_at.

    A NAV fetched before its known_at is left out; the next weekly run picks it up.
    """
    records = [
        {
            "fund": fund,
            "nav_date": nav_date,
            "nav": float(nav),
            "known_at": next_business_day_9am(nav_date),
            "fetched_at": fetched_at,
        }
        for fund, nav_date, nav in rows
        if next_business_day_9am(nav_date) <= fetched_at
    ]
    df = pd.DataFrame(records, columns=["fund", "nav_date", "nav", "known_at", "fetched_at"])
    if len(df):
        df = df.sort_values(by=["fund", "nav_date"], kind="stable").reset_index(drop=True)
    return df
