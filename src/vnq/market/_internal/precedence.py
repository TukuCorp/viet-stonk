"""Source precedence (DEC-005) and exchange band limits for vnq.market.

Precedence: Vietstock -> CafeF delisted -> CafeF -> VNDirect (spot-check/fallback).
The cafeF regular source ranks below cafef_delisted because delisted bars must
beat any overlapping regular-source copy for a delisted ticker.
"""

import pandas as pd

SOURCE_PRECEDENCE: tuple[str, ...] = ("vietstock", "cafef_delisted", "cafef", "vndirect")
SOURCE_RANK: dict[str, int] = {name: rank for rank, name in enumerate(SOURCE_PRECEDENCE)}

BAND_LIMITS: dict[str, float] = {"HOSE": 0.07, "HNX": 0.10, "UPCOM": 0.15}

_EXCHANGE_ALIASES = {"HOSE": "HOSE", "HSX": "HOSE", "HNX": "HNX", "UPCOM": "UPCOM"}


def normalize_exchange(raw) -> str:
    """Normalize an exchange label to HOSE/HNX/UPCOM ('' when unknown)."""
    if raw is None:
        return ""
    return _EXCHANGE_ALIASES.get(str(raw).strip().upper().replace(" ", ""), "")


def band_limit_for(exchange: str) -> float:
    """Daily price band for an exchange (HOSE 7%, HNX 10%, UPCoM 15%); NaN if unknown."""
    return BAND_LIMITS.get(normalize_exchange(exchange), float("nan"))


def resolve_precedence(df: pd.DataFrame) -> pd.DataFrame:
    """Keep, per (ticker, date), the bar from the highest-precedence source.

    Rows without a known source rank last. Deterministic regardless of row
    order or fetched_at: rank decides, ties keep the first row in input order.
    """
    if df is None or len(df) == 0 or "ticker" not in df.columns or "date" not in df.columns:
        return df
    out = df.copy()
    if "source" in out.columns:
        ranks = out["source"].astype(str).str.lower().map(SOURCE_RANK)
        out["_precedence_rank"] = ranks.fillna(len(SOURCE_PRECEDENCE)).astype(int)
    else:
        out["_precedence_rank"] = len(SOURCE_PRECEDENCE)
    out = out.sort_values(by=["_precedence_rank"], kind="stable")
    out = out.drop_duplicates(subset=["ticker", "date"], keep="first")
    return out.drop(columns=["_precedence_rank"]).reset_index(drop=True)
