# viet-stonk

Vietnam stock market research workspace covering catalysts, market microstructure, funds and ETFs, quantitative strategies, and brokerage or credit lessons.

## Research tracks

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/architecture-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/architecture-light.svg">
  <img alt="Architecture diagram" src=".github/assets/architecture-light.svg">
</picture>

| Track | Briefs | Reports | Working folder |
|---|---|---|---|
| `vnalpha` | `research/lanes/vnalpha-brief-vn-catalysts.md`, `research/lanes/vnalpha-brief-vn-micro.md`, `research/lanes/vnalpha-brief-vn-stack.md` | `research/lanes/vnalpha-vn-catalysts.md`, `research/lanes/vnalpha-vn-micro.md`, `research/lanes/vnalpha-vn-stack.md` | `_vnalpha/` |
| `vnbeat` | `research/lanes/vnbeat-brief-agents.md`, `research/lanes/vnbeat-brief-etf-dom.md`, `research/lanes/vnbeat-brief-etf-off.md`, `research/lanes/vnbeat-brief-funds.md`, `research/lanes/vnbeat-brief-quant.md` | `research/lanes/vnbeat-agents.md`, `research/lanes/vnbeat-etf-dom.md`, `research/lanes/vnbeat-etf-off.md`, `research/lanes/vnbeat-funds.md`, `research/lanes/vnbeat-quant.md` | `_vnbeat/` |
| `vnlessons` | `research/lanes/vnlessons-brief-brokers.md`, `research/lanes/vnlessons-brief-credit.md`, `research/lanes/vnlessons-brief-houses.md` | `research/lanes/vnlessons-brokers.md`, `research/lanes/vnlessons-credit.md`, `research/lanes/vnlessons-houses.md` | `_vnlessons/` |

## Workflow

Each research question starts as a `*-brief-*.md` prompt file in `research/lanes/` and produces a matching report markdown file there plus supporting artifacts inside `_vnalpha/`, `_vnbeat/`, or `_vnlessons/`. HTML reviews and agent scratchpads live under `.lavish/` and `.coop/`.

## vnq package

`vnq` is the point-in-time VN market data store, archive, simulator and G0 gate in `src/vnq/`.

Layering is downward-only, enforced by import-linter contracts in `pyproject.toml`:

- Order: `cli` -> `report` -> `climb` -> `broker` -> `agents` -> `paper` -> `g0` -> `archive` -> `filing_types` -> `backup` -> `bench` -> `trials` -> `sim` -> `strategies` -> `costs` -> `market` -> `sources` -> `store`.
- `duckdb` only inside `vnq.store._internal`; `httpx`/`requests` only inside `vnq.sources._http`.
- `vnq.store._internal` and `vnq.market._internal` are private to their packages; only `vnq.trials` may invoke `vnq.sim._internal`.
- `vnq.sources` never imports `vnq.store`; `vnq.strategies` never imports `vnq.store` or `vnq.sim`.

CLI commands listed by `vnq --help`:

- `filing-types` — count the filings in the store by type, from their titles alone
- `archive` — fetch fund NAVs, news and filings into the store (weekly job)
- `restore` — rebuild a store from the weekly backup zips
- `trial` — run one backtest trial and log it
- `g0` — run IS + OOS trials and evaluate the G0 gate
- `report` — backtest strategies vs market/funds and write an HTML report
- `agents` — P5 agent layer (macro brief, IS multi-seed research)
- `paper` — the frozen 12-month paper run (`start`, `step`, `health`, `page`) and `propose`, which refuses until a paper book is recorded
- `approve` — P6 Circular 121 human approve-list
- `live` — P7 G2 broker readiness, dry-run/live submit and kill switch

Store: every command defaults to `data/honest`. Update its prices with `python scripts/backfill_universe.py --refresh` (about 2 minutes). `vnq archive` does not fetch share prices.

Idle cash earns nothing by default. The cost preset `ssi_cash` pays the State Bank's maximum rate on no-term deposits, for days up to the end of 2024: the best case, not what a broker paid ([sources](research/2027-01-01_deposit-rates.md)).

Restore: the weekly job zips what is new in the store and uploads it to the Drive folder `vnq-raw-backups`. To rebuild a store, download every `vnq-raw-*.zip` into one folder. The newest alone is not enough, and the command stops if a week is missing or damaged. It writes to a new folder only, so an existing store is safe.

```powershell
vnq restore --from path/to/zips --to data/restored   # prints the rows per table
```

Paper run: agent #37 against the VN30 ETF for 12 months, pinned by file hash and labelled unproven. It keeps index numbers only and sends no orders. The start command also schedules the two Monday jobs. The paper job ends with `vnq paper health` and fails when that check fails.

