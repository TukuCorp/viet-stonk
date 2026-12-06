"""Market integration tests on a tmp_path Store seeded with a small real-shaped panel.

Panel: AAA (HOSE, overlapping vietstock/vndirect), SPL (HOSE, 2:1 split ex 2024-01-04),
DEL (HOSE, delisted effective 2024-01-31), HHH (HNX), UUU (UPCOM, huge value),
E1VFVN30 (HOSE, cash-dividend adj event), VNINDEX (optional), VEOF fund NAVs.
"""

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest

from vnq.market import Market
from vnq.store import Store

ICT = timezone(timedelta(hours=7), "ICT")
AFTER = datetime(2024, 3, 1, 15, tzinfo=ICT)
BARS_COLUMNS = [
    "date", "ticker", "open", "high", "low", "close", "volume",
    "value_vnd", "adj_factor", "exchange", "band_limit",
]
WEEKDAYS = [d.date() for d in pd.bdate_range("2023-12-01", "2024-02-15")]


def _bar(d, ticker, exchange, source, close, volume, value, fetched):
    return {
        "date": d,
        "ticker": ticker,
        "open": float(close),
        "high": float(close),
        "low": float(close),
        "close": float(close),
        "volume": float(volume),
        "value_vnd": float(value),
        "exchange": exchange,
        "source": source,
        "known_at": datetime(d.year, d.month, d.day, 15, 0, tzinfo=ICT),
        "fetched_at": fetched,
    }


def _spl_close(d):
    if d < date(2024, 1, 4):
        return 100.0
    return 51.0 if d == date(2024, 1, 5) else 50.0


def _e1_close(d):
    return 100.0 if d < date(2024, 1, 4) else 99.0


def seed_store(root: Path, *, include_index: bool = True) -> Store:
    store = Store(root)
    fetched_main = datetime(2024, 3, 1, 12, tzinfo=ICT)
    fetched_vs = datetime(2024, 2, 20, 12, tzinfo=ICT)  # vietstock AAA fetched after vndirect AAA

    # Overlapping VNDirect bars for AAA (wrong closes on purpose: 999),
    # fetched BEFORE the vietstock bars (archive fetched_at tie-break).
    vnd_rows = [
        _bar(d, "AAA", "HOSE", "vndirect", 999.0, 1.0, 999.0, datetime(2024, 1, 10, 12, tzinfo=ICT))
        for d in WEEKDAYS
        if date(2024, 1, 2) <= d <= date(2024, 1, 5)
    ]
    assert store.ingest("bars_daily", pd.DataFrame(vnd_rows), None) == len(vnd_rows)

    # Vietstock panel: AAA (real closes 100), SPL (split), E1VFVN30, HHH, UUU.
    vs_rows = []
    for d in WEEKDAYS:
        vs_rows.append(_bar(d, "AAA", "HOSE", "vietstock", 100.0, 10000, 5_000_000, fetched_vs))
        vs_rows.append(_bar(d, "SPL", "HOSE", "vietstock", _spl_close(d), 20000, 1_000_000, fetched_main))
        vs_rows.append(_bar(d, "E1VFVN30", "HOSE", "vietstock", _e1_close(d), 7500, 750_000, fetched_main))
        vs_rows.append(_bar(d, "HHH", "HNX", "vietstock", 30.0, 10000, 500_000, fetched_main))
        vs_rows.append(_bar(d, "UUU", "UPCOM", "vietstock", 5.0, 10_000_000, 50_000_000, fetched_main))
    assert store.ingest("bars_daily", pd.DataFrame(vs_rows), None) == len(vs_rows)

    # Delisted DEL via cafef_delisted: trades until 2024-01-30, delisting effective 2024-01-31.
    del_rows = [
        _bar(d, "DEL", "HOSE", "cafef_delisted", 20.0, 500000, 10_000_000, fetched_main)
        for d in WEEKDAYS
        if d <= date(2024, 1, 30)
    ]
    assert store.ingest("bars_daily", pd.DataFrame(del_rows), None) == len(del_rows)

    if include_index:
        idx_rows = [
            _bar(d, "VNINDEX", "HOSE", "cafef", 1500.0, 1_000_000, 1_500_000_000, fetched_main)
            for d in WEEKDAYS
        ]
        assert store.ingest("bars_daily", pd.DataFrame(idx_rows), None) == len(idx_rows)

    adj_rows = [
        {"ticker": "SPL", "ex_date": date(2024, 1, 4), "adj_factor": 0.5,
         "known_at": datetime(2024, 1, 4, 9, tzinfo=ICT), "fetched_at": datetime(2024, 1, 4, 12, tzinfo=ICT)},
        {"ticker": "E1VFVN30", "ex_date": date(2024, 1, 4), "adj_factor": 0.99,
         "known_at": datetime(2024, 1, 4, 9, tzinfo=ICT), "fetched_at": datetime(2024, 1, 4, 12, tzinfo=ICT)},
    ]
    assert store.ingest("adj_factors", pd.DataFrame(adj_rows), None) == 2

    delist_rows = [
        {"ticker": "DEL", "effective_date": date(2024, 1, 31), "exchange": "HOSE",
         "source": "cafef_delisted",
         "known_at": datetime(2024, 1, 31, 0, tzinfo=ICT),
         "fetched_at": datetime(2024, 1, 31, 12, tzinfo=ICT)}
    ]
    assert store.ingest("delistings", pd.DataFrame(delist_rows), None) == 1

    nav_rows = []
    for nav_date, nav in [
        (date(2024, 1, 2), 25000.0),
        (date(2024, 1, 3), 25200.0),
        (date(2024, 1, 4), 25100.0),
    ]:
        known = datetime(nav_date.year, nav_date.month, nav_date.day, 9, tzinfo=ICT) + timedelta(days=1)
        nav_rows.append({
            "fund": "VEOF", "nav_date": nav_date, "nav": nav,
            "known_at": known, "fetched_at": known + timedelta(hours=3),
        })
    assert store.ingest("fund_nav", pd.DataFrame(nav_rows), None) == 3
    return store


