"""vnq.paper.proposals: strategy target weights -> board-lot paper orders.

``propose_orders`` calls the registered strategy's ``target_weights``,
values the current book at the latest raw closes from ``market.bars``,
then emits deterministic 100-share-lot orders: sells first (capped at
settled shares and at 10% of ADTV), then buys within available cash
(current cash plus estimated net sell proceeds, same capping). Every
order carries its exchange price band, its ADTV participation percent,
a deterministic ``order_id`` and the canonical ``payload_sha256`` that
the approval audit record later binds to.
"""

import math
from collections.abc import Mapping
from datetime import date, timedelta
from typing import Any

from vnq.costs import COSTS
from vnq.market import Market
from vnq.paper._types import ProposedOrder, order_payload_sha256
from vnq.paper.ledger import LOT_SIZE, PaperLedger
from vnq.strategies import STRATEGIES

__all__ = ["order_payload_sha256", "propose_orders"]

_BAND_BY_EXCHANGE = {"HOSE": 0.07, "HNX": 0.10, "UPCOM": 0.15}
_ADTV_CAP = 0.10
_LOOKBACK_DAYS = 400  # calendar days of bars for latest price / ADTV
_ADTV_WINDOW = 60  # trailing bars averaged for ADTV


def _floor_lot(shares: float) -> int:
    if shares <= 0:
        return 0
    return int(math.floor(shares / LOT_SIZE)) * LOT_SIZE


def _latest_market_data(market: Market, tickers: list[str], on: date):
    """(latest close, band fraction, ADTV VND) per ticker from raw bars."""
    out: dict[str, tuple[float, float, float]] = {}
    if not tickers:
        return out
    bars = market.bars(tickers, on - timedelta(days=_LOOKBACK_DAYS), on)
    if bars is None or len(bars) == 0:
        return out
    for ticker, group in bars.groupby("ticker", sort=False):
        group = group.sort_values(by="date", kind="stable")
        last = group.iloc[-1]
        price = float(last["close"])
        if not price > 0:
            continue
        band = last.get("band_limit") if "band_limit" in group.columns else None
        if band is None or _is_missing(band):
            exchange = str(last.get("exchange", "HOSE")).strip().upper()
            band_frac = _BAND_BY_EXCHANGE.get(exchange, 0.07)
        else:
            band_frac = float(band)
        tail = group.tail(_ADTV_WINDOW)
        if "value_vnd" in tail.columns:
            values = [float(v) for v in tail["value_vnd"] if not _is_missing(v)]
        elif "volume" in tail.columns:
            values = [
                float(c) * float(v)
                for c, v in zip(tail["close"], tail["volume"], strict=True)
                if not _is_missing(v)
            ]
        else:
            values = []
        adtv = sum(values) / len(values) if values else 0.0
        out[str(ticker).upper()] = (price, band_frac, adtv)
    return out


def _is_missing(value: Any) -> bool:
    """True for None/NaN scalars without importing pandas maths helpers."""
    return value is None or (isinstance(value, float) and math.isnan(value))


def _order_id(on: date, ticker: str, side: str, shares: int) -> str:
    """Deterministic order id: same inputs regenerate the same id."""
    return f"{on:%Y%m%d}-{ticker}-{side}-{shares}"


def _with_hash(order: ProposedOrder) -> ProposedOrder:
    order.payload_sha256 = order_payload_sha256(order)
    return order


