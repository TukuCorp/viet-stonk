# Brief vnq-p1: Build `vnq` Phase P1 (equity sources + `vnq.market` data spine)

Folder: `C:/Users/tukum/Downloads/viet-stonk`. Output summary file: `vnq-p1.md`. Throwaway files go in `_vnq_necro/`. Today is 2026-12-06 (Asia/Ho_Chi_Minh).

Context: Wave 1 (`vnq-p0`) built `pyproject.toml`, `import-linter` contracts, `vnq.store` (PIT DuckDB/Parquet), the 5 P0 sources, `vnq.archive`, and `vnq.cli` (27 tests pass, 6/6 import-linter contracts kept). You are Wave 2 lane `vnq-p1`. A parallel lane (`vnq-p2`) is simultaneously building `vnq.costs`, `vnq.strategies`, `vnq.sim`, and `vnq.trials`.

Primary specs (READ FIRST):
- `research/2026-12-05_vnq-module-design.md` (§§2, 3.2, 3.4, 4, 5, 6, 8 — especially D-1 raw prices + PIT `adj_factor`, never back-adjusted)
- `research/2026-12-05_vn-quant-system-brainstorm.md` (DEC-005, DEC-009, DEC-016, DEC-017)
- `vnq-p0.md` (how `vnq.store`, `vnq.sources`, and `NATURAL_KEYS` work)

Reusable existing probe code to inspect for endpoints/payloads (do NOT modify or import from `_vnagent/` or `_vnalpha/`):
- `_vnalpha/liquidity_pull.py` (VNDirect finfo API)
- `_vnagent/data/vs_index.py`, `_vnagent/data/probe*.py` (Vietstock DataFeed / CafeF / delisted endpoints)

Out of scope (DO NOT EDIT — owned by `vnq-p2` or already done by `vnq-p0`):
- Do NOT edit `pyproject.toml`, `CLAUDE.md`, `activeContext.md`, `src/vnq/store/`, `src/vnq/archive.py`, `src/vnq/cli.py`
- Do NOT edit `src/vnq/costs.py`, `src/vnq/strategies/`, `src/vnq/sim/`, `src/vnq/trials.py`, `src/vnq/bench/`, `src/vnq/g0.py`
- Do NOT run `git commit` or `git push`.

Decided (do not re-open):
- D-1: `Market.bars()` returns RAW trade prices plus PIT `adj_factor` known as of `view.t` (never back-adjusted OHLCV). `Market.returns()` computes total returns from raw prices and PIT `adj_factor`.
- DEC-005: Source precedence is Vietstock -> CafeF delisted -> VNDirect (spot-check/fallback).
- DEC-009: Survivorship handled by stitching CafeF delisted HOSE/HNX tickers into the panel and rebuilding a top-N-by-ADTV universe monthly from data known at `on`.
- DEC-017: VN30 ETF benchmark is `E1VFVN30` adjusted for distributions; VN-Index rebuilt from CafeF index series with `E1VFVN30` proxy fallback if missing.
- HTTP (`httpx`) may ONLY be imported in `src/vnq/sources/_http.py`; `duckdb` may ONLY be imported in `src/vnq/store/_internal/`.
- Every `.py` file <= 1,000 lines.

## Task

1. **4 Equity Sources in `src/vnq/sources/`**
   - Add one file per source following the `Source` protocol (`plan`, `parse`) and `known_at` rules (`bars_daily`: 15:00 ICT on trade date; `adj_factors`: ex-date 09:00 ICT; `listings`/`delistings`: effective date):
     - `src/vnq/sources/vietstock.py`: Vietstock DataFeed raw OHLCV (`bars_daily`) + `TotalAdjustRate` split/dividend factors (`adj_factors`).
     - `src/vnq/sources/cafef.py`: CafeF daily OHLCV & VN-Index (`bars_daily`).
     - `src/vnq/sources/cafef_delisted.py`: CafeF delisted HOSE/HNX tickers (`bars_daily` + `delistings`).
     - `src/vnq/sources/vndirect.py`: VNDirect finfo OHLCV spot-check/fallback (`bars_daily`, adapted from `_vnalpha/liquidity_pull.py`).
   - Register all 4 in `src/vnq/sources/__init__.py` (`SOURCES`).
   - Add golden raw fixtures under `tests/golden/{vietstock,cafef,cafef_delisted,vndirect}/` (prefer real small captured snapshots; if an endpoint is unreachable, save clean representative raw fixtures and document provenance in `vnq-p1.md`).
   - Write `tests/test_sources_p1.py` testing `plan()` and `parse()` for all 4 sources against their golden fixtures (`TABLES` compliance + `known_at` rules).

