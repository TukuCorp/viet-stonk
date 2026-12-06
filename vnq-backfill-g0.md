# vnq-backfill-g0 — Live backfill (2016–2026) + Real P3 IS Trials + One-Shot P4 OOS G0 Verdict

Executed 2026-12-06 in `C:\Users\tukum\Downloads\viet-stonk` per `vnq-brief-backfill-g0.md`
(owner-authorized DEC-007 one-shot OOS). **Both G0 verdicts FAIL** — each candidate was run
through `vnq g0` exactly once on default parameters (C1 `{}`, C2 `{"top_n":50,"n_hold":20}`),
no tuning, no re-runs. `vnq g0` exit code 1 on FAIL is the designed outcome, not a crash.

## 1. Data backfill (`scripts/backfill_2016_2026.py`, 297 lines, ruff-clean)

Script uses `vnq.store.Store`, `vnq.sources`, `vnq.archive` only (never imports `duckdb`;
`ruff check scripts/backfill_2016_2026.py` → all checks passed). Phase timings (final run):
P0 archive 322s · fmarket wide union 15s · vietstock 26s · vndirect 85s · cafef benchmarks 106s ·
cafef_delisted 190s. Every fetch's raw payload is archived immutably via `Store.put_raw`;
parsed frames are grouped per source and ingested once per table (handful of parquet parts,
not thousands), so bulk rows carry no per-row `src_sha256` (raw archive remains the audit trail).