def propose_orders(
    strategy_name: str,
    market: Market,
    ledger: PaperLedger,
    on: date,
    *,
    params: Mapping[str, Any] | None = None,
    cost_name: str = "ssi",
) -> list[ProposedOrder]:
    """Board-lot orders moving the paper book toward the strategy target.

    Sells (current value above target) come first, capped at settled
    shares and 10% of ADTV; buys follow in descending target-weight
    order within available cash (cash + net sell proceeds) under the
    same ADTV cap. ``est_fee_vnd`` is commission only; sale tax on sells
    is netted in the cash estimate but recorded separately at fill time.
    Raises ``KeyError`` for an unregistered strategy, ``ValueError`` for
    an unknown cost preset.
    """
    if strategy_name not in STRATEGIES:
        raise KeyError(
            f"unknown strategy {strategy_name!r}: expected one of {sorted(STRATEGIES)}"
        )
    if cost_name not in COSTS:
        raise ValueError(f"unknown cost preset {cost_name!r}: expected one of {sorted(COSTS)}")
    cost = COSTS[cost_name]

    ledger.settle(on)
    targets = STRATEGIES[strategy_name].target_weights(market, on, dict(params or {}))
    target_weights: dict[str, float] = {}
    if targets is not None and len(targets):
        for ticker, weight in targets.items():
            w = float(weight)
            if w > 0:
                target_weights[str(ticker).upper()] = w

    held = {t: p for t, p in ledger.positions.items() if p.total_shares > 0}
    tickers = sorted(set(target_weights) | set(held))
    latest = _latest_market_data(market, tickers, on)

    def price_of(ticker: str) -> float:
        if ticker in latest:
            return latest[ticker][0]
        pos = held.get(ticker)
        return pos.avg_cost_vnd if pos is not None else 0.0

    nav = ledger.cash_vnd + sum(
        pos.total_shares * price_of(t) for t, pos in held.items()
    )
    if nav <= 0:
        return []

    def adtv_cap_shares(ticker: str, price: float) -> int:
        adtv = latest.get(ticker, (price, 0.07, 0.0))[2]
        if adtv <= 0 or price <= 0:
            return 0
        return _floor_lot(adtv * _ADTV_CAP / price)

    def adtv_pct(ticker: str, notional: float) -> float:
        adtv = latest.get(ticker, (0.0, 0.07, 0.0))[2]
        return round(100.0 * notional / adtv, 4) if adtv > 0 else 0.0

    orders: list[ProposedOrder] = []
    post_sell_shares = {t: p.total_shares for t, p in held.items()}

    # 1) Sells first: overweight names, capped at settled shares + ADTV cap.
    for ticker in sorted(held):
        price = price_of(ticker)
        if price <= 0:
            continue
        current_value = held[ticker].total_shares * price
        target_value = target_weights.get(ticker, 0.0) * nav
        if current_value <= target_value:
            continue
        desired = _floor_lot((current_value - target_value) / price)
        shares = min(
            desired,
            _floor_lot(held[ticker].settled_shares),
            adtv_cap_shares(ticker, price),
        )
        if shares < LOT_SIZE:
            continue
        notional = shares * price
        band_frac = latest.get(ticker, (price, 0.07, 0.0))[1]
        orders.append(
            _with_hash(
                ProposedOrder(
                    order_id=_order_id(on, ticker, "SELL", shares),
                    trade_date=on,
                    ticker=ticker,
                    side="SELL",
                    shares=shares,
                    limit_price_vnd=price,
                    est_notional_vnd=notional,
                    est_fee_vnd=notional * cost.sell_comm,
                    reason=(
                        f"{strategy_name} target weight {target_weights.get(ticker, 0.0):.4f} "
                        f"below current weight {current_value / nav:.4f} on {on.isoformat()}"
                    ),
                    band_low=price * (1.0 - band_frac),
                    band_high=price * (1.0 + band_frac),
                    adtv_pct=adtv_pct(ticker, notional),
                )
            )
        )
        post_sell_shares[ticker] -= shares

    available_cash = ledger.cash_vnd + sum(
        o.est_notional_vnd * (1.0 - cost.sell_comm - cost.sale_tax)
        for o in orders
        if o.side == "SELL"
    )

    # 2) Buys: underweight names in descending target weight (ticker tiebreak).
    buy_tickers = [
        t for t in target_weights
        if target_weights[t] * nav > post_sell_shares.get(t, 0) * price_of(t)
    ]
    for ticker in sorted(buy_tickers, key=lambda t: (-target_weights[t], t)):
        price = price_of(ticker)
        if price <= 0:
            continue
        current_value = post_sell_shares.get(ticker, 0) * price
        target_value = target_weights[ticker] * nav
        desired = _floor_lot((target_value - current_value) / price)
        shares = min(desired, adtv_cap_shares(ticker, price))
        # Fee-inclusive cash cap: notional * (1 + buy_comm) <= available.
        shares = min(shares, _floor_lot(available_cash / (price * (1.0 + cost.buy_comm))))
        if shares < LOT_SIZE:
            continue
        notional = shares * price
        fee = notional * cost.buy_comm
        band_frac = latest.get(ticker, (price, 0.07, 0.0))[1]
        orders.append(
            _with_hash(
                ProposedOrder(
                    order_id=_order_id(on, ticker, "BUY", shares),
                    trade_date=on,
                    ticker=ticker,
                    side="BUY",
                    shares=shares,
                    limit_price_vnd=price,
                    est_notional_vnd=notional,
                    est_fee_vnd=fee,
                    reason=(
                        f"{strategy_name} target weight {target_weights[ticker]:.4f} "
                        f"above current weight {current_value / nav:.4f} on {on.isoformat()}"
                    ),
                    band_low=price * (1.0 - band_frac),
                    band_high=price * (1.0 + band_frac),
                    adtv_pct=adtv_pct(ticker, notional),
                )
            )
        )
        available_cash -= notional + fee
        post_sell_shares[ticker] = post_sell_shares.get(ticker, 0) + shares
    return orders
