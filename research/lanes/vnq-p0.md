# vnq-p0 summary (Wave 1: skeleton, PIT store, P0 sources, archive, CLI)

Date: 2026-12-06. Brief: `vnq-brief-p0.md`. Specs implemented: `research/2026-12-05_vnq-module-design.md`,
`research/2026-12-05_vn-quant-system-brainstorm.md`. Nothing committed or pushed.

## Python environment

Active interpreter on PATH (no `.venv` created):
`C:\Users\tukum\AppData\Local\Programs\Python\Python314\python.exe` — Python 3.14.2.

Install run: `python -m pip install -e ".[dev]"` (re-run once after `src/vnq/` existed, since the
first editable install predated the package directory).

Versions: duckdb 2.0.1, pandas 2.3.3, pyarrow 22.0.0, httpx 0.28.1, pytest 9.0.3,
import-linter 2.17, ruff 0.15.7.

## Files created / changed

- `pyproject.toml` — PEP 621, hatchling src layout, deps duckdb/httpx/pandas/pyarrow,
  dev deps pytest/import-linter/ruff, console script `vnq = vnq.cli:main`,
  `[tool.importlinter]` with 6 contracts (layers + duckdb/httpx/store._internal/source/strategy rules).
  Note: `include_external_packages = true` sits at `[tool.importlinter]` root level (2.17 rejects it per-contract).
- `CLAUDE.md` — DEC-007 OOS discipline, append-only `trials.tsv`, 1,000-line cap, import-linter rules.
- `.gitignore` — added `data/` and `_vnq_necro/`.
- `src/vnq/store/` — `__init__.py` (`Store`, `View`, `TABLES`, `TableName`, `RawRef`; validated ingest,
  content-hashed idempotent `put_raw`), `_internal/duck.py` (only `duckdb` importer; PIT filter +
  restated-row dedup by per-table natural keys).
- `src/vnq/sources/` — `__init__.py` (`Source` protocol, `SOURCES`, `get_source`, re-exports),
  `_types.py` (`Request`, `Raw`), `_http.py` (only `httpx` importer: `live_fetch`, `RecordedFetcher`),
  `_helpers.py`, and one file per P0 source: `fmarket.py`, `vinacapital.py`, `dragon.py`,
  `vnexpress_rss.py`, `ssc_filings.py` (pure `plan`/`parse`, `known_at` per design section 4).
- `src/vnq/archive.py` — `run(store, sources, now, fetch=live_fetch, since=None) -> ArchiveReport`
  (`rows_per_source`, `requests_per_source`, `failures`, `total_rows`); per-source/per-request fault isolation.
- `src/vnq/cli.py` — `vnq archive [--root] [--sources] [--dry-run] [--backup-drive]`.
- Wave-2 stubs (empty, not built): `src/vnq/market/`, `strategies/`, `sim/`, `bench/` packages;
  `costs.py`, `trials.py`, `g0.py` modules. Layers contract preconfigured in design order.
- `scripts/register_p0_task.ps1` — weekly Task Scheduler registration with `StartWhenAvailable`.
  Written and parse-checked only; **not executed**.
- Tests: `tests/test_repo_rules.py`, `tests/test_store.py`, `tests/test_sources_p0.py`, `tests/test_archive.py`;
  golden fixtures under `tests/golden/<source>/`. Largest file: `src/vnq/store/__init__.py` (169 lines).
- `activeContext.md` — dated `vnq-p0` section appended (earlier sections untouched).

## Verification (exact commands and output)

Red first (tests written before implementation; output in `_vnq_necro/red_pytest.txt`):
`python -m pytest -q` → 4 collection errors, `ModuleNotFoundError: No module named 'vnq'`.

Final:

