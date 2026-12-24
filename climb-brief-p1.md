# Brief: honest base (Phase 1) for vnq

**Goal:** make the failing tests pass and write one backfill script. **Why:** the simulator ignores stock splits on held shares and the universe is a hindsight list, so every backtest is wrong.

Read first: `CLAUDE.md`, `tests/test_corporate_actions.py`, the last tests in `tests/test_sources_p1.py` and `tests/test_bench_g0.py`, `src/vnq/sim/_internal/engine.py`, `src/vnq/market/`, `src/vnq/sources/vndirect.py` and `vietstock.py`, `scripts/backfill_2016_2026.py`.

## Work
1. **Engine** (`sim/_internal/engine.py`). Remove the `last_adj` logic. On each day, for every held ticker and every order due or pending, get the event factor `f` between its previous bar and today from TODAY'S market view: `f = adj_factor(previous bar) / adj_factor(today bar)` (product of events with ex-date in (prev, today]).
   - `f < 0.90` or `f > 1`: shares scale by `1/f` (split or stock dividend). Pending orders scale the same way, rounded to 100-share lots.
   - `0.90 <= f < 1`: cash dividend. Credit `net_cash_dividend(shares * prev_close * (1 - f), cost_model)`. Leave a one-line comment stating this is an assumption (the source does not separate the two).
   - Band-lock reference on an ex-date is `prev_close * f`.
   - Delisting: when a held ticker has a known delisting with effective_date <= today, sell all shares at last close less a 50% haircut (module constant `DELISTING_HAIRCUT`, commented as an assumption), and record the trade row with `cost` = the haircut amount. Get it from a new `Market.delisted(on) -> set[str]`; adapters without the method mean no delistings. Pending orders for that ticker are dropped.
   - Keep the FakeMarket goldens passing unchanged.
2. **VNDirect parser**: emit `adj_factors` from steps in `adClose/close` between consecutive rows of the same ticker in one payload; factor = ratio_before / ratio_after, dated on the later row. Ignore steps under 0.3% or under four times the adClose rounding error (adClose has 3 decimals, in 1000 VND), whichever is larger. Rows without adClose give no events.
3. **`panel_market_factory(store, end)`** exported from `vnq.market`: loads `bars_daily`, `adj_factors`, `delistings` once through `store.as_of(end 15:00 ICT)` and returns a callable `view -> market` with the same public methods and identical output to `Market`, honouring `known_at <= view.t` for every row. Fund NAVs may delegate to the view. Raise ValueError if a view later than `end` is requested, or if one natural key has several `known_at` values. Use numpy arrays per ticker and `searchsorted`; speed matters: about 1,000 tickers, 2,700 days, thousands of `bars()` calls per trial. Cache the universe by month window if useful. No duckdb outside `store/_internal`.
4. **bench.blend / fund_series**: drop NAV prints that jump more than 15% and return to within 5% of the pre-jump level inside 3 observations (all prints in between go).
5. **`scripts/backfill_universe.py`**: args `--root` (default data), `--codes` (JSON list), `--since 2015-01-01`, `--workers 3`. For each code plus E1VFVN30, fetch VNDirect with `q=code:X~date:gte:A~date:lte:B`, size 3000, in ranges of at most 6 years that overlap by 20 days (the API silently caps at 3000 rows; fail loudly if a reply has 3000). Use `live_fetch`, `put_raw`, `parse`. Combine per ticker before ingest and drop duplicate events. Skip adj events for tickers that already have vietstock events (they would double count when the ex-date differs by a day). Derive `delistings` for tickers whose last bar is more than 30 calendar days before the newest bar in the fetch: effective_date = next calendar day after the last bar, known_at that day 09:00 ICT. Drop rows with known_at > fetched_at. Print counts and failures. DO NOT RUN IT against `data/`; test it on a temp root with 3 codes at most.

## Constraints
- Do not edit any existing test or golden file. Do not touch `trials.tsv`, `data/`, `docs/`, `research/`.
- Never run a strategy, `vnq trial`, `vnq g0` or `vnq report` on `data/`. Never look at any strategy result from 2025-01-01 on.
- Files under 1,000 lines; no new dependencies; no commits.

## Check (all must pass)
`python -m pytest -q` ; `lint-imports` ; `ruff check src tests scripts/backfill_universe.py`
Finish by writing `climb-p1.md`: what changed per file, assumptions, and the check output.
