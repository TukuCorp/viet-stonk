# Active Context

## 2026-12-06 — Execute `vnq` Phases P0, P1, P2 via `/necro` (`opencode/tinsel-alpha-free`)

**Goal:** Build and test the first three phases of `src/vnq/` (P0 archiver & store, P1 equity sources & market, P2 VN friction simulator, costs & trials) using 2-wave OpenCode `/necro` lanes on `opencode/tinsel-alpha-free`, keeping `agy` orchestration quota burn minimal.

### Plan
- [x] **Wave 1 — P0 (`vnq-p0`):**
  - `pyproject.toml`, `import-linter` contracts, `tests/test_repo_rules.py` (1,000-line file cap + registry checks), project `CLAUDE.md` (OOS discipline rule DEC-007)
  - `src/vnq/store/` (`Store`, `View`, `TABLES`, `_internal/` DuckDB + Parquet PIT store, owns I1)
  - `src/vnq/sources/` (`Source` protocol, `Raw`, `Request`, `_http.py` live/recorded seam, P0 sources: `fmarket`, `vinacapital`, `dragon`, `vnexpress_rss`, `ssc_filings`)
  - `src/vnq/archive.py` (`run(store, sources, now, fetch=...)`) & `src/vnq/cli.py` (`vnq archive`)
  - `scripts/register_p0_task.ps1` (Windows Task Scheduler registration script, not auto-registered)
  - Golden fixtures in `tests/golden/<source>/` + integration tests for `store` and `archive`
- [x] **Wave 2 — P1 (`vnq-p1`) & P2 (`vnq-p2`) in parallel:**
  - `vnq-p1`: Equity sources (`vietstock`, `cafef`, `cafef_delisted`, `vndirect`) + `src/vnq/market/` (`Market`: bars, returns, monthly ADTV universe incl. delisted, series) + golden tests
  - `vnq-p2`: `src/vnq/costs.py`, `src/vnq/strategies/` (`Strategy` protocol + `c1_etf_trend.py`), `src/vnq/sim/` (`_internal/frictions.py` + `_internal/engine.py`, owns I2), `src/vnq/trials.py` (`TrialConfig`, `run`, `history`, append-only `trials.tsv`, owns I3) + unit/golden tests
- [x] **Verification:** Run `pytest` and `lint-imports` across the integrated `src/vnq/` package and record results below.

### Results (2026-12-06)
- **Model & cost:** Executed all 3 phases via 2-wave `/necro` OpenCode `/goal` lanes on `opencode/tinsel-alpha-free` (zero `opencode-go` quota burned; minimal `agy` orchestration turns).
- **Integrated verification:**
  - `python -m pytest -q` → **98 passed in 17.49s**
  - `lint-imports` → **6 kept, 0 broken** (57 files, 153 dependencies)
  - `ruff check src tests` → **All checks passed!**
- **Honest follow-ups before P3 backfill:**
  1. Add `source` to `NATURAL_KEYS["bars_daily"]` in `src/vnq/store/_internal/duck.py` so `Market.resolve_precedence` wins regardless of `fetched_at`.
  2. Rediscover CafeF `PriceHistory.ashx` current request params (`cafef` / `cafef_delisted` fixtures are representative/synthetic; `vietstock` & `vndirect` are live-captured).
  3. Capture live `ssc_filings` fixture when `congbothongtin.ssc.gov.vn` DNS is reachable, and wire VinaCapital current NAV documents beyond the stale 2022 HTML block.
  4. Run `scripts/register_p0_task.ps1` when ready to activate the weekly Windows Task Scheduler job.

## 2026-12-06 — `vnq-p0` (Wave 1: skeleton, PIT store, P0 sources, archive, CLI)

Brief: `research/lanes/vnq-brief-p0.md`. Summary output: `research/lanes/vnq-p0.md`. Scratch: `_vnq_necro/`.

- [x] `pyproject.toml` (src layout, console script `vnq`), import-linter contracts, `CLAUDE.md` (DEC-007), `.gitignore` (`data/`, `_vnq_necro/`)
- [x] Tests first (red): `tests/test_repo_rules.py`, `test_store.py`, `test_sources_p0.py`, `test_archive.py` + golden fixtures; confirm failures
- [x] `src/vnq/store/` (`Store`, `View`, `TABLES`, `RawRef`, DuckDB only in `_internal/`)
- [x] `src/vnq/sources/` (pure `plan`/`parse`, `_http.py` seam, 5 P0 sources) + golden fixtures
- [x] `src/vnq/archive.py`, `src/vnq/cli.py`, `scripts/register_p0_task.ps1` (written, not executed)
- [x] Prove import-linter catches a scratch violation, then clean `lint-imports` exits 0
- [x] Green `pytest`; write `research/lanes/vnq-p0.md`; last action `hc send t163 ...`

### Results (2026-12-06)
- `python -m pytest -q` → 27 passed, exit 0. `lint-imports` → 6 kept / 0 broken, exit 0 (scratch `import duckdb` in `sources/fmarket.py` → BROKEN exit 1, reverted).
- `ruff check src tests` → all checks passed. `vnq archive --dry-run` smoke OK. PS registration script parse-checked, not executed.
- Caveats: VinaCapital page NAV block stale (2022), SSC portal DNS-unreachable → representative fixture; details in `research/lanes/vnq-p0.md`.

Live-probe notes (2026-12-06): Fmarket monthly windows return single shifted rows (wide window returns full history) — keep every monthly slice per brief, never window-filter in `parse`. Dragon endpoint `api.dragoncapital.com.vn/nav/getAllLatestNav.php` (latest snapshot only). VinaCapital fund-page `NAV/Unit as of` block is stale (2022); raw page archived, caveat for Wave 2. SSC disclosure portal `congbothongtin.ssc.gov.vn` DNS-unreachable from this host; parser built to its documented table columns, fixture adapted/synthetic. VnExpress RSS live.


## 2026-12-06 — Execute `vnq` Phases P3 & P4 via `/necro` (`opencode/tinsel-alpha-free`) + `agy` Review/Audit/Verify

**Goal:** Build and test Phases P3 (store multi-source key fix + C2 momentum/low-vol strategy + IS golden test) and P4 (`vnq.bench`, `vnq.g0`, CLI `trial`/`g0` + golden tests) in parallel via `/necro` OpenCode `/goal` lanes on `opencode/tinsel-alpha-free`, then perform a fresh-eyed `agy` review/audit/verification pass across P0–P4 (keeping `agy` weekly quota burn ≤ 5%).

### Plan
- [x] Write disjoint briefs `research/lanes/vnq-brief-p3.md` and `research/lanes/vnq-brief-p4.md` (preserving DEC-007 OOS discipline: synthetic/in-sample fixtures on `tmp_path` only).
- [x] Run parallel `/necro` lanes (`vnq-p3` and `vnq-p4`) on `opencode/tinsel-alpha-free` via `_vnq_necro/launch_tinsel.py`.
- [x] Clean up necro terminals and run integrated verification (`pytest`, `lint-imports`, `ruff`, CLI smoke checks).
- [x] Perform `agy` review/audit/verify across P0–P4 (invariants I1/I2/I3, import-linter privacy contracts, OOS discipline, G0 criteria, file-size cap) and fix any real defects.
- [x] Record final audit results below and check `quota-axi`.

