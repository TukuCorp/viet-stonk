"""Unit tests for the pure VN friction rules in vnq.sim._internal.frictions (I2).

These are the only unit tests in the codebase (DEC-016): every rule is a pure
function of its inputs, so each is pinned here with exact expected values.
"""

from datetime import date, timedelta

import pytest

from vnq.costs import COSTS, CostModel
from vnq.sim._internal.frictions import (
    band_bounds,
    cap_participation,
    half_spread_bps,
    is_locked_limit,
    net_cash_dividend,
    round_lot,
    settlement_date,
    trade_cost,
)


# --------------------------------------------------------------------- costs


def test_cost_presets_exact() -> None:
    assert set(COSTS) == {"ssi", "tcbs", "retail", "ssi_cash"}
    ssi = COSTS["ssi"]
    assert (ssi.buy_comm, ssi.sell_comm, ssi.sale_tax, ssi.div_tax) == (
        0.0015,
        0.0015,
        0.0010,
        0.05,
    )
    assert COSTS["tcbs"].buy_comm == COSTS["tcbs"].sell_comm == 0.0003
    assert COSTS["retail"].buy_comm == COSTS["retail"].sell_comm == 0.0025
    for model in COSTS.values():
        assert model.sale_tax == 0.0010
        assert model.div_tax == 0.05
    # Round trips before slippage (DEC-013).
    assert COSTS["ssi"].buy_comm + COSTS["ssi"].sell_comm + COSTS["ssi"].sale_tax == pytest.approx(0.0040)
    assert COSTS["tcbs"].buy_comm + COSTS["tcbs"].sell_comm + COSTS["tcbs"].sale_tax == pytest.approx(0.0016)
    assert (
        COSTS["retail"].buy_comm + COSTS["retail"].sell_comm + COSTS["retail"].sale_tax
        == pytest.approx(0.0060)
    )


def test_cost_model_is_frozen() -> None:
    with pytest.raises(Exception):
        COSTS["ssi"].buy_comm = 0.0  # type: ignore[misc]
    assert isinstance(COSTS["ssi"], CostModel)


# ------------------------------------------------------------------- lots


@pytest.mark.parametrize(
    "shares,expected",
    [(0, 0), (1, 0), (99, 0), (100, 100), (101, 100), (199, 100), (200, 200), (250, 200), (123_456, 123_400)],
)
def test_round_lot_floors_to_100(shares: float, expected: int) -> None:
    assert round_lot(shares) == expected


def test_round_lot_toward_zero_for_negatives() -> None:
    assert round_lot(-250) == -200
    assert round_lot(-99) == 0


def test_round_lot_custom_size() -> None:
    assert round_lot(55, lot_size=10) == 50


# ------------------------------------------------------------------ bands


def test_band_bounds_hose() -> None:
    lo, hi = band_bounds(10_000.0, "HOSE")
    assert lo == pytest.approx(9_300.0)
    assert hi == pytest.approx(10_700.0)


def test_band_bounds_hnx_and_upcom() -> None:
    assert band_bounds(10_000.0, "HNX") == (pytest.approx(9_000.0), pytest.approx(11_000.0))
    assert band_bounds(10_000.0, "UPCoM") == (pytest.approx(8_500.0), pytest.approx(11_500.0))
    assert band_bounds(10_000.0, "UPCOM") == band_bounds(10_000.0, "upcom")


def test_band_bounds_rejects_unknown_exchange_and_bad_ref() -> None:
    with pytest.raises(ValueError, match="exchange"):
        band_bounds(10_000.0, "NYSE")
    with pytest.raises(ValueError, match="ref_price"):
        band_bounds(0.0, "HOSE")
    with pytest.raises(ValueError, match="ref_price"):
        band_bounds(-5.0, "HOSE")


# ----------------------------------------------------------- locked limit


def test_locked_ceiling_blocks_buys_not_sells() -> None:
    # Whole day pinned at the HOSE ceiling (ref 10,000 -> ceiling 10,700).
    args = dict(bar_open=10_700.0, bar_high=10_700.0, bar_low=10_700.0, bar_close=10_700.0)
    assert is_locked_limit(**args, ref_price=10_000.0, exchange="HOSE", side="buy") is True
    assert is_locked_limit(**args, ref_price=10_000.0, exchange="HOSE", side="sell") is False


