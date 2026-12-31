"""vnq.costs: broker cost presets (DEC-013).

Rates are fractions (0.0015 = 0.15%). `ssi` is the G0 gate case: 0.15%
commission per side + 0.10% sale tax (0.40% round-trip before slippage) and
5% tax on cash dividends. `tcbs` (0.03%/side) and `retail` (0.25%/side) are
the reported cheaper/dearer cases. `ssi_cash` is `ssi` plus interest on idle cash;
nothing uses it unless a run asks for it by name.
"""

from dataclasses import dataclass, replace
from datetime import date

# The most a bank may pay on dong deposits with no term or under one month, by the day each
# State Bank decision took effect (research/2027-01-01_deposit-rates.md). A bank may pay less.
DEMAND_RATES: tuple[tuple[date, float], ...] = (
    (date(2014, 10, 29), 0.010),  # 2173/QD-NHNN
    (date(2019, 11, 19), 0.008),  # 2415/QD-NHNN
    (date(2020, 3, 17), 0.005),  # 419/QD-NHNN
    (date(2020, 5, 13), 0.002),  # 919/QD-NHNN, kept by 1729/QD-NHNN
    (date(2022, 9, 23), 0.005),  # 1607/QD-NHNN
    (date(2022, 10, 25), 0.010),  # 1812/QD-NHNN
    (date(2023, 4, 3), 0.005),  # 575/QD-NHNN, kept by 951, 1124 and 2411/QD-NHNN
)
DEMAND_RATES_CHECKED_TO = date(2024, 12, 31)


def demand_rate(day: date) -> float:
    """Yearly rate on no-term deposits in force on `day`; ValueError outside the checked years."""
    if not DEMAND_RATES[0][0] <= day <= DEMAND_RATES_CHECKED_TO:
        raise ValueError(f"no sourced deposit rate for {day}")
    return next(rate for since, rate in reversed(DEMAND_RATES) if since <= day)


@dataclass(frozen=True)
class CostModel:
    """One broker's friction rates, as fractions of traded notional."""

    name: str
    buy_comm: float
    sell_comm: float
    sale_tax: float
    div_tax: float
    # Broker's fee for spending sale money before it settles (T+2). Assumption: about
    # 0.038% a day at SSI (third-party tables, 2026) over 2 to 4 calendar days.
    advance_fee: float = 0.0010
    cash_interest: bool = False  # idle cash earns `demand_rate`


COSTS: dict[str, CostModel] = {
    "ssi": CostModel(
        name="ssi", buy_comm=0.0015, sell_comm=0.0015, sale_tax=0.0010, div_tax=0.05
    ),
    "tcbs": CostModel(
        name="tcbs", buy_comm=0.0003, sell_comm=0.0003, sale_tax=0.0010, div_tax=0.05
    ),
    "retail": CostModel(
        name="retail", buy_comm=0.0025, sell_comm=0.0025, sale_tax=0.0010, div_tax=0.05
    ),
}
COSTS["ssi_cash"] = replace(COSTS["ssi"], name="ssi_cash", cash_interest=True)
