"""Agent-layer tests: research runs, macro brief and the C3 strategy, all on synthetic 2019 data."""

import statistics
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.agents import build_macro_brief, run_multi_seed
from vnq.market import Market
from vnq.store import Store
from vnq.strategies import C1EtfTrend, C3QualityValue

ICT = timezone(timedelta(hours=7), "ICT")
FETCHED = datetime(2026, 12, 1, 9, tzinfo=ICT)
START = date(2019, 1, 2)


def _business_days(start: date, n: int) -> list[date]:
    days = []
    day = start
    while len(days) < n:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def _ingest_bars(store: Store, series_by_ticker: dict[str, list[float]]) -> None:
    rows = []
    for ticker, closes in series_by_ticker.items():
        for day, close in zip(_business_days(START, len(closes)), closes, strict=True):
            rows.append(
                {
                    "date": day,
                    "ticker": ticker,
                    "open": float(close),
                    "high": float(close),
                    "low": float(close),
                    "close": float(close),
                    "volume": 1_000_000.0,
                    "value_vnd": float(close) * 1_000_000.0,
                    "exchange": "HOSE",
                    "source": "vietstock",
                    "known_at": datetime(day.year, day.month, day.day, 15, tzinfo=ICT),
                    "fetched_at": FETCHED,
                }
            )
    assert store.ingest("bars_daily", pd.DataFrame(rows), None) == len(rows)


def _rise_then_fall(n_rise: int = 30, n_fall: int = 20) -> list[float]:
    prices = [10_000.0 * (1.005**i) for i in range(n_rise)]
    prices += [prices[-1] * (0.995**i) for i in range(1, n_fall + 1)]
    return prices


# ---------------------------------------------------------------------------
# Researcher: DEC-007 guard + multi-seed via vnq.trials.run
# ---------------------------------------------------------------------------