JAN2, JAN5 = date(2024, 1, 2), date(2024, 1, 5)


def test_bars_contract_precedence_raw_and_bands(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    bars = market.bars(["AAA", "SPL", "HHH", "UUU"], JAN2, JAN5)
    assert list(bars.columns) == BARS_COLUMNS
    aaa = bars[bars["ticker"] == "AAA"].sort_values("date")
    assert list(aaa["close"]) == [100.0] * 4, "vietstock must win over vndirect (999)"
    spl = bars[bars["ticker"] == "SPL"].sort_values("date")
    assert list(spl["close"]) == [100.0, 100.0, 50.0, 51.0], "bars stay RAW across the split"
    assert list(spl["adj_factor"]) == [0.5, 0.5, 1.0, 1.0]
    bands = bars.drop_duplicates("ticker").set_index("ticker")["band_limit"].to_dict()
    assert bands == {"AAA": 0.07, "SPL": 0.07, "HHH": 0.10, "UUU": 0.15}


def test_precedence_resolve_unit() -> None:
    from vnq.market._internal.precedence import resolve_precedence

    df = pd.DataFrame([
        {"date": JAN2, "ticker": "AAA", "close": 999.0, "source": "vndirect",
         "fetched_at": pd.Timestamp("2024-02-01", tz=ICT)},
        {"date": JAN2, "ticker": "AAA", "close": 100.0, "source": "vietstock",
         "fetched_at": pd.Timestamp("2024-01-10", tz=ICT)},
        {"date": JAN2, "ticker": "DEL", "close": 20.0, "source": "cafef_delisted"},
        {"date": JAN2, "ticker": "DEL", "close": 21.0, "source": "vndirect"},
    ])
    out = resolve_precedence(df)
    assert len(out) == 2
    by_ticker = out.set_index("ticker")["close"].to_dict()
    assert by_ticker == {"AAA": 100.0, "DEL": 20.0}, "rank, not fetched_at, decides"


def test_split_factor_invisible_before_ex_date_known(tmp_path: Path) -> None:
    store = seed_store(tmp_path / "data")
    before = Market(store.as_of(datetime(2024, 1, 3, 16, tzinfo=ICT)))
    bars = before.bars(["SPL"], JAN2, JAN5)
    assert list(bars["date"]) == [JAN2, date(2024, 1, 3)], "Jan 4 bar not known yet at Jan 3 16:00"
    assert list(bars["adj_factor"]) == [1.0, 1.0], "split not knowable before ex-date 09:00"


def test_returns_continuous_across_split(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    rets = market.returns(["SPL"], JAN2, JAN5)
    assert list(rets.columns) == ["SPL"]
    assert rets.index.name == "date"
    vals = rets["SPL"].tolist()
    assert pd.isna(vals[0])
    assert vals[1] == pytest.approx(0.0)
    assert vals[2] == pytest.approx(0.0), "ex-date return must be continuous, not -50%"
    assert vals[3] == pytest.approx(0.02)


def test_returns_unknown_ticker_column_all_nan(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    rets = market.returns(["SPL", "NOPE"], JAN2, JAN5)
    assert list(rets.columns) == ["SPL", "NOPE"]
    assert rets["NOPE"].isna().all()


def test_universe_delisted_before_and_after(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    assert market.universe(date(2024, 1, 15), 2) == ["DEL", "AAA"]
    assert market.universe(date(2024, 2, 15), 2) == ["AAA", "SPL"]
    top5 = market.universe(date(2024, 1, 15), 5)
    assert "HHH" in top5, "HNX tickers are eligible"
    assert "UUU" not in top5, "UPCOM excluded from HOSE/HNX universe despite huge value"
    assert "VNINDEX" not in top5, "index pseudo-ticker excluded"


def test_series_e1vfvn30_adjusted(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    s = market.series("E1VFVN30", JAN2, date(2024, 1, 4))
    assert s.name == "E1VFVN30"
    assert list(s) == pytest.approx([99.0, 99.0, 99.0]), "close * PIT adj_factor (0.99 pre-ex)"


def test_series_vnindex_present(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    s = market.series("VNINDEX", JAN2, date(2024, 1, 4))
    assert list(s) == pytest.approx([1500.0, 1500.0, 1500.0])


def test_series_vnindex_fallback_to_e1vfvn30(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data", include_index=False).as_of(AFTER))
    s = market.series("VNINDEX", JAN2, date(2024, 1, 4))
    assert list(s) == pytest.approx([99.0, 99.0, 99.0]), "DEC-017 proxy fallback"


def test_series_fund_nav_and_pit(tmp_path: Path) -> None:
    store = seed_store(tmp_path / "data")
    market = Market(store.as_of(AFTER))
    s = market.series("VEOF", JAN2, date(2024, 1, 4))
    assert list(s) == pytest.approx([25000.0, 25200.0, 25100.0])
    early = Market(store.as_of(datetime(2024, 1, 3, 8, tzinfo=ICT)))
    assert len(early.series("VEOF", JAN2, date(2024, 1, 4))) == 0, "NAV not known until Jan 3 09:00"


def test_empty_contracts(tmp_path: Path) -> None:
    market = Market(seed_store(tmp_path / "data").as_of(AFTER))
    bars = market.bars(["NOPE"], JAN2, JAN5)
    assert list(bars.columns) == BARS_COLUMNS and len(bars) == 0
    assert len(market.series("NOPE", JAN2, JAN5)) == 0
