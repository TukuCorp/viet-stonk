# Brief strat-mom: Cross-Sectional Momentum, Trend Breakouts & Hysteresis Buffers

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnstrat-strat-mom.md`. Throwaway/working files go in `_vnstrat/strat-mom/`. Today is 2026-12-13 (ICT / UTC+7).

Context: We are researching systematic Vietnam stock market strategies in `viet-stonk` (`src/vnq/`) to identify at least 3 distinct strategies/tactics that **outperform BOTH the VN market and active VN equity funds** in-sample (`2016-01-01` to `2024-12-31`), net of full VN frictions (T+2 fill, 100-share lots, locked price bands, 10% ADTV cap, SSI/TCBS brokerage + 0.10% sell tax + half-spread slippage). Existing baseline strategies (`c1_etf_trend` 8.14%, `c2_mom_lowvol` 4.79%, `c3_quality_value` 5.20%) all trailed the benchmarks.
Other parallel agents cover:
- `strat-regime`: Market-regime switching, breadth, volatility targeting, and risk-on/risk-off rotation
- `strat-rev`: Mean reversion, oversold pullbacks in uptrends, and volume/liquidity flow signals
- `strat-qual`: Price-action quality, low-beta/BAB, return consistency (frog-in-the-pan), and downside-risk factors
- `strat-combo`: Multi-factor composites, core-satellite, and adaptive/trailing-stop tactics
Stay strictly on **Cross-Sectional Momentum, Trend Breakouts & Hysteresis/Turnover-Control** tactics.

Out of scope:
- NEVER edit `src/`, `tests/`, root `trials.tsv`, `data/`, `docs/`, `research/`, or any other lane's files (`vnstrat-*.md`, `_vnstrat/<other>/`).
- **HARD RULE (DEC-007 OOS discipline):** NEVER load, inspect, tune, or run any backtest whose dates touch `2025-01-01` or later. Every query and backtest MUST enforce `end <= 2024-12-31` and `touches_oos == False`.

Decided (do not re-open):
- In-sample window is strictly `2016-01-01` to `2024-12-31`.
- Benchmarks to beat (2016-2024 IS, `cost="ssi"`):
  - Market: `VNINDEX` CAGR **9.19%** (Sharpe 0.587, MDD -45.3%); `E1VFVN30` CAGR **9.73%** (Sharpe 0.491, MDD -42.6%)
  - Active funds: `VEOF` **13.13%**, `DCDS` **14.79%**, `DCDE` **11.44%**, `VESAF` **16.11%** (from 2017-04-25), `blend_with_dcde` **14.79%** (Sharpe 0.876, MDD -41.2%), `blend_no_dcde` **15.56%** (Sharpe 0.948, MDD -39.6%).
- Primary hurdle: **CAGR > 15.56%** (beats both market AND fund blend), ideally with **Sharpe > 0.95** and **MDD better than -39.6%**, on `cost="ssi"`.
- Known data fault: `E1VFVN30` has a 2017-12 data gap (+41% jump); do not rely on `E1VFVN30` anomalies, and audit whether any single ticker or bar drives >35% of profit.

## Task
1. **Stage 1 — Fast In-Memory Screening (`_vnstrat/strat-mom/screen.py`):**
   - Load `bars_daily` (and `adj_factors`) strictly `<= 2024-12-31` ONCE from `Store(Path("data"))` into memory. Exclude index/ETF tickers (`VNINDEX`, `E1VFVN30`) from stock selection unless intentionally tested, and include delisted tickers (`ROS`, `BCG`, `TCD`, `AMD`) in the PIT universe so there is no survivorship bias.
   - Screen **at least 20 distinct momentum/breakout configurations** across these sub-tactics:
     a. **Medium/Long-horizon momentum with skip**: 60d/120d/180d/252d lookback with 5d–21d skip (note: C2 used 20d which suffers from short-term reversal!).
     b. **Risk-adjusted / Sharpe / Sortino momentum**: return / realized vol (or downside vol), and Information Ratio vs `VNINDEX`.
     c. **52-week high proximity & Donchian/channel breakouts**: `close / max_high_252d` or `close / max_high_126d`, combined with trend confirmation.
     d. **Concentration & Weighting**: `n_hold` in {5, 8, 10, 12, 15} with equal-weight, inverse-vol, and score-proportional weights (`max_weight` 0.15–0.25).
     e. **Hysteresis / Rank-Buffer Bands** (critical for VN turnover!): e.g. buy top `K` (e.g. top 8), hold existing positions until rank drops below `M` (e.g. top 20), plus optional absolute momentum filter (stay in cash for slots where ticker return <= 0 or close < 200d MA).
   - Keep screening realistic (~0.40%–0.50% round-trip cost + T+2 lag). Log all screened variants to `_vnstrat/strat-mom/screen_results.tsv`.

2. **Stage 2 — Exact `vnq.trials.run()` Verification (`_vnstrat/strat-mom/strategies.py` + `verify.py`):**
   - Implement your **top 2–3 distinct, strongest candidates** as clean `Strategy` protocol classes in `_vnstrat/strat-mom/strategies.py` (only using `market.universe`, `market.returns`, `market.bars`, `market.series` — zero lookahead, no `vnq.store` or `vnq.sim` imports inside strategy classes!).
   - In `_vnstrat/strat-mom/verify.py`, register each candidate in-process into `vnq.strategies.STRATEGIES[strat.name] = strat` and run the **exact** simulator:
     ```python
     from datetime import date
     from pathlib import Path
     from vnq.store import Store
     from vnq.strategies import STRATEGIES
     from vnq.trials import TrialConfig, run

     store = Store(Path("data"))
     res = run(
         TrialConfig(strategy=strat.name, params=params, start=date(2016, 1, 1), end=date(2024, 12, 31), cost="ssi"),
         store,
         trials_path=Path("_vnstrat/strat-mom/trials.tsv"),
     )
     ```
   - For your best candidate(s) that beat `15.56%` CAGR (or closest if none yet — keep iterating in Stage 1 until you find genuine winners or exhaust the hypothesis space!), also run `cost="tcbs"` and `cost="retail"` via `vnq.trials.run()`.

3. **Robustness & Audit Checks (mandatory for every Stage 2 verified candidate):**
   - Annual returns (2016–2024) and sub-period split (`2016–2019` vs `2020–2024`).
   - Trade/ticker concentration audit: top 5 contributing tickers and whether any single ticker accounts for >35% of total PnL.
   - Parameter neighborhood check (in Stage 1 or Stage 2): show at least 2 neighboring parameter sets still outperform market (`9.73%`) and funds (`14.79%–15.56%`).
   - Confirm `touches_oos == False` on every row of `_vnstrat/strat-mom/trials.tsv`.

## Evidence rules
- Label every performance figure:
  - `VERIFIED`: produced by exact `vnq.trials.run()` in `_vnstrat/strat-mom/trials.tsv` (cite `config_hash` and `trials.tsv` row).
  - `SCREENED`: produced by fast in-memory `screen.py` (clearly distinguished from `VERIFIED`).
- Never invent or round away bad metrics (report exact CAGR, Sharpe, MDD, turnover, worst year). If a hypothesis fails to beat funds, report it honestly as a negative finding and iterate to better momentum tactics.

## Hard rules
1. Do not print raw DataFrames or large logs to terminal; write concise summary tables to files.
2. UTF-8 for all files; in Python pass `encoding="utf-8"`. Avoid the dollar sign in shell commands.
3. Strictly in-sample (`2016-01-01` to `2024-12-31`). Zero access to `>= 2025-01-01`.
4. Never modify `src/`, `tests/`, or root `trials.tsv`. All code/data artifacts go in `_vnstrat/strat-mom/` and final report in `vnstrat-strat-mom.md`.
5. Keep total wall-clock runtime reasonable (~15–30 min): do fast exploration in Stage 1, and run exact `vnq.trials.run()` on the top 2–3 winners + cost sensitivity.

## Output
`vnstrat-strat-mom.md`:
1. Executive verdict (how many VERIFIED strategies beat BOTH market 9.73% and fund blend 15.56% on `cost="ssi"`).
2. Verified Strategy Leaderboard (`strategy`, `params`, `cost`, `cagr`, `sharpe`, `mdd`, `turnover`, `beats_market`, `beats_funds`, `config_hash`, `label`).
3. Detailed breakdown of top 2–3 verified candidates (exact rules, annual returns 2016–2024, 2016–2019 vs 2020–2024 split, ticker concentration audit, parameter stability, cost sensitivity `ssi`/`tcbs`/`retail`).
4. Stage 1 Screening Summary (what worked vs what failed across all 20+ tested momentum tactics).
5. Code pointers (`_vnstrat/strat-mom/strategies.py`, `_vnstrat/strat-mom/trials.tsv`) and honest risks/limitations.

## Done when
- At least 20 momentum/breakout variants screened in `_vnstrat/strat-mom/screen_results.tsv`.
- Top 2–3 candidates verified via exact `vnq.trials.run()` in `_vnstrat/strat-mom/trials.tsv` with `touches_oos == False` on every row.
- `vnstrat-strat-mom.md` is complete, verified against `_vnstrat/strat-mom/trials.tsv`, and `git status` shows no modifications to `src/`, `tests/`, or root `trials.tsv`.

## Last action (mandatory)
When `vnstrat-strat-mom.md` is finished, as your very last action run:
hc send t1qn "strat-mom finished: N verified candidates, best CAGR X.XX% (Sharpe Y.YY, MDD Z.Z%), file vnstrat-strat-mom.md"
(replace N, X.XX, Y.YY, Z.Z with the real VERIFIED `ssi` numbers).
