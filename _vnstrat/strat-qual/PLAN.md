# strat-qual plan (2026-12-13)

Scope: Price-Action Quality, Low-Beta/BAB, Return Consistency (Frog-in-the-Pan),
Downside-Risk factors only. In-sample 2016-01-01..2024-12-31, cost="ssi" primary.
Hurdle: CAGR > 15.56% (fund blend), ideally Sharpe > 0.95, MDD better than -39.6%.

- [x] Probe data <=2024-12-31 (54 tickers from 2015-01-05, VNINDEX from 2016-01-04, adj 5 tickers)
- [x] Stage 1: screen.py — 91 variants screened -> screen_results.tsv (SCREENED). Best: bab126_score2 15.27%
- [x] Stage 2: strategies.py (QualBab/QualWeeklyFrog/QualCapture/QualClenow, smoke-tested)
- [ ] Stage 2: verify.py — exact vnq.trials.run() ssi (+tcbs/retail on best) -> trials.tsv
- [ ] Robustness: annual returns, 2016-19 vs 2020-24 split, ticker concentration,
      parameter neighborhood, touches_oos check (audit.py)
- [ ] vnstrat-strat-qual.md report; git status clean for src/tests/root trials.tsv
- [ ] Last action: hc send t1qn "..."