def test_locked_floor_blocks_sells_not_buys() -> None:
    args = dict(bar_open=9_300.0, bar_high=9_300.0, bar_low=9_300.0, bar_close=9_300.0)
    assert is_locked_limit(**args, ref_price=10_000.0, exchange="HOSE", side="sell") is True
    assert is_locked_limit(**args, ref_price=10_000.0, exchange="HOSE", side="buy") is False


def test_traded_through_band_is_not_locked() -> None:
    # Touched the ceiling at the close but traded below it during the day: a buy
    # could have filled earlier, so it is not locked.
    assert (
        is_locked_limit(10_400.0, 10_700.0, 10_300.0, 10_700.0, 10_000.0, "HOSE", "buy") is False
    )
    # Ordinary mid-band day: neither side blocked.
    assert (
        is_locked_limit(10_000.0, 10_200.0, 9_900.0, 10_100.0, 10_000.0, "HOSE", "buy") is False
    )
    assert (
        is_locked_limit(10_000.0, 10_200.0, 9_900.0, 10_100.0, 10_000.0, "HOSE", "sell") is False
    )


@pytest.mark.parametrize(("ref", "price", "exchange", "side", "locked"), [
    (8_750.0, 8_140.0, "HOSE", "sell", True),  # exact floor 8,137.5, real floor 8,140 (a real 2019 day)
    (8_750.0, 8_150.0, "HOSE", "sell", False),
    (8_750.0, 9_360.0, "HOSE", "buy", True),  # exact ceiling 9,362.5
    (15_300.0, 16_350.0, "HOSE", "buy", True),  # 50 VND steps from 10,000
    (15_300.0, 16_300.0, "HOSE", "buy", False),
    (52_300.0, 55_900.0, "HOSE", "buy", True),  # 100 VND steps from 50,000
    (8_700.0, 9_500.0, "HNX", "buy", True),  # 100 VND steps at any price
    (8_700.0, 7_900.0, "HNX", "sell", True),
    (900.0, 900.0, "HNX", "buy", False),  # 10% is less than one step: the band is one step wide
    (900.0, 1_000.0, "HNX", "buy", True),
])
def test_limits_are_rounded_to_the_price_step(ref, price, exchange, side, locked) -> None:
    assert is_locked_limit(price, price, price, price, ref, exchange, side) is locked


def test_locked_limit_rejects_bad_side() -> None:
    with pytest.raises(ValueError, match="side"):
        is_locked_limit(1.0, 1.0, 1.0, 1.0, 1.0, "HOSE", "hold")  # type: ignore[arg-type]


# ------------------------------------------------------------- half-spread


def test_half_spread_buckets_decrease_with_adtv() -> None:
    adtvs = [200_000_000_000, 20_000_000_000, 2_000_000_000, 200_000_000, 1_000_000]
    spreads = [half_spread_bps(a) for a in adtvs]
    assert spreads == sorted(spreads)
    assert all(s > 0 for s in spreads)


def test_half_spread_bucket_values() -> None:
    # Documented DEC-018 assumption (see frictions module docstring).
    assert half_spread_bps(60_000_000_000) == 5.0
    assert half_spread_bps(50_000_000_000) == 5.0
    assert half_spread_bps(10_000_000_000) == 10.0
    assert half_spread_bps(1_000_000_000) == 20.0
    assert half_spread_bps(100_000_000) == 40.0
    assert half_spread_bps(1_000_000) == 80.0
    assert half_spread_bps(0.0) == 80.0


def test_half_spread_rejects_negative_adtv() -> None:
    with pytest.raises(ValueError, match="adtv"):
        half_spread_bps(-1.0)


# ---------------------------------------------------------- participation


def test_cap_participation_under_cap_unchanged() -> None:
    assert cap_participation(50_000, 1_000_000) == 50_000


