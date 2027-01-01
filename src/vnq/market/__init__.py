"""vnq.market: the one place market rules live (DEC-005, DEC-009, DEC-017, D-1).

Market wraps a PIT View and hides source precedence (Vietstock -> CafeF
delisted -> CafeF -> VNDirect), delisted stitching, corporate-action factors
and the VN-Index/E1VFVN30 fallback behind a few reads. `bars()` returns RAW
trade prices plus a PIT `adj_factor` known as of `view.t` (never back-adjusted
OHLCV); `returns()` derives total returns from close * adj_factor.
"""

from collections.abc import Sequence
from datetime import date, timedelta

import pandas as pd

from vnq.market._internal import adjust as _adjust
from vnq.market._internal import filings as _filings
from vnq.market._internal import panel as _panel
from vnq.market._internal import precedence as _precedence
from vnq.market._internal import universe as _universe
from vnq.store import View

BARS_COLUMNS: list[str] = [
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "adj_factor", "exchange", "band_limit",
]
INDEX_TICKER = "VNINDEX"
ETF_TICKER = "E1VFVN30"
FILING_EXCHANGES = tuple(_filings.DELAYS)  # the exchanges whose filings `Market.filings` answers


def _empty_bars() -> pd.DataFrame:
    return pd.DataFrame(columns=BARS_COLUMNS)


