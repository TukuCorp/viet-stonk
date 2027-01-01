"""Company filings as a market read: what was public at the decision time, and no sooner."""

from datetime import date, timedelta, timezone

import pandas as pd

from vnq.store import View

ICT = timezone(timedelta(hours=7), "ICT")
# HOSE sometimes approves a notice up to 20 minutes after the time it prints, and printed times
# drop the seconds (research/2027-01-01_filing-times.md).
# Only exchanges whose printed times were compared with VNDirect's are listed, so no other is read.
DELAYS = {"HOSE": timedelta(minutes=60), "HNX": timedelta(minutes=60), "UPCOM": timedelta(minutes=60)}
COLUMNS = ["date", "ticker", "exchange", "kind", "title"]


def known_filings(view: View, tickers, start: date, end: date) -> pd.DataFrame:
    """Filings of `tickers` that became known in [start, end], oldest first.

    `date` is the Vietnam day a filing became known, delay included.
    """
    rows = view.read_all("filings")  # not read(): a correction inside the delay would hide the version before it
    if rows.empty:
        return pd.DataFrame(columns=COLUMNS)
    # The weekly job stores the same filing again and again; only a copy whose title differs from the copy before it
    # counts. VNDirect keeps the first time when it edits a filing, so an edited copy is known from the day it was
    # fetched, not from that time.
    rows = rows.sort_values("fetched_at", kind="stable").assign(title=rows["title"].fillna(""))
    before = rows.groupby(["url", "known_at", "ticker"], dropna=False)["title"].shift()
    rows = rows[rows["title"] != before]
    edited = rows.duplicated(["url", "known_at"])
    rows = rows.assign(known=(rows["known_at"] + rows["exchange"].map(DELAYS)).where(~edited, rows["fetched_at"]))
    rows = rows[rows["known"] <= pd.Timestamp(view.t)].sort_values(["known", "fetched_at", "url"], kind="stable")
    # Assumption: a filing moved to another ticker stays readable under the first one, where it was first seen.
    rows = rows.drop_duplicates(["url", "ticker"], keep="last")
    rows = rows.assign(date=rows["known"].dt.tz_convert(ICT).dt.date, kind=rows["excerpt"])
    start, end = pd.Timestamp(start).date(), pd.Timestamp(end).date()
    wanted = rows["ticker"].isin([str(t).upper() for t in tickers]) & rows["exchange"].isin(list(DELAYS))
    return rows.loc[wanted & (rows["date"] >= start) & (rows["date"] <= end), COLUMNS].reset_index(drop=True)
