# vnact-c3test: `c3_quality_value` In-Sample (2016–2024) Backtest and Grid Search

Date: 2026-12-08 (ICT, UTC+7). Window for every run below: `2016-01-01` to `2024-12-31` (in-sample only).
OOS discipline (DEC-007): **zero OOS touches** — all 6 newly appended `trials.tsv` rows have
`end = 2024-12-31` and `touches_oos = False` (verified below). Nothing with `end >= 2025-01-01` was run, tuned, or inspected.

## Verdict (up front)

**SHELVE active stock-picking.** Default `c3_quality_value` IS CAGR is 5.20% (ssi) / 5.91% (tcbs) versus the
15.56% IS 5-fund blend. Even the best of the 4 grid configs reaches only 8.07% CAGR, with a −50.5% max drawdown.
By the brief's gate (GO to a one-shot OOS G0 only if IS CAGR beats the 15.56% blend with reasonable MDD/Sharpe),
C3 does not earn an OOS run.

## What `c3_quality_value` actually has to work with in `data/` (honest inventory)

- Implemented strategy (`src/vnq/strategies/c3_quality_value.py`): monthly rebalance; score =
  price steadiness (mean return / volatility, `0.30`) + low volatility (`0.30`) + traded-value
  liquidity stability from `bars_daily` (`0.20`), percentile-ranked and renormalised; optional
  filing-score component (`0.20`) that activates **only** if `params["filing_scores"]` is supplied.
- The local store (`data/tables/`) contains only `bars_daily`, `adj_factors`, `fund_nav`, and `news`
  directories. There is **no `filings` table and no historical PIT `filing_scores`** in `data/`, and the
  trial CLI passes only the params JSON given on the command line — so the filing component never
  activated in any run below. There is likewise no earnings/E/P data in the store: despite the
  "quality/value (E/P)" label from the 48-option screen, this test is price-bars only.
- `bars_daily`: 161,075 rows / 56 tickers (`data/backfill_spotcheck.json`).
- `adj_factors`: only 68 rows / **5 tickers** (the Vietstock-whitelisted BVH/SSI/VCB/VIC/VNM);
  the other tickers' bars come from VNDirect/CafeF without adjustment factors.
- Default weighting when `weighting` is not in params is `inverse_vol` (strategy code default),
  with a 0.10 `max_weight` cap.

## Exact commands run

Launched with an attribute-list Python runner (`_vnact/run_trials.py`) to avoid PowerShell
quote-mangling of the JSON arguments (an initial PowerShell attempt failed at argument parsing,
exit 2, and appended no rows).

```powershell
vnq trial --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost ssi  --params '{"top_n":50,"n_hold":20}'
vnq trial --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost tcbs --params '{"top_n":50,"n_hold":20}'
vnq agents research --strategy c3_quality_value --start 2016-01-01 --end 2024-12-31 --cost tcbs --grid '{"top_n":[50],"n_hold":[10,20],"weighting":["equal","inverse_vol"]}'
```

Runtime note: each full-window backtest took roughly 10–15 minutes. The server restarted mid-grid;
the orphaned `vnq agents research` process survived, finished all 4 configs, and appended its rows
(timestamps 14:08–14:48 UTC in `trials.tsv`). The parent shell's stdout for the grid was lost, so grid
metrics below are taken verbatim from the appended `trials.tsv` rows (the append-only source of truth)
rather than from console output.

## Default params `{top_n: 50, n_hold: 20}` — verbatim metrics

Source: `trials.tsv` rows `5ec2427657c3b67e` (ssi) and `70d31be966bed651` (tcbs); console output in
`_vnact/trial_ssi.log` / `_vnact/trial_tcbs.log` agrees (880.6s and 800.2s elapsed).

| cost | cagr | sharpe | mdd | turnover | touches_oos |
|---|---|---|---|---|---|
| ssi  | 0.0519582398665841 (5.20%) | 0.3748043326062941 | -0.5320779126952576 (-53.21%) | 3.29365156067557 | False |
| tcbs | 0.05907725908104844 (5.91%) | 0.4128529745945013 | -0.5268249494300914 (-52.68%) | 3.305472180857087 | False |

## Grid (`vnq agents research`, tcbs, 4 configs) — verbatim metrics

| params (`top_n=50`) | cagr | sharpe | mdd | turnover | touches_oos | config_hash |
|---|---|---|---|---|---|---|
| `{"n_hold":10,"weighting":"equal"}`        | 0.07328015903274876 (7.33%) | 0.4636480633070084 | -0.5191558997391392 (-51.92%) | 4.463910880147474 | False | 08fd558cc93877fb |
| `{"n_hold":10,"weighting":"inverse_vol"}`  | 0.07328015903274876 (7.33%) | 0.4636480633070084 | -0.5191558997391392 (-51.92%) | 4.463910880147474 | False | 06c8ef6d32dbd370 |
| `{"n_hold":20,"weighting":"equal"}`        | 0.0807234083188344 (8.07%)  | 0.5027419667021823 | -0.5054173944095559 (-50.54%) | 3.1940338015495153 | False | a02adfefcb8b24f7 |
| `{"n_hold":20,"weighting":"inverse_vol"}`  | 0.05907725908104844 (5.91%) | 0.4128529745945013 | -0.5268249494300914 (-52.68%) | 3.305472180857087 | False | 241a8b7dddd0e78f |

