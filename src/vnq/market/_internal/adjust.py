"""PIT corporate-action adjustment factors for vnq.market (D-1).

Semantics: an adj_factors row (ticker, ex_date, adj_factor) is an EVENT
multiplier — raw prices BEFORE ex_date are multiplied by adj_factor to express
them in post-ex terms (2:1 split -> 0.5; cash dividend -> 1 - div/prev_close as
encoded by the source's cumulative rate). The input frame must already be
PIT-filtered by the View (known_at <= view.t), so an event only affects bars
when it was knowable at the view. The cumulative factor for a bar date d is
the product of event factors with ex_date > d; bars on/after ex_date already
trade at post-event levels and get no multiplier from that event.
"""

from datetime import date

import numpy as np
import pandas as pd


def _to_ordinals(values) -> np.ndarray:
    if pd.api.types.is_datetime64_any_dtype(values) or isinstance(values.dtype, pd.DatetimeTZDtype):
        dates = pd.to_datetime(values).dt.date
    else:
        dates = pd.to_datetime(pd.Series(list(values))).dt.date
    return np.array([d.toordinal() for d in dates], dtype=np.int64)


def _to_dates(values) -> list[date]:
    if pd.api.types.is_datetime64_any_dtype(values) or isinstance(values.dtype, pd.DatetimeTZDtype):
        return list(pd.to_datetime(values).dt.date)
    out: list[date] = []
    for v in values:
        if isinstance(v, date) and not isinstance(v, pd.Timestamp):
            out.append(v)
        else:
            out.append(pd.to_datetime(v).date())
    return out


def attach_adj_factor(bars: pd.DataFrame, adj: pd.DataFrame | None) -> pd.DataFrame:
    """Return a copy of bars with an `adj_factor` column (1.0 when no known events)."""
    out = bars.copy()
    out["adj_factor"] = 1.0
    if adj is None or len(adj) == 0 or "ticker" not in adj.columns or "ex_date" not in adj.columns:
        return out
    if "adj_factor" not in adj.columns:
        return out
    bar_ordinals = _to_ordinals(out["date"].reset_index(drop=True))
    out = out.reset_index(drop=True)
    factors = np.ones(len(out), dtype=float)
    adj = adj.copy()
    adj["_ex_ord"] = _to_ordinals(adj["ex_date"].reset_index(drop=True))
    adj["ticker"] = adj["ticker"].astype(str).str.upper()
    tickers = out["ticker"].astype(str).str.upper()
    for ticker, events in adj.groupby("ticker", sort=False):
        # collapse duplicate ex_dates (product) and sort events by ex_date
        grouped = events.groupby("_ex_ord", sort=True)["adj_factor"].prod()
        ex_ordinals = grouped.index.to_numpy(dtype=np.int64)
        event_factors = grouped.to_numpy(dtype=float)
        # suffix[i] = product of event_factors[i:]; factor(d) uses first event with ex > d
        suffix = np.ones(len(event_factors) + 1, dtype=float)
        for i in range(len(event_factors) - 1, -1, -1):
            suffix[i] = suffix[i + 1] * event_factors[i]
        mask = (tickers == ticker).to_numpy()
        if not mask.any():
            continue
        idx = np.searchsorted(ex_ordinals, bar_ordinals[mask], side="right")
        factors[mask] = suffix[idx]
    out["adj_factor"] = factors
    return out