def test_cap_participation_at_cap() -> None:
    assert cap_participation(200_000, 1_000_000) == 100_000
    assert cap_participation(100_000, 1_000_000) == 100_000


def test_cap_participation_rounds_down_to_lots() -> None:
    # 10% of 999,999 = 99,999.9 -> 99,900 shares.
    assert cap_participation(500_000, 999_999) == 99_900


def test_cap_participation_preserves_sell_sign() -> None:
    assert cap_participation(-250_000, 1_000_000) == -100_000


def test_cap_participation_rejects_negative_adtv() -> None:
    with pytest.raises(ValueError, match="adtv"):
        cap_participation(100, -1.0)


# ------------------------------------------------------------ trade cost


def test_trade_cost_ssi_buy_and_sell() -> None:
    ssi = COSTS["ssi"]
    # Notional 100m, half-spread 10 bps = 0.1% slippage = 100,000.
    assert trade_cost(100_000_000.0, "buy", ssi, 10.0) == pytest.approx(250_000.0)
    # Sell adds 0.10% sale tax = 100,000.
    assert trade_cost(100_000_000.0, "sell", ssi, 10.0) == pytest.approx(350_000.0)


def test_trade_cost_tcbs_and_retail() -> None:
    notional, hs = 100_000_000.0, 10.0
    assert trade_cost(notional, "buy", COSTS["tcbs"], hs) == pytest.approx(130_000.0)
    assert trade_cost(notional, "sell", COSTS["tcbs"], hs) == pytest.approx(230_000.0)
    assert trade_cost(notional, "buy", COSTS["retail"], hs) == pytest.approx(350_000.0)
    assert trade_cost(notional, "sell", COSTS["retail"], hs) == pytest.approx(450_000.0)


def test_trade_cost_zero_spread_is_pure_commission_and_tax() -> None:
    assert trade_cost(100_000_000.0, "buy", COSTS["ssi"], 0.0) == pytest.approx(150_000.0)
    assert trade_cost(100_000_000.0, "sell", COSTS["ssi"], 0.0) == pytest.approx(250_000.0)


def test_trade_cost_rejects_bad_side_and_negative_notional() -> None:
    with pytest.raises(ValueError, match="side"):
        trade_cost(1.0, "hold", COSTS["ssi"], 0.0)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="notional"):
        trade_cost(-1.0, "buy", COSTS["ssi"], 0.0)


# ------------------------------------------------------------- dividends


@pytest.mark.parametrize("preset", ["ssi", "tcbs", "retail"])
def test_net_cash_dividend_applies_5pct_tax(preset: str) -> None:
    assert net_cash_dividend(1_000_000.0, COSTS[preset]) == pytest.approx(950_000.0)


def test_net_cash_dividend_zero_and_negative() -> None:
    assert net_cash_dividend(0.0, COSTS["ssi"]) == 0.0
    with pytest.raises(ValueError, match="gross"):
        net_cash_dividend(-1.0, COSTS["ssi"])


# ------------------------------------------------------------ settlement


def _weekdays(start: date, n: int) -> list[date]:
    days = []
    d = start
    while len(days) < n:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


def test_settlement_t_plus_2_trading_days() -> None:
    days = _weekdays(date(2019, 1, 7), 10)  # Mon 2019-01-07 ...
    assert settlement_date(date(2019, 1, 7), days) == date(2019, 1, 9)  # Mon -> Wed
    assert settlement_date(date(2019, 1, 11), days) == date(2019, 1, 15)  # Fri -> Tue


def test_settlement_insufficient_days_returns_none() -> None:
    days = _weekdays(date(2019, 1, 7), 2)
    assert settlement_date(date(2019, 1, 7), days) is None


def test_settlement_signal_on_non_trading_day_and_unsorted_input() -> None:
    days = _weekdays(date(2019, 1, 7), 10)
    shuffled = list(reversed(days))
    # Saturday signal: effective T is the next trading day (Mon), settles Wed.
    assert settlement_date(date(2019, 1, 12), shuffled) == date(2019, 1, 16)


def test_settlement_empty_calendar() -> None:
    assert settlement_date(date(2019, 1, 7), []) is None
