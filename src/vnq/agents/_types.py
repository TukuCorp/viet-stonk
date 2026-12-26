"""Types shared by the agent modules: a ranked research run and a macro brief."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Literal

Regime = Literal["risk_on", "neutral", "risk_off"]

_REGIMES = ("risk_on", "neutral", "risk_off")


def _as_mapping_tuple(value: Mapping[str, Any] | None) -> dict[str, Any]:
    return dict(value or {})


@dataclass(frozen=True)
class SeedRunSummary:
    """One config's trial result plus the batch-wide spread statistics.

    The spread fields (``cagr_min``/``cagr_median``/``cagr_max``,
    ``sharpe_std``, ``mdd_worst``) describe the whole multi-seed batch this
    summary came from and are identical on every record of the batch.
    ``sharpe_std`` is the sample standard deviation (ddof=1), 0.0 for a
    single-config batch. ``mdd_worst`` is the minimum (most negative) MDD.
    """

    strategy: str = ""
    params: Mapping[str, Any] = field(default_factory=dict)
    start: date | None = None
    end: date | None = None
    cost: str = "ssi"
    cagr: float = 0.0
    sharpe: float = 0.0
    mdd: float = 0.0
    turnover: float = 0.0
    config_hash: str = ""
    rank: int = 0
    cagr_min: float = 0.0
    cagr_median: float = 0.0
    cagr_max: float = 0.0
    sharpe_std: float = 0.0
    mdd_worst: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "params", _as_mapping_tuple(self.params))


@dataclass(frozen=True)
class MacroBrief:
    """Point-in-time macro/regime brief. ``realized_vol`` is annualized."""

    as_of: datetime | None = None
    regime: Regime = "neutral"
    trailing_return: float = 0.0
    realized_vol: float = 0.0
    lookback_days: int = 30
    news_count: int = 0
    filings_count: int = 0
    headlines: tuple[str, ...] = ()
    filing_tickers: tuple[str, ...] = ()
    summary: str = ""

    def __post_init__(self) -> None:
        if self.regime not in _REGIMES:
            raise ValueError(f"regime must be one of {_REGIMES}, got {self.regime!r}")
        object.__setattr__(self, "headlines", tuple(self.headlines or ()))
        object.__setattr__(self, "filing_tickers", tuple(self.filing_tickers or ()))


