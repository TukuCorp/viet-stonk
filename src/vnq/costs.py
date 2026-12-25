"""vnq.costs: broker cost presets (DEC-013).

Rates are fractions (0.0015 = 0.15%). `ssi` is the G0 gate case: 0.15%
commission per side + 0.10% sale tax (0.40% round-trip before slippage) and
5% tax on cash dividends. `tcbs` (0.03%/side) and `retail` (0.25%/side) are
the reported cheaper/dearer cases.
"""

from dataclasses import dataclass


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
