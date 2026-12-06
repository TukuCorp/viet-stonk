---
title: "vnq module design: deep modules and seams for P0–P4"
date: "2026-12-05"
type: "design"
inputs: "research/2026-12-05_vn-quant-system-brainstorm.md (DEC-001..018), research/2026-12-04_vn-agentic-beat-funds.md §§4–6"
---

# vnq module design (P0–P4)

The readers are Codex/agy, which write the code (DEC-014), and Claude, which reviews against this doc. Each agent sees only the files it has open. So each module below is shaped so that a change that looks right from inside one file is also right for the whole system. The rules are enforced by import contracts and tests, not by this prose.

## 1. The three invariants that a silent bug would turn into a fake G0 pass

| # | Invariant | Owner module | Enforced by |
|---|---|---|---|
| I1 | No read sees data unknowable at time *t* | `vnq.store` (`View`) | Architecture: `View.as_of(t)` is the only read path, and DuckDB is importable only inside `store/_internal` |
| I2 | Fills obey VN rules: T+2 afternoon, bands, locked-limit no-fill, 100-share lots, sale tax and dividend tax | `vnq.sim` | Architecture: the engine sits in `sim/_internal`, and strategies return weights, never orders |
| I3 | Every backtest counts as a trial | `vnq.trials` | Architecture: `trials.run()` is the only public way to simulate, and it writes the log before it returns |

Everything else is ordinary code.

## 2. Module map

```mermaid
flowchart TD
  CLI[vnq.cli] --> ARC[vnq.archive]
  CLI --> TR[vnq.trials]
  CLI --> G0[vnq.g0]
  ARC --> SRC[vnq.sources]
  ARC --> ST[(vnq.store)]
  TR --> SIM[vnq.sim]
  TR --> STRAT[vnq.strategies]
  SIM --> MK[vnq.market]
  STRAT --> MK
  G0 --> BENCH[vnq.bench]
  G0 --> TR
  BENCH --> MK
  MK --> ST
```

Allowed imports point down the arrows only. Sources never import store (archive moves their output), and strategies never import store or sim.

```
src/vnq/
  store/        __init__: Store, View, TABLES     _internal/: duckdb, parquet, schema checks
  sources/      __init__: SOURCES, Source, Raw    _http.py; one file per source
  archive.py    run(store, sources, now)
  market/       __init__: Market                  _internal/: adjust, precedence, universe
  strategies/   __init__: STRATEGIES, Strategy    c1_etf_trend.py, c2_mom_lowvol.py
  sim/          __init__: (nothing public)        _internal/: engine, frictions, costs
  costs.py      COSTS: dict[str, CostModel]       ssi (gate), tcbs, retail
  trials.py     run(config) -> TrialResult; history()
  bench/        __init__: blend, random_control
  g0.py         verdict(...) -> Verdict
  cli.py        vnq archive | vnq trial | vnq g0
```

## 3. Module interfaces

### 3.1 `vnq.store`: the point-in-time store (owns I1)

```python
class Store:
    def __init__(self, root: Path): ...
    def put_raw(self, raw: Raw) -> RawRef            # immutable, content-hashed; repeat put is a no-op
    def ingest(self, table: TableName, rows: pd.DataFrame, src: RawRef) -> int
    def as_of(self, t: datetime) -> View

class View:                                        # read-only; t is fixed at creation
    t: datetime
    def read(self, table: TableName, *, tickers=None, start=None, end=None) -> pd.DataFrame
```

- **Interface facts:** every row carries `known_at` (when it could first have been known) and `fetched_at` (audit). `ingest` rejects any row without `known_at`, any row whose `known_at` is later than its `fetched_at`, and any table not in `TABLES`. `View.read` returns only rows where `known_at <= t`, and returns the latest version of a restated row as of *t*. That is how restated fundamentals and NAV corrections stay honest.
- **Backfill rule:** 2016 bars fetched in 2026 get `known_at` = the session close on that date, not the fetch time. Each parser states its own `known_at` rule, listed in section 4.
- **Why deep:** PIT filtering, versioning, schema validation, Parquet partitioning and the DuckDB SQL all sit behind two read methods.
- **Seam:** none. DuckDB is local-substitutable, so tests use a `tmp_path` store. There is no port and no fake.
- **Tests:** go through the interface only. Ingest a restated row and check `as_of` before and after the restatement. Rejected rows raise errors that name the missing field.

### 3.2 `vnq.sources`: external data, with a real seam (two adapters)

```python
class Source(Protocol):
    name: str
    def plan(self, since: date, now: datetime) -> list[Request]       # pure
    def parse(self, raw: Raw) -> dict[TableName, pd.DataFrame]         # pure; sets known_at

SOURCES: tuple[Source, ...]   # the one registry: vietstock, cafef, cafef_delisted, vndirect,
                              # fmarket, vinacapital, dragon, vnexpress_rss, ssc_filings
```

