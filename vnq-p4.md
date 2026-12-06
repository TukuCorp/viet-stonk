# vnq-p4 summary — Phase P4 (`vnq.bench`, `vnq.g0`, CLI `trial`/`g0`)

## Files changed

- `src/vnq/bench/__init__.py` — `blend` (per-date window-dependent active
  fund set: VEOF+DCDS to 2017-04-30, +VESAF from 2017-05-01, +VMEEF from
  2023-05-01, +DCDE when `include_dcde`; daily mean of valid active-fund
  returns compounded from 1.0; no fee subtraction), `fund_series`
  (first-observation-normalised NAV for the five funds + E1VFVN30), and
  `random_control` (deterministic `default_rng(seed)`, vectorised daily
  weight drift, partial whole-name resampling every 20 trading days
  targeted at `strategy_result.turnover`, net of the chosen `COSTS`
  preset; sector-matched when sector metadata exists, universe-matched
  fallback documented in the module docstring).
- `src/vnq/g0.py` — frozen `Criterion`/`Verdict`, Bailey–López de Prado
  `deflated_sharpe` (per-observation Sharpe in, `math.erf` CDF, Acklam
  inverse CDF), `probability_of_backtest_overfitting` (documented
  trial-log proxy: share of non-positive-Sharpe trials, `nan` for
  `n_trials <= 1`), strict all-must-hold `verdict` (9 criteria, DEC-012),
  and `format_report`. The `## OOS Touch Audit (touches_oos)` section is
  first in `summary_markdown` (and right after the title in
  `format_report`), before the criteria table.
- `src/vnq/cli.py` — `vnq archive` unchanged; added `vnq trial`
  (summary metrics + `touches_oos` warning) and `vnq g0` (IS+OOS trials,
  history load, verdict, optional `--report`, DEC-013 non-`ssi` warning,
  exit 0 only if passed else 1).
- `tests/test_bench_g0.py` (27 tests) and `tests/golden/g0/cases.json`
  (8 verdict golden cases built deterministically in the test module).

## Key conventions / caveats

- **MDD sign:** engine stores `mdd <= 0` signed
  (`sim/_internal/engine.py:_metrics`), so `mdd_le_blend_*` passes when
  `oos.mdd >= blend_mdd` (e.g. −0.05 beats −0.20). Covered by a dedicated
  test.
- DSR takes a *per-observation* Sharpe; `verdict` converts the OOS
  annualised Sharpe by `/sqrt(252)` and estimates skew/kurtosis from OOS
  daily returns. True CSCV PBO needs a per-fold matrix the trial log does
  not store, hence the documented proxy (reported, not gated on).
- Random-control turnover is annualised one-way turnover *from
  replacements*, excluding the one-off establishment buy (its commission
  is charged); discrete whole-name replacement makes the match
  approximate. The `seed` column records the run seed for every row.
- All tests are synthetic on `tmp_path`; repo-root `trials.tsv` untouched,
  no 2025–26 real data run (DEC-007). Red first: the new test file failed
  27/27 before implementation.

## Verification (exact outputs)

- `python -m pytest tests/test_bench_g0.py tests/test_trials_sim.py tests/test_repo_rules.py -q`
  → `41 passed in 44.17s`
- `lint-imports` → `Contracts: 6 kept, 0 broken.` (exit 0)
- `ruff check src tests` → `All checks passed!` (exit 0)
- `tests/test_bench_g0.py` alone: `27 passed` (incl. `random_control`
  n=1000 timing assert < 2s, blend window transitions, golden verdict
  pass/fail-per-criterion cases, `touches_oos` ordering, CLI `trial`/`g0`
  smoke on a synthetic in-sample store).