Honest endpoint findings (live probes, 2026-12-06 — the brief's assumptions needed correction):

- **fmarket**: monthly slices return a single row shifted far into the past (e.g. the 2019-06
  slice returns one row dated 2018-12-06), and one wide window `2016-01-01..2026-12-06`
  truncates at 2025-10-31. A wide window with `toDate=2027-06-30` reaches 2026-12-04.
  The script therefore unions several wide windows per fund (stopping once coverage reaches
  2026-12-01) and dedups on `(fund, nav_date)`. The final NAV row as-at 2026-12-04 was
  **dropped** by the store PIT invariant (`known_at` Mon 2026-12-07 09:00 ICT > Sunday
  2026-12-06 fetch) — correct point-in-time behaviour, so `fund_nav` ends 2026-12-03.
- **P0 archive phase** (`archive.run`, CLI-equivalent 35-day since): `vinacapital` 72 rows,
  `dragon` 13, `vnexpress_rss` 60, `fmarket` 0 (recent monthly slices returned empty frames);
  `vinacapital` recorded as the only failed source — its deterministic daily-XLSX candidates
  for non-publication days 404 and are isolated per-request by design (this dominated the
  phase's 322s: 3 retries × ~100 candidates). Coverage is unaffected (wide union + dragon).
- **vietstock demo endpoint only serves a whitelist.** With `PageSize=3000` it returns full
  2016–2026 history in one request (VNM/VIC: 2,726 rows) — but of the brief's 50 liquid names
  only **BVH, SSI, VCB, VIC, VNM** return data; TCB/GAS/SHB/MSN/etc. return `null`.
  (PageSize=1000 returns only the latest 1,000 rows.) The remaining names were therefore
  pulled from **vndirect** finfo (`q=code:<T>&size=3000&sort=date:asc`, one request per ticker,
  full listed history — verified: TCB 2,126 rows 2018-06-04..2026-12-04), the DEC-005
  precedence fallback (`vietstock → cafef_delisted → cafef → vndirect`); vietstock still wins
  where both exist. Consequence: `adj_factors` (vietstock TotalAdjustRate steps) exist **only
  for BVH/SSI/VCB/VIC/VNM** — all other tickers' `market.returns` are raw-price returns.
- **E1VFVN30** is `null` on the vietstock demo endpoint; it and **VNINDEX** were pulled from
  cafef monthly slices (server PageSize cap 30; US MM/DD/YYYY dates), as were the delisted
  names via `cafef_delisted` monthly slices. cafef gives **no history at all** for BCG before
  2026-07-24 or TCD before 2026-07-24 despite date-filtered queries (probed 2020/2022/2024/2025
  windows → 0 rows), while ROS (from 2016-09-01) and AMD (from 2016-01-04) stitch fully.

### Spot-checks (PIT view as-of 2027-01-01; also in `data/backfill_spotcheck.json`)

| Table | Rows | Span | Distinct tickers/funds |
| --- | --- | --- | --- |
| `bars_daily` | 161,075 | 2013-01-02 .. 2026-12-04 | 56 |
| `adj_factors` | 68 | 2016-06-03 .. 2026-11-26 (ex_dates) | 5 (BVH, SSI, VCB, VIC, VNM) |
| `news` | 61 | 2026-12-02 .. 2026-12-06 (published_at) | — |
| `delistings` | 0 | — (no effective dates known; bars-only stitching) | — |

56 distinct bar tickers = 50 liquid names + `VNINDEX` + `E1VFVN30` + delisted ROS/BCG/TCD/AMD.
Benchmarks: `E1VFVN30` 2,193 rows 2016-01-03..2026-12-04 (cafef); `VNINDEX` 2,724 rows
2016-01-04..2026-12-04 (cafef). Delisted: ROS 1,452 rows 2016-09-01..2022-08-12; AMD 2,361 rows
2016-01-04..2025-12-30; BCG **18 rows** 2026-07-24..2026-08-18; TCD **92 rows**
2026-07-24..2026-12-04 (all cafef_delisted). Latest common 2026 trading date
(`E1VFVN30` ∩ `VNINDEX`) = **2026-12-04** → `OOS_END`.

Fund NAV coverage and anchor spot-checks (nearest `nav_date` ≤ anchor):

| Fund | Rows | Span | 2019-06-28 anchor | 2022-06-30 anchor | 2026-06-30 anchor |
| --- | --- | --- | --- | --- | --- |
| VEOF | 1,880 | 2015-11-30 .. 2026-12-03 | 2019-06-27: 14147.0 | 25272.51 | 34412.45 |
| VESAF | 1,564 | 2017-04-25 .. 2026-12-03 | 2019-06-25: 11975.0 | 24815.06 | 33366.18 |
| VMEEF | 885 | 2023-05-09 .. 2026-12-03 | — (pre-inception) | — (pre-inception) | 16608.35 |
| DCDS | 2,799 | 2015-12-01 .. 2026-12-03 | 37633.45 | 61637.06 | 100550.64 |
| DCDE | 2,798 | 2015-12-01 .. 2026-12-03 | 16452.92 | 24062.15 | 28691.13 |

Note VEOF/VESAF have far fewer early rows than DCDS/DCDE (e.g. VEOF 2016: 74 rows vs DCDS 290) —
that is the funds' actual publication frequency as returned by fmarket (weekly-ish pre-2022),
ingested as-is; `parse()` never window-filters.

## 2. Performance fix (brief-sanctioned small pure optimization)

A C2 trial was projected at ~15–20 min (each `Market.bars` ≈ 150 ms: DuckDB reconnect +
DESCRIBE + adj read per call, thousands of calls). Three result-identical optimizations:

- `src/vnq/store/_internal/duck.py`: cache one DuckDB connection and the DESCRIBE column list
  keyed by the exact parquet file set (new part ⇒ new key, never stale).
- `src/vnq/market/__init__.py`: per-`Market`-instance memoization of `_panel`/`bars`/adj reads
  (the engine's prev-close and ADTV lookups issue identical windows per order).
- `src/vnq/sim/_internal/engine.py`: reuse the day's `Market` instance for signal-time calls
  instead of building a second identical `as_of` view.

Effect: `view.read` 82 ms → 28 ms/call, `market.universe` 145 ms → 9 ms (cached), identical
outputs on spot checks; full suite 73 s → 15–21 s. **154 tests pass, 8/8 import-linter
contracts kept, ruff clean** (before trials and again at the end). Actual trial runtimes:
C1 ≈ 81–91 s each; C2 ≈ 378–391 s each.

## 3. P3 In-Sample trials (2016-01-01..2024-12-31, `touches_oos=False`, via `vnq trial`)

| Strategy | Cost | CAGR | Sharpe | MDD (signed) | Turnover |
| --- | --- | --- | --- | --- | --- |
| c1_etf_trend `{}` | ssi | 0.0814 | 0.507 | −0.2885 | 2.714 |
| c1_etf_trend `{}` | tcbs | 0.0878 | 0.540 | −0.2729 | 2.703 |
| c1_etf_trend `{}` | retail | 0.0760 | 0.479 | −0.3012 | 2.720 |
| c2_mom_lowvol `{"top_n":50,"n_hold":20}` | ssi | 0.0479 | 0.358 | −0.4968 | 5.866 |
| c2_mom_lowvol `{"top_n":50,"n_hold":20}` | tcbs | 0.0621 | 0.437 | −0.4810 | 5.875 |
| c2_mom_lowvol `{"top_n":50,"n_hold":20}` | retail | 0.0380 | 0.304 | −0.5036 | 5.866 |

C2 params were recorded in `trials.tsv` as `{"n_hold":20,"top_n":50}` (canonical sorted JSON).
(PowerShell quoting required `--params '{\"top_n\":50,\"n_hold\":20}'`; a first unescaped
attempt exited 2 at argument parsing and appended nothing — verified row count before proceeding.)

## 4. P4 One-Shot OOS G0 Verdicts (2025-01-01..2026-12-04, cost=ssi, seed 0, random-n 1000)

Each `vnq g0` ran **once** (its internal IS re-run + the OOS trial append 2 rows each).
Reports: `reports/g0-c1.md`, `reports/g0-c2.md`. Both **FAIL** (exit 1, expected).

**C1 `c1_etf_trend`** — OOS CAGR 0.0563, Sharpe 0.452, MDD −0.2002, turnover 4.356.
`n_trials=8`, DSR **0.198**, PBO 0 (see caveat). 6/9 criteria pass:

| Criterion | Value | Threshold | Passed |
| --- | --- | --- | --- |
| cagr_gt_blend_with_dcde | 0.05628 | −0.02658 | yes |
| cagr_gt_blend_no_dcde | 0.05628 | −0.00923 | yes |
| cagr_gt_vn30_etf | 0.05628 | 0.17223 | **no** |
| sharpe_gt_blend_with_dcde | 0.45235 | −0.04472 | yes |
| sharpe_gt_blend_no_dcde | 0.45235 | 0.04916 | yes |
| mdd_le_blend_with_dcde | −0.20019 | −0.25864 | yes |
| mdd_le_blend_no_dcde | −0.20019 | −0.24107 | yes |
| beats_random_95pct | 0.842 | 0.95 | **no** (84.2% of 1000) |
| edge_not_only_oos | 0.08136 (IS CAGR) | 0.26747 (max IS blend CAGR) | **no** |

**C2 `c2_mom_lowvol`** — OOS CAGR 0.0334, Sharpe 0.324, MDD −0.1917, turnover 2.316.
`n_trials=10`, DSR **0.129**, PBO 0. Same 6/9 split:

| Criterion | Value | Threshold | Passed |
| --- | --- | --- | --- |
| cagr_gt_blend_with_dcde | 0.03338 | −0.02764 | yes |
| cagr_gt_blend_no_dcde | 0.03338 | −0.00911 | yes |
| cagr_gt_vn30_etf | 0.03338 | 0.17223 | **no** |
| sharpe_gt_blend_with_dcde | 0.32358 | −0.05074 | yes |
| sharpe_gt_blend_no_dcde | 0.32358 | 0.04949 | yes |
| mdd_le_blend_with_dcde | −0.19169 | −0.25867 | yes |
| mdd_le_blend_no_dcde | −0.19169 | −0.24089 | yes |
| beats_random_95pct | 0.585 | 0.95 | **no** (58.5% of 1000) |
| edge_not_only_oos | 0.04788 (IS CAGR) | 0.26747 | **no** |

Reading: OOS 2025–26 was a strong VN30 tape (ETF CAGR 17.2%) and a weak one for the fund
blends (negative CAGR); both strategies beat the blends and the drawdown bounds but neither
kept pace with buy-and-hold VN30, neither clears the 95th-percentile random bar (C1 close at
84.2%, C2 near the median at 58.5%), and neither showed an IS edge over the fund blends
(IS blend CAGR up to 26.7%). **Trusted NO-GO for both candidates at default parameters.**

OOS discipline audit: final `trials.tsv` = header + 10 rows; exactly **2** rows have
`touches_oos=True` — the two authorized one-shot OOS trials (C1 at its report time showed
1 audit row with `n_trials=8`; C2's report shows both with `n_trials=10`). No other run
touched 2025-01-01+. `trials.tsv` was only ever appended to (by `vnq.trials.run` via the CLI).

## 5. Survivorship & data caveats (ASM-002)

- **Universe survivorship by construction**: the 50-name liquid list is today's large caps,
  not the 2016 listing set; names that were liquid in 2016 but shrank/delisted before the
  list was drawn are absent (beyond the 4 brief-named delisted tickers). C2's IS/OOS results
  inherit an upward survivorship bias. `Market.universe` ranks only over ingested bars.
- **Delisted stitching is partial**: ROS and AMD have long cafef_delisted histories, but BCG
  (18 rows, Jul–Aug 2026) and TCD (92 rows, Jul–Dec 2026) have no recoverable pre-2026-07
  history from cafef — during 2016–2024 they simply never enter any universe. The
  `delistings` table is empty (no effective dates sourced), so `DEC-009` delisting-date
  eligibility filtering has nothing to act on; eligibility is determined purely by bar presence.
- **Adjustment factors cover 5 tickers only** (vietstock whitelist). Every other ticker's
  total returns treat raw closes as total returns: cash-dividend and bonus-issue ex-date
  price drops appear as losses, biasing C2 momentum/volatility signals around ex-dates.
  `E1VFVN30` (cafef) likewise has no adj factors, so its `series()` and C1's bars are raw
  closes (ETF distributions unadjusted). This flatters/penalizes benchmarks and signals by
  ticker-specific amounts that were not corrected here.
- **Exchange mapping** is best-effort (all HOSE except SHB=HNX): it feeds only band-limit
  lock detection and universe eligibility (both exchanges eligible), so impact is confined
  to locked-limit fill decisions for mis-mapped names.
- **Fund NAV publication density** varies by fund/era as returned by fmarket (see §1); blend
  NAVs use available observations only. `fund_nav` ends 2026-12-03 (PIT rule above) while
  bars end 2026-12-04; the G0 evaluator's post-hoc `as_of` (+5d) handles the lag.
- **Bars minimum date 2013-01-02** (some vndirect series return pre-2016 rows at size=3000);
  trials still slice strictly to their windows. Data before a ticker's listing is absent,
  not zero-filled.
- **PBO = 0 is a proxy artifact, not a CSCV estimate**: `vnq.g0`'s documented proxy is the
  share of logged trials with non-positive Sharpe — all 10 logged trials have positive
  Sharpe, hence 0. It is reported, never gated on (DEC-012 gates on the nine criteria).
  DSR (0.198 / 0.129) is the multiplicity-deflated figure and is low in absolute terms.

## 6. Verification (final, this run)

```
python -m pytest -q        → 154 passed in 21.36s, exit 0
lint-imports               → Contracts: 8 kept, 0 broken, exit 0
ruff check src tests       → All checks passed!, exit 0
ruff check scripts/backfill_2016_2026.py → All checks passed! (297 lines)
trials.tsv                 → header + 10 rows (8 touches_oos=False, 2 True)
reports/g0-c1.md, reports/g0-c2.md → written by the single authorized vnq g0 runs (both FAIL, exit 1)
```
