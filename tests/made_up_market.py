"""A store filled with random walks: no real price, no real company."""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")


def random_walks(root: Path, first: str, last: str, fetched: datetime, split: date | None = None, stocks: int = 30) -> Store:
    """`stocks` names from S00 plus the ETF and the index; S00 halves its price on `split`."""
    days = [d.date() for d in pd.bdate_range(first, last)]
    rng, rows = np.random.default_rng(7), []
    for k in range(stocks + 2):
        ticker = {stocks: "E1VFVN30", stocks + 1: "VNINDEX"}.get(k, f"S{k:02d}")
        close = 20_000 * np.cumprod(1 + 0.0004 + rng.normal(0, 0.01, len(days)))
        if ticker == "S00" and split:
            close = close / [2 if d >= split else 1 for d in days]
        rows += [{
            "date": d, "ticker": ticker, "open": c, "high": c * 1.005, "low": c * 0.995, "close": c, "volume": 5e6,
            "value_vnd": c * 5e6, "exchange": "HOSE", "source": "cafef" if ticker == "VNINDEX" else "vndirect",
            "known_at": datetime(d.year, d.month, d.day, 15, tzinfo=ICT), "fetched_at": fetched,
        } for d, c in zip(days, close, strict=True)]
    store = Store(root)
    store.ingest("bars_daily", pd.DataFrame(rows))
    if split:
        store.ingest("adj_factors", pd.DataFrame([{
            "ticker": "S00", "ex_date": split, "adj_factor": 0.5, "source": "vndirect",
            "known_at": datetime(split.year, split.month, split.day, 9, tzinfo=ICT), "fetched_at": fetched,
        }]))
    return store