```
$ python -m pytest -q
...........................                                              [100%]
27 passed in 2.63s
(PYTEST_EXIT=0)

$ lint-imports
Analyzed 41 files, 77 dependencies.
downward-only layers (cli -> archive -> sources/store) KEPT
duckdb only inside vnq.store._internal KEPT (1 ignored import)
httpx/requests only inside vnq.sources._http KEPT (1 ignored import)
vnq.store._internal is private to vnq.store KEPT (1 ignored import)
vnq.sources never imports vnq.store KEPT
vnq.strategies never imports vnq.store or vnq.sim KEPT
Contracts: 6 kept, 0 broken.
(exit 0)

$ lint-imports   # with a scratch `import duckdb` added to src/vnq/sources/fmarket.py
duckdb only inside vnq.store._internal BROKEN (1 ignored import)
vnq is not allowed to import duckdb:
-   vnq.sources.fmarket -> duckdb (l.13)
Contracts: 5 kept, 1 broken.   (exit 1; scratch then reverted, clean run above)

$ ruff check src tests
All checks passed!

$ vnq archive --dry-run --sources dragon,vnexpress_rss,fmarket
dragon: 1 request(s) since 2026-11-01
  GET https://api.dragoncapital.com.vn/nav/getAllLatestNav.php
vnexpress_rss: 1 request(s) since 2026-11-01
  GET https://vnexpress.net/rss/kinh-doanh.rss
fmarket: 10 request(s) since 2026-11-01
  POST https://api.fmarket.vn/res/product/get-nav-history

$ powershell -File _vnq_necro/check_ps.ps1   (parse check only, registration NOT run)
parse-ok: scripts/register_p0_task.ps1
```

## Fixture provenance and caveats for Wave 2

- `fmarket/veof_2025-10.json` — **live-captured**: VEOF rows Sep-Oct 2025 from the `_vnagent` probe
  snapshot `fm_nav.json`, wrapped as `{fund, productId, data}`. Live probe 2026-12-06 confirmed the
  quirk: one-month windows return a single far-shifted row (e.g. 2025-10 window -> 2024-10-31) while a
  wide window returns full history. Per brief, `plan()` emits monthly slices and `parse()` keeps every
  row returned (no window filtering); store PIT dedup collapses restated copies.
- `dragon/latest.json` — **live-captured, trimmed**: from `api.dragoncapital.com.vn/nav/getAllLatestNav.php`
  (DCDS/DCDE/DCBF kept; DCBA kept with empty fields to test the skip). Endpoint returns latest-only
  snapshots (dated 2026-03-24..26 at capture); the weekly archive accumulates history.
- `vnexpress_rss/kinh-doanh.rss` — **live-captured, trimmed** to channel head + first 3 items.
- `vinacapital/veof.html` — **adapted live capture** (excerpt of the real VEOF fund page around the
  NAV/Unit block). Caveat: that block is stale — `NAV/Unit as of 13/6/2022` on all three funds — and
  current values sit behind linked NAV-report documents / a JS chart feed that P0 does not parse.
  Raw HTML is still archived immutably; wiring the NAV-report documents is a Wave 2 follow-up.
- `ssc_filings/list.html` — **synthetic/representative**: `congbothongtin.ssc.gov.vn` was DNS-unreachable
  from this host, so rows follow the portal's documented table columns (observed via web search) rather
  than a captured page. Re-capture a live fixture when reachable. Date-only publish stamps are taken as
  00:00 ICT that day (`known_at` = publish stamp).

## Notes for Wave 2 lanes

- `Store.put_raw` accepts the `vnq.sources.Raw` shape duck-typed (store never imports sources);
  `archive.run` stamps `fetched_at` = injected `now` and defaults `since` = now − 35 days.
- `View.read` date filtering uses the first present of `date/nav_date/trade_date/ex_date/effective_date`;
  the tickers filter matches a `ticker` column, else `fund`. Natural keys live in
  `src/vnq/store/_internal/duck.py` (`NATURAL_KEYS`) — extend there if Wave 2 schemas differ.
- Import-linter root option `include_external_packages = true` is required for the duckdb/httpx contracts.