### Results & `agy` Audit (2026-12-06)
- **Model & cost:** P3 (`vnq-p3`) and P4 (`vnq-p4`) executed in parallel via `/necro` OpenCode `/goal` lanes on `opencode/tinsel-alpha-free` (zero `opencode-go` quota burned; stayed at 13% weekly; minimal `agy` orchestration + audit turns).
- **`agy` audit findings fixed directly:**
  1. `src/vnq/g0.py`: missing benchmark series (`< 2` obs) previously evaluated `_metrics()` as `(0.0, 0.0, 0.0)`, allowing a positive strategy to silently pass against empty benchmarks; fixed to **fail closed** (`passed=False`, `threshold=nan`) + regression test `test_g0_fails_closed_when_benchmarks_missing`.
  2. `src/vnq/g0.py`: `random_control` now uses `oos.config.cost` (default `"ssi"`) instead of hardcoding `"ssi"`, so TCBS/retail comparison reports match strategy costs.
  3. `src/vnq/cli.py`: `_cmd_g0` post-hoc `as_of` advanced to `oos_end + 5 days` so `fund_nav` rows (`known_at = nav_date + 1bd 09:00 ICT`) at the end of the OOS window are not truncated.
  4. `src/vnq/bench/__init__.py`: `_sector_matched_picks` fallback skips already-held stocks before falling back to `dropped[i, j]`, preventing silent weight overwrite.
  5. `pyproject.toml`: added 2 `import-linter` contracts enforcing `_internal` privacy for `vnq.sim._internal` (only `vnq.trials` may call engine — I3) and `vnq.market._internal` (design §5).
- **Integrated verification (post-audit):**
  - `python -m pytest -q` → **151 passed in 73.50s**
  - `lint-imports` → **Contracts: 8 kept, 0 broken** (58 files, 178 dependencies)
  - `ruff check src tests` → **All checks passed!**
  - OOS discipline (DEC-007): repo-root `trials.tsv` does not exist; zero real 2025–26 data touched.


## 2026-12-06 — Full Send to G0: Live Sources, Drive/Scheduler, Backfill, Real IS + One-Shot OOS G0 Verdict

**Goal:** Resolve remaining live-source caveats, activate weekly P0 archiver + `gws` Drive backup, run live P0/P1 historical backfill (2016–2026), run real P3 in-sample C1/C2 trials (2016–2024), run the one-shot P4 OOS 2025–26 G0 verdict on default C1 & C2, audit/verify with `agy` (≤ 5% weekly burn from 92% baseline → floor 87%), and commit + push to `origin/main`.

### Plan
- [x] Record `agy` quota baseline (`gemini_weekly`: 92%, `gemini_5h`: 78%) and write Wave 1 briefs (`research/lanes/vnq-brief-sources-fix.md`, `research/lanes/vnq-brief-ops-drive.md`).
- [x] **Wave 1 (parallel `/necro` on `opencode/tinsel-alpha-free`):**
  - `vnq-sources-fix`: fix `cafef`, `cafef_delisted`, `vinacapital`, probe `ssc_filings`, capture live golden fixtures.
  - `vnq-ops-drive`: wire `gws` Google Drive raw backup in `scripts/run_p0_archive.ps1` and register `vnq-weekly-archive` in Windows Task Scheduler.
- [x] **Wave 2 (`vnq-backfill-g0` on `opencode/tinsel-alpha-free`):**
  - Live P0 archive + P1 2016–2026 historical backfill into `data/` + data spot-checks.
  - Real P3 IS trials (2016–2024) for C1 & C2 (`ssi`, `tcbs`, `retail`).
  - One-shot P4 OOS 2025–26 G0 verdict (`cost=ssi`) for default C1 & C2 → `reports/g0-c1.md`, `reports/g0-c2.md`.
- [x] **`agy` Review / Audit / Verify:** verify tests, `lint-imports`, `ruff`, `trials.tsv`, G0 reports, Task Scheduler, and `agy` quota (≥ 87% weekly).
- [x] Commit & push `src/vnq/`, `tests/`, `pyproject.toml`, `CLAUDE.md`, `scripts/`, `trials.tsv`, `reports/g0-*.md`, `activeContext.md`, `.gitignore` to `origin/main`.

### Results & `agy` Audit (2026-12-06)
- **Live sources (`vnq-sources-fix`):** `cafef` (`cafef.vn` US `MM/DD/YYYY`), `cafef_delisted` (`ROS`, `BCG`, `TCD`, `AMD`), and `vinacapital` (daily XLSX via stdlib zip/XML) all live-captured; `ssc_filings` still DNS-blocked upstream (`congbothongtin.ssc.gov.vn`).
- **Ops & Drive (`vnq-ops-drive`):** registered weekly Windows Task Scheduler job `vnq-weekly-archive` (`State: Ready`, Monday 07:00, `StartWhenAvailable: True`) + wired `gws` Google Drive raw backup (`vnq-raw-backups`, ID `1SECpiAbGDMZAdLObizMfLH1G86Yd4vWZ`).
- **Backfill (`scripts/backfill_2016_2026.py`):** 161,075 bars across 56 tickers (50 liquid + `VNINDEX` + `E1VFVN30` + 4 delisted; VNDirect promoted for 45 tickers outside Vietstock demo whitelist per ASM-001), full 5-fund NAVs through `2026-12-03`, `OOS_END = 2026-12-04`.
- **`agy` audit catch fixed directly:** `vnq.bench.blend()` previously averaged weekly-published fund multi-day returns (`VEOF`/`VESAF` pre-2022) with daily-published fund returns (`DCDS`/`DCDE`), inflating IS blend CAGR from **15.56%** to **26.75%** (+11.2pp/yr double-counting). Fixed by forward-filling each fund's NAV onto the union date grid from its first observation before `pct_change()`, added regression test `test_blend_mixed_daily_and_weekly_no_double_counting`, and refreshed `reports/g0-c1.md` & `reports/g0-c2.md` from existing `trials.tsv` rows (no extra OOS runs).
- **One-Shot OOS 2025–26 G0 Verdict (cost=ssi, 10 logged trials, 2 `touches_oos=True`):**
  - **C1 (`c1_etf_trend`):** **FAIL (6/9)** — OOS CAGR `+5.63%`, Sharpe `0.452`, MDD `-20.0%` (beats fund blends and MDD bounds, but fails VN30 ETF `+17.22%`, random 95% bar at `84.2%`, and IS edge `8.14% < 15.56%`).
  - **C2 (`c2_mom_lowvol`):** **FAIL (6/9)** — OOS CAGR `+3.34%`, Sharpe `0.324`, MDD `-19.2%` (beats fund blends and MDD bounds, but fails VN30 ETF `+17.22%`, random 95% bar at `58.5%`, and IS edge `4.79% < 15.56%`).
  - **Trusted NO-GO** for both default candidates under strict DEC-012 rules.
- **Verification:** `155 passed in 15.51s`, `lint-imports` **8 kept / 0 broken**, `ruff` clean, `vnq-weekly-archive` `Ready`, `agy` quota **93% weekly** (0% net burn vs 92% baseline; well under 5% cap).

## 2026-12-06 — `vnq-backfill-g0` (live backfill + IS trials + one-shot OOS G0)

Brief: `research/lanes/vnq-brief-backfill-g0.md`. Output: `research/lanes/vnq-backfill-g0.md`. Owner-authorized (DEC-007) one-shot OOS on default C1/C2 only — each candidate's OOS run exactly once via `vnq g0`, no tuning/re-runs. `trials.tsv` append-only.

