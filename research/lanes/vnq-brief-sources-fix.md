# Brief: `vnq-sources-fix` — Fix Live Source Caveats (CafeF, VinaCapital, SSC)

## Goal
Resolve the 3 external source caveats left from P0/P1 in `C:\Users\tukum\Downloads\viet-stonk` so live archiving and historical 2016–2026 backfill work cleanly with real fixtures:
1. **`cafef` & `cafef_delisted`** (`src/vnq/sources/cafef.py`, `src/vnq/sources/cafef_delisted.py`): discover the working CafeF endpoint/parameters for daily OHLCV (including delisted tickers and `VNINDEX`), update `plan()`/`parse()`, and replace synthetic fixtures in `tests/golden/cafef/` and `tests/golden/cafef_delisted/` with real live-captured responses.
2. **`vinacapital`** (`src/vnq/sources/vinacapital.py`): wire current VinaCapital NAV retrieval (beyond the stale 2022 HTML block — inspect the fund pages / linked xlsx/pdf/JSON endpoints for current VEOF/VESAF/VMEEF NAVs), update `plan()`/`parse()`, and refresh `tests/golden/vinacapital/`.
3. **`ssc_filings`** (`src/vnq/sources/ssc_filings.py`): probe `congbothongtin.ssc.gov.vn` and `ssc.gov.vn` disclosure endpoints; if reachable, capture a real golden fixture in `tests/golden/ssc_filings/`. If still DNS-unreachable from this host, keep the existing parser/fixture and document the exact error.

## File Ownership (strict — `vnq-ops-drive` runs in parallel on `scripts/`)
- **You own (may edit/create):**
  - `src/vnq/sources/cafef.py`
  - `src/vnq/sources/cafef_delisted.py`
  - `src/vnq/sources/vinacapital.py`
  - `src/vnq/sources/ssc_filings.py`
  - `tests/golden/cafef/`
  - `tests/golden/cafef_delisted/`
  - `tests/golden/vinacapital/`
  - `tests/golden/ssc_filings/`
  - `tests/test_sources_p0.py`
  - `tests/test_sources_p1.py`
  - `vnq-sources-fix.md` (your concise summary)
- **Do NOT touch:** `scripts/`, `src/vnq/cli.py`, `src/vnq/store/`, `src/vnq/market/`, `src/vnq/sim/`, `src/vnq/trials.py`, `src/vnq/bench/`, `src/vnq/g0.py`, `pyproject.toml`, `docs/`, `research/`, or repo-root `trials.tsv`.

## Technical Notes & Hints
- Check existing probe scripts in `_vnagent/data/` (read-only reference — never import from `_vnagent/`!) to see how CafeF / VinaCapital URLs were previously queried.
- Remember: `httpx` is allowed ONLY in `src/vnq/sources/_http.py` (import-linter enforced!). Source modules must keep `plan()` and `parse()` pure.
- For CafeF: check `https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx?Symbol=VNM&StartDate=&EndDate=&PageIndex=1&PageSize=20` (note `cafef.vn` vs `s.cafef.vn`, exact capitalization of `Symbol`, `StartDate`, `EndDate`, `PageIndex`, `PageSize`, and `User-Agent`/`Referer` headers!). Also check `Symbol=VNINDEX` and a known delisted HOSE/HNX ticker (e.g., `FLC`, `ROS`, `HAI`, `AMD`, `KLF`).
- Every parsed row must still carry timezone-aware `known_at` and `fetched_at` (`known_at <= fetched_at`), matching the `known_at` rules in `research/2026-12-05_vnq-module-design.md` §4.

## Constraints & Checks
- Every `.py` file <= 1,000 lines.
- Run before finishing:
  - `python -m pytest tests/test_sources_p0.py tests/test_sources_p1.py tests/test_archive.py tests/test_market.py tests/test_repo_rules.py -q`
  - `lint-imports` (must exit 0: 8 kept, 0 broken)
  - `ruff check src tests` (must exit 0)
- Write a concise summary to `vnq-sources-fix.md` stating which sources now have live-captured fixtures vs any remaining upstream block.
- **Last action:** `hc send t163 "vnq-sources-fix finished: pytest and lint-imports pass, summary in vnq-sources-fix.md"`.
