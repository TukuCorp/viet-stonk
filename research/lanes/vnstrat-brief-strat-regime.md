# Brief strat-regime: Market-Regime Switching, Breadth, Vol-Targeting & Defensive Rotation

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnstrat-strat-regime.md`. Throwaway/working files go in `_vnstrat/strat-regime/`. Today is 2026-12-13 (ICT / UTC+7).

Context: We are researching systematic Vietnam stock market strategies in `viet-stonk` (`src/vnq/`) to identify at least 3 distinct strategies/tactics that **outperform BOTH the VN market and active VN equity funds** in-sample (`2016-01-01` to `2024-12-31`), net of full VN frictions (T+2 fill, 100-share lots, locked price bands, 10% ADTV cap, SSI/TCBS brokerage + 0.10% sell tax + half-spread slippage). Vietnam equity markets suffer severe periodic bear markets (2018 -9.3%, 2020 COVID shock, 2022 -32.8% VNINDEX / -40% to -53% on baseline stock strategies).
Other parallel agents cover:
- `strat-mom`: Cross-sectional momentum, trend breakouts & hysteresis buffers
- `strat-rev`: Mean reversion, oversold pullbacks in uptrends, and volume/liquidity flow signals
- `strat-qual`: Price-action quality, low-beta/BAB, return consistency, and downside-risk factors
- `strat-combo`: Multi-factor composites, core-satellite, and adaptive/trailing-stop tactics
Stay strictly on **Market-Regime / Breadth / Volatility-Targeting & Risk-On/Risk-Off Rotation** tactics.

Out of scope:
- NEVER edit `src/`, `tests/`, root `trials.tsv`, `data/`, `docs/`, `research/`, or any other lane's files (`vnstrat-*.md`, `_vnstrat/<other>/`).
- **HARD RULE (DEC-007 OOS discipline):** NEVER load, inspect, tune, or run any backtest whose dates touch `2025-01-01` or later. Every query and backtest MUST enforce `end <= 2024-12-31` and `touches_oos == False`.

Decided (do not re-open):
- In-sample window is strictly `2016-01-01` to `2024-12-31`.
- Benchmarks to beat (2016-2024 IS, `cost="ssi"`):
  - Market: `VNINDEX` CAGR **9.19%** (Sharpe 0.587, MDD -45.3%); `E1VFVN30` CAGR **9.73%** (Sharpe 0.491, MDD -42.6%)
  - Active funds: `VEOF` **13.13%**, `DCDS` **14.79%**, `DCDE` **11.44%**, `VESAF` **16.11%** (from 2017-04-25), `blend_with_dcde` **14.79%** (Sharpe 0.876, MDD -41.2%), `blend_no_dcde` **15.56%** (Sharpe 0.948, MDD -39.6%).
- Primary hurdle: **CAGR > 15.56%** (beats both market AND fund blend), ideally with **Sharpe > 0.95** and **MDD better than -39.6%**, on `cost="ssi"`.
- Known data fault: `E1VFVN30` has a 2017-12 data gap (+41% jump); do NOT use `E1VFVN30` as the sole asset or exploit that gap; prefer `VNINDEX` for regime signals and liquid stocks for holdings.

## Task
1. **Stage 1 — Fast In-Memory Screening (`_vnstrat/strat-regime/screen.py`):**
   - Load `bars_daily` (and `adj_factors`) strictly `<= 2024-12-31` ONCE from `Store(Path("data"))` into memory. Include delisted tickers in the PIT universe (no survivorship bias).
   - Screen **at least 20 distinct regime/rotation configurations** across these sub-tactics:
     a. **VNINDEX Trend & Drawdown Regime Gate + Stock Leaders**: e.g., when `VNINDEX > MA(N)` (N in 50/100/150/200) or `VNINDEX` drawdown from 126d/252d high > -X%, hold top concentrated leaders (6–12 stocks by 6m/12m trend or relative strength vs VNINDEX); when risk-off, scale exposure to 0%–30% cash or rotate into defensive low-beta/low-vol names.
     b. **Market Breadth Regime**: compute % of liquid universe trading above their own 50d/100d/200d MA (or % with positive 60d return). Scale portfolio gross exposure linearly or via 2/3-state regime (bull=100%, neutral=50%, bear=0%–20%).
     c. **Volatility-Managed / Vol-Targeted Portfolio** (Moreira-Muir / Barroso-Santa-Clara): scale equity exposure by `min(1.0, target_vol / realized_vol_20d_or_60d)` using VNINDEX or portfolio realized vol (since VN is long-only, no leverage > 1.0).
     d. **Dual-Momentum / Relative-Strength Rotation**: compare top liquid stocks vs `VNINDEX` and cash (0% hurdle); only allocate to stocks with both strong relative strength AND positive absolute trend.
     e. **Weekly vs Monthly Regime Check**: test whether weekly regime exits (fast crash protection in 2018/2020/2022) + monthly/buffered stock rotation cuts MDD dramatically while preserving CAGR.
   - Keep screening realistic (~0.40%–0.50% round-trip cost + T+2 lag). Log all screened variants to `_vnstrat/strat-regime/screen_results.tsv`.

2. **Stage 2 — Exact `vnq.trials.run()` Verification (`_vnstrat/strat-regime/strategies.py` + `verify.py`):**
   - Implement your **top 2–3 distinct, strongest candidates** as clean `Strategy` protocol classes in `_vnstrat/strat-regime/strategies.py` (only using `Market` methods — zero lookahead, no `vnq.store` or `vnq.sim` imports inside strategy classes!).
   - Register each candidate in-process into `vnq.strategies.STRATEGIES[strat.name] = strat` in `_vnstrat/strat-regime/verify.py` and run exact `vnq.trials.run(TrialConfig(..., start=date(2016,1,1), end=date(2024,12,31), cost="ssi"), Store(Path("data")), trials_path=Path("_vnstrat/strat-regime/trials.tsv"))`.
   - Also run `cost="tcbs"` and `cost="retail"` on your best candidate(s).

3. **Robustness & Audit Checks (mandatory for every Stage 2 verified candidate):**
   - Annual returns (2016–2024) — specifically highlight 2018, 2020, and 2022 drawdown protection!
   - Sub-period split (`2016–2019` vs `2020–2024`).
   - Ticker concentration audit (top 5 contributors; flag if any single ticker >35% of profit).
   - Parameter neighborhood check (confirm adjacent regime thresholds/lookbacks also beat market & funds).
   - Confirm `touches_oos == False` on every row of `_vnstrat/strat-regime/trials.tsv`.

## Evidence rules
- `VERIFIED`: produced by exact `vnq.trials.run()` in `_vnstrat/strat-regime/trials.tsv` (cite `config_hash`).
- `SCREENED`: produced by fast in-memory `screen.py`.
- Never invent figures; report failures honestly and iterate.

## Hard rules
1. Do not print raw DataFrames or large logs to terminal; write concise summary tables to files.
2. UTF-8 for all files; in Python pass `encoding="utf-8"`. Avoid the dollar sign in shell commands.
3. Strictly in-sample (`2016-01-01` to `2024-12-31`). Zero access to `>= 2025-01-01`.
4. Never modify `src/`, `tests/`, or root `trials.tsv`. All working files go in `_vnstrat/strat-regime/` and final report in `vnstrat-strat-regime.md`.
5. Keep total wall-clock runtime reasonable (~15–30 min): fast Stage 1 screening, exact `vnq.trials.run()` on top 2–3 winners + cost sensitivity.

## Output
`vnstrat-strat-regime.md`:
1. Executive verdict (how many VERIFIED strategies beat BOTH market 9.73% and fund blend 15.56% on `cost="ssi"`).
2. Verified Strategy Leaderboard (`strategy`, `params`, `cost`, `cagr`, `sharpe`, `mdd`, `turnover`, `beats_market`, `beats_funds`, `config_hash`, `label`).
3. Detailed breakdown of top 2–3 verified candidates (exact rules, annual returns 2016–2024, bear-year 2018/2020/2022 behavior, 2016–2019 vs 2020–2024 split, ticker concentration audit, parameter stability, cost sensitivity).
4. Stage 1 Screening Summary (all 20+ tested regime/rotation tactics).
5. Code pointers (`_vnstrat/strat-regime/strategies.py`, `_vnstrat/strat-regime/trials.tsv`) and honest risks/limitations.

## Done when
- At least 20 regime/breadth/vol-target variants screened in `_vnstrat/strat-regime/screen_results.tsv`.
- Top 2–3 candidates verified via exact `vnq.trials.run()` in `_vnstrat/strat-regime/trials.tsv` with `touches_oos == False` on every row.
- `vnstrat-strat-regime.md` is complete, verified against `_vnstrat/strat-regime/trials.tsv`, and `git status` shows no modifications to `src/`, `tests/`, or root `trials.tsv`.

## Last action (mandatory)
When `vnstrat-strat-regime.md` is finished, as your very last action run:
hc send t1qn "strat-regime finished: N verified candidates, best CAGR X.XX% (Sharpe Y.YY, MDD Z.Z%), file vnstrat-strat-regime.md"
(replace N, X.XX, Y.YY, Z.Z with the real VERIFIED `ssi` numbers).