2. **`src/vnq/market/` (owns market rules, hides precedence/delisted/universe behind `Market`)**
   - Public API in `src/vnq/market/__init__.py`:
     ```python
     class Market:
         def __init__(self, view: View): ...
         def bars(self, tickers: Sequence[str], start: date, end: date) -> pd.DataFrame
         def returns(self, tickers: Sequence[str], start: date, end: date) -> pd.DataFrame
         def universe(self, on: date, top_n: int, *, lookback_days: int = 60) -> list[str]
         def series(self, name: str, start: date, end: date) -> pd.Series
     ```
   - Exact column contract (used by `vnq-p2` simulator):
     - `bars(...)` returns DataFrame with columns: `["date", "ticker", "open", "high", "low", "close", "volume", "value_vnd", "adj_factor", "exchange", "band_limit"]` (`band_limit`: HOSE `0.07`, HNX `0.10`, UPCoM `0.15`), raw trade prices + PIT `adj_factor` known as of `view.t`.
     - `returns(...)` returns DataFrame indexed by `date` with columns = `tickers`, daily total returns computed from `close * adj_factor` (with `adj_factor` known as of `view.t`).
     - `universe(on, top_n)` ranks all HOSE/HNX tickers with trading history in `(on - lookback_days, on]` by median/mean daily traded value (`value_vnd` or `close * volume`), INCLUDING delisted tickers whose `delisting_date > on` (or still trading at `on`), and returns the top `top_n` tickers sorted descending by ADTV.
     - `series(name, start, end)` returns `pd.Series` indexed by `date` for `"E1VFVN30"`, `"VNINDEX"` (with E1VFVN30 fallback if VNINDEX rows absent), or any fund code in `fund_nav` (e.g. `"VEOF"`, `"VESAF"`, `"DCDS"`, `"DCDE"`).
   - Hide implementation inside `src/vnq/market/_internal/` (`precedence.py`, `adjust.py`, `universe.py`).
   - Write golden/integration tests in `tests/test_market.py` using a `tmp_path` `Store` seeded with a small real-shaped panel including:
     - Overlapping Vietstock + VNDirect bars (proving Vietstock precedence)
     - A 2:1 split / dividend `adj_factor` (proving `bars()` stays raw while `returns()` is continuous and `as_of` before ex-date does not see the factor)
     - A delisted ticker (proving `universe()` includes it before delisting and excludes it after)
     - `series("E1VFVN30")`, `series("VNINDEX")` + fallback, and `series("VEOF")`.

## Hard rules
1. Red/green: write `tests/test_sources_p1.py` and `tests/test_market.py` before implementing, then make them green.
2. Every `.py` file <= 1,000 lines. UTF-8 everywhere.
3. Run `python -m pytest tests/test_repo_rules.py tests/test_store.py tests/test_sources_p0.py tests/test_sources_p1.py tests/test_market.py -q`, `lint-imports`, and `ruff check src/vnq/sources src/vnq/market tests/test_sources_p1.py tests/test_market.py`.
4. Never commit or push.

## Done when
- All P0 + P1 pytest tests pass with 0 failures.
- `lint-imports` exits 0.
- `vnq-p1.md` is written with files created, exact command output, and fixture provenance.

## Last action (mandatory)
When finished, as your very last action run:
hc send t163 "vnq-p1 finished: pytest and lint-imports pass, summary in vnq-p1.md"
(If partial or blocked, send `hc send t163 "vnq-p1 finished: partial, see vnq-p1.md"`.)
