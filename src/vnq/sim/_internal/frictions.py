"""Pure VN friction rules for the simulator (invariant I2, DEC-013/DEC-018, CON-001).

Every function here is pure and unit-tested in `tests/test_frictions.py` —
the one internal seam the design allows tests to reach (design section 6).

DEC-018 assumption (logged here as required): slippage is a half-spread by
ADTV bucket, and each order is capped at 10% of ADTV. Bucket thresholds are
in VND of average daily traded value; the half-spread is returned in basis
points (1 bp = 0.01%):

    ADTV >= 50bn VND   ->  5 bps
    ADTV >= 10bn VND   -> 10 bps
    ADTV >=  1bn VND   -> 20 bps
    ADTV >= 100m VND   -> 40 bps
    otherwise          -> 80 bps
"""

import math
from datetime import date
from typing import Literal, Sequence

from vnq.costs import CostModel

Side = Literal["buy", "sell"]

_BAND_PCT: dict[str, float] = {"HOSE": 0.07, "HNX": 0.10, "UPCOM": 0.15}

# (min ADTV in VND, half-spread in bps), descending by threshold.
_SPREAD_BUCKETS: tuple[tuple[float, float], ...] = (
    (50_000_000_000.0, 5.0),
    (10_000_000_000.0, 10.0),
    (1_000_000_000.0, 20.0),
    (100_000_000.0, 40.0),
)

_EPS = 1e-9


def round_lot(shares: float, lot_size: int = 100) -> int:
    """Floor `shares` toward zero to whole lots of `lot_size` shares."""
    if lot_size <= 0:
        raise ValueError(f"lot_size must be positive, got {lot_size}")
    lots = math.floor(shares / lot_size) if shares >= 0 else math.ceil(shares / lot_size)
    return int(lots) * lot_size


def _price_step(price: float, exchange: str) -> int:
    """Smallest price move in VND. HOSE steps are the ones in force since September 2016."""
    if exchange != "HOSE":
        return 100
    return 10 if price < 10_000 else 50 if price < 50_000 else 100


def band_bounds(ref_price: float, exchange: str) -> tuple[float, float]:
    """(floor, ceiling) prices for `exchange` around `ref_price` (CON-001).

    HOSE +/-7%, HNX +/-10%, UPCoM +/-15%, around the previous close, with the floor
    rounded up and the ceiling rounded down to the price step, as the exchanges do.
    """
    key = str(exchange).strip().upper()
    if key not in _BAND_PCT:
        raise ValueError(f"unknown exchange {exchange!r}: expected one of {sorted(_BAND_PCT)}")
    if ref_price <= 0:
        raise ValueError(f"ref_price must be positive, got {ref_price}")
    pct = _BAND_PCT[key]
    floor, ceiling = ref_price * (1.0 - pct), ref_price * (1.0 + pct)
    low_step, high_step = _price_step(floor, key), _price_step(ceiling, key)
    floor = float(math.ceil(floor / low_step - _EPS) * low_step)
    ceiling = float(math.floor(ceiling / high_step + _EPS) * high_step)
    # On very cheap names the band is narrower than one step; the exchange then allows one step.
    if floor >= ref_price:
        floor = ref_price - low_step
    if ceiling <= ref_price:
        ceiling = ref_price + high_step
    return floor, ceiling


def is_locked_limit(
    bar_open: float,
    bar_high: float,
    bar_low: float,
    bar_close: float,
    ref_price: float,
    exchange: str,
    side: Side,
) -> bool:
    """True when the day is locked at the band on the side that would fill.

    Locked means the ticker never traded off the limit all day (the whole
    bar sits at the ceiling, or at the floor). A day that merely touches the
    limit but traded below/above it is fillable. A locked ceiling blocks
    buys; a locked floor blocks sells.
    """
    if side not in ("buy", "sell"):
        raise ValueError(f"side must be 'buy' or 'sell', got {side!r}")
    floor, ceiling = band_bounds(ref_price, exchange)
    eps = max(_EPS, abs(ref_price) * _EPS)
    if side == "buy":
        return bar_low >= ceiling - eps
    return bar_high <= floor + eps


def half_spread_bps(adtv_vnd: float) -> float:
    """Half-spread slippage in bps for a name with `adtv_vnd` average daily
    traded value (DEC-018 buckets; see module docstring). Zero ADTV gets the
    widest bucket."""
    if adtv_vnd < 0:
        raise ValueError(f"adtv_vnd must be >= 0, got {adtv_vnd}")
    for threshold, bps in _SPREAD_BUCKETS:
        if adtv_vnd >= threshold:
            return bps
    return 80.0


def cap_participation(
    shares: int, adtv_shares: float, cap: float = 0.10, lot_size: int = 100
) -> int:
    """Cap an order at `cap` of ADTV shares, rounded down to whole lots.

    Sign is preserved (negative = sell). The result is also floored to lots
    so a non-lot input can never leak an odd lot into the book.
    """
    if adtv_shares < 0:
        raise ValueError(f"adtv_shares must be >= 0, got {adtv_shares}")
    if not 0.0 < cap <= 1.0:
        raise ValueError(f"cap must be in (0, 1], got {cap}")
    allowed = round_lot(adtv_shares * cap, lot_size)
    signed = shares if shares >= 0 else -round_lot(abs(shares), lot_size)
    if signed >= 0:
        return min(signed, allowed)
    return max(signed, -allowed)


def trade_cost(
    notional: float, side: Side, cost: CostModel, half_spread: float
) -> float:
    """Total friction in VND for trading `notional` VND on one side.

    Commission (per-side rate) + half-spread slippage + the 0.10% sale tax
    on sells. `half_spread` is in basis points, as returned by
    `half_spread_bps` (10 bps on 100m VND = 100,000 VND).
    """
    if side not in ("buy", "sell"):
        raise ValueError(f"side must be 'buy' or 'sell', got {side!r}")
    if notional < 0:
        raise ValueError(f"notional must be >= 0, got {notional}")
    total = notional * (cost.buy_comm if side == "buy" else cost.sell_comm)
    total += notional * half_spread / 10_000.0
    if side == "sell":
        total += notional * cost.sale_tax
    return total


def net_cash_dividend(gross_vnd: float, cost: CostModel) -> float:
    """Cash dividend after the 5% dividend tax (DEC-013)."""
    if gross_vnd < 0:
        raise ValueError(f"gross_vnd must be >= 0, got {gross_vnd}")
    return gross_vnd * (1.0 - cost.div_tax)


def settlement_date(signal_date: date, trading_days: Sequence[date]) -> date | None:
    """The T+2 trading day for a signal at the close of `signal_date`.

    `trading_days` may be unsorted. A signal on a non-trading day counts the
    next trading day as T. Returns None when the calendar runs out before T+2.
    """
    days = sorted(set(trading_days))
    effective = [d for d in days if d >= signal_date]
    if len(effective) < 3:
        return None
    return effective[2]
