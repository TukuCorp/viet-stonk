# Brief: `vnq-p4` — Phase P4 (`vnq.bench`, `vnq.g0`, CLI `trial`/`g0`, Golden Tests)

## Goal
Complete Phase P4 code & test infrastructure of `src/vnq/` in `C:\Users\tukum\Downloads\viet-stonk` by:
1. Implementing `src/vnq/bench/` (`blend`, `fund_series`, `random_control`).
2. Implementing `src/vnq/g0.py` (`Criterion`, `Verdict`, `deflated_sharpe`, `probability_of_backtest_overfitting`, `verdict`, `format_report`).
3. Extending `src/vnq/cli.py` with `vnq trial` and `vnq g0` subcommands (keeping `vnq archive` intact).
4. Writing red/green golden and CLI tests (`tests/test_bench_g0.py` and `tests/golden/g0/`).

## Why
Phase P4 delivers the benchmark panel, Monte Carlo random control, DSR/PBO overfitting statistics, and the strict all-must-hold G0 verdict gate (`research/2026-12-05_vnq-module-design.md` §3.8 & §7, `research/2026-12-05_vn-quant-system-brainstorm.md` DEC-012, DEC-013, D-5).

## File Ownership (strict — `vnq-p3` runs in parallel on disjoint files)
- **You own (may edit/create):**
  - `src/vnq/bench/__init__.py` (and `src/vnq/bench/_internal/` if splitting cleanly)
  - `src/vnq/g0.py`
  - `src/vnq/cli.py`
  - `tests/test_bench_g0.py`
  - `tests/golden/g0/` (golden fixture files)
  - `vnq-p4.md` (your concise final summary)
- **Do NOT touch:** `src/vnq/store/`, `src/vnq/strategies/`, `src/vnq/trials.py`, `src/vnq/sim/`, `pyproject.toml`, `CLAUDE.md`, `activeContext.md`, `docs/`, `research/`, or any repo-root `trials.tsv`.

## Requirements & Specs
Read `CLAUDE.md`, `research/2026-12-05_vnq-module-design.md` (§2, §3.8, §5, §6), `research/2026-12-04_vn-agentic-beat-funds.md` (§6), `src/vnq/market/__init__.py`, `src/vnq/trials.py`, `src/vnq/costs.py`, and `src/vnq/cli.py` first.

1. **`src/vnq/bench/`:**
   - **Import-linter rule:** `vnq.bench` may import `vnq.market`, `vnq.costs`, `vnq.trials` (prefer `vnq.market` + `vnq.costs` + stdlib/pandas/numpy). NEVER import `vnq.store._internal`, `duckdb`, `httpx`, or `vnq.sim`.
   - `blend(market: Market, start: date, end: date, *, include_dcde: bool) -> pd.Series`:
     - Window-dependent equal-weight fund blend per brief §6:
       - `2016-01-01` to `2017-04-30`: `VEOF`, `DCDS` (+ `DCDE` if `include_dcde=True`)
       - `2017-05-01` to `2023-04-30`: `VEOF`, `DCDS`, `VESAF` (+ `DCDE` if `include_dcde=True`)
       - `2023-05-01` onward: `VEOF`, `DCDS`, `VESAF`, `VMEEF` (+ `DCDE` if `include_dcde=True`)
     - Reads each fund's NAV via `market.series(fund_name, start, end)`.
     - Fund NAVs are already net of fees — do NOT subtract any fee.
     - On each date, averages the daily simple returns of the active funds that have valid returns on that date, then compounds to a daily NAV series normalized to `1.0` at the start date. Returns a `pd.Series` indexed by `date`.
   - `fund_series(market: Market, start: date, end: date) -> dict[str, pd.Series]`:
     - Returns normalized NAV series for each available fund (`VEOF`, `VESAF`, `VMEEF`, `DCDS`, `DCDE`) plus `E1VFVN30`.
   - `random_control(market: Market, strategy_result, *, n: int = 1000, seed: int = 0, top_n: int = 50, n_hold: int = 20, cost: str = "ssi") -> pd.DataFrame`:
     - Deterministic (`numpy.random.default_rng(seed)`), fast vectorized simulation of `n` random long-only portfolios over the strategy's date window with matched turnover (targeting `strategy_result.turnover` via periodic partial resampling of holdings) and net of `COSTS[cost]` round-trip friction on the realized turnover.
     - If sector metadata is available, stratify by sector; otherwise document the universe-matched fallback cleanly.
     - Returns `pd.DataFrame` with columns `["seed", "cagr", "sharpe", "mdd", "turnover"]` and `len(df) == n`.
     - Must run `n=1000` over a 1–2 year synthetic panel in < 2 seconds so tests stay fast.

