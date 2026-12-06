# Brief vnq-p0: Build `vnq` Phase P0 (skeleton, PIT store, P0 sources, archive, CLI)

Folder: `C:/Users/tukum/Downloads/viet-stonk`. Output summary file: `vnq-p0.md`. Throwaway files go in `_vnq_necro/`. Today is 2026-12-06 (Asia/Ho_Chi_Minh).

Context: We are building `src/vnq/` in two waves. You are Wave 1 (`vnq-p0`). After you finish, Wave 2 will run two parallel lanes (`vnq-p1` for equity sources + `vnq.market`, and `vnq-p2` for `vnq.costs`, `vnq.sim`, `vnq.strategies`, `vnq.trials`) on top of your package skeleton and `vnq.store`.

Primary specs (READ FIRST before coding):
- `research/2026-12-05_vnq-module-design.md` (architecture, invariants I1-I3, module map, interfaces, `known_at` rules, `import-linter` contracts, test surface)
- `research/2026-12-05_vn-quant-system-brainstorm.md` (DEC-001..018, CON-001..004)

Reusable existing probe code to inspect for endpoints/payload shapes (do NOT modify or import from `_vnagent/` or `_vnalpha/`):
- `_vnagent/data/fm_nav_all.py`, `_vnagent/data/fm_nav6.py` (Fmarket NAV API & monthly `toDate` quirk)
- `_vnagent/data/dragon2.py`, `_vnagent/data/dragon3.py`, `_vnagent/data/funds.py` (VinaCapital & Dragon Capital)

Out of scope (do NOT build these; Wave 2 owns them):
- Equity sources (`vietstock`, `cafef`, `cafef_delisted`, `vndirect`) and `src/vnq/market/`
- `src/vnq/sim/`, `src/vnq/costs.py`, `src/vnq/strategies/`, `src/vnq/trials.py`, `src/vnq/bench/`, `src/vnq/g0.py`
- Do NOT register a live Windows Task Scheduler job; only write the script `scripts/register_p0_task.ps1`.
- Do NOT edit `docs/`, `research/`, or `.gitignore` (except adding `data/` and `_vnq_necro/` to `.gitignore` if missing).

Decided (do not re-open):
- Python 3.14, `pyproject.toml` with `src/` layout (`src/vnq/`).
- Storage: DuckDB over Parquet (`data/raw/` immutable content-hashed files; normalized Parquet tables with mandatory `known_at` and `fetched_at` UTC/ICT-aware timestamps).
- `vnq.store` owns Invariant I1: `View.as_of(t)` is the ONLY read path; `duckdb` may ONLY be imported inside `src/vnq/store/_internal/`.
- `vnq.sources` has pure `plan(since, now)` and `parse(raw)` methods; HTTP (`httpx`) may ONLY be imported inside `src/vnq/sources/_http.py`.
- Every code file under `src/` and `tests/` must be <= 1,000 lines, enforced by a test.
- Red/green: write tests for each module, confirm they fail before implementation (or verify contracts fail on a violation), then implement until green.

## Task

1. **Package skeleton & repo rules**
   - Create `pyproject.toml` (PEP 621, `hatchling` or `setuptools` src-layout, dependencies: `duckdb`, `pandas`, `pyarrow`, `httpx`; dev dependencies: `pytest`, `import-linter`, `ruff`; console script `vnq = "vnq.cli:main"`). Install editable in the active Python environment (`pip install -e ".[dev]"` or create `.venv` if needed — check `python -m pytest` first and use whatever Python is active on PATH, or `.venv` consistently and document which one in `vnq-p0.md`).
   - Add `import-linter` configuration in `pyproject.toml` (`[tool.importlinter]`) enforcing:
     - Downward-only layers per `vnq-module-design.md` §2 (`cli` -> `archive` -> `sources`/`store`; also pre-configure stubs or contracts ready for `market`, `strategies`, `sim`, `trials`, `bench`, `g0` so `lint-imports` passes right now on P0 modules).
     - Forbidden imports: `duckdb` forbidden everywhere except `vnq.store._internal`; `httpx` and `requests` forbidden everywhere except `vnq.sources._http`; `vnq.store._internal` forbidden outside `vnq.store`.
   - Create `CLAUDE.md` at repo root encoding DEC-007 (OOS 2025-26 discipline rule, `trials.tsv` append-only rule, 1,000-line cap, `import-linter` rule).
   - Add `data/` and `_vnq_necro/` to `.gitignore` if not already present.
   - Create `tests/test_repo_rules.py`:
     - Enforces every `.py` file in `src/` and `tests/` is <= 1,000 lines.
     - Checks `TABLES` registry and `SOURCES` registry invariants (every `SOURCES` entry has at least one golden fixture under `tests/golden/<source.name>/`).

