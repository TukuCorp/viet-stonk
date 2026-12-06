"""C1 reference strategy: VN30 ETF trend filter (minimal deterministic stub).

Long the VN30 ETF (`E1VFVN30` by default) when its close is above its
moving average, otherwise all cash. This is the clean P2 reference strategy
used by the golden end-to-end test; richer C1 variants belong to P3.

Strategies receive a `Market`, never a `Store` or `View` (D-4), and return
target weights — never orders. This module must never import `vnq.store`
or `vnq.sim` (import-linter contract).
"""

from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any, Literal

import pandas as pd


class C1EtfTrend:
    """Close-vs-moving-average trend filter on a single ETF ticker."""

    name: str = "c1_etf_trend"
    rebalance: Literal["W", "M"] = "W"

    def target_weights(
        self, market, on: date, params: Mapping[str, Any]
    ) -> pd.Series:
        ticker = str(params.get("ticker", "E1VFVN30"))
        ma_window = int(params.get("ma_window", 50))
        weight = float(params.get("weight", 1.0))
        if ma_window < 1:
            raise ValueError(f"ma_window must be >= 1, got {ma_window}")
        if not 0.0 < weight <= 1.0:
            raise ValueError(f"weight must be in (0, 1], got {weight}")

        # Calendar lookback generously covers ma_window trading days.
        start = on - timedelta(days=ma_window * 3 + 30)
        bars = market.bars([ticker], start, on)
        if bars is None or len(bars) == 0 or "close" not in bars.columns:
            return pd.Series(dtype=float)
        closes = pd.to_numeric(bars["close"], errors="coerce").dropna()
        if len(closes) < ma_window:
            return pd.Series(dtype=float)
        window = closes.tail(ma_window)
        if float(window.iloc[-1]) > float(window.mean()):
            return pd.Series({ticker: weight}, dtype=float)
        return pd.Series(dtype=float)