```powershell
powershell -File scripts/start_paper_run.ps1 -DryRun          # rehearsal on 2021 dates, schedules nothing
powershell -File scripts/start_paper_run.ps1 -On YYYY-MM-DD -Check   # says what the start would do, changes nothing
powershell -File scripts/start_paper_run.ps1 -On YYYY-MM-DD   # the real start, today or later
                                                              # add -PublishPage to let the weekly job write docs/paper.html
vnq paper health
vnq paper page                                                # writes reports/paper.html, index numbers only
```

The weekly step refuses a week with a hole in its prices. If no refresh can fill it, `vnq paper accept --day YYYY-MM-DD --reason "..."` lets that one day pass and writes it into the weekly record. The record also names any cost rate or code file that changed since the start.

The page refuses to build if a stock code appears anywhere in the run's records. It is not linked from the public site until the run has started.

Filings: `Market.filings(tickers, start, end)` gives a strategy the HOSE, HNX and UPCOM notices known at the decision time, one hour after their printed time ([why](research/2027-01-01_filing-times.md)). The store holds filings from 24 November 2026 only. The feed goes back to January 2024, so 2024 is the only in-sample year that can be loaded.

OOS rule: in-sample is 2016-2024. The 2025-26 window is out-of-sample, so do not run, tune, inspect or reason from any strategy result touching 2025-01-01 or later, except the single pre-registered OOS run at the G0 gate.

Trial log: `trials.tsv` is append-only; never edit, delete, reorder or rewrite existing rows. The only writer is `vnq.trials.run()`, which appends before returning, and every simulator run goes through it.

Backtest report: `vnq report` takes about 55 minutes and appends 3 trials, and writes `reports/backtest.html`. `vnq report --from-json reports/backtest.json` only re-renders from saved JSON.

## Current verdict (clean store, in-sample)

No strategy is proven. All figures below are in-sample. They use `data/honest` (951 tickers through 2024, delisted names included), recorded in `activeContext.md`, except the `Old (withdrawn)` column, which shows the withdrawn returns. Those earlier returns were withdrawn because the old store used a 2026 hindsight stock list and missed price adjustments, and the old simulator did not apply splits to held shares.

**Re-baseline (2016-2024, in-sample).** None of the 7 re-baselined strategies beat `E1VFVN30` (`10.72%` a year on complete VNDirect prices; equal-weight real top 50 returned `5.45%` a year). Strategy figures below use SSI costs:

| Strategy | Old (withdrawn) | Clean data | Max drawdown |
|---|---:|---:|---:|
| `c1_etf_trend` | 8.14% | 5.04% | -37.1% |
| `c2_mom_lowvol` | 4.79% | 8.74% | -53.7% |
| `c3_quality_value` | 5.20% | 9.34% | -54.6% |
| `combo_compmom_tier` | 11.01% | 5.54% | -49.7% |
| `regime_tier_mom126` | 11.44% | 3.14% | -52.0% |
| `rev_midmom126_buf` | 14.30% | 0.82% | -63.8% |
| `qual_bab` | 10.5-14.7% | -9.33% | -81.2% |

**Agent hill-climb (2016-2021, SSI costs, in-sample).**

| Run | CAGR | Sharpe | Max drawdown | Deflated Sharpe |
|---|---:|---:|---:|---:|
| Agent #37 (as logged, 52 tries) | 36.28% | 1.804 | -32.5% | 0.86 (fail) |
| Agent #37 (after 26 Dec fix) | 35.52% | 1.751 | -32.8% | not re-run |
| Random #7 (22 tries) | 28.5% | 1.45 | -32.7% | 0.63 (fail) |
| Fund blend hurdle | 20.9% | - | -40.4% | - |

Agent #37 beat the hurdle in-sample (968 trades) but failed the deflated Sharpe check (`0.86` against the `0.95` threshold, counting `562` unlogged trials for `653` total tries; `0` of `3` confirm looks used). After 26 December simulator fixes (rounded price-step limits, a 10% volume cap with no fills on days without volume, and a 0.10% fee for buying with sale money before it settles), agent #37 dropped to `35.52%` a year (`970` trades); the deflated Sharpe check was not re-run on the corrected figures. Language models may also remember this market's history.

**2024 dry paper run (in-sample).** Agent #37 returned `11.6%` against `20.0%` for `E1VFVN30`. Four plain factors (calm `+8.2`, market `+4.2`, momentum `+3.7`, small `-1.0`) explained `87%` of daily moves; other was `-3.0`. Parts add daily returns without compounding, so they do not sum to `11.6%`. One year is thin evidence.

**Status.** The 12-month frozen paper run of agent #37 (unproven, index numbers only, no holdings) is not started yet.

## Disclaimer

This repository contains personal market research notes and scripts for study only. Nothing here is investment advice.