2. **`src/vnq/store/` (owns I1)**
   - Public API in `src/vnq/store/__init__.py`: `Store`, `View`, `TABLES`, `TableName`, `RawRef`.
   - `TABLES` tuple/frozenset: `("bars_daily", "adj_factors", "fund_nav", "listings", "delistings", "news", "filings")`.
   - `Store(root: Path)`:
     - `put_raw(raw: Raw) -> RawRef`: writes immutable content-hashed bytes + metadata JSON under `root / "raw" / source / ...`; repeat put of identical content is a no-op returning the existing `RawRef`.
     - `ingest(table: TableName, rows: pd.DataFrame, src: RawRef) -> int`: validates `table in TABLES`, rejects missing `known_at` or `fetched_at` or any row with `known_at > fetched_at` with clear `ValueError` naming the field, writes Parquet under `root / "tables" / table /`, returns row count ingested.
     - `as_of(t: datetime) -> View`: returns read-only `View` fixed at `t`.
   - `View.read(table, *, tickers=None, start=None, end=None) -> pd.DataFrame`: queries Parquet via DuckDB inside `store/_internal/`, filters `known_at <= t`, and for restated rows (same natural key with multiple `known_at`/`fetched_at` versions) returns only the latest version as of `t`.
   - Integration tests in `tests/test_store.py` on `tmp_path`: test `put_raw` idempotency, rejected rows (missing `known_at`, `known_at > fetched_at`, bad table), and restated-row PIT correctness (`as_of` before vs after restatement).

3. **`src/vnq/sources/` (P0 sources + HTTP seam)**
   - Public API in `src/vnq/sources/__init__.py`: `Source` (Protocol with `name: str`, `plan(since: date, now: datetime) -> list[Request]`, `parse(raw: Raw) -> dict[TableName, pd.DataFrame]`), `Request`, `Raw`, `SOURCES`, `get_source(name)`.
   - `src/vnq/sources/_http.py`: `live_fetch(req: Request) -> Raw` (using `httpx`, retries, timeouts, headers) and `RecordedFetcher(fixtures_root: Path)` adapter for tests.
   - Implement the 5 P0 sources (one file per source, clean pure `plan`/`parse`, setting `known_at` per `vnq-module-design.md` §4):
     - `fmarket.py` (`fund_nav`, monthly slices per `toDate` quirk, `known_at` = NAV date + 1 business day 09:00 ICT)
     - `vinacapital.py` (`fund_nav`, `known_at` = NAV date + 1 business day 09:00 ICT)
     - `dragon.py` (`fund_nav`, `known_at` = NAV date + 1 business day 09:00 ICT)
     - `vnexpress_rss.py` (`news`, `known_at` = RSS `pubDate`, else `fetched_at`)
     - `ssc_filings.py` (`filings`, `known_at` = SSC publish timestamp)
   - Create realistic golden fixtures in `tests/golden/<source>/` (prefer real small snapshots fetched or adapted from `_vnagent/data/` if available; if a live endpoint is unreachable, save clean minimal representative raw fixtures and note which ones are synthetic vs live-captured in `vnq-p0.md`).
   - Golden tests in `tests/test_sources_p0.py`: test `plan()` and `parse()` for all 5 P0 sources against their golden fixtures, asserting output tables are in `TABLES` and `known_at` rules hold.

4. **`src/vnq/archive.py`, `src/vnq/cli.py`, and Task Scheduler script**
   - `archive.py`: `run(store: Store, sources: Sequence[Source], now: datetime, fetch=live_fetch, since: date | None = None) -> ArchiveReport`. Iterates sources, runs `plan -> fetch -> put_raw -> parse -> ingest`. One source failing logs the error into `ArchiveReport.failures` without stopping the others.
   - `cli.py`: `vnq archive` subcommand (with `--root`, `--sources`, `--dry-run`, optional `--backup-drive` hook).
   - `scripts/register_p0_task.ps1`: PowerShell script that registers a weekly Windows Task Scheduler job running `vnq archive` with "run ASAP after missed start" (`StartWhenAvailable`). Do NOT execute the registration command.
   - Integration test `tests/test_archive.py`: runs `archive.run()` end-to-end with `RecordedFetcher`, injected clock, and a simulated failing source to verify fault isolation and `ArchiveReport`.

5. **Prove `import-linter` catches violations**
   - Briefly test (and revert) a scratch forbidden import (e.g. importing `duckdb` outside `store/_internal`) to confirm `lint-imports` fails, then confirm clean `lint-imports` exits 0.

## Hard rules
1. Keep every `.py` file <= 1,000 lines.
2. UTF-8 for all files (`encoding="utf-8"`). Avoid `$` inside double-quoted shell strings if using Bash/PowerShell.
3. Never commit or push to git; leave changes in the working tree for review.
4. Keep `vnq-p0.md` concise: files created, exact test/lint commands run and their output, Python environment used, and any fixture caveats for Wave 2.

## Done when
- `pytest` passes with 0 failures (including `test_repo_rules.py`, `test_store.py`, `test_sources_p0.py`, `test_archive.py`).
- `lint-imports` exits 0 with all contracts kept.
- `vnq-p0.md` is written in the project root with exact verification output.

## Last action (mandatory)
When finished, as your very last action run:
hc send t163 "vnq-p0 finished: pytest and lint-imports pass, summary in vnq-p0.md"
(If partial or blocked, send the true status instead, e.g. `hc send t163 "vnq-p0 finished: partial, see vnq-p0.md"`.)