class Market:
    """Point-in-time market data over a vnq.store View (see module docstring for the contract)."""

    def __init__(self, view: View):
        self.view = view
        # Per-instance memoization (pure: same view + same args -> same frame).
        # The simulator issues repeated identical bars/adj reads on one
        # day's Market (e.g. prev-close and ADTV windows per order).
        self._panel_cache: dict = {}
        self._adj_cache: dict = {}
        self._bars_cache: dict = {}

    # -- internals ---------------------------------------------------------

    def _panel(self, tickers, start: date | None, end: date | None) -> pd.DataFrame:
        """Precedence-resolved normalized bars (raw prices, with source column if stored)."""
        ticker_list = [str(t).upper() for t in tickers] if tickers else None
        cache_key = (tuple(ticker_list) if ticker_list else None, start, end)
        if cache_key in self._panel_cache:
            return self._panel_cache[cache_key]
        df = self.view.read("bars_daily", tickers=ticker_list, start=start, end=end)
        if df is None or len(df) == 0 or "ticker" not in df.columns or "date" not in df.columns:
            self._panel_cache[cache_key] = pd.DataFrame()
            return self._panel_cache[cache_key]
        df = df.copy()
        df["ticker"] = df["ticker"].astype(str).str.upper()
        df["date"] = _adjust._to_dates(df["date"])
        if "exchange" in df.columns:
            df["exchange"] = df["exchange"].map(_precedence.normalize_exchange)
        else:
            df["exchange"] = ""
        if "value_vnd" not in df.columns:
            df["value_vnd"] = pd.to_numeric(df["close"], errors="coerce") * pd.to_numeric(
                df["volume"], errors="coerce"
            )
        else:
            fallback = pd.to_numeric(df["close"], errors="coerce") * pd.to_numeric(
                df.get("volume", pd.Series(index=df.index, dtype=float)), errors="coerce"
            )
            df["value_vnd"] = pd.to_numeric(df["value_vnd"], errors="coerce").fillna(fallback)
        resolved = _precedence.resolve_precedence(df)
        self._panel_cache[cache_key] = resolved
        return resolved

    def _ticker_series(self, ticker: str, start: date, end: date, *, adjusted: bool) -> pd.Series:
        panel = self.bars([ticker], start, end)
        if len(panel) == 0:
            return pd.Series(dtype=float, index=pd.Index([], name="date"), name=ticker)
        values = panel["close"] * panel["adj_factor"] if adjusted else panel["close"]
        series = pd.Series(values.to_numpy(dtype=float), index=pd.Index(panel["date"], name="date"))
        return series.sort_index()

    # -- public API ----------------------------------------------------------

    def bars(self, tickers: Sequence[str], start: date, end: date) -> pd.DataFrame:
        """Raw OHLCV + PIT adj_factor + exchange + band_limit, sorted by (date, ticker)."""
        ticker_list = [str(t).upper() for t in tickers]
        if not ticker_list:
            return _empty_bars()
        cache_key = (tuple(ticker_list), start, end)
        if cache_key in self._bars_cache:
            return self._bars_cache[cache_key].copy()
        panel = self._panel(ticker_list, start, end)
        if len(panel) == 0:
            self._bars_cache[cache_key] = _empty_bars()
            return self._bars_cache[cache_key].copy()
        # PIT factors: read adj_factors unfiltered by date; the View already
        # restricts to known_at <= view.t (all ex-dates known at the view count).
        adj_key = tuple(ticker_list)
        if adj_key not in self._adj_cache:
            adj = self.view.read("adj_factors", tickers=ticker_list)
            self._adj_cache[adj_key] = adj if adj is not None else pd.DataFrame()
        panel = _adjust.attach_adj_factor(panel, self._adj_cache[adj_key])
        out = pd.DataFrame(
            {
                "date": panel["date"],
                "ticker": panel["ticker"],
                "open": pd.to_numeric(panel.get("open"), errors="coerce"),
                "high": pd.to_numeric(panel.get("high"), errors="coerce"),
                "low": pd.to_numeric(panel.get("low"), errors="coerce"),
                "close": pd.to_numeric(panel["close"], errors="coerce"),
                "volume": pd.to_numeric(panel.get("volume"), errors="coerce"),
                "value_vnd": pd.to_numeric(panel["value_vnd"], errors="coerce"),
                "adj_factor": panel["adj_factor"].astype(float),
                "exchange": panel["exchange"],
                "band_limit": panel["exchange"].map(_precedence.band_limit_for).astype(float),
            }
        )
        result = out[BARS_COLUMNS].sort_values(by=["date", "ticker"], kind="stable").reset_index(drop=True)
        self._bars_cache[cache_key] = result
        return result.copy()

    def returns(self, tickers: Sequence[str], start: date, end: date) -> pd.DataFrame:
        """Daily total returns from close * adj_factor; indexed by date, columns = tickers.

        The first observation per ticker is NaN (no prior close inside the window).
        """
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
        """Top-N HOSE/HNX tickers by mean daily traded value in (on-lookback, on].

        Uses data known at the view; delisted tickers are included while their
        delisting effective_date is after `on` (DEC-009).
        """
        start = on - timedelta(days=lookback_days)
        panel = self._panel(None, start, on)
        delistings = self.view.read("delistings")
        return _universe.rank_universe(
            panel, delistings if delistings is not None else pd.DataFrame(), on, top_n,
            lookback_days=lookback_days,
        )

    def delisted(self, on: date) -> set[str]:
        """Tickers with a known delisting effective on or before `on`."""
        df = self.view.read("delistings")
        if (
            df is None
            or len(df) == 0
            or "ticker" not in df.columns
            or "effective_date" not in df.columns
        ):
            return set()
        eff_dates = _adjust._to_dates(df["effective_date"])
        return {
            str(ticker).upper()
            for ticker, eff in zip(df["ticker"], eff_dates, strict=False)
            if eff <= on
        }

    def filings(self, tickers, start: date, end: date) -> pd.DataFrame:
        """HOSE, HNX and UPCOM filings by the day they became known (an hour after their printed time)."""
        return _filings.known_filings(self.view, tickers, start, end)

    def series(self, name: str, start: date, end: date) -> pd.Series:
        """Daily series by date for E1VFVN30 (adjusted), VNINDEX (E1VFVN30 proxy
        fallback when index rows are absent, DEC-017), or a fund code in fund_nav."""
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
            dates = _adjust._to_dates(nav["nav_date"])
            values = pd.Series(
                pd.to_numeric(nav["nav"], errors="coerce").to_numpy(dtype=float),
                index=pd.Index(dates, name="date"),
                name=key,
            )
            return values.sort_index()
        values = self._ticker_series(key, start, end, adjusted=True)
        values.name = key
        return values


def panel_market_factory(store, end: date):
    """Load a PIT panel snapshot once at `end` 15:00 ICT and return `view -> Market`."""
    data = _panel.PanelData(store, end)
    end_ts = pd.Timestamp(data.end_t)

    def factory(view):
        try:
            requested = pd.Timestamp(view.t)
            if requested.tzinfo is not None:
                requested = requested.tz_convert("UTC")
        except Exception as exc:
            raise ValueError(f"invalid view timestamp {getattr(view, 't', None)!r}") from exc
        if requested > end_ts.tz_convert("UTC"):
            raise ValueError(
                f"view at {view.t.isoformat()} is later than panel end "
                f"{data.end_t.isoformat()}"
            )
        return _panel.PanelMarket(data, view)

    factory.trading_days = data.trading_days
    return factory
