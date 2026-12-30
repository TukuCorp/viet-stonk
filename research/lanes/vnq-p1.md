# vnq-p1 summary (Wave 2 lane vnq-p1: 4 equity sources + vnq.market data spine)

Date: 2026-12-06. Brief: `vnq-brief-p1.md`. Specs implemented: `research/2026-12-05_vnq-module-design.md`
(§§2, 3.2, 3.4, 4, 5, 6, 8; D-1 raw prices + PIT `adj_factor`), DEC-005/009/016/017.
Nothing committed or pushed. No forbidden files edited (pyproject, CLAUDE.md, activeContext.md,
store, archive, cli, costs, strategies, sim, trials, bench, g0 untouched by this lane).

## Files created / changed

- `src/vnq/sources/vietstock.py` (153 lines) — Vietstock DataFeed demo history
  (`api-demo.vietstock.vn/demo/stocktradinghistory`) -> `bars_daily` (raw VND) + `adj_factors`.
  DataFeed docs define TotalAdjustRate with adjusted close = close × TotalAdjustRate (<1 after
  dividend/issue events), i.e. a cumulative-to-latest multiplier stepping UP at ex-dates;
  `parse()` converts each step to an event with factor = TAR_before / TAR_after.
  plan(): monthly slices × seed symbols (VNM, HPG, VCB, FPT, E1VFVN30).
- `src/vnq/sources/cafef.py` (147) — CafeF PriceHistory.ashx -> `bars_daily` (incl. VNINDEX).
  Array rows `[epoch_ms, open, high, low, close, volume, value]` or dict rows; prices ×1000
  (CafeF quotes 1000 VND) except VNINDEX levels. plan(): monthly × (VNINDEX, VNM, HPG, E1VFVN30).
- `src/vnq/sources/cafef_delisted.py` (87) — same payload for delisted names -> `bars_daily` +
  `delistings` (when effective date is in meta/payload). Seed: BCG, TCD, ROS (all HOSE).
- `src/vnq/sources/vndirect.py` (92) — VNDirect finfo `stock_prices` (adapted from
  `_vnalpha/liquidity_pull.py`) -> `bars_daily`; plan() = weekday dates × HOSE/HNX/UPCOM sweep;
  finfo prices scaled ×1000 (1000-VND quotes, verified live), nmValue kept as VND; raw fields
  only (ad* ignored per D-1).
- `src/vnq/sources/_helpers.py` — extended with `bars_frame`/`adj_frame`/`delistings_frame`
  (known_at: bars trade-date 15:00 ICT, adj ex-date 09:00 ICT, listings/delistings effective
  date 00:00 ICT), `month_slices`, `normalize_exchange`. `src/vnq/sources/__init__.py` registers
  all 4 in `SOURCES` (9 total).
- `src/vnq/market/__init__.py` (166) — `Market(view)` with `bars`/`returns`/`universe`/`series`
  per the brief's exact column contract (`date, ticker, open, high, low, close, volume,
  value_vnd, adj_factor, exchange, band_limit`; HOSE 0.07 / HNX 0.10 / UPCoM 0.15).
- `src/vnq/market/_internal/precedence.py` (46) — DEC-005 ranking
  vietstock > cafef_delisted > cafef > vndirect, `resolve_precedence`, band limits.
- `src/vnq/market/_internal/adjust.py` (69) — PIT `adj_factor`: product of event factors with
  ex_date > bar date over events known at `view.t` (View-filtered); default 1.0.
- `src/vnq/market/_internal/universe.py` (78) — mean daily traded value over
  `(on - lookback_days, on]`, HOSE/HNX only, VNINDEX excluded, delisted excluded once
  effective_date <= on, ties by ticker.
- Tests: `tests/test_sources_p1.py` (11 tests), `tests/test_market.py` (11 tests); golden
  fixtures under `tests/golden/{vietstock,cafef,cafef_delisted,vndirect}/` (below).
  Largest new file: 225 lines (`tests/test_market.py`); all `.py` <= 1,000 lines.

## Verification (exact commands and output)

Red first (tests written before implementation; output in `_vnq_necro/red_p1.txt`):
`python -m pytest tests/test_sources_p1.py tests/test_market.py -q` → EXIT=2,
`ImportError: cannot import name 'Market' from 'vnq.market'`.

Final:

```
$ python -m pytest tests/test_repo_rules.py tests/test_store.py tests/test_sources_p0.py tests/test_sources_p1.py tests/test_market.py -q
..............................................                           [100%]
46 passed in 4.88s
(PYTEST_EXIT=0)