- **The seam is HTTP**, and it lives in one place: `sources/_http.py` handles rate limits, retries, headers and timeouts. It has two adapters. The live one fetches over the network. The recorded one serves checked-in raw fixtures from `tests/golden/<source>/`. Nothing else may import `httpx` or `requests`.
- **Why `plan`/`parse` and not `fetch()`:** both stay pure, so each source is golden-testable with no network. Each edge-case bug adds a raw fixture plus its expected Parquet output (DEC-016). Existing probe code ports straight in: `_vnagent/data/fm_nav*.py` becomes `fmarket`, and `_vnalpha/liquidity_pull.py` becomes `vndirect`.
- **Fmarket quirk** (from the brief): the date window shifts with `toDate`, so `plan()` emits monthly slices and the archive keeps every slice.

### 3.3 `vnq.archive`: P0

```python
def run(store: Store, sources: Sequence[Source], now: datetime, fetch=live_fetch) -> ArchiveReport
```

`run` does plan, fetch, `put_raw`, parse and `ingest` for each source. One source failing doesn't stop the others. The report lists the rows added per source and the failures. The clock and the fetch function are injected, so the full P0 job runs in a test against recorded fixtures. Windows Task Scheduler calls `vnq archive`, and the backup zip to Drive (Q-002) is the CLI's last step.

### 3.4 `vnq.market`: the one place market rules live

```python
class Market:
    def __init__(self, view: View): ...
    def bars(self, tickers, start, end) -> pd.DataFrame     # raw OHLCV + adj_factor + exchange + band_limit
    def returns(self, tickers, start, end) -> pd.DataFrame  # total return, from adj_factor
    def universe(self, on: date, top_n: int) -> list[str]   # ADTV-ranked, delisted included
    def series(self, name: SeriesName, start, end) -> pd.Series  # E1VFVN30, VNINDEX, fund NAVs
```

- **Hidden inside:** source precedence (Vietstock, then CafeF delisted, then VNDirect as a check, DEC-005), stitching delisted names, corporate-action factors, the ADTV window, and the VN-Index rebuild with the ETF as a proxy if it fails (DEC-017).
- **Raw prices and factors, not back-adjusted prices.** Bands, lot cost and locked-limit detection need the price that actually traded, and a back-adjusted series uses split factors that are only known later. So `bars` returns raw prices plus an `adj_factor` known as of the view, and `returns` derives total return from them. This is the design's main correction to the brief's "Vietstock adjusted OHLCV": store Vietstock's TotalAdjustRate as factors keyed by ex-date.
- **Constraint test:** a strategy never touches a table. If price logic were written twice (one copy in C2, one in the benchmark), the copies would drift apart.

### 3.5 `vnq.strategies`: weights, never orders

```python
class Strategy(Protocol):
    name: str
    rebalance: Literal["W", "M"]
    def target_weights(self, market: Market, on: date, params: Mapping) -> pd.Series  # sums to <= 1; rest is cash

STRATEGIES = {"c1_etf_trend": ..., "c2_mom_lowvol": ...}
```

The sim hands each strategy a `Market` built on `store.as_of(signal close of T)`, so a strategy can't see the future even if it tries (I1). Returning weights rather than orders means it can't skip lots, bands or T+2 (I2). Long-only is in the type, because negative weights fail validation in the sim.

### 3.6 `vnq.sim`: the friction engine (owns I2; nothing public)

Its only public caller is `trials.run`. Internally:

- the rebalance calendar, then `target_weights` at the close of T
- orders sized in 100-share lots from raw prices
- fills in the T+2 afternoon session; no fill when the price is locked at the band (HOSE ±7%, HNX ±10%, UPCoM ±15%)
- a participation cap of 10% of ADTV per order and half-spread slippage by ADTV bucket (DEC-018)
- commission and the 0.1% sale tax from a `CostModel`, and 5% tax on cash dividends
- output: a daily NAV path, trades and turnover

`CostModel` is a value, not a seam. The presets in `costs.py` are the single list, and G0 always uses `COSTS["ssi"]` (DEC-013). The internal seam is `frictions.py`, a set of pure functions with unit tests on every rule. They are the only unit tests in the codebase (DEC-016).

### 3.7 `vnq.trials`: the only way to run a backtest (owns I3)

```python
@dataclass(frozen=True)
class TrialConfig:
    strategy: str; params: Mapping; start: date; end: date; cost: str = "ssi"

def run(config: TrialConfig, store: Store) -> TrialResult   # simulate, then append trials.tsv, then return
def history() -> pd.DataFrame                                # every row ever logged
```