Notes:

- The `(20, inverse_vol)` grid row is numerically identical to the default tcbs trial, as expected:
  `inverse_vol` is the strategy default, so both runs are the same effective configuration
  (different `config_hash` only because the params JSON spells `weighting` out).
- The two `n_hold=10` rows are also numerically identical. That is structural, not a bug: with
  10 holdings and the 0.10 `max_weight` cap, capped inverse-vol weights mathematically collapse
  to 0.10 per name — identical to equal weighting (`n_hold × cap = 1.0`).
- Research ranking (Sharpe descending, then CAGR): #1 `(20, equal)`, #2=`#3` `(10, equal/inverse_vol)`,
  #4 `(20, inverse_vol)`.

### Parameter spread (4-config grid, tcbs)

Computed over the 4 grid rows with the same formulas `run_multi_seed` uses
(`src/vnq/agents/researcher.py`: min/median/max CAGR, sample Sharpe std with ddof=1, worst MDD):

- `cagr_min = 0.05907725908104844` (5.91%)
- `cagr_median = 0.07328015903274876` (7.33%)
- `cagr_max = 0.0807234083188344` (8.07%)
- `sharpe_std (ddof=1) = 0.03685215907526093`
- `mdd_worst = -0.5268249494300914` (−52.68%)

Spread read: the whole 4-config family lives in a narrow 5.91–8.07% CAGR band — parameter choice
moves the result by about 2.2pp/yr, nowhere near the 7.5pp gap between the best config and the blend.
This is a robustly below-benchmark result, not a knife-edge tuning artefact.

## Side-by-side IS comparison

C1/C2 figures are the existing `trials.tsv` IS rows (2016–2024); the IS 5-fund blend CAGR (15.56%)
is the backfilled benchmark from the C1/C2 G0 work.

| candidate | cost | CAGR | Sharpe | MDD | Turnover |
|---|---|---|---|---|---|
| C1 `c1_etf_trend` | ssi  | 8.14% | 0.507 | −28.85% | 2.714 |
| C1 `c1_etf_trend` | tcbs | 8.78% | 0.540 | −27.29% | 2.703 |
| C2 `c2_mom_lowvol` | ssi  | 4.79% | 0.358 | −49.68% | 5.866 |
| C2 `c2_mom_lowvol` | tcbs | 6.21% | 0.437 | −48.10% | 5.875 |
| **C3 `c3_quality_value` (default)** | **ssi**  | **5.20%** | **0.375** | **−53.21%** | **3.294** |
| **C3 `c3_quality_value` (default)** | **tcbs** | **5.91%** | **0.413** | **−52.68%** | **3.305** |
| C3 grid best `(20, equal)` | tcbs | 8.07% | 0.503 | −50.54% | 3.194 |
| IS 5-fund blend | — | 15.56% | — | — | — |

Full-precision C1/C2 rows: C1 ssi `0.08135534518774468 / 0.5070567922395518 / -0.2885307964953534`;
C1 tcbs `0.0878320333543483 / 0.5398515181648393 / -0.27293986056250796` (turnover `2.703052354653398`);
C2 ssi `0.04787645088394332 / 0.3584827825999913 / -0.4968001811042787`; C2 tcbs
`0.06214368273292714 / 0.43715411353544076 / -0.4810460399617925`.

Read: C3 default (tcbs 5.91%) sits between C2 (4.79% ssi / 6.21% tcbs) and C1 (8.14% / 8.78%),
with the deepest drawdown of the three (−52.7% vs C2 −48.1% tcbs, C1 −27.3% tcbs). Even cherry-picking
the best grid cell — which the discipline forbids for a G0 candidate anyway — C3 reaches only 8.07%,
still 7.49pp/yr below the blend and roughly at C1's level with far worse drawdown.

## Verdict: SHELVE active stock-picking

- GO criterion from the brief (IS CAGR beats 15.56% blend with reasonable MDD/Sharpe): **failed by a wide margin**.
  Default C3 tcbs CAGR 5.91% is 9.65pp/yr below the blend; best grid config 8.07% is 7.49pp/yr below.
- Risk: every C3 config has MDD between −50.5% and −53.2% — worse than C2, roughly double C1's.
- Robustness: the 4-config spread (5.91–8.07%) does not straddle the blend; no plausible parameter
  neighbourhood rescues it. The missing PIT filing scores / E/P data might change the strategy's
  character, but that is a different, untested strategy — it cannot retroactively promote this one.
- **Recommendation: SHELVE. Do not spend the one-shot OOS G0 run on C3.** Capital allocation stays
  with the benchmark side (fund blend / VN30 ETF track) unless a future candidate with real
  point-in-time fundamentals clears the IS blend gate first.

## Verification

- `trials.tsv`: 11 lines before → 17 lines after (header + 10 pre-existing + 6 new). The pre-existing
  content is an unchanged prefix of the new file (byte-compared against `_vnact/trials_before.txt`);
  append-only discipline (DEC-008) holds. No edits to `src/`, `tests/`, or `pyproject.toml`.
- All 6 new rows: `strategy = c3_quality_value`, `start = 2016-01-01`, `end = 2024-12-31`,
  `touches_oos = False`. **Zero OOS touches.**
- Trial console logs: `_vnact/trial_ssi.log`, `_vnact/trial_tcbs.log` (exit 0 each).
