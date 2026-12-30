# vnq-p3 summary — Phase P3 (store multi-source key fix + C2 + golden test)

## Files changed (owned paths only)

- `src/vnq/store/_internal/duck.py` — one line: `NATURAL_KEYS["bars_daily"]`
  `("ticker", "date")` -> `("ticker", "date", "source")`. `duck.py` already
  filters `partition_cols = [c for c in keys if c in cols]`, so fixtures
  without a `source` column are unaffected (existing store/market tests pass).
- `src/vnq/strategies/c2_mom_lowvol.py` (new) — `C2MomLowVol`, see below.
- `src/vnq/strategies/__init__.py` — registered `STRATEGIES["c2_mom_lowvol"]`
  and exported `C2MomLowVol` in `__all__`.
- `tests/test_strategies_p3.py` (new, 25 tests) — precedence regression,
  C2 behaviour, PIT, golden trial.
- `tests/golden/sim_c2_2019/` (new) — `prices.csv` (252 rows: AAA/BBB/CCC/DDD,
  business days 2019-01-02..2019-03-29, deterministic compounded paths,
  `source=vietstock`) and `expected.json` (NAV path, trades, metrics).

No forbidden files touched (`bench/`, `g0.py`, `cli.py`, `trials.py`,
`pyproject.toml`, docs/research, repo-root `trials.tsv` — none exists/was
created; all trials in tests/generate scripts used `tmp_path`).

## C2 design (`c2_mom_lowvol`)

- Monthly by default (`rebalance = "M"` instance attribute; override with
  `C2MomLowVol(rebalance="W")`). A `rebalance` param is validated but cannot
  change the simulator cadence mid-run, because the engine reads the
  strategy attribute before looping — documented in the module docstring.
- Uses only `market.universe(on, top_n)` and `market.returns(...)`.
  Never imports `vnq.store`, `vnq.sim`, `duckdb`, or `httpx` (lint-imports).
- Defaults: `top_n=50, n_hold=20, mom_window=20, skip_window=0,
  vol_window=20, vol_weight=0.5, min_history=15, max_weight=0.10,
  weighting="inverse_vol"`.
- Score = `(1-vol_weight)*momentum_rank_pct + vol_weight*lowvol_rank_pct`
  (momentum = compounded last `mom_window` returns ending `skip_window`
  days before `on`; vol = std of last `vol_window` returns). Ties break by
  momentum, then vol, then ticker. `< min_history` non-NaN returns = ineligible.
- Weighting: `"inverse_vol"` (default) or `"equal"`, normalized under the
  `max_weight` cap with redistribution to uncapped names; remainder stays
  cash when all names cap. Weights are finite, `>= 0`, `<= max_weight`,
  sum `<= 1`. Empty universe / no eligible names -> empty `pd.Series(dtype=float)`.
- Zero/NaN vol: std `< 1e-12` snaps to 0 (float-noise constant series);
  NaN vol fills with median positive vol for ranking; zero vol uses that
  median for inverse-vol weighting (no div-by-zero/inf/NaN).

## Red -> green

Written first and confirmed failing before implementing:

- `python -m pytest tests/test_strategies_p3.py -q` ->
  `ImportError: cannot import name 'C2MomLowVol'` (collection error).
- Precedence scratch check (vietstock fetched 2024-01-10 close 100 ingested
  first; vndirect fetched 2024-02-20 close 999 ingested later, same
  `(ticker, date)`): before fix `Market.bars` returned `999.0`; after fix
  `100.0` (vietstock wins by source precedence regardless of `fetched_at`).

## Tests added (`tests/test_strategies_p3.py`)

- Multi-source precedence regression (above) through real Store + Market.
- Registration (`STRATEGIES`, name, `rebalance="M"`, instance override).
- Ranking: pure momentum picks the higher-momentum name; pure low-vol picks
  the low-vol name (and pure momentum picks the opposite); a 50/50 blend
  picks the steady compounder over a high-momentum/high-vol name and a laggard.
- Respects `top_n` (universe cut), `n_hold`, `max_weight`, `min_history`,
  and `skip_window` (recent spike ignored).
- Empty universe / all-NaN history -> 100% cash (empty float Series).
- `inverse_vol` tilts to the lower-vol name; `equal` is flat; zero-vol
  weighting stays finite with sum `<= 1`.
- Invalid params raise `ValueError` (vol_weight, max_weight, weighting,
  top_n, n_hold, mom_window, skip_window, rebalance).
- PIT: wild future bars (2019-03-01..15) ingested after the fact do not
  change `target_weights(market, 2019-02-28, params)` even from a later view.
- Golden: real `vnq.trials.run(TrialConfig(strategy="c2_mom_lowvol",
  params={top_n=4, n_hold=2, mom_window=10, vol_window=10, vol_weight=0.5,
  min_history=8, max_weight=0.5, weighting="equal"}, start=2019-01-02,
  end=2019-03-29, cost="ssi"), store, trials_path=tmp_path/"trials.tsv")`
  matches checked-in `expected.json` (NAV, trades, CAGR/Sharpe/MDD/turnover),
  `touches_oos is False`, `trials.tsv` has exactly 1 data row. Sanity:
  buys AAA+BBB on 2019-02-05 (signals 2019-02-01) and rebalances slightly
  on 2019-03-05; January signal is cash (insufficient history).

## Verification (final runs)

```
$ python -m pytest tests/test_strategies_p3.py tests/test_store.py tests/test_market.py tests/test_trials_sim.py tests/test_repo_rules.py -q
61 passed in 60.86s

$ lint-imports
downward-only layers (cli -> archive -> sources/store) KEPT
duckdb only inside vnq.store._internal KEPT (1 ignored import)
httpx/requests only inside vnq.sources._http KEPT (1 ignored import)
vnq.store._internal is private to vnq.store KEPT (1 ignored import)
vnq.sources never imports vnq.store KEPT
vnq.strategies never imports vnq.store or vnq.sim KEPT
Contracts: 6 kept, 0 broken.

$ ruff check src tests
All checks passed!
```

All tests are in-sample (2019) with `tmp_path / "trials.tsv"` (DEC-007);
no OOS window was run or inspected.

## Caveats

- `params["rebalance"]` is validated but inert (see C2 design above); the
  effective override is `C2MomLowVol(rebalance=...)` on the registry instance.
- Momentum/vol use the last N *non-NaN* returns per ticker, so sparse names
  stretch further back in calendar time than dense names.
- Golden metrics describe the invented synthetic panel only; they are a
  regression fixture, not evidence about C2 performance.
