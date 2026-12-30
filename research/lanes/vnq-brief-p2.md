# Brief vnq-p2: Build `vnq` Phase P2 (`costs`, `strategies` protocol, `sim` VN friction engine, `trials`)

Folder: `C:/Users/tukum/Downloads/viet-stonk`. Output summary file: `vnq-p2.md`. Throwaway files go in `_vnq_necro/`. Today is 2026-12-06 (Asia/Ho_Chi_Minh).

Context: Wave 1 (`vnq-p0`) built `pyproject.toml`, `import-linter` contracts, `vnq.store` (PIT DuckDB/Parquet), the 5 P0 sources, `vnq.archive`, and `vnq.cli` (27 tests pass, 6/6 import-linter contracts kept). You are Wave 2 lane `vnq-p2`. A parallel lane (`vnq-p1`) is simultaneously building equity sources and `src/vnq/market/`.

Primary specs (READ FIRST):
- `research/2026-12-05_vnq-module-design.md` (§§1, 2, 3.5, 3.6, 3.7, 5, 6, 8 — especially I2, I3, D-3, D-4, D-5)
- `research/2026-12-05_vn-quant-system-brainstorm.md` (DEC-006, DEC-007, DEC-008, DEC-013, DEC-016, DEC-018, CON-001)
- `vnq-p0.md` (Python environment and `vnq.store` details)

Out of scope (DO NOT EDIT — owned by `vnq-p1` or already done by `vnq-p0`):
- Do NOT edit `pyproject.toml`, `CLAUDE.md`, `activeContext.md`, `src/vnq/store/`, `src/vnq/sources/`, `src/vnq/market/`, `src/vnq/archive.py`, `src/vnq/cli.py`, `src/vnq/bench/`, `src/vnq/g0.py`
- Do NOT run `git commit` or `git push`.

Decided (do not re-open):
- I2 (`vnq.sim`): `src/vnq/sim/__init__.py` exports NOTHING public (D-3). The engine lives in `src/vnq/sim/_internal/`. Only `vnq.trials` calls it.
- I3 (`vnq.trials`): `trials.run()` is the ONLY public way to run a simulation, and it ALWAYS appends a row to `trials.tsv` before returning (no opt-out).
- D-4 (`vnq.strategies`): Strategies receive a `Market`, never `Store` or `View`, and return target weights (`pd.Series`, long-only, sum <= 1.0, remainder is cash), never orders.
- DEC-013 (`vnq.costs`): Presets in `COSTS`:
  - `"ssi"` (G0 gate): 0.15% commission per side + 0.10% sale tax (0.40% round-trip before slippage) + 5% cash dividend tax
  - `"tcbs"`: 0.03% commission per side + 0.10% sale tax (0.16% round-trip before slippage) + 5% cash dividend tax
  - `"retail"`: 0.25% commission per side + 0.10% sale tax (0.60% round-trip before slippage) + 5% cash dividend tax
- DEC-018: Slippage is half-spread by ADTV bucket with a 10% ADTV participation cap per order (log assumption in config/docstring).
- D-5: `trials.tsv` includes `touches_oos` (`end >= 2025-01-01`) as a warning flag, not a hard block.
- Every `.py` file <= 1,000 lines.

Shared `Market` interface contract (implemented in parallel by `vnq-p1` in `src/vnq/market/__init__.py`):
- `Market(view: View)`
- `bars(tickers, start, end) -> pd.DataFrame` with columns `["date", "ticker", "open", "high", "low", "close", "volume", "value_vnd", "adj_factor", "exchange", "band_limit"]`
- `returns(tickers, start, end) -> pd.DataFrame`
- `universe(on, top_n) -> list[str]`
- `series(name, start, end) -> pd.Series`
Important for parallel execution: in `vnq.sim._internal.engine` / `vnq.trials`, accept an optional `market_factory=None` (defaulting to lazy `from vnq.market import Market` when called) so your unit and golden tests can pass a minimal `Market` adapter built on a `tmp_path` `Store` without colliding with `vnq-p1` while it writes `src/vnq/market/`.

## Task

1. **`src/vnq/costs.py`**
   - Frozen dataclass `CostModel(name: str, buy_comm: float, sell_comm: float, sale_tax: float, div_tax: float)`.
   - `COSTS: dict[str, CostModel]` with `"ssi"`, `"tcbs"`, `"retail"`.

2. **`src/vnq/strategies/__init__.py` (+ minimal C1 reference strategy stub for P2 golden test)**
   - `Strategy` Protocol: `name: str`, `rebalance: Literal["W", "M"]`, `target_weights(self, market, on: date, params: Mapping) -> pd.Series`.
   - `STRATEGIES: dict[str, Strategy]` registry.
   - Include a clean `c1_etf_trend.py` (minimal deterministic VN30 ETF + cash moving-average trend filter) registered in `STRATEGIES` so `trials.run` has a real end-to-end golden test on a frozen 2019 slice. Remember: `vnq.strategies` must NEVER import `vnq.store` or `vnq.sim` (enforced by `import-linter`).