$ lint-imports
Analyzed 57 files, 153 dependencies.
downward-only layers (cli -> archive -> sources/store) KEPT
duckdb only inside vnq.store._internal KEPT (1 ignored import)
httpx/requests only inside vnq.sources._http KEPT (1 ignored import)
vnq.store._internal is private to vnq.store KEPT (1 ignored import)
vnq.sources never imports vnq.store KEPT
vnq.strategies never imports vnq.store or vnq.sim KEPT
Contracts: 6 kept, 0 broken.
(exit 0)

$ ruff check src/vnq/sources src/vnq/market tests/test_sources_p1.py tests/test_market.py
All checks passed!
(RUFF_EXIT=0)

$ python -m pytest -q          # whole suite incl. parallel vnq-p2 lane tests now present
98 passed in 17.30s

$ vnq archive --dry-run        # plan counts only, no network
vietstock: 10 request(s) since 2026-11-01
cafef: 8 request(s) since 2026-11-01
cafef_delisted: 6 request(s) since 2026-11-01
vndirect: 75 request(s) since 2026-11-01
```

Market behavior proven by `tests/test_market.py`: overlapping vietstock beats vndirect
(999-close copy loses); SPL 2:1 split keeps raw closes `[100, 100, 50, 51]` with
adj_factor `[0.5, 0.5, 1, 1]`, ex-date return ≈ 0 (not -50%), and a view at 2024-01-03 16:00
sees adj_factor 1.0 (split knowable only from ex-date 09:00); universe includes DEL on
2024-01-15 and excludes it on 2024-02-15, excludes UPCoM/VNINDEX despite huge seeded values;
`series("E1VFVN30")` = close × PIT adj (99/99/99), `series("VNINDEX")` present-case and
E1VFVN30-proxy fallback case both tested, `series("VEOF")` respects NAV known_at PIT.

## Fixture provenance

- `vietstock/vnm_2019-06.json`, `vietstock/vnm_2016-01.json` — **live-captured 2026-12-06**
  from the DataFeed demo endpoint (VNM 2019-06-03..07 contains the real TotalAdjustRate step
  0.547408 -> 0.553868 at ex-date 2019-06-05; 2016 window TAR-constant, no events).
- `vndirect/2025-10-31_hose.json` — **live-captured 2026-12-06** (`date:2025-10-31~floor:HOSE`,
  size=3: VCA/NHH/DRH). Confirms finfo field names and the 1000-VND price scale.
- `cafef/vnm_2016-01.json`, `cafef/vnindex_2016-01.json`, `cafef_delisted/bcg_2026-07.json` —
  **representative/synthetic**: `s.cafef.vn/.../PriceHistory.ashx` answered
  `{"Success": false, "Message": "symbol is null or empty"}` for every variant probed
  2026-12-06 (Symbol/symbol, ISO and DD/MM/YYYY dates, ±Referer; cafef.vn host 404), so no live
  payload could be captured. Arrays follow the endpoint's documented shape with CafeF's
  1000-VND convention; BCG rows are illustrative Jul-2026 bars before its real HOSE forced
  delisting effective 2026-07-15 (CafeF, 2026-07-10; TCD same date). Re-capture live fixtures
  when the endpoint's current parameters are known.

## Caveats for later waves

- **Store dedup vs precedence:** `bars_daily` natural key is `(ticker, date)` (store-owned, out
  of this lane's edit scope), so the store collapses overlapping source bars to the latest
  `known_at`/`fetched_at` version before Market sees them. `resolve_precedence` is the
  authoritative ranking whenever candidates coexist (unit-tested directly), and Market tests
  seed vietstock with later `fetched_at` so the surviving row is the vietstock one. Root-cause
  follow-up (store lane): add `source` to the `bars_daily` natural key so precedence is
  enforced end-to-end regardless of fetch timestamps (archive stamps one `now` per run).
- **plan() seed universes:** equity plans enumerate documented seed symbol lists (P0 pattern),
  not the full listing; the bulk 2016-2024 backfill should drive `plan()` from a listings
  source. `parse()` itself is symbol-agnostic.
- **CafeF endpoint** needs its current request parameters rediscovered (see provenance above);
  until then cafef/cafef_delisted live fetches will ingest zero rows rather than fail.
