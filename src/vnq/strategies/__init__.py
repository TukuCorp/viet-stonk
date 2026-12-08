"""vnq.strategies: weight-returning strategies (D-4).

A strategy receives a `Market` (never a `Store`/`View`) and returns target
weights: a long-only `pd.Series` indexed by ticker, summing to <= 1.0, with
the remainder held as cash. Strategies never return orders — sizing, lots,
bands and T+2 settlement are the simulator's job (I2).
"""

from collections.abc import Mapping
from datetime import date
from typing import Any, Literal, Protocol, runtime_checkable

import pandas as pd

from vnq.strategies.c1_etf_trend import C1EtfTrend
from vnq.strategies.c2_mom_lowvol import C2MomLowVol
from vnq.strategies.c3_quality_value import C3QualityValue


@runtime_checkable
class Strategy(Protocol):
    """The strategy protocol handed to the simulator by `vnq.trials`."""

    name: str
    rebalance: Literal["W", "M"]

    def target_weights(
        self, market, on: date, params: Mapping[str, Any]
    ) -> pd.Series:
        """Target long-only weights known at the close of `on` (sum <= 1)."""
        ...


STRATEGIES: dict[str, Strategy] = {
    C1EtfTrend.name: C1EtfTrend(),
    C2MomLowVol.name: C2MomLowVol(),
    C3QualityValue.name: C3QualityValue(),
}

__all__ = ["STRATEGIES", "Strategy", "C1EtfTrend", "C2MomLowVol", "C3QualityValue"]
