# Brief strat-combo: Multi-Factor Composites, Core-Satellite & Adaptive Risk Tactics

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnstrat-strat-combo.md`. Throwaway/working files go in `_vnstrat/strat-combo/`. Today is 2026-12-13 (ICT / UTC+7).

Context: We are researching systematic Vietnam stock market strategies in `viet-stonk` (`src/vnq/`) to identify at least 3 distinct strategies/tactics that **outperform BOTH the VN market and active VN equity funds** in-sample (`2016-01-01` to `2024-12-31`), net of full VN frictions (T+2 fill, 100-share lots, locked price bands, 10% ADTV cap, SSI/TCBS brokerage + 0.10% sell tax + half-spread slippage). Single-factor strategies often underperform in certain market regimes; combining orthogonal factors with disciplined risk/exit rules can produce higher Sharpe and lower drawdowns.
Other parallel agents cover:
- `strat-mom`: Pure cross-sectional momentum, trend breakouts & hysteresis buffers
- `strat-regime`: Market-regime switching, breadth, volatility targeting & defensive rotation
- `strat-rev`: Mean reversion, oversold pullbacks in uptrends & volume/liquidity flow signals
- `strat-qual`: Price-action quality, low-beta/BAB, return consistency & downside-risk factors
Stay strictly on **Multi-Factor Composites, Core-Satellite Allocations, and Adaptive / Asymmetric Entry-Exit Tactics**.

Out of scope:
- NEVER edit `src/`, `tests/`, root `trials.tsv`, `data/`, `docs/`, `research/`, or any other lane's files (`vnstrat-*.md`, `_vnstrat/<other>/`).
- **HARD RULE (DEC-007 OOS discipline):** NEVER load, inspect, tune, or run any backtest whose dates touch `2025-01-01` or later. Every query and backtest MUST enforce `end <= 2024-12-31` and `touches_oos == False`.

Decided (do not re-open):
- In-sample window is strictly `2016-01-01` to `2024-12-31`.
- Benchmarks to beat (2016-2024 IS, `cost="ssi"`):
  - Market: `VNINDEX` CAGR **9.19%** (Sharpe 0.587, MDD -45.3%); `E1VFVN30` CAGR **9.73%** (Sharpe 0.491, MDD -42.6%)
  - Active funds: `VEOF` **13.13%**, `DCDS` **14.79%**, `DCDE` **11.44%**, `VESAF` **16.11%** (from 2017-04-25), `blend_with_dcde` **14.79%** (Sharpe 0.876, MDD -41.2%), `blend_no_dcde` **15.56%** (Sharpe 0.948, MDD -39.6%).
- Primary hurdle: **CAGR > 15.56%** (beats both market AND fund blend), ideally with **Sharpe > 0.95** and **MDD better than -39.6%**, on `cost="ssi"`.
- Known data fault: `E1VFVN30` has a 2017-12 data gap (+41% jump); if testing Core-Satellite with `E1VFVN30`, explicitly test with AND without the 2017-12 bar or use a diversified top-liquid stock core instead so alpha is real.

## Task
1. **Stage 1 — Fast In-Memory Screening (`_vnstrat/strat-combo/screen.py`):**
   - Load `bars_daily` (and `adj_factors`) strictly `<= 2024-12-31` ONCE from `Store(Path("data"))` into memory. Include delisted tickers in the PIT universe (no survivorship bias).
   - Screen **at least 20 distinct multi-factor / hybrid / adaptive configurations** across these sub-tactics:
     a. **Orthogonal Multi-Factor Rank Composite**: combine 3–4 simple, un-overfit signals (e.g. 6–12m momentum + trend smoothness/R^2 + volume confirmation + low downside vol), with a clean market-regime throttle (`VNINDEX` trend or breadth) and concentrated holdings (6–12 stocks).
     b. **Sequential Funnel / Quality-Filtered Momentum**: Step 1 filter out worst 30%–50% by volatility/drawdown/liquidity-stability; Step 2 rank remaining high-quality stocks by 6m–12m relative strength; Step 3 apply rank-buffer hold rule.
     c. **Core-Satellite Portfolio**: e.g. 40%–50% defensive/trend core (low-vol/low-beta leaders or trend-filtered index proxy) + 50%–60% concentrated high-conviction satellite (top 5–8 trend/breakout stocks), dynamically re-weighted by market regime.
     d. **Asymmetric Entry/Exit (Individual Stock Trend Stop + Rebalance Buffer)**: enter top-ranked multi-factor leaders, exit any individual holding whose close falls below its own 50d/100d MA or drops >15%–20% from its 60d/126d peak (freeing cash in bear phases without needing a single brittle market timer!).
     e. **Multi-Horizon Ensemble**: average target weights across 2–3 simple sub-portfolios (e.g. 3m+6m+12m trend + quality + regime throttle) to reduce parameter sensitivity and turnover.
   - Keep screening realistic (~0.40%–0.50% round-trip cost + T+2 lag). Log all screened variants to `_vnstrat/strat-combo/screen_results.tsv`.

2. **Stage 2 — Exact `vnq.trials.run()` Verification (`_vnstrat/strat-combo/strategies.py` + `verify.py`):**
   - Implement your **top 2–3 distinct, strongest candidates** as clean `Strategy` protocol classes in `_vnstrat/strat-combo/strategies.py` (only using `Market` methods — zero lookahead, no `vnq.store` or `vnq.sim` imports inside strategy classes!).
   - Register each candidate in-process into `vnq.strategies.STRATEGIES[strat.name] = strat` in `_vnstrat/strat-combo/verify.py` and run exact `vnq.trials.run(TrialConfig(..., start=date(2016,1,1), end=date(2024,12,31), cost="ssi"), Store(Path("data")), trials_path=Path("_vnstrat/strat-combo/trials.tsv"))`.
   - Also run `cost="tcbs"` and `cost="retail"` on your best candidate(s).

3. **Robustness & Audit Checks (mandatory for every Stage 2 verified candidate):**
   - Annual returns (2016–2024) and sub-period split (`2016–2019` vs `2020–2024`).
   - Ablation check: show that the composite/hybrid actually beats its simplest single-component baseline (no gratuitous complexity!).
   - Ticker concentration audit (top 5 contributors; flag if any single ticker >35% of profit).
   - Parameter neighborhood check.
   - Confirm `touches_oos == False` on every row of `_vnstrat/strat-combo/trials.tsv`.

## Evidence rules
- `VERIFIED`: produced by exact `vnq.trials.run()` in `_vnstrat/strat-combo/trials.tsv` (cite `config_hash`).
- `SCREENED`: produced by fast in-memory `screen.py`.
- Never invent figures; report negative results honestly and iterate.

## Hard rules
1. Do not print raw DataFrames or large logs to terminal; write concise summary tables to files.
2. UTF-8 for all files; in Python pass `encoding="utf-8"`. Avoid the dollar sign in shell commands.
3. Strictly in-sample (`2016-01-01` to `2024-12-31`). Zero access to `>= 2025-01-01`.
4. Never modify `src/`, `tests/`, or root `trials.tsv`. All working files go in `_vnstrat/strat-combo/` and final report in `vnstrat-strat-combo.md`.
5. Keep total wall-clock runtime reasonable (~15–30 min): fast Stage 1 screening, exact `vnq.trials.run()` on top 2–3 winners + cost sensitivity.

## Output
`vnstrat-strat-combo.md`:
1. Executive verdict (how many VERIFIED strategies beat BOTH market 9.73% and fund blend 15.56% on `cost="ssi"`).
2. Verified Strategy Leaderboard (`strategy`, `params`, `cost`, `cagr`, `sharpe`, `mdd`, `turnover`, `beats_market`, `beats_funds`, `config_hash`, `label`).
3. Detailed breakdown of top 2–3 verified candidates (exact rules, ablation vs single components, annual returns 2016–2024, 2016–2019 vs 2020–2024 split, ticker concentration audit, parameter stability, cost sensitivity).
4. Stage 1 Screening Summary (all 20+ tested multi-factor/hybrid tactics).
5. Code pointers (`_vnstrat/strat-combo/strategies.py`, `_vnstrat/strat-combo/trials.tsv`) and honest risks/limitations.

## Done when
- At least 20 multi-factor/hybrid/adaptive variants screened in `_vnstrat/strat-combo/screen_results.tsv`.
- Top 2–3 candidates verified via exact `vnq.trials.run()` in `_vnstrat/strat-combo/trials.tsv` with `touches_oos == False` on every row.
- `vnstrat-strat-combo.md` is complete, verified against `_vnstrat/strat-combo/trials.tsv`, and `git status` shows no modifications to `src/`, `tests/`, or root `trials.tsv`.

## Last action (mandatory)
When `vnstrat-strat-combo.md` is finished, as your very last action run:
hc send t1qn "strat-combo finished: N verified candidates, best CAGR X.XX% (Sharpe Y.YY, MDD Z.Z%), file vnstrat-strat-combo.md"
(replace N, X.XX, Y.YY, Z.Z with the real VERIFIED `ssi` numbers).
