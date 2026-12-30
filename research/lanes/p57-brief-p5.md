# Brief p57-p5: Build P5 Agent Layer (`src/vnq/agents/`)

Worktree: `C:\Users\tukum\.treehouse\viet-stonk-432880\1\viet-stonk` (branch `necro/p57-p5`, cut from `necro/p57`). Work, edit and run every command there.
Notes file: `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p5.md`.
Today is 2026-12-08 (ICT, UTC+7).

Context: `vnq` is an own-account point-in-time VN quant system (P0–P4 complete: PIT DuckDB/Parquet store, sources, market, VN friction simulator, trials log, G0 gate). You own **Phase P5 (Agent Layer)** per `research/2026-12-04_vn-agentic-beat-funds.md` §§3, 5, 8, 9. Two other parallel lanes own P6 (`src/vnq/paper/`) and P7 (`src/vnq/broker/`). Stay strictly on P5.

Out of scope:
- Do NOT touch `src/vnq/paper/`, `src/vnq/broker/`, `src/vnq/cli.py`, `pyproject.toml`, `activeContext.md`, `CLAUDE.md`, `trials.tsv`, `docs/`, `research/`, or any P0–P4 module.
- Do NOT import `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` (enforced by `import-linter`).
- Do NOT run or touch any strategy window with `end >= 2025-01-01` (DEC-007 hard rule). All tests use synthetic/in-sample data on `tmp_path` only.
- Do NOT make live LLM or network calls in tests; put LLM calls behind a clean `CriticModel` protocol with a deterministic/recorded test adapter.

Decided (do not re-open):
- All backtests MUST go through `vnq.trials.run()` (I3) — never call `vnq.sim` directly.
- All market/news/filing reads MUST go through `Store.as_of(t)` / `View` / `Market` (I1).
- Every `.py` file under `src/` and `tests/` MUST be <= 1,000 lines (`tests/test_repo_rules.py`).
- Keep `STRATEGIES` untouched in `src/vnq/strategies/__init__.py` (shared file); export `C3QualityValue` from `vnq.agents.c3_quality_value` and request registration in your notes file.

## Task

Build a clean, modular, deeply tested `src/vnq/agents/` package (split cleanly into focused modules, each <= 400 lines):

