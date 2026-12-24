"""Fast panel-backed Market for repeated backtests.

`PanelData` loads bars_daily, adj_factors and delistings once at the end
view and keeps per-ticker numpy arrays sorted by date. `PanelMarket` exposes
the same public methods as `Market` and filters every row by
`known_at <= view.t`, so a factory view produces identical output to
`Market(view)` without touching DuckDB or Parquet on every call.
"""

from datetime import date, datetime, time, timedelta, timezone

import numpy as np
import pandas as pd

from vnq.market._internal import universe as _universe
from vnq.market._internal.precedence import (
    SOURCE_PRECEDENCE,
    SOURCE_RANK,
    band_limit_for,
    normalize_exchange,
)

ICT = timezone(timedelta(hours=7), "ICT")
BARS_COLUMNS: list[str] = [
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "adj_factor", "exchange", "band_limit",
]
INDEX_TICKER = "VNINDEX"
ETF_TICKER = "E1VFVN30"
_EPOCH_ORD = date(1970, 1, 1).toordinal()
_NATURAL_KEYS: dict[str, tuple[str, ...]] = {
    "bars_daily": ("ticker", "date", "source"),
    "adj_factors": ("ticker", "ex_date"),
    "delistings": ("ticker", "effective_date"),
}


def _empty_bars() -> pd.DataFrame:
    return pd.DataFrame(columns=BARS_COLUMNS)


def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return pd.Timestamp(value).date()


def _date_ord(value) -> int:
    return _as_date(value).toordinal()


def _ord_to_dates(ordinals: np.ndarray) -> np.ndarray:
    out = np.empty(len(ordinals), dtype=object)
    for i, ordinal in enumerate(ordinals):
        out[i] = date.fromordinal(int(ordinal))
    return out


def _datetime_to_ns(series: pd.Series) -> np.ndarray:
    ts = pd.to_datetime(series, utc=True)
    return ts.astype("int64").to_numpy(dtype=np.int64)