- `trials.tsv` columns: `ts, git_sha, dirty, config_hash, strategy, params_json, start, end, cost, cagr, sharpe, mdd, turnover, touches_oos`.
- `touches_oos = end >= 2025-01-01`. This is the default answer to Q-001: it doesn't block (DEC-007), but `g0.verdict` puts every such row at the top of the report.
- The log is append-only. A test checks that the file only grows, and a review-time check fails any diff that edits or deletes existing rows.

### 3.8 `vnq.bench` and `vnq.g0`: the verdict

```python
def blend(market: Market, start, end, *, include_dcde: bool) -> pd.Series   # window-dependent weights (brief §6)
def random_control(market, strategy_result, n=1000, seed=0) -> pd.DataFrame # same turnover, same sector mix

def verdict(oos: TrialResult, is_: TrialResult, trials: pd.DataFrame, market: Market) -> Verdict
```

`Verdict` is one row per criterion: `name, value, threshold, passed`. The criteria are CAGR > blend (with DCDE and without), CAGR > VN30 ETF, Sharpe > blend, MDD ≤ blend, beating ≥ 95% of random portfolios, an "edge not only in OOS" check, and DSR/PBO reported from `len(trials)`. The verdict is `all(passed)` (DEC-012). Fund NAVs are already net of fees, so nothing is subtracted from them.

## 4. `known_at` rules (stated per parser, tested by golden cases)

| Table | known_at |
|---|---|
| `bars_daily` | 15:00 ICT on the trade date |
| `adj_factors` | ex-date 09:00 ICT (from the announcement date if the source has it) |
| `fund_nav` | NAV date + 1 business day, 09:00 ICT (funds publish after the valuation date) |
| `listings` / `delistings` | the effective date |
| `news` | RSS `pubDate`, else `fetched_at` |
| `filings` | the SSC portal publish timestamp |

## 5. Enforcement: keeping the next agent off the wrong path

| Rule | Mechanism (strongest that works) |
|---|---|
| `_internal` unreachable from outside its package | `import-linter` "forbidden" contracts; error text names the public entry point to use |
| Layering in §2 | `import-linter` "layers" contract |
| `duckdb` only in `store/_internal`; `httpx` only in `sources/_http.py` | `import-linter` forbidden external imports |
| One registry each: `TABLES`, `SOURCES`, `STRATEGIES`, `COSTS` | Test: every parser output table is in `TABLES`, every `SOURCES` entry has a golden fixture, every `STRATEGIES` key has a C-test |
| Files ≤ 1000 lines | Test that counts lines (global rule), from the first commit |
| OOS discipline (DEC-007) | Project `CLAUDE.md` rule + `touches_oos` surfaced in G0. A judgment call, with docs as the only enforcement, by owner choice |

Before trusting each import contract, prove it fails on a scratch change, such as `strategies/c2` importing `vnq.store`.

## 6. Test surface by module

| Module | Test type (DEC-016) | Through |
|---|---|---|
| sources | golden: raw fixture → expected Parquet | `parse` |
| store | integration on `tmp_path` | `ingest` / `as_of().read` |
| archive | integration: recorded fetch + injected clock | `run` |
| market | golden: small real panel incl. one delisted name and one split | `Market` methods |
| sim frictions | unit (pure rules) | `_internal/frictions` (internal seam, the one exception) |
| trials + sim | golden: C1 on a frozen 2019 slice → checked-in NAV path | `trials.run` |
| g0 | golden: synthetic results with known pass/fail per criterion | `verdict` |

## 7. Build order (maps to P0–P4; specs and red tests first, by Claude)

1. Skeleton: `pyproject`, import-linter contracts, the line-count test, `store` → P0's foundation.
2. `sources` (Fmarket, VinaCapital, Dragon, VnExpress, SSC) + `archive` + the scheduled task → **P0 done**.
3. `sources` (Vietstock, CafeF, CafeF delisted, VNDirect) + `market` → **P1**.
4. `sim` frictions + engine, `trials`, `costs` → **P2**.
5. `strategies` C1, C2; IS runs → **P3, human review**.
6. `bench`, `g0`; one OOS run → **P4, go/no-go**.

## 8. Decisions this design adds

- **D-1:** Raw prices plus a PIT `adj_factor`, not back-adjusted OHLCV (§3.4). This refines DEC-005.
- **D-2:** Sources are pure `plan`/`parse`, with a single HTTP module. Live and recorded fetchers are the two adapters, which makes this the codebase's only real external seam.
- **D-3:** `sim` has no public interface, and `trials.run` is the only entry. I3 is enforced by architecture, not discipline.
- **D-4:** Strategies get a `Market`, never a `Store` or `View`. Strategy code can't express PIT leakage.
- **D-5:** Q-001 resolved as a warning only: `touches_oos` column, surfaced first in the G0 report.