2. **`src/vnq/g0.py`:**
   - **Import-linter rule:** `vnq.g0` may import `vnq.bench`, `vnq.trials`, `vnq.market`, `vnq.costs`. NEVER import `vnq.sim` or `duckdb` or `httpx`.
   - Check the exact `mdd` sign convention in `src/vnq/sim/_internal/engine.py` and `src/vnq/trials.py`! (Read `engine.py` to see whether `mdd` is stored as a positive magnitude like `0.15` or negative like `-0.15`, and handle the comparison `mdd <= blend_mdd` accurately according to that convention!)
   - Public types & functions:
     - `@dataclass(frozen=True) class Criterion`: `name: str`, `value: float`, `threshold: float`, `passed: bool`, `detail: str = ""`
     - `@dataclass(frozen=True) class Verdict`: `passed: bool`, `criteria: tuple[Criterion, ...]`, `touches_oos_rows: pd.DataFrame`, `dsr: float`, `pbo: float`, `n_trials: int`, `summary_markdown: str`
     - `deflated_sharpe(sharpe: float, n_trials: int, n_obs: int, *, skew: float = 0.0, kurt: float = 3.0) -> float`: Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio probability in `[0.0, 1.0]` (using `math.erf` for normal CDF — zero extra dependencies!).
     - `probability_of_backtest_overfitting(trials: pd.DataFrame) -> float`: PBO estimate in `[0.0, 1.0]` from `trials` (gracefully handles small `n_trials <= 1` returning `float("nan")` or `0.0` documented clearly).
     - `verdict(oos: TrialResult, is_: TrialResult, trials: pd.DataFrame, market: Market, *, random_n: int = 1000, random_seed: int = 0) -> Verdict`:
       - Strict all-must-hold criteria (DEC-012, DEC-013):
         1. `cagr_gt_blend_with_dcde` (OOS net CAGR > blend with DCDE)
         2. `cagr_gt_blend_no_dcde` (OOS net CAGR > blend without DCDE)
         3. `cagr_gt_vn30_etf` (OOS net CAGR > E1VFVN30)
         4. `sharpe_gt_blend_with_dcde` (OOS Sharpe > blend with DCDE)
         5. `sharpe_gt_blend_no_dcde` (OOS Sharpe > blend without DCDE)
         6. `mdd_le_blend_with_dcde` (OOS max drawdown no worse than blend with DCDE)
         7. `mdd_le_blend_no_dcde` (OOS max drawdown no worse than blend without DCDE)
         8. `beats_random_95pct` (OOS CAGR beats >= 95% of `random_n` random portfolios)
         9. `edge_not_only_oos` (IS net CAGR > IS blend CAGR with DCDE AND without DCDE — edge cannot come only from OOS)
       - `passed = all(c.passed for c in criteria)`
       - **D-5 / Q-001 (`touches_oos`):** Extract every row in `trials` where `touches_oos` is truthy or `end >= "2025-01-01"`. Put them FIRST at the very top of `summary_markdown` under an explicit `## OOS Touch Audit (touches_oos)` section!
       - Also report `n_trials = len(trials)`, `dsr`, and `pbo` in `Verdict` and `summary_markdown`.
     - `format_report(v: Verdict, *, title: str = "G0 Verdict Report") -> str`

3. **`src/vnq/cli.py`:**
   - Keep `vnq archive` completely intact.
   - Add `vnq trial`:
     - `--strategy` (required), `--start` (`YYYY-MM-DD`, required), `--end` (`YYYY-MM-DD`, required), `--cost` (default `"ssi"`), `--params` (JSON string, default `"{}"`), `--root` (default `"data"`), `--trials-path` (default `"trials.tsv"`).
     - Runs `vnq.trials.run(...)`, prints summary metrics + `touches_oos` warning if true.
   - Add `vnq g0`:
     - `--strategy` (required), `--is-start`, `--is-end`, `--oos-start`, `--oos-end` (all `YYYY-MM-DD`, required), `--cost` (default `"ssi"` — warn if non-`"ssi"` since DEC-013 requires SSI for G0), `--params` (default `"{}"`), `--root` (default `"data"`), `--trials-path` (default `"trials.tsv"`), `--report` (optional markdown output path), `--random-n` (default `1000`), `--seed` (default `0`).
     - Runs IS trial, OOS trial, loads `trials.history(trials_path)`, computes `g0.verdict(...)`, writes report if `--report` given, prints verdict summary, returns exit code `0` if passed else `1`.

4. **Red/Green Tests & Golden Fixtures (`tests/test_bench_g0.py` + `tests/golden/g0/`):**
   - Write failing tests first (red), confirm they fail, then implement.
   - **CRITICAL OOS DISCIPLINE (DEC-007):** Do NOT touch repo-root `trials.tsv` or run real 2025–26 market data. All tests use `tmp_path` and synthetic fixtures! (To test `touches_oos` surfacing in `g0.verdict`, pass an in-memory synthetic `trials` DataFrame or `tmp_path / "trials.tsv"` with synthetic rows.)
   - Cover:
     - `blend()` window transitions (2016–2017 vs 2017–2023 vs 2023+) and `include_dcde=True/False`.
     - `random_control()` determinism (`seed=0` reproducible), shape, columns, finite metrics.
     - `deflated_sharpe()` monotonicity (more trials -> lower DSR for same Sharpe) and `[0, 1]` bounds.
     - `g0.verdict()` golden cases (`tests/golden/g0/`): all-pass case (`passed is True`), and failure cases proving that failing any single criterion (e.g. MDD worse than blend, beats < 95% random, edge only in OOS, loses to VN30 ETF, loses to blend without DCDE) flips `passed` to `False`.
     - `touches_oos` rows appear BEFORE criteria table in `summary_markdown`.
     - CLI smoke tests via `vnq.cli.main([...])` on `tmp_path` (`trial` and `g0` on synthetic in-sample store).

## Constraints & Checks
- Every `.py` file <= 1,000 lines (`tests/test_repo_rules.py`).
- Run before finishing:
  - `python -m pytest tests/test_bench_g0.py tests/test_trials_sim.py tests/test_repo_rules.py -q`
  - `lint-imports` (must exit 0: 6 kept, 0 broken)
  - `ruff check src tests` (must exit 0)
- Write a concise summary to `vnq-p4.md` (files changed, test/lint commands & outputs, any caveats).
- **Last action:** send completion ping via `hc send t163 "vnq-p4 finished: pytest and lint-imports pass, summary in vnq-p4.md"`.
