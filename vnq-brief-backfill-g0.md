# Brief: `vnq-backfill-g0` — Live P0/P1 Backfill (2016–2026) + Real P3 IS Trials + One-Shot P4 OOS G0 Verdict

## Goal
Execute the live data backfill, real in-sample backtests, and the owner-authorized one-shot OOS 2025–26 G0 verdict for `c1_etf_trend` and `c2_mom_lowvol` in `C:\Users\tukum\Downloads\viet-stonk`.

## Authorization Note (DEC-007)
The owner explicitly authorized running the one-shot OOS 2025–26 G0 verdict on default `c1_etf_trend` and `c2_mom_lowvol` parameters in this run ("Full send through P4: fix sources + backfill + IS trials + run the one-shot OOS 2025-26 G0 verdict on default C1/C2 now").
- Do **NOT** tune, iterate, or re-run OOS parameters! Run each candidate's OOS window **strictly ONCE** via `vnq g0`.
- Keep repo-root `trials.tsv` strictly **append-only** (never edit, delete, or truncate rows).

## Steps
1. **Create & run `scripts/backfill_2016_2026.py` (historical backfill into gitignored `data/`):**
   - Must stay clean (<= 300 lines, passes `ruff`, uses `vnq.store.Store`, `vnq.sources`, `vnq.archive` — never imports `duckdb` directly).
   - Backfill **2016-01-01 through 2026-12-06** into `data/`:
     a. **P0 live archive**: run `vnq archive --root data --sources fmarket,vinacapital,dragon,vnexpress_rss` (for current NAVs/RSS) PLUS full historical `fmarket` NAVs (`VEOF`, `VESAF`, `VMEEF`, `DCDS`, `DCDE`) from `2016-01-01` to `2026-12-06` (check how `fmarket.py` handles wide vs monthly slices so all 5 funds have full 2016–2026 daily NAV coverage!).
     b. **Benchmarks (`E1VFVN30`, `VNINDEX`)**: full 2016–2026 daily bars + `adj_factors` via `vietstock` (`E1VFVN30`) and `cafef` (`VNINDEX`).
     c. **Liquid Equity Universe (~50 major HOSE/HNX tickers) + Delisted Tickers (`cafef_delisted`)**:
        - Pull 2016–2026 daily OHLCV + `adj_factors` via `vietstock` for a broad 50-name liquid VN universe (e.g., `VNM, VIC, VHM, VCB, BID, CTG, TCB, MBB, ACB, VPB, STB, HDB, TPB, SHB, HPG, HSG, NKG, FPT, MWG, MSN, SAB, VJC, GAS, PLX, POW, GVR, SSI, VND, VCI, HCM, KDH, NLG, NVL, PDR, DIG, DXG, KBC, BCM, REE, PNJ, DGC, DPM, DCM, VHC, ANV, FRT, DGW, VRE, BVH, GEX`) — `vietstock` accepts a wide date range in 1 request per ticker so 50 tickers takes < 1 minute!
        - Pull delisted tickers (`ROS, BCG, TCD, AMD`) via `cafef_delisted` (monthly slices for their active years, e.g. 2016–2026) so delisted names are stitched into `bars_daily`.
   - **Data spot-checks** (log exact numbers in `vnq-backfill-g0.md`):
     - Row counts & min/max dates per table (`bars_daily`, `adj_factors`, `fund_nav`, `news`).
     - Per-fund NAV count & date span (`VEOF`, `VESAF`, `VMEEF`, `DCDS`, `DCDE`) and spot-check values at 3 anchor dates (e.g. 2019, 2022, 2026).
     - `E1VFVN30` and `VNINDEX` row counts & date spans; total distinct equity tickers + delisted tickers ingested.

2. **Real P3 In-Sample Trials (2016-01-01 to 2024-12-31, `touches_oos=False`):**
   - Run via `vnq trial` (appending to repo-root `trials.tsv`):
     - `c1_etf_trend` (default `{}`) with `--cost ssi`, `--cost tcbs`, `--cost retail`
     - `c2_mom_lowvol` (`{"top_n": 50, "n_hold": 20}`) with `--cost ssi`, `--cost tcbs`, `--cost retail`
   - Note: check runtime of one `c2_mom_lowvol` trial first; if `Market` queries over DuckDB per day are slow on 10 years of 50 tickers, measure and report honestly (do NOT fake results or skip dates; if a small pure optimization in `sim`/`market` is needed, keep all 154 tests + 8 import-linter contracts green).

3. **One-Shot P4 OOS 2025–26 G0 Verdict (`cost=ssi`, DEC-012 & DEC-013):**
   - Determine the latest common trading/NAV date in 2026 (e.g., `2026-12-03` or `2026-12-04`) as `OOS_END`.
   - Run `vnq g0` **ONCE** for `c1_etf_trend`:
     `vnq g0 --strategy c1_etf_trend --is-start 2016-01-01 --is-end 2024-12-31 --oos-start 2025-01-01 --oos-end <OOS_END> --cost ssi --params "{}" --root data --trials-path trials.tsv --report reports/g0-c1.md --random-n 1000 --seed 0`
   - Run `vnq g0` **ONCE** for `c2_mom_lowvol`:
     `vnq g0 --strategy c2_mom_lowvol --is-start 2016-01-01 --is-end 2024-12-31 --oos-start 2025-01-01 --oos-end <OOS_END> --cost ssi --params '{"top_n":50,"n_hold":20}' --root data --trials-path trials.tsv --report reports/g0-c2.md --random-n 1000 --seed 0`
   - Note: `vnq g0` exits with code `1` on a G0 FAIL — that is **expected and valid** (a trusted NO-GO is a valid outcome per brainstorm Statement of Intent!). Do NOT treat a G0 FAIL exit code as a crash or re-run with tweaked params.

4. **Verification & Summary:**
   - Run `python -m pytest -q`, `lint-imports`, `ruff check src tests` (all must exit 0).
   - Write a thorough, honest summary to `vnq-backfill-g0.md` containing:
     - Data backfill & spot-check table
     - P3 In-Sample comparison table (`c1_etf_trend` & `c2_mom_lowvol` across `ssi`/`tcbs`/`retail`)
     - P4 OOS 2025–26 G0 Verdict summary for C1 (`reports/g0-c1.md`) and C2 (`reports/g0-c2.md`) — pass/fail per criterion, DSR, PBO, `n_trials`, `touches_oos` audit count
     - Explicit survivorship & data caveats (ASM-002)
   - **Last action:** `hc send t163 "vnq-backfill-g0 finished: backfill, IS trials, and G0 verdicts complete, summary in vnq-backfill-g0.md"`.