1. `src/vnq/agents/_types.py`:
   - Typed frozen dataclasses: `FactorProposal`, `SeedRunSummary`, `MacroBrief`, `CriticVote` (with `voter`, `verdict: Literal["approve", "reject", "abstain"]`, `confidence: float`, `reasons: tuple[str, ...]`), `PanelDecision` (including `agreement_rate: float` and `martingale_alert: bool` to track Open Question #5 from brief §9), `PostMortemReport`, `AblationResult`.
   - `CriticModel` Protocol: `vote(proposal: FactorProposal, macro: MacroBrief, evidence: Mapping[str, Any]) -> CriticVote`.
   - `DeterministicCritic` (pure rule-based default adapter using Sharpe/MDD/turnover/regime thresholds; zero network) and `ScriptedCritic` (for tests).

2. `src/vnq/agents/researcher.py`:
   - `run_multi_seed(strategy, param_grid, start, end, store, trials_path, cost="ssi") -> list[SeedRunSummary]`:
     - Hard-rejects any `end >= date(2025, 1, 1)` (raises `ValueError` referencing DEC-007) so the researcher agent cannot accidentally peek OOS.
     - Runs each config through `vnq.trials.run(...)`, computes cross-config/seed spread (`cagr_min`, `cagr_median`, `cagr_max`, `sharpe_std`, `mdd_worst`), and returns ranked `SeedRunSummary` records.
   - `propose_candidates(...) -> list[FactorProposal]`: converts top IS summaries into structured `FactorProposal` objects with explicit evidence metrics.

3. `src/vnq/agents/macro.py`:
   - `build_macro_brief(view: View, market: Market, on: date, *, lookback_days: int = 30) -> MacroBrief`:
     - Reads PIT `news` and `filings` from `view` (`known_at <= view.t`) and `VNINDEX` trend/vol from `market`.
     - Classifies regime (`risk_on`, `neutral`, `risk_off`) using deterministic trailing return & realized vol thresholds, extracts top dated headlines/filings count, and emits `MacroBrief` with `as_of` timestamp.

4. `src/vnq/agents/critic.py`:
   - `CriticPanel(voters: Sequence[CriticModel], log_path: Path | None = None)`:
     - Collects votes from all voters, computes `agreement_rate` (fraction matching majority), logs each decision to append-only JSONL (`critic_log.jsonl`) when `log_path` is provided, and computes rolling agreement rate across history (`martingale_alert = True` if rolling agreement > 0.90 over >= 5 decisions, directly measuring Open Question #5).
     - `consensus`: requires strict majority `approve` AND no high-confidence (`>= 0.8`) `reject` veto.

5. `src/vnq/agents/postmortem.py`:
   - `generate_postmortem(strategy: str, nav: pd.Series, benchmark_nav: pd.Series, trades: pd.DataFrame | None = None, *, period_label: str = "") -> PostMortemReport`:
     - Computes active return, tracking error, worst drawdown window (`dd_start`, `dd_trough`, `dd_depth`), turnover/cost drag summary, and structured action items.
   - `format_postmortem_md(report: PostMortemReport) -> str`: concise markdown report.

6. `src/vnq/agents/c3_quality_value.py` & `src/vnq/agents/c4_ablation.py`:
   - `C3QualityValue`: implements the `vnq.strategies.Strategy` protocol (`name = "c3_quality_value"`, `rebalance = "M"`). Reads PIT `bars_daily` (and optional `filings` if present in `market.view` — wait: to respect D-4/import-linter, `C3QualityValue.target_weights(market, on, params)` uses ONLY `Market` methods `universe`, `bars`, `returns`, and optional pre-extracted PIT filing scores passed in `params["filing_scores"]` so it never imports `vnq.store`!). Computes a clean quality/low-vol/liquidity-stability composite ready for forward testing as SSC filings accumulate.
   - `run_c4_ablation(baseline_strategy, overlay_fn, start, end, store, trials_path, ...) -> AblationResult`: compares deterministic baseline vs agent-filtered overlay (e.g. `MacroBrief` risk-off cash scaling) on IS-only dates via `vnq.trials.run()`, reporting delta CAGR, delta Sharpe, delta MDD, and seed/window spread.

7. `src/vnq/agents/__init__.py`:
   - Clean public exports of all types, `run_multi_seed`, `propose_candidates`, `build_macro_brief`, `CriticPanel`, `DeterministicCritic`, `generate_postmortem`, `format_postmortem_md`, `C3QualityValue`, `run_c4_ablation`.

8. Tests (write failing tests FIRST, red/green):
   - `tests/test_agents.py`: integration & unit tests on `tmp_path` covering:
     - DEC-007 guard: `run_multi_seed` and `run_c4_ablation` reject `end >= 2025-01-01`.
     - Multi-seed researcher runs via `vnq.trials.run()` and appends to `tmp_path/trials.tsv`.
     - `build_macro_brief` PIT isolation (future news/filings after `view.t` invisible).
     - `CriticPanel` consensus, high-confidence veto, append-only JSONL logging, and `martingale_alert` trigger.
     - `generate_postmortem` + markdown rendering.
     - `C3QualityValue` produces valid long-only weights summing <= 1.0.
     - `run_c4_ablation` computes accurate deltas on synthetic IS data.

## Environment & Checks (run inside your worktree!)

Because the host Python has an editable install pointing to the main checkout, ALWAYS prefix test/lint commands in PowerShell with:
```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest -q
lint-imports
ruff check src tests
```
Verify `python -c "import vnq; print(vnq.__file__)"` points inside your worktree before trusting test results!

## Hard rules
1. Commit on branch `necro/p57-p5` only, staging files by name (never `git add -A`). Never push, merge, rebase, or switch branches.
2. UTF-8 for all files. Avoid the dollar sign in shell text except PowerShell `$env:` / `$PWD`.
3. Every `.py` file <= 1,000 lines. No `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` imports.
4. Leave `git status --porcelain` completely clean in the worktree when done.

## Done when
- `$env:PYTHONPATH = "$PWD\src"; python -m pytest -q` passes (all existing 155+ tests + new `tests/test_agents.py`).
- `$env:PYTHONPATH = "$PWD\src"; lint-imports` exits 0 (all contracts kept).
- `ruff check src tests` exits 0.
- `git status --porcelain` is empty in the worktree.
- Notes file `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p5.md` is written with: files changed, commits (`git log --oneline necro/p57..`), exact check commands & outputs, requested shared-file changes (`pyproject.toml` layers, `cli.py` `vnq agents` subcommand, `STRATEGIES` registration), and anything unfinished.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "p57-p5 finished: <N> commits on necro/p57-p5, checks <PASS|FAIL>, notes p57-p5.md"
```
(Replace `<N>` and `<PASS|FAIL>` with real values.)
