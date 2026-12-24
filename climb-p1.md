# climb-p1 summary: honest base (Phase 1) for vnq

Date: 2026-12-24. Brief: `climb-brief-p1.md`. Nothing committed. No existing test,
golden file, `trials.tsv`, `data/`, `docs/`, or `research/` was edited (the two
tracked test files and new test/golden were already present as brief fixtures).
No strategy/trial/g0/report was run on `data/`.

## What changed per file

- `src/vnq/sim/_internal/engine.py` (556 lines)
  - Removed the `last_adj` logic. On each day, for held tickers and every due /
    pending-order ticker, the engine reads today's PIT view in one window query
    (`_window_bars`) and computes `f = adj_factor(previous bar) / adj_factor(today bar)`
    (product of events with ex-date in `(prev, today]`).
  - `f < 0.90` or `f > 1`: held shares scale by `1/f`; due and pending orders scale
    by `1/f` and are rounded to 100-share lots with `round_lot`.
  - `0.90 <= f < 1`: credits `net_cash_dividend(shares * prev_close * (1 - f), cost_model)`.
  - Band-lock reference on an ex-date uses `prev_close * f`.
  - Known delistings (`Market.delisted(on)`): held shares are closed at last close
    less `DELISTING_HAIRCUT` (`0.5`, module constant); the trade row is recorded with
    `cost` = haircut amount, and pending/due orders for that ticker are dropped.
    Adapters without a `delisted` method mean no delistings.
  - FakeMarket goldens remain unchanged and passing.
- `src/vnq/market/__init__.py` (227 lines)
  - Added `Market.delisted(on) -> set[str]` (PIT read of `delistings`, effective_date <= on).
  - Exported `panel_market_factory(store, end)`: validates stale/restated keys at
    creation and rejects a view later than `end` 15:00 ICT at call time.
- `src/vnq/market/_internal/panel.py` (new, 454 lines)
  - `PanelData` loads `bars_daily`, `adj_factors`, `delistings` once through
    `store.as_of(end 15:00 ICT)` into per-ticker numpy arrays (`searchsorted` date
    slicing, PIT `known_at <= view.t` filtering, lazy precedence resolution for
    duplicate dates, cached universe per query).
  - `PanelMarket` implements the same public methods/columns as `Market`:
    `bars`, `returns`, `universe`, `series`, `delisted`; fund NAVs delegate to the view.
- `src/vnq/store/__init__.py` (184 lines) + `src/vnq/store/_internal/duck.py` (130 lines)
  - Added `View.read_all(table)` / `query_read(..., all_versions=True)` so
    `panel_market_factory` can detect that one natural key has several `known_at`
    versions and raise `ValueError` instead of silently serving a non-PIT snapshot.
- `src/vnq/sources/vndirect.py` (145 lines)
  - Emits `adj_factors` from `adClose/close` steps between consecutive rows of the
    same ticker in one payload: `factor = ratio_before / ratio_after`, dated on the
    later row, `known_at` ex-date 09:00 ICT, source `vndirect`.
  - Ignores steps under `max(0.3%, 4 * adClose rounding error)`; rows without
    `adClose` emit no events.
- `src/vnq/bench/__init__.py` (481 lines)
  - `_clean_series` now applies `_drop_reverting_misprints` for `blend` and
    `fund_series`: prints jumping >15% that return to within 5% of the pre-jump
    level within the next 3 observations are dropped, together with all prints
    between the jump and the returning print.
- `scripts/backfill_universe.py` (new, 323 lines)
  - CLI args `--root` (default `data`), `--codes` (JSON list), `--since`
    (default `2015-01-01`), `--workers 3`. Adds `E1VFVN30` to the requested codes.
  - Fetches VNDirect `q=code:X~date:gte:A~date:lte:B` with `size=3000` in ranges of
    at most 6 calendar years overlapping by 20 days, using `live_fetch`, `put_raw`,
    `parse`; a reply with >=3000 rows raises `CappedReplyError` (loud failure; the
    ticker's partial data is not ingested).
  - Combines per ticker before ingest, dedups bars on `(ticker, date, source)` and
    events on `(ticker, ex_date)`, skips `adj_factors` for tickers that already have
    Vietstock events, derives delistings (>30 calendar days before the fetch's newest
    bar; effective_date = next calendar day; known_at that day 09:00 ICT), drops rows
    with `known_at > fetched_at`, and prints counts/failures.
- `pyproject.toml`
  - Added import-linter ignore entries for the new `vnq.market._internal.panel`
    module and its internal helper imports.

## Assumptions recorded in code

- `0.90 <= f < 1` is treated as a cash dividend because the source does not separate
  cash from stock dividends (one-line comment in `engine.py`).
- Delisting exit recovers only `1 - DELISTING_HAIRCUT` (50%) of the last close; the
  haircut is booked as the trade `cost` (comments in `engine.py`).
- VNDirect `adClose` has 3 decimals in 1000 VND, so relative rounding error is
  `0.0005/adClose`; the step threshold is `max(0.003, 4 * (0.0005/adClose_cur +
  0.0005/adClose_prev))`. A row without `adClose` breaks the consecutive-row chain.
- Panel snapshot duplicate detection raises at factory creation (load-time) when a
  table natural key has >1 `known_at`; a view after `end` 15:00 ICT raises at call.
- Backfill range end defaults to the current ICT date; capped replies are hard errors
  (non-zero / exception), ordinary fetch failures are isolated per ticker and printed.
- NAV misprint recovery is checked within the next 3 observations after the jump
  print; the returning print is kept, jump/intermediate prints are dropped.

## Check output

```
$ python -m pytest -q
287 passed in 347.16s (0:05:47)
EXIT=0

$ lint-imports
Analyzed 98 files, 358 dependencies.
downward-only layers (cli -> archive -> sources/store) KEPT
duckdb only inside vnq.store._internal KEPT (1 ignored import)
httpx/requests only inside vnq.sources._http KEPT (1 ignored import)
vnq.store._internal is private to vnq.store KEPT (1 ignored import)
vnq.sources never imports vnq.store KEPT
vnq.strategies never imports vnq.store or vnq.sim KEPT
vnq.sim._internal is private (only vnq.trials may invoke engine) KEPT (2 ignored imports)
vnq.market._internal is private to vnq.market KEPT (6 ignored imports)
Contracts: 8 kept, 0 broken.

$ ruff check src tests scripts/backfill_universe.py
All checks passed!
```

Backfill script was exercised only on a temp store with 3 codes (`AAA`, `BBB`,
`DEL`) plus `E1VFVN30` using a monkeypatched `live_fetch`: bars/events/delisting
counts printed, Vietstock-event ticker skipped for `adj_factors`, `DEL` derived
effective `2020-05-01` 09:00 ICT, and a synthetic 3000-row reply raised
`CappedReplyError`. `data/` was not touched.
