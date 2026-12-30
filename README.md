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

- Order: `cli` -> `report` -> `climb` -> `broker` -> `agents` -> `paper` -> `g0` -> `archive` -> `bench` -> `trials` -> `sim` -> `strategies` -> `costs` -> `market` -> `sources` -> `store`.
- `duckdb` only inside `vnq.store._internal`; `httpx`/`requests` only inside `vnq.sources._http`.
- `vnq.store._internal` and `vnq.market._internal` are private to their packages; only `vnq.trials` may invoke `vnq.sim._internal`.
- `vnq.sources` never imports `vnq.store`; `vnq.strategies` never imports `vnq.store` or `vnq.sim`.

CLI commands listed by `vnq --help`:

- `archive` — fetch fund NAVs, news and filings into the store (weekly job)
- `trial` — run one backtest trial and log it
- `g0` — run IS + OOS trials and evaluate the G0 gate
- `report` — backtest strategies vs market/funds and write an HTML report
- `agents` — P5 agent layer (macro brief, IS multi-seed research)
- `paper` — the frozen 12-month paper run (`start`, `step`, `health`) and the P6 proposal generator
- `approve` — P6 Circular 121 human approve-list
- `live` — P7 G2 broker readiness, dry-run/live submit and kill switch

Store: every command defaults to `data/honest`. Update its prices with `python scripts/backfill_universe.py --refresh` (about 2 minutes). `vnq archive` does not fetch share prices.

Paper run: agent #37 against the VN30 ETF for 12 months, pinned by file hash and labelled unproven. It keeps index numbers only and sends no orders. The start command also schedules the two Monday jobs.

```powershell
powershell -File scripts/start_paper_run.ps1 -DryRun          # rehearsal on 2021 dates, schedules nothing
powershell -File scripts/start_paper_run.ps1 -On YYYY-MM-DD   # the real start, today or later
vnq paper health
```

OOS rule: in-sample is 2016-2024. The 2025-26 window is out-of-sample, so do not run, tune, inspect or reason from any strategy result touching 2025-01-01 or later, except the single pre-registered OOS run at the G0 gate.

Trial log: `trials.tsv` is append-only; never edit, delete, reorder or rewrite existing rows. The only writer is `vnq.trials.run()`, which appends before returning, and every simulator run goes through it.

Backtest report: `vnq report` takes about 55 minutes and appends 3 trials, and writes `reports/backtest.html`. `vnq report --from-json reports/backtest.json` only re-renders from saved JSON.

In-sample 2016-2024 CAGR was C1 8.1%, C3 5.2% and C2 4.8%, against E1VFVN30 9.7% and VNINDEX 9.2% (in-sample, not a forecast):

| Strategy | 2016-2024 CAGR |
|---|---|
| C1 | 8.1% |
| C3 | 5.2% |
| C2 | 4.8% |

## Disclaimer

This repository contains personal market research notes and scripts for study only. Nothing here is investment advice.
