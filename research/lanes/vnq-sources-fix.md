# vnq-sources-fix — live source caveats resolved (2026-12-06)

## cafef — LIVE-CAPTURED ✅
- Working endpoint: `https://cafef.vn/du-lieu/Ajax/PageNew/DataHistory/PriceHistory.ashx`
  (the old `s.cafef.vn` host answers `{"Success": false, "Message": "symbol is null or empty"}`).
- Parameters: `Symbol`, `StartDate`, `EndDate` in **US `MM/DD/YYYY`** (ISO dates are silently
  ignored), `PageIndex=1`, `PageSize=30` (server cap; monthly slices fit one page). No
  Referer/header beyond UA needed.
- Payload: nested `Data.Data[]` dict rows — `Ngay` DD/MM/YYYY, `Gia*` prices in 1000 VND,
  `KhoiLuongKhopLenh` matched volume, `GiaTriKhopLenh` matched value in **billion VND** (×1e9).
  `parse()` now reads both (plus keeps the legacy array shape); day-first date parsing fixed.
- Fixtures replaced with real captures: `tests/golden/cafef/vnm_2016-01.json` (20 rows),
  `tests/golden/cafef/vnindex_2016-01.json` (20 rows, unscaled). `known_at` = trade date 15:00 ICT.

## cafef_delisted — LIVE-CAPTURED ✅
- Same endpoint/parameters via shared `URL`/`PAGE_SIZE` from `cafef.py`; seed stays {BCG, TCD, ROS}.
- Real captures: `bcg_2026-07.json` (6 rows, flat 2500 VND suspended tail) and new
  `ros_2022-01.json` (19 rows — ROS final-month history that the no-date query returns as 0).
- Hint tickers probed with date-filtered queries: AMD Jan-2022 returns 19 rows (works, not added
  to seed); FLC / HAI / KLF returned 0 rows in sampled Jan-2020/Jan-2022/Jul-2026 windows.

## vinacapital — LIVE-CAPTURED ✅ (via daily XLSX, stale HTML block dropped)
- Fund pages still show a stale `NAV/Unit as of 13/6/2022` block (VMEEF's copy repeats VESAF
  values from before VMEEF existed) — `parse()` now ingests **nothing** from HTML; pages are
  still planned so raw HTML archives as discovery evidence.
- Current NAVs are in the linked **daily NAV report XLSX** files: header `As at <date>`, row 1.3
  `per Fund Certificate` = NAV/unit. `plan()` emits deterministic filing URLs
  (filing = nav+1 day; VEOF `BC_Ngay_Ky-so`, VESAF/VMEEF `BC_Daily`) for nav dates in
  [since, now−1d] plus the 3 pages. Publication days are irregular (no Saturday files in
  Oct/Nov 2026 samples; Sundays exist; Fri 2026-11-27 missing) — non-publication candidates
  404 live and the archiver isolates per-request failures. Weekly `BC_Tuan` files are avoided
  (their row 1.3 has a different meaning — verified live).
- Parser uses stdlib zip/XML only (no new dependency; `openpyxl` is not in `pyproject.toml`).
- Fixtures: real `veof/vesaf/vmeef.html` + `veof/vesaf/vmeef_2026-12-03.xlsx`
  (as at 2026-12-03, filed 2026-12-04): VEOF 30567.22, VESAF 29217.75, VMEEF 14199.08;
  known_at = 2026-12-04 09:00 ICT.

## ssc_filings — STILL BLOCKED UPSTREAM ⚠️ (parser/fixture kept, per brief)
- `congbothongtin.ssc.gov.vn` DNS-unreachable from this host: `socket.getaddrinfo` and urllib
  (http+https) fail with `gaierror [Errno 11001] getaddrinfo failed`.
- `ssc.gov.vn`/`www.ssc.gov.vn` resolve (103.3.252.109) but serve only the ADF WebCenter JS
  shell (`/webcenter/portal/ubck`, ~6.7 KB) with no disclosure table to capture.
- Existing parser/fixture/test unchanged; exact error recorded in `ssc_filings.py` docstring.
  Re-capture when the disclosure host resolves.

## Checks (2026-12-06)
- `python -m pytest tests/test_sources_p0.py tests/test_sources_p1.py tests/test_archive.py tests/test_market.py tests/test_repo_rules.py -q` → **41 passed**
- Full suite `python -m pytest -q` → **154 passed** (red first: 8 new/updated tests failed before fixes)
- `lint-imports` → **8 kept, 0 broken**, exit 0 · `ruff check src tests` → all checks passed, exit 0
- Live end-to-end spot-check (plan → `live_fetch` → parse): cafef VNM Jan-2016 = 20 rows,
  first close 126000 VND / value 59.38e9; vinacapital VEOF as-at 2026-12-03 = 30567.22.
- All edited `.py` files ≤ 235 lines (cap 1000). Only brief-owned files touched.