def _date_ordinals(series: pd.Series) -> tuple[np.ndarray, pd.Series, np.ndarray]:
    ts = pd.to_datetime(series)
    if getattr(ts.dt, "tz", None) is not None:
        ts = ts.dt.tz_localize(None)
    days = (ts.astype("int64") // 86_400_000_000_000).to_numpy(dtype=np.int64)
    dates_obj = np.empty(len(ts), dtype=object)
    dates_obj[:] = list(ts.dt.date)
    return days + _EPOCH_ORD, ts, dates_obj


def _validate_natural_keys(df: pd.DataFrame, table: str) -> None:
    if df is None or len(df) == 0 or "known_at" not in df.columns:
        return
    keys = [k for k in _NATURAL_KEYS.get(table, ()) if k in df.columns]
    if not keys:
        return
    counts = df.groupby(keys, dropna=False)["known_at"].nunique()
    if len(counts) and int(counts.max()) > 1:
        bad = counts[counts > 1].index[0]
        raise ValueError(
            f"{table} natural key {bad!r} has several known_at values; "
            "panel_market_factory needs a single PIT version per natural key"
        )


def _dedup_latest(df: pd.DataFrame, table: str) -> pd.DataFrame:
    if df is None or len(df) == 0:
        return pd.DataFrame() if df is None else df.reset_index(drop=True)
    keys = [k for k in _NATURAL_KEYS.get(table, ()) if k in df.columns]
    if not keys or "known_at" not in df.columns:
        return df.reset_index(drop=True)
    out = df.copy()
    if "fetched_at" in out.columns:
        out["_known"] = pd.to_datetime(out["known_at"], utc=True)
        out["_fetched"] = pd.to_datetime(out["fetched_at"], utc=True)
        out = out.sort_values(
            ["_known", "_fetched"], ascending=[False, False], kind="stable"
        ).drop(columns=["_known", "_fetched"])
    else:
        out = out.sort_values("known_at", ascending=False, kind="stable")
    return out.drop_duplicates(subset=keys, keep="first").reset_index(drop=True)


class _Ticker:
    __slots__ = (
        "dates", "dates_obj", "known", "rank", "open", "high", "low", "close",
        "volume", "value", "exchange", "band", "listed", "has_dup",
    )

    def __init__(self, **kwargs):
        for name in self.__slots__:
            setattr(self, name, kwargs[name])


class _Adj:
    __slots__ = ("ex_ord", "factor", "known")

    def __init__(self, ex_ord, factor, known):
        self.ex_ord = ex_ord
        self.factor = factor
        self.known = known


def _num(df: pd.DataFrame, column: str) -> np.ndarray:
    if column not in df.columns:
        return np.full(len(df), np.nan, dtype=float)
    return pd.to_numeric(df[column], errors="coerce").to_numpy(dtype=float)


class PanelData:
    """One immutable snapshot of the PIT tables loaded at `end` 15:00 ICT."""

    def __init__(self, store, end: date):
        end_t = datetime.combine(_as_date(end), time(15, 0), tzinfo=ICT)
        self.end_t = end_t
        end_view = store.as_of(end_t)
        read_all = getattr(end_view, "read_all", None)
        frames: dict[str, pd.DataFrame] = {}
        for table in ("bars_daily", "adj_factors", "delistings"):
            df = read_all(table) if callable(read_all) else end_view.read(table)
            if df is None:
                df = pd.DataFrame()
            _validate_natural_keys(df, table)
            frames[table] = _dedup_latest(df, table)
        self._build_bars(frames["bars_daily"])
        self._build_adj(frames["adj_factors"])
        self._build_delistings(frames["delistings"])

    def _build_bars(self, df: pd.DataFrame) -> None:
        self.tickers: dict[str, _Ticker] = {}
        if df is None or len(df) == 0 or not {"ticker", "date", "close"} <= set(df.columns):
            return
        df = df.copy()
        ticker_values = df["ticker"].astype(str).str.upper().to_numpy(dtype=object)
        ordinals, _ts, dates_obj = _date_ordinals(df["date"])
        known = _datetime_to_ns(df["known_at"]) if "known_at" in df.columns else np.full(
            len(df), np.iinfo(np.int64).max, dtype=np.int64
        )
        if "source" in df.columns:
            ranks = (
                df["source"].astype(str).str.lower().map(SOURCE_RANK)
                .fillna(len(SOURCE_PRECEDENCE)).astype(np.int32).to_numpy()
            )
        else:
            ranks = np.full(len(df), len(SOURCE_PRECEDENCE), dtype=np.int32)
        if "exchange" in df.columns:
            exch_s = df["exchange"].map(normalize_exchange)
        else:
            exch_s = pd.Series([""] * len(df), index=df.index)
        exchange = exch_s.to_numpy(dtype=object)
        band = exch_s.map(band_limit_for).astype(float).to_numpy(dtype=float)
        close = _num(df, "close")
        volume = _num(df, "volume")
        if "value_vnd" in df.columns:
            values = pd.to_numeric(df["value_vnd"], errors="coerce")
            fallback = pd.Series(close, index=df.index) * pd.Series(volume, index=df.index)
            value = values.fillna(fallback).to_numpy(dtype=float)
        else:
            value = close * volume
        columns = {
            "open": _num(df, "open"),
            "high": _num(df, "high"),
            "low": _num(df, "low"),
            "close": close,
            "volume": volume,
            "value": value,
        }
        ticker_keys = np.asarray(ticker_values, dtype=str)
        order = np.lexsort((np.arange(len(df)), ordinals, ticker_keys))
        ticker_values = ticker_values[order]
        ticker_keys = ticker_keys[order]
        ordinals = ordinals[order]
        dates_obj = dates_obj[order]
        known = known[order]
        ranks = ranks[order]
        exchange = exchange[order]
        band = band[order]
        listed = np.isin(exchange.astype(str), sorted(_universe.UNIVERSE_EXCHANGES))
        columns = {name: values[order] for name, values in columns.items()}
        n = len(ticker_keys)
        if n == 0:
            return
        bounds = np.concatenate(([0], np.flatnonzero(ticker_keys[1:] != ticker_keys[:-1]) + 1, [n]))
        for pos in range(len(bounds) - 1):
            a, b = int(bounds[pos]), int(bounds[pos + 1])
            ticker = str(ticker_keys[a])
            dates = ordinals[a:b]
            has_dup = bool(len(dates) > 1 and np.any(dates[1:] == dates[:-1]))
            self.tickers[ticker] = _Ticker(
                dates=dates,
                dates_obj=dates_obj[a:b],
                known=known[a:b],
                rank=ranks[a:b],
                open=columns["open"][a:b],
                high=columns["high"][a:b],
                low=columns["low"][a:b],
                close=columns["close"][a:b],
                volume=columns["volume"][a:b],
                value=columns["value"][a:b],
                exchange=exchange[a:b],
                band=band[a:b],
                listed=listed[a:b],
                has_dup=has_dup,
            )

    def _build_adj(self, df: pd.DataFrame) -> None:
        self.adj: dict[str, _Adj] = {}
        if df is None or len(df) == 0 or not {"ticker", "ex_date", "adj_factor"} <= set(df.columns):
            return
        df = df.copy()
        tickers = df["ticker"].astype(str).str.upper().to_numpy(dtype=object)
        ex_ord, _ts, _obj = _date_ordinals(df["ex_date"])
        factor = pd.to_numeric(df["adj_factor"], errors="coerce").to_numpy(dtype=float)
        known = _datetime_to_ns(df["known_at"]) if "known_at" in df.columns else np.full(
            len(df), np.iinfo(np.int64).max, dtype=np.int64
        )
        good = np.isfinite(factor) & (factor > 0)
        tickers = tickers[good]
        ex_ord = ex_ord[good]
        factor = factor[good]
        known = known[good]
        if len(tickers) == 0:
            return
        ticker_keys = np.asarray(tickers, dtype=str)
        order = np.lexsort((np.arange(len(tickers)), ex_ord, ticker_keys))
        ticker_keys = ticker_keys[order]
        ex_ord = ex_ord[order]
        factor = factor[order]
        known = known[order]
        n = len(ticker_keys)
        bounds = np.concatenate(([0], np.flatnonzero(ticker_keys[1:] != ticker_keys[:-1]) + 1, [n]))
        for pos in range(len(bounds) - 1):
            a, b = int(bounds[pos]), int(bounds[pos + 1])
            self.adj[str(ticker_keys[a])] = _Adj(ex_ord[a:b], factor[a:b], known[a:b])

    def _build_delistings(self, df: pd.DataFrame) -> None:
        empty_i = np.array([], dtype=np.int64)
        self.del_ticker = np.array([], dtype=object)
        self.del_eff = empty_i
        self.del_known = empty_i
        if df is None or len(df) == 0 or not {"ticker", "effective_date"} <= set(df.columns):
            return
        eff, _ts, _obj = _date_ordinals(df["effective_date"])
        known = _datetime_to_ns(df["known_at"]) if "known_at" in df.columns else np.full(
            len(df), np.iinfo(np.int64).max, dtype=np.int64
        )
        self.del_ticker = df["ticker"].astype(str).str.upper().to_numpy(dtype=object)
        self.del_eff = eff
        self.del_known = known


    def trading_days(self, start: date, end: date) -> list[date]:
        """Distinct bar dates in [start, end] visible at `end` 15:00 ICT."""
        t_ns = pd.Timestamp(datetime.combine(end, time(15, 0), tzinfo=ICT)).tz_convert("UTC").value
        low, high = _date_ord(start), _date_ord(end)
        found: set[int] = set()
        for series in self.tickers.values():
            days = series.dates[series.known <= t_ns]
            found.update(days[(days >= low) & (days <= high)].tolist())
        return [date.fromordinal(day) for day in sorted(found)]


class PanelMarket:
    """Fast Market over a `PanelData` snapshot, PIT-filtered at `view.t`."""

    def __init__(self, data: PanelData, view):
        self.view = view
        self._data = data
        ts = pd.Timestamp(view.t)
        self._t_ns = int(ts.tz_convert("UTC").value) if ts.tzinfo is not None else int(ts.value)
        self._bars_cache: dict = {}
        self._universe_cache: dict = {}

    # -- internals ---------------------------------------------------------

    def _adj_for(self, ticker: str, bar_ords: np.ndarray) -> np.ndarray:
        ev = self._data.adj.get(ticker)
        if ev is None:
            return np.ones(len(bar_ords), dtype=float)
        mask = ev.known <= self._t_ns
        if not mask.any():
            return np.ones(len(bar_ords), dtype=float)
        ex = ev.ex_ord[mask]
        fac = ev.factor[mask]
        if ex.size == 1:
            return np.where(bar_ords < ex[0], fac[0], 1.0)
        suffix = np.ones(ex.size + 1, dtype=float)
        for i in range(ex.size - 1, -1, -1):
            suffix[i] = suffix[i + 1] * fac[i]
        idx = np.searchsorted(ex, bar_ords, side="right")
        return suffix[idx]

    def _visible(self, series: _Ticker, start_ord: int, end_ord: int) -> np.ndarray:
        """Row numbers in [start, end] known at t, best source per date."""
        i0 = int(np.searchsorted(series.dates, start_ord, side="left"))
        i1 = int(np.searchsorted(series.dates, end_ord, side="right"))
        idx = np.arange(i0, i1)
        visible = series.known[i0:i1] <= self._t_ns
        if not visible.all():
            idx = idx[visible]
        if series.has_dup and idx.size > 1:
            d = series.dates[idx]
            if np.any(d[1:] == d[:-1]):
                idx_sorted = idx[np.lexsort((idx, series.rank[idx]))]
                _, first = np.unique(series.dates[idx_sorted], return_index=True)
                idx = idx_sorted[first]
        return idx

    def _build_bars(self, ticker_list: list[str], start_ord: int, end_ord: int) -> pd.DataFrame:
        chunks: dict[str, list[np.ndarray]] = {
            name: [] for name in (
                "date", "ticker", "open", "high", "low", "close", "volume",
                "value_vnd", "adj_factor", "exchange", "band_limit",
            )
        }
        total = 0
        used = 0
        for ticker in ticker_list:
            series = self._data.tickers.get(ticker)
            if series is None:
                continue
            idx = self._visible(series, start_ord, end_ord)
            if idx.size == 0:
                continue
            bar_ords = series.dates[idx]
            chunks["date"].append(series.dates_obj[idx])
            chunks["ticker"].append(np.full(idx.size, ticker, dtype=object))
            chunks["open"].append(series.open[idx])
            chunks["high"].append(series.high[idx])
            chunks["low"].append(series.low[idx])
            chunks["close"].append(series.close[idx])
            chunks["volume"].append(series.volume[idx])
            chunks["value_vnd"].append(series.value[idx])
            chunks["adj_factor"].append(self._adj_for(ticker, bar_ords))
            chunks["exchange"].append(series.exchange[idx])
            chunks["band_limit"].append(series.band[idx])
            total += idx.size
            used += 1
        if total == 0:
            return _empty_bars()
        out = pd.DataFrame({name: np.concatenate(parts) for name, parts in chunks.items()})
        if used > 1:
            out = out.sort_values(by=["date", "ticker"], kind="stable").reset_index(drop=True)
        return out[BARS_COLUMNS]

    def _ticker_series(self, ticker: str, start: date, end: date, *, adjusted: bool) -> pd.Series:
        panel = self.bars([ticker], start, end)
        if len(panel) == 0:
            return pd.Series(dtype=float, index=pd.Index([], name="date"), name=ticker)
        values = panel["close"] * panel["adj_factor"] if adjusted else panel["close"]
        series = pd.Series(values.to_numpy(dtype=float), index=pd.Index(panel["date"], name="date"))
        return series.sort_index()

    def _delistings_view(self) -> pd.DataFrame:
        mask = self._data.del_known <= self._t_ns
        if not mask.any():
            return pd.DataFrame(columns=["ticker", "effective_date"])
        return pd.DataFrame(
            {
                "ticker": self._data.del_ticker[mask],
                "effective_date": _ord_to_dates(self._data.del_eff[mask]),
            }
        )

    # -- public API ----------------------------------------------------------

    def bars(self, tickers, start: date, end: date) -> pd.DataFrame:
        ticker_list = [str(t).upper() for t in tickers]
        if not ticker_list:
            return _empty_bars()
        cache_key = (tuple(ticker_list), start, end)
        if cache_key in self._bars_cache:
            return self._bars_cache[cache_key].copy()
        unique = list(dict.fromkeys(ticker_list))
        result = self._build_bars(unique, _date_ord(start), _date_ord(end))
        self._bars_cache[cache_key] = result
        return result.copy()

    def returns(self, tickers, start: date, end: date) -> pd.DataFrame:
        ticker_list = [str(t).upper() for t in tickers]
        panel = self.bars(ticker_list, start, end)
        if len(panel) == 0:
            return pd.DataFrame(index=pd.Index([], name="date"), columns=ticker_list, dtype=float)
        panel = panel.assign(_adj_close=panel["close"] * panel["adj_factor"])
        series_by_ticker: dict[str, pd.Series] = {}
        for ticker, group in panel.groupby("ticker", sort=False):
            ordered = group.sort_values(by="date", kind="stable")
            rets = ordered["_adj_close"].pct_change()
            series_by_ticker[str(ticker)] = pd.Series(
                rets.to_numpy(dtype=float), index=pd.Index(ordered["date"], name="date")
            )
        if not series_by_ticker:
            return pd.DataFrame(index=pd.Index([], name="date"), columns=ticker_list, dtype=float)
        out = pd.DataFrame(series_by_ticker)
        out = out.reindex(columns=ticker_list)
        out.index.name = "date"
        return out.sort_index()

    def universe(self, on: date, top_n: int, *, lookback_days: int = 60) -> list[str]:
        cache_key = (on, top_n, lookback_days)
        if cache_key in self._universe_cache:
            return list(self._universe_cache[cache_key])
        # Same rules as universe.rank_universe, on the arrays instead of a frame.
        first = _date_ord(on - timedelta(days=lookback_days)) + 1
        last = _date_ord(on)
        skip = self.delisted(on) | _universe.INDEX_TICKERS
        adtv: list[tuple[float, str]] = []
        for ticker, series in self._data.tickers.items():
            if ticker in skip:
                continue
            idx = self._visible(series, first, last)
            value = series.value[idx][series.listed[idx]]
            value = value[value > 0]
            if value.size:
                adtv.append((-float(value.mean()), ticker))
        result = [ticker for _, ticker in sorted(adtv)[: max(int(top_n or 0), 0)]]
        self._universe_cache[cache_key] = result
        return list(result)

    def delisted(self, on: date) -> set[str]:
        on_ord = _date_ord(on)
        mask = (self._data.del_known <= self._t_ns) & (self._data.del_eff <= on_ord)
        return {str(t).upper() for t in self._data.del_ticker[mask]}

    def series(self, name: str, start: date, end: date) -> pd.Series:
        key = str(name).strip().upper()
        if key == INDEX_TICKER:
            values = self._ticker_series(INDEX_TICKER, start, end, adjusted=False)
            if len(values) == 0:
                values = self._ticker_series(ETF_TICKER, start, end, adjusted=True)
            values.name = key
            return values
        if key == ETF_TICKER:
            values = self._ticker_series(ETF_TICKER, start, end, adjusted=True)
            values.name = key
            return values
        nav = self.view.read("fund_nav", tickers=[key], start=start, end=end)
        if nav is not None and len(nav) and "nav_date" in nav.columns and "nav" in nav.columns:
            ts = pd.to_datetime(nav["nav_date"])
            if getattr(ts.dt, "tz", None) is not None:
                ts = ts.dt.tz_localize(None)
            dates = list(ts.dt.date)
            values = pd.Series(
                pd.to_numeric(nav["nav"], errors="coerce").to_numpy(dtype=float),
                index=pd.Index(dates, name="date"),
                name=key,
            )
            return values.sort_index()
        values = self._ticker_series(key, start, end, adjusted=True)
        values.name = key
        return values