- [x] Probe live endpoints (fmarket wide vs monthly, vietstock wide range, cafef) — **done**: fmarket monthly = 1 shifted row; wide truncated at 2025-10-31 for to=2026-12-06 but to=2027-06-30 reaches 2026-12-04 (union of wide windows); vietstock PageSize=3000 returns full 2016–2026 in 1 req/ticker (2726 rows VNM), E1VFVN30 null on vietstock demo → cafef monthly; cafef PageSize cap 30 → monthly slices.
- [x] Write `scripts/backfill_2016_2026.py` (297 lines, ruff-clean, `Store`+`sources`+`archive`, no direct `duckdb`) and run it: P0 archive (35d, CLI-equivalent) + wide-window fmarket union (5 funds) + vietstock whitelist (BVH/SSI/VCB/VIC/VNM only) + vndirect `code:` wide for all 50 + E1VFVN30/VNINDEX + delisted (ROS/BCG/TCD/AMD) into `data/`; spot-checks logged (`data/backfill_spotcheck.json`): bars 161,075 rows/56 tickers to 2026-12-04, adj 68 rows/5 tickers, fund NAVs full to 2026-12-03, news 61. Pure optimizations applied (DuckDB conn/DESCRIBE cache, Market memoization, engine Market reuse): reads 82ms→28ms, suite 73s→15s, 154 passed / 8 contracts kept.
- [x] P3 IS trials 2016–2024 via `vnq trial`: C1 `{}` × (ssi, tcbs, retail); C2 `{"top_n":50,"n_hold":20}` × (ssi, tcbs, retail). C2 ssi timed at 378s after optimization. Results in `research/lanes/vnq-backfill-g0.md` §3.
- [x] `OOS_END=2026-12-04`; `vnq g0` ONCE each for C1/C2 (ssi, seed 0, random-n 1000) → `reports/g0-c1.md`, `reports/g0-c2.md`. **Both FAIL (exit 1)**, 6/9 criteria each; DSR 0.198/0.129, PBO 0 (proxy). No re-runs.
- [x] Verify: `python -m pytest -q` → 154 passed exit 0; `lint-imports` → 8 kept exit 0; `ruff check src tests` → clean exit 0. `trials.tsv` = header + 10 rows (exactly 2 `touches_oos=True`). Wrote `research/lanes/vnq-backfill-g0.md`; last action `hc send t163 ...`.

### Results (2026-12-06, `vnq-backfill-g0`)
- **Data:** `data/` backfilled 2016–2026 — bars 161,075 rows/56 tickers to 2026-12-04, adj 68/5 tickers, fund NAVs full to 2026-12-03, news 61. Corrections vs brief assumptions: fmarket needs wide-window union (monthly = shifted single rows; wide to=2026-12-06 truncates 2025-10-31); vietstock demo serves only BVH/SSI/VCB/VIC/VNM of the 50 → vndirect `code:` wide for the rest (adj factors therefore 5 tickers only); E1VFVN30 via cafef; BCG/TCD cafef history only from 2026-07-24.
- **IS (2016–2024):** C1 ssi/tcbs/retail CAGR 8.1%/8.8%/7.6%; C2 4.8%/6.2%/3.8% (MDD ≈ −48…−50%). C2 trial runtime 378–391s after pure optimizations (DuckDB conn/DESCRIBE cache, Market memoization, engine instance reuse; 154 tests + 8 contracts green before and after).
- **OOS G0 (2025–2026-12-04, one-shot each, no re-runs):** C1 FAIL 6/9 (DSR 0.198), C2 FAIL 6/9 (DSR 0.129); both fail `cagr_gt_vn30_etf`, `beats_random_95pct`, `edge_not_only_oos`. Trusted NO-GO ×2. Exactly 2 `touches_oos=True` rows in `trials.tsv`.
- Full evidence: `research/lanes/vnq-backfill-g0.md`, `reports/g0-c1.md`, `reports/g0-c2.md`, `data/backfill_spotcheck.json`.


## 2026-12-08 — Build P5–P7 via `/necro --code --goal` (`opencode/tinsel-alpha-free`) + `agy` Integration & Audit

**Goal:** Build the remaining roadmap phases P5 (agent layer: researcher, macro, critic panel, post-mortem, C3/C4 scaffolds), P6 (paper ledger G1, approve-list workflow + HTML UI, weekly scheduler scripts), and P7 (live broker adapter G2 for TCBS/SSI, pre-trade risk guard, kill switch, Circular 121 reconciliation & readiness gate) in 3 parallel isolated `treehouse` worktrees on `opencode/tinsel-alpha-free` (zero `opencode-go` burn, `agy` weekly burn capped ≤ 5%), then merge, wire shared files (`pyproject.toml`, `src/vnq/cli.py`), audit, and verify.

Note on `--horde`: per `necro` skill §1b/§3b, `--horde` is for 40+ identical TSV shards and is incompatible with `--code`; 3 disjoint `--code --goal` worktree lanes (`p57-p5`, `p57-p6`, `p57-p7`) provide maximum conflict-free parallelism for P5–P7.

### Plan
- [x] Cut branch `necro/p57` from `main` and acquire 3 `treehouse` worktrees (`necro/p57-p5`, `necro/p57-p6`, `necro/p57-p7`).
- [x] Write disjoint code-lane briefs (`research/lanes/p57-brief-p5.md`, `research/lanes/p57-brief-p6.md`, `research/lanes/p57-brief-p7.md`) and launch all 3 `/goal` lanes on `opencode/tinsel-alpha-free` with stall watcher.
- [x] Review diffs, merge `necro/p57-p5`, `necro/p57-p6`, `necro/p57-p7` one by one into `necro/p57`, running `pytest` + `lint-imports` + `ruff` after each merge.
- [x] Wire shared files (`pyproject.toml` import-linter layers, `src/vnq/cli.py` subcommands `agents`/`paper`/`approve`/`live`, and `STRATEGIES` registration of `C3QualityValue`).
- [x] Run `agy` fresh-eyed audit/verification (invariants I1–I3, Circular 121 approval/kill-switch safety, OOS discipline DEC-007, 1,000-line cap, `shot.py` on approve-list HTML UI), clean up lanes & worktrees, check `quota-axi`, and record results below.

