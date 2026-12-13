# strat-mom plan (2026-12-13)

- [ ] Stage 1: `_vnstrat/strat-mom/screen.py` — load bars_daily+adj_factors ≤2024-12-31 once from Store(Path("data")), resolve precedence like vnq.market, adjusted prices, ≥20 (target ~70+) momentum/breakout/hysteresis configs → `screen_results.tsv`. Approx frictions: T+2 fill lag, one-way cost buy 0.20% / sell 0.30% incl. spread+tax proxy, monthly/weekly first-trading-day signals replicating simulator rebalance calendar.
- [ ] Inspect screen ranking; pick top 2-3 distinct families; check parameter neighborhoods + subperiods in screen.
- [ ] Stage 2: `_vnstrat/strat-mom/strategies.py` — Strategy classes using only market.universe/bars/returns; `_vnstrat/strat-mom/verify.py` registers in-process and calls exact vnq.trials.run() (2016-2024, cost ssi/tcbs/retail) → `_vnstrat/strat-mom/trials.tsv`. Assert touches_oos==False, end≤2024-12-31.
- [ ] Audit: annual returns, 2016-19 vs 2020-24 split, ticker concentration from trades (diag script), neighborhood via trials or screen.
- [ ] Report `vnstrat-strat-mom.md` labeled VERIFIED vs SCREENED; git status clean for src/tests/root trials.tsv.
- [ ] Last action: `hc send t1qn "..."` with real VERIFIED ssi numbers.