def test_run_multi_seed_dec007_guard(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    with pytest.raises(ValueError, match="DEC-007"):
        run_multi_seed(
            "c1_etf_trend",
            [{"ma_window": 10}],
            START,
            date(2025, 1, 1),
            store,
            tmp_path / "trials.tsv",
        )
    assert not (tmp_path / "trials.tsv").exists()


def test_run_multi_seed_runs_trials_and_ranks(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    _ingest_bars(store, {"E1VFVN30": _rise_then_fall()})
    end = _business_days(START, 50)[-1]
    grid = [{"ma_window": 5}, {"ma_window": 10}, {"ma_window": 20}]
    trials_path = tmp_path / "trials.tsv"
    summaries = run_multi_seed("c1_etf_trend", grid, START, end, store, trials_path)

    assert len(summaries) == 3
    lines = trials_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4, "one header + one trial row per config"

    sharpes = [s.sharpe for s in summaries]
    assert sharpes == sorted(sharpes, reverse=True), "ranked by sharpe desc"
    assert [s.rank for s in summaries] == [1, 2, 3]
    cagrs = [s.cagr for s in summaries]
    for summary in summaries:
        assert summary.cagr_min == pytest.approx(min(cagrs))
        assert summary.cagr_max == pytest.approx(max(cagrs))
        assert summary.cagr_median == pytest.approx(statistics.median(cagrs))
        assert summary.mdd_worst == pytest.approx(min(s.mdd for s in summaries))
        assert summary.sharpe_std == pytest.approx(
            statistics.stdev(sharpes) if len(sharpes) > 1 else 0.0
        )
        assert summary.config_hash


def test_run_multi_seed_accepts_dict_grid(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    _ingest_bars(store, {"E1VFVN30": _rise_then_fall(20, 10)})
    end = _business_days(START, 30)[-1]
    summaries = run_multi_seed(
        "c1_etf_trend",
        {"ma_window": [5, 15]},
        START,
        end,
        store,
        tmp_path / "trials.tsv",
    )
    assert len(summaries) == 2
    assert {s.params["ma_window"] for s in summaries} == {5, 15}


def test_run_multi_seed_accepts_strategy_object(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    _ingest_bars(store, {"E1VFVN30": _rise_then_fall(20, 10)})
    end = _business_days(START, 30)[-1]
    summaries = run_multi_seed(
        C1EtfTrend(), [{"ma_window": 5}], START, end, store, tmp_path / "trials.tsv"
    )
    assert len(summaries) == 1
    assert summaries[0].strategy == "c1_etf_trend"
    assert summaries[0].sharpe_std == 0.0


# ---------------------------------------------------------------------------
# Macro brief: PIT isolation with a real store + view
# ---------------------------------------------------------------------------


def _news_row(title, published: datetime, url: str):
    return {
        "title": title,
        "url": url,
        "summary": title,
        "published_at": published,
        "known_at": published,
        "fetched_at": FETCHED,
    }


def _filing_row(title, published: datetime, url: str, ticker: str = "AAA"):
    return {
        "ticker": ticker,
        "exchange": "HOSE",
        "title": title,
        "org": "AAA JSC",
        "excerpt": title,
        "url": url,
        "published_at": published,
        "known_at": published,
        "fetched_at": FETCHED,
    }


def test_build_macro_brief_pit_isolation(tmp_path: Path) -> None:
    store = Store(tmp_path / "data")
    # VNINDEX rising steadily: +0.4%/day over 60 business days from 2019-01-02.
    index_prices = [1_000.0 * (1.004**i) for i in range(60)]
    _ingest_bars(store, {"VNINDEX": index_prices})
    news = pd.DataFrame(
        [
            _news_row("Visible rally one", datetime(2019, 2, 20, 9, tzinfo=ICT), "https://x/1"),
            _news_row("Visible rally two", datetime(2019, 2, 27, 9, tzinfo=ICT), "https://x/2"),
            _news_row("Future leak", datetime(2019, 3, 5, 9, tzinfo=ICT), "https://x/3"),
        ]
    )
    assert store.ingest("news", news, None) == 3
    filings = pd.DataFrame(
        [
            _filing_row("Visible filing", datetime(2019, 2, 25, 9, tzinfo=ICT), "https://f/1"),
            _filing_row("Future filing", datetime(2019, 3, 10, 9, tzinfo=ICT), "https://f/2"),
            _filing_row("Printed half an hour ago", datetime(2019, 2, 28, 14, 30, tzinfo=ICT), "https://f/3", ticker="BBB"),
        ]
    )
    assert store.ingest("filings", filings, None) == 3

    on = date(2019, 2, 28)
    view = store.as_of(datetime(2019, 2, 28, 15, tzinfo=ICT))
    brief = build_macro_brief(view, Market(view), on, lookback_days=30)

    assert brief.as_of == view.t
    assert brief.news_count == 2
    assert brief.filings_count == 1
    joined = " | ".join(brief.headlines)
    assert "Visible rally" in joined
    assert "Future leak" not in joined
    assert brief.regime == "risk_on"
    assert brief.trailing_return > 0.03
    assert brief.filing_tickers == ("AAA",)


class _FakeMarketSeries:
    def __init__(self, series: pd.Series):
        self._series = series

    def series(self, name, start, end):
        return self._series


class _FakeView:
    t = datetime(2019, 2, 28, 15, tzinfo=ICT)

    def read(self, table, **kwargs):
        return pd.DataFrame()


def test_build_macro_brief_risk_off_on_falling_index() -> None:
    days = _business_days(date(2019, 1, 2), 40)
    falling = pd.Series([1_000.0 * (0.995**i) for i in range(40)], index=days)
    brief = build_macro_brief(
        _FakeView(), _FakeMarketSeries(falling), date(2019, 2, 28), lookback_days=30
    )
    assert brief.regime == "risk_off"
    assert brief.trailing_return < -0.03
    assert brief.news_count == 0 and brief.filings_count == 0


# ---------------------------------------------------------------------------
# C3 quality/value composite
# ---------------------------------------------------------------------------


class _C3FakeMarket:
    """Market stand-in exposing only universe()/returns()/bars()."""

    def __init__(self, returns_df: pd.DataFrame, bars_df: pd.DataFrame, universe: list[str]):
        self._returns = returns_df.sort_index()
        self._bars = bars_df
        self._universe = list(universe)

    def universe(self, on, top_n):
        return self._universe[:top_n]

    def returns(self, tickers, start, end):
        dates = pd.Index(self._returns.index).date
        mask = [start <= d <= end for d in dates]
        return self._returns.loc[mask].reindex(columns=list(tickers))

    def bars(self, tickers, start, end):
        mask = (self._bars["date"] >= start) & (self._bars["date"] <= end)
        mask &= self._bars["ticker"].isin(list(tickers))
        return self._bars.loc[mask].sort_values(["date", "ticker"]).reset_index(drop=True)


def _c3_market(specs: dict[str, list[float]], value_specs: dict[str, list[float]]):
    n = len(next(iter(specs.values())))
    dates = pd.bdate_range(end=pd.Timestamp(date(2019, 2, 28)), periods=n)
    returns_df = pd.DataFrame(specs, index=dates)
    rows = []
    for ticker, values in value_specs.items():
        for day, value in zip(dates.date, values, strict=True):
            rows.append(
                {
                    "date": day,
                    "ticker": ticker,
                    "close": 100.0,
                    "volume": 1_000_000.0,
                    "value_vnd": float(value),
                }
            )
    return _C3FakeMarket(returns_df, pd.DataFrame(rows), list(specs))


def test_c3_quality_value_picks_steady_name_and_valid_weights() -> None:
    n = 40
    market = _c3_market(
        {
            "GOOD": [0.004] * n,
            "STEADY": [0.002] * n,
            "BAD": [0.03 if i % 2 == 0 else -0.025 for i in range(n)],
        },
        {
            "GOOD": [1_000_000.0] * n,
            "STEADY": [900_000.0] * n,
            "BAD": [1_000_000.0 if i % 2 == 0 else 100_000.0 for i in range(n)],
        },
    )
    weights = C3QualityValue().target_weights(
        market,
        date(2019, 2, 28),
        {"top_n": 10, "n_hold": 2, "max_weight": 0.60, "weighting": "equal"},
    )
    assert "GOOD" in weights.index
    assert "BAD" not in weights.index
    assert weights.sum() <= 1.0 + 1e-9
    assert (weights >= 0).all()
    assert (weights <= 0.60 + 1e-12).all()
    assert weights.notna().all()


def test_c3_filing_scores_break_ties() -> None:
    n = 40
    identical = [0.003] * n
    market = _c3_market(
        {"AAA": identical, "BBB": list(identical)},
        {"AAA": [1_000_000.0] * n, "BBB": [1_000_000.0] * n},
    )
    weights = C3QualityValue().target_weights(
        market,
        date(2019, 2, 28),
        {
            "top_n": 10,
            "n_hold": 1,
            "max_weight": 1.0,
            "filing_scores": {"AAA": 0.0, "BBB": 10.0},
        },
    )
    assert list(weights.index) == ["BBB"]


def test_c3_empty_universe_returns_cash_and_validates_params() -> None:
    n = 40
    market = _c3_market({"AAA": [0.001] * n}, {"AAA": [1_000.0] * n})
    market._universe = []
    weights = C3QualityValue().target_weights(market, date(2019, 2, 28), {})
    assert len(weights) == 0
    with pytest.raises(ValueError):
        C3QualityValue().target_weights(market, date(2019, 2, 28), {"max_weight": 0.0})
    assert C3QualityValue().name == "c3_quality_value"
    assert C3QualityValue().rebalance == "M"