### Results & `agy` Audit (2026-12-08)
- **Model & cost:** Executed P5 (`p57-p5`), P6 (`p57-p6`), and P7 (`p57-p7`) in parallel via 3 isolated `treehouse` worktrees on `opencode/tinsel-alpha-free` (`/goal` mode, ~9 min wall clock total, **0% `opencode-go` quota burned**; minimal `agy` orchestration/wiring/audit turns).
- **Deliverables merged:**
  - **P5 (`src/vnq/agents/`):** `run_multi_seed` (with hard DEC-007 OOS guard), `propose_candidates`, `build_macro_brief` (PIT `View`/`Market`), `CriticPanel` (consensus, high-confidence veto, append-only `critic_log.jsonl`, `martingale_alert` for Open Question #5), `generate_postmortem` + markdown, `run_c4_ablation`, and `C3QualityValue` (moved to `src/vnq/strategies/c3_quality_value.py` + registered in `STRATEGIES` with re-export from `vnq.agents.c3_quality_value` to preserve downward-only layers).
  - **P6 (`src/vnq/paper/` + `scripts/run_p6_weekly.ps1`, `scripts/register_p6_task.ps1`):** `PaperLedger` (T+2 business-day settlement, 100-share board lots, locked-limit/out-of-band refusal logged as incidents, `COSTS` commission + 0.1% sale tax + 5% dividend tax, JSON/JSONL persistence), `propose_orders`, `ApproveStore` (Circular 121 append-only `approvals.jsonl`), responsive mobile-friendly approve-list HTML (verified via `shot.py` 393px phone, no overflow) + stdlib `127.0.0.1` server, `check_g1_health`. Task Scheduler registration intentionally not auto-executed.
  - **P7 (`src/vnq/broker/`):** `TcbsBroker` (8 req/s rate limit, stdlib `urllib.request` transport — zero `httpx`/`requests`), `SsiBroker` (UAT default, per-order PIN/OTP hook), `MockBroker`, `KillSwitch` (`emergency_halt` cancels open orders), `RiskGuard` (7 fail-closed checks: kill switch, Circular 121 approval hash, G2 ETF-only whitelist, 100-share lots, VND 20m notional cap, 1% daily loss cap, max position weight), `SafeExecutor` (dry-run default; live fails closed without `LIVE_TRADING_ARMED=1`), `G2Gate.check_readiness`, `reconcile_daily`.
- **`agy` audit & wiring catches:**
  1. Verified P6 (`paper._types.order_payload_sha256`, 12 fields) vs P7 (`broker._types.order_payload_sha256`, 5 execution fields) hash schemas and bridged them in `cli.py` (`vnq live submit`) by verifying the P6 approval hash first before constructing P7 `OrderRequest` + `ApprovalProof` (tested with tamper-rejection in `tests/test_cli_p57.py`).
  2. Moved `C3QualityValue` implementation into `src/vnq/strategies/c3_quality_value.py` so `STRATEGIES` registration stays strictly downward-only under `import-linter`.
  3. Added `vnq.broker`, `vnq.agents`, `vnq.paper` to `pyproject.toml` `import-linter` layers contract.
- **Integrated verification:**
  - `python -m pytest -q` → **246 passed in 23.27s** (155 P0–P4 + 18 P5 + 26 P6 + 42 P7 + 5 CLI/bridge integration tests)
  - `lint-imports` → **Contracts: 8 kept, 0 broken** (93 files, 334 dependencies)
  - `ruff check src tests` → **All checks passed!**
  - `hc ls` → all 3 lanes + stall watcher cleanly removed; all 3 `treehouse` worktrees released and lane branches deleted.

## 2026-12-08 — `vnact-verify` (independent audit of `vnopt-sample.tsv`, 25 rows)

Brief: `research/lanes/vnact-brief-verify.md`. Output: `research/lanes/vnact-verify.md`. Scratch: `_vnact/`. No `src/`, `tests/`, `trials.tsv` or other lane files touched.

- [x] Re-opened each cited URL (max 2 fetches/searches per row: Python fetch with PDF extraction first, then `webfetch`/`websearch`/targeted re-read only where blocked) and checked `annual_cost` + `evidence_metric` numbers and the original `label`.
- [x] Wrote `research/lanes/vnact-verify.md`: scorecard CONFIRMED 18, DOWNGRADE_LABEL 2, CORRECTION_NEEDED 1, UNREACHABLE 4 (of 25); full 25-row table (`id`, `original_label`, `verified_status`, `checked_url`, `finding`); top corrections for the PURSUE/HYBRID rows.
- [x] Verified with `_vnact/check_report.py`: 25 table rows in sample order, labels/URLs match TSV, counts sum to 25, UTF-8 clean.

### Results (2026-12-08, `vnact-verify`)
- **Downgrades:** `strat_earnings_surprise_pead` VERIFIED→PARTIAL (ScienceDirect 403; abstract confirms PEAD existence/direction but not the claimed 3.70%/6.50% long-short returns, 2009-2020 span or 20,491 firm-quarters); `bench_fuemav30_kiv30` VERIFIED→PARTIAL on cited URL (KIM factsheet exact for FUEKIV30 0.55%/NAV 2,597.6bn; FUEMAV30 0.6% correct per Mirae factsheet but absent from cited KIM PDF). PURSUE stands on FUEKIV30 leg alone.
- **Correction:** `bench_ssisca_dca` citation stale (SSI page data as of 31 Oct 2024); its +11.99% 2025 figure is correct in SSIAM's 2025 performance report — repoint citation.
- **Unreachable (2 attempts each, no guessing):** `strat_dual_momentum_vn` (SSRN), `data_wichart` (Facebook), `hybrid_80_etf_20_sat` + `bench_fuevfvnd_dca` (Dragon Capital JS shells). `bench_e1vfvn30_dca` is not in the sample; its figures inside `hybrid_80_etf_20_sat` are unverified.
- **Confirmed highlights:** TCBS Zero Fee verbatim (0 VND + 0.03% exchange, from 2023-01-01 excl. iWealth referrals); all VinaCapital VEOF/VESAF/VMEEF fees and calendar returns exact; SSIAM VNFIN Lead, FiinPro-X, FireAnt, Simplize, SSC 20-day rule, VN30 futures specs, JFE vol-managed 53/103 all exact.


## 2026-12-11 — Backtest pipeline + visual artifact (`/necro --code --goal`, `opencode-go/muse-ember-1.1-free`)

Goal: `vnq report` backtests strategies vs VNINDEX / VN30 ETF / funds (in-sample 2016-2024) and writes a visual HTML page, published as an artifact. Claude weekly burn cap 5% (start: 38% left).

- [x] Lanes `btdata` (collect + CLI) and `btviz` (renderer), contract in `research/lanes/bt-contract.md`
- [x] Merge into `necro/bt`, pytest / lint-imports / ruff
- [x] Real in-sample run in main checkout, phone screenshot check
- [x] Publish artifact

### Results
- Page: https://claude.ai/artifact/MwPGBibRgdE6uLJzXmBJRa (private). Rebuild: `vnq report` (about 55 min, appends 3 trials); re-render only: `vnq report --from-json reports/backtest.json`.
- IS 2016-2024 CAGR: C1 8.1%, C3 5.2%, C2 4.8% vs E1VFVN30 9.7%, VNINDEX 9.2%, fund blend 14.8-15.6%.
- Open data faults: E1VFVN30 gap in 2017 (+41% jump week of 2017-12-15, C1 trades it); DCDS/DCDE spike Jan 2020.
- 275 tests pass, 8 import contracts kept, ruff clean. Post-merge fixes are uncommitted on `necro/bt`.

## 2026-12-13 — `vnstrat-strat-regime` (Market-Regime / Breadth / Vol-Targeting & Defensive Rotation)

Brief: `research/lanes/vnstrat-brief-strat-regime.md`. Output: `research/lanes/vnstrat-strat-regime.md`. Scratch: `_vnstrat/strat-regime/`. Strict IS 2016-01-01..2024-12-31, no OOS access.

- [x] Probe data PIT view <=2024-12-31 (54 tickers incl VNINDEX/E1VFVN30, 2015 warmup, adj only 5 tickers)
- [x] Stage 1: `_vnstrat/strat-regime/screen.py` — 112 variants (4 rounds, obs-basis feature fix) -> `screen_results.tsv`; best SCREENED 15.08%, 0 beat funds 15.56%
- [x] Stage 2: `_vnstrat/strat-regime/strategies.py` (3 distinct, Market-only) + `verify.py` exact `vnq.trials.run()` ssi (+tcbs/retail best) -> `trials.tsv` (5 rows, all touches_oos=False)
- [x] Robustness: annual 2016-2024 (2018/2020/2022), sub-period split, concentration audit (`audit.py`), parameter neighborhood (`neighborhood.py`, SCREENED), touches_oos check (`check_final.py`)
- [x] Write `research/lanes/vnstrat-strat-regime.md`, verify vs trials.tsv, git status clean for src/tests/root trials.tsv, then `hc send t1qn ...`

### Results (2026-12-13, `vnstrat-strat-regime`)
- **VERIFIED ssi (0 beat both hurdles):** tier 11.44%/0.647/−39.5% (`9a1ee7fae2321977`), ma150_blend15 10.26%/0.613/−33.6% (`c03a3841baf28c7d`), hybrid_calmhalf 7.37%/0.466/−50.0% (`7d876d104ab746a3`). Best = tier also tcbs 12.29% (`dc0577e0ded1b6f2`), retail 10.68% (`57d6059ff47881ea`).
- Screened weekly-hybrid leader (15.08%) fails exact (weekly drift turnover 4.82). Regime gates protect 2018/2022 but miss 2019/2023-24; no fund-beating verified strategy in this lane. E1VFVN30-in-universe episodes disclosed in report §3e.
- Full evidence: `research/lanes/vnstrat-strat-regime.md`, `_vnstrat/strat-regime/trials.tsv`, `screen_results.tsv`, `audit_summary.tsv`.


## 2026-12-13 — 5-Lane Strategy Research (`/necro --goal`, `opencode-go/muse-ember-1.1-free`)

**Goal:** Run 5 OpenCode `/goal` lanes on `opencode-go/muse-ember-1.1-free` (IS 2016–2024 only, DEC-007; `agy` weekly burn cap ≤ 3% from 97% baseline → floor 94%) to identify 3+ distinct strategies beating both market (`E1VFVN30` 9.73% / `VNINDEX` 9.19%) and active fund blend (`blend_no_dcde` 15.56%) net of VN frictions (`cost="ssi"`).

### Plan
- [x] Write 5 disjoint briefs (`research/lanes/vnstrat-brief-strat-{mom,regime,rev,qual,combo}.md`) covering momentum/breakouts, regime/breadth/vol-targeting, reversal/pullbacks/liquidity-flow, quality/BAB/frog-in-the-pan, and multi-factor/core-satellite composites.
- [x] Execute all 5 OpenCode `/goal` lanes on `opencode-go/muse-ember-1.1-free` in 2 RAM-safe waves (Wave 1: `strat-mom`, `strat-regime`, `strat-qual`; Wave 2: `strat-rev`, `strat-combo` after Wave 1 freed Windows commit memory).
- [x] Verify all 24 exact `vnq.trials.run()` rows (`_vnstrat/verify_all.py`, 100% `touches_oos=False`) and audit data faults (`_vnstrat/audit_splits.py`).
- [x] Clean up all necro lanes & watchers, write synthesized report `research/lanes/vnstrat-report.md`, and verify `agy` quota (≥ 94% weekly).

### Results (2026-12-13)
- **Deliverable:** `research/lanes/vnstrat-report.md` (24 VERIFIED `vnq.trials.run()` trials across 5 lanes, 100% `touches_oos=False`, `src/`/`tests/`/root `trials.tsv` untouched).
- **Verdict:** **0 of 24** VERIFIED runs beat `blend_no_dcde` (15.56% `ssi`) because of a **critical `data/` fault**: `adj_factors` covers only 5/56 tickers (`BVH, SSI, VCB, VIC, VNM`), leaving **169 unadjusted stock-dividend/split drops < −10% across 47 VNDirect tickers** booked as fake portfolio losses in the simulator.
- **Top 3 distinct VERIFIED strategies (even with the unadjusted-split handicap):**
  1. `qual_bab` (`strat-qual`, Low-Beta + 126d trend, `n=8, buf=20`): **14.70% `ssi`** / **15.43% `tcbs`** (Sharpe 0.713, MDD −44.9%, `25b8b14d1e1728b6`)
  2. `rev_midmom126_buf` (`strat-rev`, ADTV rank 15–50 mid-cap + 126d mom, `n=15, buf=25`): **14.30% `ssi`** (Sharpe 0.730, MDD −55.1%, turnover 1.70, `8121c6a0ec3a883f`)
  3. `regime_tier_mom126` (`strat-regime`) / `combo_compmom_tier` (`strat-combo`, MA100/MA50 tiered throttle): **11.44% / 11.01% `ssi`** (**12.29% / 11.99% `tcbs`**, MDD **−39.5% / −37.8%**)
- **Next step:** Backfill `adj_factors` for all 50+ tickers before re-testing top candidates and running G0.


## 2026-12-24 — Agentic hill-climb to beat market and funds (approved "Proceed all"; PAUSED 2026-12-24 to save quota)

**Goal:** an agent loop that proposes, tests and keeps or rejects strategy changes until one beats E1VFVN30, VNINDEX and the fund blend net of VN frictions, on data that would really have been available at the time.
**Why now:** the 2026-12-13 leads cannot be trusted. Climbing on the current store would optimise three faults.
**Out of scope:** live orders, any 2025-26 strategy run before Phase 5, third-party money.

### Diagnosis (2026-12-24, read-only, data <= 2024-12-31, no strategy run, no trials.tsv row)
Equal-weight, monthly, no costs, 2016-2024. Scripts: `_vnq_necro/climb-diag/` (gitignored).

| Universe | Unadjusted prices | Adjusted prices |
|---|---:|---:|
| Current 50 names (picked in 2026) | 8.5% | **21.4%** (Sharpe 1.02) |
| Real top 50 by traded value each month | -4.7% | **6.0%** (Sharpe 0.36) |

1. **Hindsight universe (+15.4pp/yr).** `LIQUID_50` in `scripts/backfill_2016_2026.py` is a 2026 list. On average only 17 of the real monthly top 50 were on it in 2016, and 32-35 in 2018-2024. Result holds with moves clipped to 7%; zero moves above 15.5% inside the real top 50.
2. **Missing price adjustments.** 5 of 56 tickers have factors. VNDirect `adClose` is already in `data/raw/vndirect`, unused.
3. **Simulator never applies splits to held shares.** `engine.py` compares the same-day `adj_factor`, which is always 1.0 in a PIT view (checked on VNM, VCB, VIC, SSI ex-dates). Backfilling factors alone does not fix NAV.
4. **Trial count understated.** Root `trials.tsv` has 19 rows; the lanes ran 24 more exact runs and 538 screens. DSR must count all of them.

Fixing only (2), as `research/lanes/vnstrat-report.md` section 4 advises, would push most strategies past 15.56% for the wrong reason.

### Plan
- [x] **Phase 1 — honest base** (red tests first)
  - [x] Engine: apply ex-date events to held shares and pending orders; reference price for band locks adjusted on ex-date
  - [x] `vndirect` parser: emit `adj_factors` from `adClose/close` steps
  - [x] Universe: every HOSE/HNX name that ever ranked near the monthly top 100, delisted included (302 found so far); `delistings` filled; explicit exit rule for a held name that stops trading
  - [x] Benchmarks: repair E1VFVN30 2017 gap and DCDS/DCDE Jan 2020 spike
  - [x] (sourced 2027-01-01, still off by default) Idle cash: deposit-rate accrual as an explicit, sourced setting (default off until sourced)
  - [x] (30 s for a 9-year run, logged metrics identical to every digit) Trial speed: C2 took about 380 s; get it under 30 s with an identical NAV
- [x] (7 of 7; none beats the ETF) **Phase 2 — re-baseline** C1-C3 and the four 12-13 leads through `trials.run()`. **Owner checkpoint.**
- [x] **Phase 3 — frozen judge** the proposer cannot edit (hash-checked)
  - [x] (0 looks used) Climb on 2016-2021; confirm on 2022-2024, at most 3 looks. Earlier lanes already saw 2022-2024, so this is a weak check and is reported as such
  - [x] Score: excess return over the best of ETF and fund blend, averaged across years, less drawdown and turnover penalties
  - [x] (random check runs on every would-be champion; `climb.py <arm> --gate` runs all three) Must also beat 95% of same-turnover random portfolios, survive neighbouring parameters, and pass DSR on the full trial count
- [x] (finished; nothing proven) **Phase 4 — agent loop:** hypothesis -> one code change -> judge -> keep or revert -> post-mortem feeds the next idea
  - [x] (stopped at try 52: 15 with no gain) Pilot 3 iterations, then at most 60 per run; stop after 15 with no gain
  - [x] (stopped at try 22: 15 with no gain; it can only move the seed's numbers, not add signals) Control arm: same budget with random proposals, to show whether the agent adds anything
- [ ] **Phase 5 — proof:** freeze one champion, one pre-registered 2025-26 run, then forward paper trading against the ETF and funds. Forward results decide, because the models may already know VN market history.

**Builder:** OpenCode `opencode-go/deepseek-v4.1-flash`; Claude writes the red tests, reviews and verifies.
**Checks:** `python -m pytest -q`, `lint-imports`, `ruff check src tests`; buy-and-hold through a real split keeps NAV continuous; rebuilt universe reproduces the 6.0% figure above.

### Status at pause (2026-12-24)
Nothing is proven yet. No 2025-26 strategy run was made and no confirm look was spent.

**Clean store** `data/honest/` (gitignored, this machine only): 951 tickers through 2024, delisted names included. Equal weight in the real top 50 gives 5.45% a year; E1VFVN30 gives 10.72% on complete VNDirect prices.

**Re-baseline, 2016-2024, ssi costs, clean store**

| Strategy | Before | Clean data | Drawdown |
|---|---:|---:|---:|
| c1_etf_trend | 8.14% | 5.04% | -37.1% |
| c2_mom_lowvol | 4.79% | 8.74% | -53.7% |
| c3_quality_value | 5.20% | 9.34% | -54.6% |
| combo_compmom_tier | 11.01% | 5.54% | -49.7% |
| regime_tier_mom126 | 11.44% | 3.14% | -52.0% |
| rev_midmom126_buf | 14.30% | 0.82% | -63.8% |
| qual_bab | 10.5-14.7% | -9.33% | -81.2% |

None beats the ETF. `qual_bab` loses on names the 2026 list left out (ROS, HKB, TTF, CDO, HID, DST), so do not rely on `research/lanes/vnstrat-report.md`.

**Pilot, climb window 2016-2021** (hurdle: fund blend, 20.9% a year)

| Candidate | Score | CAGR | Drawdown |
|---|---:|---:|---:|
| Seed | -0.027 | 20.0% | -44.2% |
| Agent #1: inverse-volatility weights | +0.010 | 22.1% | -39.4% |
| Random #2 (best of 3) | +0.007 | 22.6% | -41.8% |

Too few tries to say the agent beats random changes. Both are in-sample.

**Also found**
- The 2026-12-06 G0 verdict on C2 is void: 25 of its 50 names had almost no bars for Feb 2025 to Oct 2026 (3000-row cap in the old backfill).
- The CafeF E1VFVN30 series has long gaps in 2017-2018 and some fake dates. `data/honest` uses VNDirect.
- DSR must also count the 24 exact runs and 538 screens from the 2026-12-13 lanes.
- The first three agent tries were lost to a Windows temp-folder crash in `scripts/climb.py`; fixed, and their rows were dropped from the ledger.

### Resumed 2026-12-24
**Gates, thresholds fixed before the full run:** beat 95% of random portfolios, deflated Sharpe at least 0.95 counting 562 trials the log never saw, and 75% of neighbouring settings still above the hurdle. With about 600 trials over six years, the deflated Sharpe gate needs a yearly Sharpe near 2.

| Pilot champion | Beats random | Deflated Sharpe | Verdict |
|---|---:|---:|---|
| Agent #1 | 93.3% | 0.43 | fail |
| Random #2 | 92.6% | 0.35 | fail |

Agent #2 (breadth gate, +0.003) and #3 (market-residual momentum, -0.011) were reverted.

### Result of the full climb (2026-12-24)
**No strategy is proven.** Both champions fail the deflated Sharpe gate, so neither got a confirm look (0 of 3 used) and Phase 5 has not started. All figures are in-sample, 2016-2021, ssi costs.

| | Agent #37 | Random #7 | Fund blend | Gate |
|---|---:|---:|---:|---:|
| Tries | 52 | 22 | | |
| Score | +0.120 | +0.061 | 0 | > 0 |
| CAGR | 36.3% | 28.5% | 20.9% | |
| Drawdown | -32.5% | -32.7% | -40.4% | |
| Sharpe | 1.80 | 1.45 | | |
| Beats random portfolios | 100% | 96.5% | | 95% |
| Deflated Sharpe | **0.86** | **0.63** | | 0.95 |
| Neighbouring settings | not run | not run | | 75% |

- Agent #37: fresh 52-week highs, rising traded value, cost-basis overhang, low volatility, inverse-volatility sizing, softer index-trend gate; 13 settings. Above the fund blend in each of the six years.
- After 22 tries each, the kept score was +0.089 for the agent and +0.061 for random. One run per arm, so this is a hint, not proof.
- More tries raise the trial count and so the Sharpe a champion needs. The models may also remember this market's history.

### Resume here
1. Owner decided 2026-12-24: paper trade agent #37, frozen and labelled unproven. Not started. First move paper trading to `data/honest` and let it load a champion by file hash. Do not loosen a gate or spend a confirm look on a failed champion.
2. If `data/honest` is missing: `python scripts/backfill_universe.py --root data/honest --codes <json list>` (about 90 minutes), then `python scripts/finish_honest_store.py`.

## 2026-12-24 Masterplan
- [x] Owner answered seven direction questions; they are on the page
- [x] `reports/masterplan.html` and `reports/masterplan.state.json` rendered and checked on phone and desktop sizes
- [x] Owner approved the vision text (2026-12-24)

**Direction:** a trusted yes or no for the owner's own money. Paper trade agent #37 for 12 months. Behind the ETF after costs: stop and hold the ETF. Ahead: a review for small real money. Search again only with new kinds of data. Publish paper results, never current holdings.

**Found while writing it**
- All three weekly archive runs ended in a source error, and the script then skips the Drive upload. Only a smoke-test zip was ever uploaded.
- `vnq live submit --live` does not call the G2 readiness check; the arm switch, approvals and risk caps still apply.
- The climb guard lets `pd.io.common.os` through, so it is not a sandbox.

### Paused by the owner 2026-12-24 (items 1 to 4 done 2026-12-26, see below)
1. Make the clean store the only default: `src/vnq/cli.py`, `scripts/run_p6_weekly.ps1` and `scripts/run_p0_archive.ps1` still use the old `data/`.
2. Let paper trading load agent #37 by file hash, then start the 12-month run.
3. Upload the weekly backup even when one source fails (`scripts/run_p0_archive.ps1:77`).
4. Make `vnq live submit --live` refuse unless the readiness check passes.
The rest is in `reports/masterplan.html`.

## 2026-12-26 Ready for the paper run (`/coop --full`, branch `coop/paper-ready`)
Brief: the four readiness fixes, so the owner can start the 12-month paper run with one command. The run itself is not started.

- [x] `data/honest` is the only default store, with a weekly `--refresh` for prices, splits, new names and delistings
- [x] The paper run loads agent #37 by file hash and refuses a changed file
- [x] `vnq paper start` and `vnq paper step`: a weekly replay by the simulator that judged it, index numbers only
- [x] The weekly backup uploads even when a source fails, holds only new files, and retries a failed upload
- [x] `vnq live submit --live` refuses unless the readiness check passes; paper months are counted, not typed in
- [x] Dry run on 2021 dates, twice, with identical results
- [x] agy review, fixes, Verify, merge

**Results:** 330 tests pass, 8 import contracts kept, ruff clean. agy approved the change in review round 2 (9/10) and passed it in Verify (10/10). Agent #37 and `trials.tsv` are unchanged. The Drive upload was tested with a stub client only, and the new Monday jobs exist only once the start command has run.

**Design choice:** each weekly step replays the run from its first day. Stepping a separate ledger would have needed a second copy of the split, dividend and fill rules, and the champion forgets what it holds between processes. A missed week loses nothing. If a data source later restates prices, the step says by how much an earlier week moved and leaves the old row alone.

### Resume here
1. Start when ready: `powershell -File scripts/start_paper_run.ps1 -On YYYY-MM-DD` (today or later). It refreshes prices, freezes the champion and schedules both Monday jobs on `data/honest`.
2. Until then the registered Monday job still archives into the old `data/`. Its three waiting backups go to Drive on its next run.

## 2026-12-26 Attack the judge (`/coop --full`, branch `coop/judge-attack`)
Brief: find ways the simulator, costs, universe, prices or paper run could flatter agent #37 or the ETF. Prove each with a failing test, then fix it.

- [x] Two separate hunts, claude and agy; each checked the other's findings
- [x] Price limits are rounded to the price step. The old exact 7% and 10% test caught 3,949 of 32,305 one-price limit days in 2016-2024
- [x] No fill on a day without volume; a fill is at most 10% of that day's volume
- [x] Buying with sale money before it settles costs 0.10% (about 0.038% a day at SSI, from third-party fee tables; not confirmed with SSI)
- [x] agy review, Verify, merge

**Results:** agy approved the change (9/10) and passed it in Verify. The golden C2 2019 file changed: one buy now pays the fee, 46,656 VND instead of 33,961. With the fee at zero the old file comes back exactly.

**Effect on agent #37, 2016-2021** (`trials.tsv` keeps the old row; the new numbers come from a scratch log):

| Judge | CAGR | Sharpe | Max drawdown | Trades |
|---|---|---|---|---|
| Old, as logged | 36.28% | 1.804 | -32.5% | 968 |
| New | 35.52% | 1.751 | -32.8% | 970 |

**Found and left alone:**
- The paper run charges the ETF commission but no spread: 0.10-0.20% once. Fixing it would make the test easier for agent #37.
- Averaging traded value over all sessions in the universe raises agent #37's return (36.18% against 35.83% with the same fixes), so today's rule does not flatter it.
- Small cash dividends and stock dividends cannot be told apart in this source. Odd lots left by splits stay in the book. Both are small.
- Foreign room is not modelled. It matters only if the owner trades through a foreign account.
- HOSE price steps were larger before September 2016, so a few limit days in early 2016 are still missed.

**Clean:** no duplicate split events, an ETF bar for every index day, no trading after a delisting date, and 7 moves beyond the price band on liquid stocks in 1.64 million stock days.

## 2026-12-26 Study HKUDS/AI-Trader

- [x] Read the bot, the exchange, the paper and the authors' own run logs (nothing installed or run)
- [x] agy tried to prove each finding wrong; one number was (GPT-5 hourly, 7.80% became 7.41%)
- [x] agy review (9/10), Verify (10/10), merge

**Results:** `research/2026-12-26_ai-trader-study.md`, one page. No strategy was run.

## 2026-12-26 A forward-only agent arena

Brief: one command starts a fair weekly paper contest between language models, agent #37, the VN30 ETF and an equal-weight basket. It never scores anyone on the past.

- [x] Plan, critique by agy (5 findings, 4 fixed, 1 partly)
- [x] `vnq arena start | step`, scored by the paper run's simulator and costs
- [x] Model caller with no tools, no project files and no API keys except the OpenCode Go login
- [x] `scripts/start_arena.ps1`: refresh, freeze, one job for weekday evenings (each model is asked once a week)
- [x] One live question per model on made-up prices: all three answered within the rules
- [x] Review by a fresh Claude reviewer (agy's five-hour quota was empty): 11 findings, 10 fixed
- [x] Verify by agy: PASS 10/10. Full suite: 376 passed, 3 skipped (the live model tests are off by default)
- [x] Merged into main

**Not started and not scheduled.** Start: `powershell -File scripts/start_arena.ps1 -On <a Monday, today or later>`.

**How long before it means anything** (random baskets of 10 out of the 60 most traded names, 2016-2021 prices, 16% a year away from the ETF): with four model entries, an edge of 20 points a year takes about 330 weeks to show, and 10 points about 1,300. What shows sooner: missed answers, cost of trading, and the gap between the two entries of the same model.

**Known limits:** the equal-weight basket holds 30 names, not 60, because 100-share lots would leave 12.5% of 60 names idle (7% with 30). Models see prices and, once the archive has them, headlines.

## 2026-12-26 Clean-up and checks on GitHub

Brief: less code, fewer tests that cannot fail, faster checks, and one GitHub workflow that needs no market data.

- [x] Listed code no command or script reaches: 1,390 lines, 419 after the cut. What stays is the broker's safety code, the paper ledger's fills, and test doubles
- [x] Removed the critic panel, the post-mortem, the C4 ablation, factor proposals and their tests
- [x] `.github/workflows/checks.yml`: ruff, `lint-imports` and the full suite on every push, read-only, no secrets
- [x] The first GitHub runs found two real faults, now fixed: `pandas` 3 breaks `vnq` (no trading days found), so it is capped below 3; ruff's default rules change between versions, so the ones in use are written down

| | Before | After |
|---|---|---|
| Lines in `src` (.py) | 12,467 | 11,440 |
| Lines in `tests` (.py) | 6,455 | 6,170 |
| Tests (passed + skipped) | 379 | 370 |

**Speed:** the suite takes 75 seconds on GitHub and nearly 6 minutes on this machine. Git calls are about 5% of the local time and price reads about 24%, so no test was changed or dropped for speed.

**Root folder tidied (81 Markdown files moved to `research/lanes/` on 2026-12-30, the 7 `vnopt-*.tsv` files on 2027-01-01):** originally 88 research briefs and lane reports sat in the root folder: `bt-*` 3, `climb-*` 2, `p57-*` 6, `vnact-*` 6, `vnagent-*` 10, `vnalpha-*` 6, `vnbeat-*` 10, `vnlessons-*` 6, `vnopt-*` 14, `vnq-*` 16, `vnstrat-*` 9.

**Known limit:** `vnq paper propose` reads a paper book that no command fills, so it always proposes from an empty one.

## 2026-12-29 The weekly archive tells the truth, and tries are counted one way

Brief: two new transcripts (Hedgineer interview, finance panel) say lasting edge comes from dated data others cannot rebuild. Check that the archive really collects it, then close the "count tries one way" item. Stop at 30% of the weekly Claude quota.

- [x] Fmarket dates sent as YYYYMMDD: with dashes the API answers "success" and an empty list, so four weekly runs stored nothing
- [x] A source that stores no rows is a failure
- [x] A guessed VinaCapital file that was never published (404) is not a failure, and is not retried
- [x] Drop the VinaCapital pages (403, never parsed) and the SSC portal (no DNS record) from the weekly run
- [x] G0 and the climb judge use one count of tries
- [x] Checks, merge into main, push
- [x] Masterplan updated

**Results:** 371 tests pass, 3 skipped (the paid model tests), 8 import contracts kept. A live run stored 273 rows with no failures, 125 of them from Fmarket. `trials.tsv` and agent #37 are unchanged; no strategy was run.

**Effect on G0:** it now counts 653 tries (91 logged settings plus 562 unlogged) where it counted 105 log rows, so the luck check is stricter.

**Found:**
- Dragon Capital's NAV feed has been frozen since 26 March 2026. Fmarket now covers DCDS and DCDE; their stored history stopped at 3 December.
- VinaCapital never lost data: 69 rows arrived every week. Its "failures" were files that were never published.
- No dated company filings are collected. The SSC portal has no DNS record, and nothing replaces it yet.

**Reviewed** by DeepSeek through OpenCode: three findings, none needing a change.

## 2026-12-29 What agent #37 bets on, dated filings, and three small holes

Goal: close the open masterplan items that should be in place before the paper year starts. Stop near 30% of the weekly Claude quota. The paper run itself is not started: that needs a clear yes from Tung.

- [x] Each weekly paper step splits the return into market, momentum, small, calm and other (numbers only, no holdings)
- [x] Dated company filings: VNDirect's disclosure feed, one request per day, in the weekly archive
- [x] A source whose newest row is over two weeks old is a failure; Dragon (frozen since March) is out of the weekly run
- [x] The approval page takes decisions only from its own page (token per run, localhost Host header only)
- [x] Work email out of the three tracked files (it stays in old commits)
- [x] Checks, merge into main, push
- [x] First filings into `data/honest`, masterplan updated

**Results:** 383 tests pass, 3 skipped (the paid model tests), 8 import contracts kept. A live archive into a scratch store: 5,666 rows, 5,406 of them filings, no failures. `trials.tsv` and agent #37 are unchanged.

**First look at the split** (one dry paper run on 2024, in-sample, state kept outside the repo): agent #37 made 11.6% against 20.0% for the ETF. In points: calm stocks +8.2, market +4.2, momentum +3.7, small -1.0, other -3.0. The four plain bets explain 87% of its daily moves. One year is thin evidence, but nothing in it points to stock-picking skill.

**Know before using the filings:** the feed's history starts in January 2024, so only one in-sample year exists. Publish times for old notices come from VNDirect and were not checked against the exchanges.

**Reviewed** in a fresh context (Claude Sonnet; the DeepSeek review hung and was stopped): one small point, fixed. The printed split now says it adds up daily returns without compounding.

**Left open:** the candidate guard. pandas offers too many ways to the operating system for a list of banned names to hold, so candidates need their own restricted process before any new search.

## 2026-12-30 Candidates run in their own locked process

Goal: close the hole that blocks any new strategy search. Model-written code ran inside the judge, where a list of banned words was the only thing between it and the full price store. Unattended; stop near 30% of the weekly Claude quota.

- [x] Ten lines that pass the text check and reach files, programs, the network, a secret or the price store: all ten worked before the change
- [x] Each candidate runs in its own Python process: files, programs, network and new imports are refused for good before its code runs
- [x] It may ask for five market reads and send back weights. Only JSON comes back, never a pickle
- [x] A candidate that does not answer within 120 seconds is stopped
- [x] Agent #37 goes through the same door; its file is unchanged
- [x] Checks, merge into main, push

**Results:** all ten lines are now refused. Agent #37 gives identical weights in all 54 months compared on real prices (June 2017 to December 2021, weights only, no simulation), at about the same speed. All 76 earlier candidates that pass the text check still load. `trials.tsv` is unchanged.

**First push failed on GitHub** (cdb86d3): pandas loads `numpy.rec` on first use, and scipy, installed only on this machine, had hidden that. Optional packages are now kept out of the process, so it behaves the same everywhere, and the full suite is run in a clean environment too.

**What the lock is not:** it is Python's own audit hook, not a Windows sandbox. It stops code that strays or cheats. It does not stop someone who corrupts memory through numpy.

**New for candidates:** `DEFAULTS` may hold only numbers, text, true/false or None. scipy cannot be used, so `Series.corr(method="spearman")` fails; `DataFrame.corr(method="spearman")` works.

**Review:** a fresh Claude Sonnet reviewer checked correctness only: five small findings, all fixed. A separate review that would try to break out was stopped by the model's safety filter and was not done.

## 2026-12-30 Clean root, honest public pages, report store label, filing health

Goal: on `main`, the root holds only project files, the README and public page show the clean-data verdict instead of the old returns, the backtest report names its data store, and `vnq paper health` flags stale filings. Unattended run; no strategy, trial, G0, climb, or full `vnq report` run.

- [x] Move old lane notes out of the root to `research/lanes/`, fix links/paths, and enforce allowed root Markdown files in `tests/test_repo_rules.py`
- [x] Replace old 2016-2024 returns and plan in `README.md` and `docs/index.html` with recorded clean-store figures from `activeContext.md`; check phone and desktop screenshots and live page
- [x] Label backtest report data store in `vnq report` JSON and HTML (flagging reports without the clean-data marker as old and superseded) and re-render the existing report with `--from-json`
- [x] Add filing staleness check (>14 days) to `vnq paper health` with fresh, old, and empty store tests on `tmp_path`

## 2027-01-01 Ready for the paper year, and filings usable without looking ahead

Goal: the weekly paper job reports its own health, its results can be published without holdings, and a future candidate can read company filings as they were known at the time. Unattended run; no strategy, trial, G0, climb or full `vnq report` run.

- [x] Weekly job runs `vnq paper health` after the step, logs it, and fails when it fails
- [x] `vnq paper propose` refuses when there is no recorded paper book
- [x] Seven `vnopt-*.tsv` files moved to `research/lanes/`, root-files test covers them
- [x] Filing times compared with HOSE and HNX (at least 60 filings from 2024), with a safe delay
- [x] Filings as a point-in-time market read for locked candidates, with that delay
- [x] Public paper results page, ready but empty
- [x] Idle cash: a dated source for Vietnamese deposit rates, off by default, or a record of what was tried
- [x] Restore drill: a weekly backup zip rebuilds a store
- [x] Masterplan page updated (not committed)

### Results

- Health, proposals, root files, filing times, filings read, paper page, restore and idle cash are on `main`, each reviewed by a second agent.
- Filing times: 150 filings from 2024 match HOSE and HNX to the minute. The market read waits one hour more, because HOSE can approve a notice after its printed time. Agent #37's weights did not change on 55 month-ends.
- Restore drill on the real clean store: 6,040 files and all seven tables came back identical, `known_at` and `fetched_at` included. The four December zips hold raw pages only and cannot be restored; the next backup is a full one.
- Idle cash: the State Bank's maximum rate for no-term deposits, eleven decisions, 29 October 2014 to 31 December 2024. Off unless a run names `ssi_cash`. No strategy was run with it.
- `trials.tsv` is byte-identical to the start of the run.
- Left: the paper run has not started, so the weekly archive still fills the old store. Filings before January 2024 do not exist in the feed.

## 2027-01-01 (second run) The paper run survives a bad year on paper, and 2024 filings are ready to load

Goal: the 12-month paper run is rehearsed against what is likely to go wrong, the owner can preview the start command, and the 2024 filings load with one checked command. Unattended run; no strategy on real prices, no trial, G0, climb or full `vnq report` run.

- [x] Try to break the last run's work: restore and backup, filings read, idle cash, paper page, weekly health
- [x] Rehearse the paper year on made-up prices with a stand-in strategy
- [x] `start_paper_run.ps1 -Check` previews the start and changes nothing
- [x] The proposer rules list the filings read, and a test keeps the list true
- [x] One repeatable command loads the 2024 filings; run against a scratch store
- [x] Note: how one year of filings may be judged
- [x] The weekly job can write the paper page into `docs/`, off by default
- [x] UPCOM filing times compared with HNX
- [x] Masterplan page updated (not committed)

Results so far: the 2024 filings load cleanly into a scratch store (54,687 rows, no failed days, a second run adds none). `trials.tsv` is unchanged. UPCOM times match in 75 of 75 samples, so UPCOM joined the read with its own one-hour delay. The full test suite passes.

## 2027-01-01 (third run) A verdict that is harder to fool, and a paper run that explains its own changes

Goal: the code behind the verdict has been attacked on made-up prices and holds, the paper run records what it was started with, and the owner can choose filing types from a table. Unattended run; no strategy, trial, G0, climb or full `vnq report` run. agy is at its quota floor, so Claude builds and a fresh read-only subagent reviews.

- [x] run.json keeps the cost rates and the commit; the weekly row names a later change to either
- [x] `vnq paper accept` accepts one named day with a hole in prices, with a reason kept in the weekly record
- [x] The macro brief waits for the filing delay; a title edited and restored, or a changed ticker, reads right
- [x] Attack the simulator, benchmarks, G0, trial count and costs with known answers worked out by hand
- [x] 2024 filings sorted by type from titles; table in the judging note; no prices read
- [x] `src/vnq/cli.py` split by responsibility, behaviour pinned by a golden test first
- [x] Masterplan page updated (not committed)

### Results

- Merged: the paper run keeps its rates and commit, `vnq paper accept`, filing reads right after edits, G0 and the climb judge refuse a benchmark with missing prices, an index cannot be bought, `vnq filing-types`, and `src/vnq/cli/` in four parts.
- Parked on `parked/engine-restates-results`, needs the owner: a weekly strategy buys twice in a week with one session (27 January 2023), and a buy after a share dividend can be for odd lots. Both fixes may move published numbers, C1's first of all.
- Held: fees and tax, no look-ahead by a day, dividends and splits counted once, a split during a halt, ties at the gates, the count of tries when settings are reordered.
- 2024 filings: 54,687 in 31 types, 0.5% unsorted, 99 of 100 blind labels agree. VNDirect's feed loses a group of filings from August 2024.
- trials.tsv is unchanged. No strategy, trial, G0, climb or report run was made.
