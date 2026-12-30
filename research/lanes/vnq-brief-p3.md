# Brief: `vnq-p3` — Phase P3 (Store Multi-Source Key Fix + C2 Strategy + IS Golden Test)

## Goal
Complete Phase P3 of `src/vnq/` in `C:\Users\tukum\Downloads\viet-stonk` by:
1. Fixing the P0/P1 store dedup caveat in `src/vnq/store/_internal/duck.py` so multi-source precedence in `vnq.market` works regardless of `fetched_at`.
2. Implementing Strategy C2 (`src/vnq/strategies/c2_mom_lowvol.py` — liquid-universe momentum + low-volatility tilt) and registering it in `src/vnq/strategies/__init__.py`.
3. Writing red/green integration and golden tests (`tests/test_strategies_p3.py` and `tests/golden/sim_c2_2019/`) covering store+market precedence, C2 behavior, and deterministic `trials.run()` execution on an in-sample 2019 slice.

## Why
- `NATURAL_KEYS["bars_daily"]` in `src/vnq/store/_internal/duck.py` is currently `("ticker", "date")` without `"source"`, so DuckDB dedup drops the higher-precedence `vietstock` row whenever `vndirect` has a later `fetched_at` before `Market` sees it.
- C2 (`c2_mom_lowvol`) is the second systematic strategy candidate required by `research/2026-12-05_vnq-module-design.md` §3.5 & §7 and `research/2026-12-04_vn-agentic-beat-funds.md` §5.

## File Ownership (strict — `vnq-p4` runs in parallel on disjoint files)
- **You own (may edit/create):**
  - `src/vnq/store/_internal/duck.py` (ONLY `NATURAL_KEYS["bars_daily"]` -> `("ticker", "date", "source")`, preserving existing tests!)
  - `src/vnq/strategies/c2_mom_lowvol.py`
  - `src/vnq/strategies/__init__.py`
  - `tests/test_strategies_p3.py`
  - `tests/golden/sim_c2_2019/` (golden fixture files)
  - `vnq-p3.md` (your concise final summary)
- **Do NOT touch:** `src/vnq/bench/`, `src/vnq/g0.py`, `src/vnq/cli.py`, `src/vnq/trials.py`, `pyproject.toml`, `CLAUDE.md`, `activeContext.md`, `docs/`, `research/`, or any repo-root `trials.tsv`.

## Requirements & Specs
Read `CLAUDE.md`, `research/2026-12-05_vnq-module-design.md` (§3.5, §5, §6), `src/vnq/strategies/__init__.py`, `src/vnq/strategies/c1_etf_trend.py`, `src/vnq/market/__init__.py`, and `tests/test_trials_sim.py` first.

1. **Store multi-source key fix (`src/vnq/store/_internal/duck.py`):**
   - Update `NATURAL_KEYS["bars_daily"]` from `("ticker", "date")` to `("ticker", "date", "source")` (note: `duck.py` already filters `partition_cols = [c for c in keys if c in cols]`, so fixtures without a `source` column continue to work unchanged!).
   - Verify all existing `tests/test_store.py` and `tests/test_market.py` tests still pass, AND add a regression test in `tests/test_strategies_p3.py` proving that when `vietstock` is ingested earlier and `vndirect` is ingested later with a newer `fetched_at` for the same `(ticker, date)`, `Market.bars()` still returns the `vietstock` bar!

2. **Strategy C2 (`src/vnq/strategies/c2_mom_lowvol.py`):**
   - Implements `Strategy` protocol (`name = "c2_mom_lowvol"`, `rebalance: Literal["W", "M"] = "M"` — allow overriding rebalance via `params.get("rebalance")` or instance default `"M"`).
   - Purely uses `Market` (`market.universe(on, top_n=...)` and `market.returns(tickers, start, on)`). **NEVER** import `vnq.store`, `vnq.sim`, `duckdb`, or `httpx` (enforced by `import-linter`).
   - Parameters (sensible defaults from `research/2026-12-04_vn-agentic-beat-funds.md` §5):
     - `top_n: int = 50` (monthly ADTV-ranked liquid universe)
     - `n_hold: int = 20` (20–30 names target; cap at available eligible names)
     - `mom_window: int = 20` (~4 weeks of trading days; also supports longer windows like 60/120)
     - `skip_window: int = 0` (optional recent days to skip to avoid 1-week reversal)
     - `vol_window: int = 20` (realized volatility lookback in trading days)
     - `vol_weight: float = 0.5` (blend weight in `[0, 1]` between cross-sectional momentum rank and low-volatility rank; `0.0` = pure momentum, `1.0` = pure low-vol)
     - `min_history: int = 15` (minimum non-NaN daily returns required to score a ticker)
     - `max_weight: float = 0.10` (per-name weight cap, default 10%; re-normalize or leave remainder in cash so total weight <= 1.0)
     - `weighting: str = "inverse_vol"` or `"equal"` (default `"inverse_vol"` or `"equal"` — document clearly, ensure deterministic, finite, non-negative weights summing to <= 1.0)
   - Edge cases:
     - Empty universe or no tickers with sufficient history -> return empty `pd.Series(dtype=float)` (100% cash).
     - Zero/NaN volatility -> safe fallback (avoid div-by-zero / inf / NaN).
     - All returned weights strictly `>= 0.0`, finite, and `weights.sum() <= 1.0 + 1e-9` (clamp cleanly to `<= 1.0`).
   - Register `C2MomLowVol` in `src/vnq/strategies/__init__.py` (`STRATEGIES["c2_mom_lowvol"] = C2MomLowVol()`, export in `__all__`).

3. **Red/Green Tests & Golden Fixture (`tests/test_strategies_p3.py` + `tests/golden/sim_c2_2019/`):**
   - Write failing tests first (red), confirm they fail, then implement.
   - Include:
     - Multi-source precedence integration test (`vietstock` beats `vndirect` even with newer `fetched_at`).
     - C2 behavioral tests: ranks higher-momentum + lower-volatility names ahead of laggards/high-vol names; respects `top_n`, `n_hold`, `max_weight`, `min_history`; empty universe -> 100% cash; PIT check (future bars after `on` do not affect `target_weights(market, on, params)`).
     - Golden test on a deterministic synthetic 2019 in-sample multi-ticker panel (`tests/golden/sim_c2_2019/`): run `vnq.trials.run(TrialConfig(strategy="c2_mom_lowvol", ...), store, trials_path=tmp_path / "trials.tsv")`, assert NAV path and metrics match checked-in golden expectations, `touches_oos is False`, and `trials.tsv` has exactly 1 appended row.
   - **OOS Discipline (DEC-007):** All tests MUST use in-sample dates (`end < 2025-01-01`) and `tmp_path / "trials.tsv"`. Never touch real `trials.tsv`.

## Constraints & Checks
- Every `.py` file <= 1,000 lines (`tests/test_repo_rules.py`).
- Run before finishing:
  - `python -m pytest tests/test_strategies_p3.py tests/test_store.py tests/test_market.py tests/test_trials_sim.py tests/test_repo_rules.py -q`
  - `lint-imports` (must exit 0: 6 kept, 0 broken)
  - `ruff check src tests` (must exit 0)
- Write a concise summary to `vnq-p3.md` (files changed, test/lint commands & outputs, any caveats).
- **Last action:** send completion ping via `hc send t163 "vnq-p3 finished: pytest and lint-imports pass, summary in vnq-p3.md"`.