3. **`src/vnq/sim/` (owns I2; `src/vnq/sim/__init__.py` exports NOTHING public)**
   - `src/vnq/sim/_internal/frictions.py` — pure functions (unit-tested in `tests/test_frictions.py`):
     - `round_lot(shares: float, lot_size: int = 100) -> int` (floor toward zero to 100-share lots)
     - `band_bounds(ref_price: float, exchange: str) -> tuple[float, float]` (HOSE ±7%, HNX ±10%, UPCoM ±15%)
     - `is_locked_limit(bar_open: float, bar_high: float, bar_low: float, bar_close: float, ref_price: float, exchange: str, side: Literal["buy", "sell"]) -> bool` (locked ceiling blocks buys; locked floor blocks sells)
     - `half_spread_bps(adtv_vnd: float) -> float` (ADTV-bucketed half-spread slippage, DEC-018)
     - `cap_participation(shares: int, adtv_shares: float, cap: float = 0.10, lot_size: int = 100) -> int` (10% ADTV cap, rounded down to 100-share lots)
     - `trade_cost(notional: float, side: Literal["buy", "sell"], cost: CostModel, half_spread: float) -> float` (commission + slippage + 0.1% sale tax on sells)
     - `net_cash_dividend(gross_vnd: float, cost: CostModel) -> float` (applies 5% dividend tax)
     - `settlement_date(signal_date: date, trading_days: Sequence[date]) -> date | None` (T+2 trading day)
   - `src/vnq/sim/_internal/engine.py`:
     - `SimResult` dataclass (`nav: pd.Series`, `trades: pd.DataFrame`, `turnover: float`, `cagr: float`, `sharpe: float`, `mdd: float`).
     - `simulate(strategy, params, start, end, cost, store, *, initial_cash=1_000_000_000.0, market_factory=None) -> SimResult`:
       - Validates strategy target weights (no negative weights, sum <= 1.0 + 1e-9; raises `ValueError` on violation).
       - Builds rebalance calendar (`W` or `M`), calls `strategy.target_weights(market_at_T, T, params)` where `market_at_T` uses `store.as_of(T 15:00 ICT)` (enforcing I1).
       - Sizes orders in 100-share lots from raw prices, fills on T+2 afternoon session, skips fills when locked at price limit, applies 10% ADTV cap, half-spread slippage, commissions, 0.1% sale tax, and 5% cash dividend tax.
       - Computes daily NAV series, CAGR, annualized Sharpe (0% rf), max drawdown (MDD), and annualized turnover.

4. **`src/vnq/trials.py` (owns I3)**
   - `@dataclass(frozen=True) class TrialConfig`: `strategy: str`, `params: Mapping[str, Any]`, `start: date`, `end: date`, `cost: str = "ssi"`.
   - `@dataclass(frozen=True) class TrialResult`: `config: TrialConfig`, `config_hash: str`, `nav: pd.Series`, `trades: pd.DataFrame`, `cagr: float`, `sharpe: float`, `mdd: float`, `turnover: float`, `touches_oos: bool`.
   - `run(config: TrialConfig, store: Store, *, trials_path: Path = Path("trials.tsv"), market_factory=None) -> TrialResult`:
     - Runs `sim._internal.engine.simulate(...)`, appends one row to `trials_path` (creating header if new) BEFORE returning.
     - Exact TSV columns: `ts, git_sha, dirty, config_hash, strategy, params_json, start, end, cost, cagr, sharpe, mdd, turnover, touches_oos`.
     - `touches_oos = config.end >= date(2025, 1, 1)`.
   - `history(trials_path: Path = Path("trials.tsv")) -> pd.DataFrame`.

5. **Tests (red/green)**
   - `tests/test_frictions.py`: thorough unit tests for every pure function in `sim/_internal/frictions.py` (100-share lots, HOSE/HNX/UPCoM bands, locked ceiling/floor no-fill, T+2 settlement, 10% ADTV cap, SSI/TCBS/retail costs, 5% dividend tax).
   - `tests/test_trials_sim.py`:
     - Golden test: C1 on a frozen 2019 price slice (checked-in fixture JSON/CSV under `tests/golden/sim_c1_2019/`) -> deterministic NAV path, trades, and metrics.
     - Negative weight rejection test (long-only enforced).
     - Append-only `trials.tsv` test (running two trials grows rows from 1 to 2 without mutating row 1).
     - `touches_oos` flag test (`end=2024-12-31` -> `False`; `end=2025-01-02` -> `True`).

## Hard rules
1. Red/green: write `tests/test_frictions.py` and `tests/test_trials_sim.py` first, then implement until green.
2. Every `.py` file <= 1,000 lines. UTF-8 everywhere.
3. Run `python -m pytest tests/test_repo_rules.py tests/test_frictions.py tests/test_trials_sim.py -q`, `lint-imports`, and `ruff check src/vnq/costs.py src/vnq/strategies src/vnq/sim src/vnq/trials.py tests/test_frictions.py tests/test_trials_sim.py`.
4. Never commit or push.

## Done when
- All `test_frictions.py`, `test_trials_sim.py`, and `test_repo_rules.py` tests pass with 0 failures.
- `lint-imports` exits 0.
- `vnq-p2.md` is written with files created and exact command output.

## Last action (mandatory)
When finished, as your very last action run:
hc send t163 "vnq-p2 finished: pytest and lint-imports pass, summary in vnq-p2.md"
(If partial or blocked, send `hc send t163 "vnq-p2 finished: partial, see vnq-p2.md"`.)
