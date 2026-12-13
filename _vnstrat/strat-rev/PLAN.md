# strat-rev plan (2026-12-13)

Window strictly 2016-01-01..2024-12-31, touches_oos must be False. Hurdle: CAGR > 15.56% on cost=ssi (also report >9.73% market leg).

1. [ ] Stage 1 screen.py: load bars_daily+adj_factors <=2024-12-31 once, precedence dedup, feature matrices (short rets, RSI, MA trends, rel volume/value, OBV, up/down vol, VW mom, Amihud, vol/ATR squeeze, ADTV ranks). Screen >=20 configs in 5 families (pullback-in-uptrend, pure reversal W/M, volume surge, mid-cap/Amihud hybrid, squeeze). T+2 fills, buy 0.20%/sell 0.30% drag. Output screen_results.tsv.
2. [ ] Pick top 2-3 distinct families; implement strategies.py Market-only Strategy classes (universe+bars, own-series tails, hysteresis state reset).
3. [ ] verify.py: register in-process, exact vnq.trials.run ssi for top candidates + tcbs/retail on best + neighbors; audits (annual, subperiod 16-19 vs 20-24, ticker concentration, turnover).
4. [ ] vnstrat-strat-rev.md report; git status check src/tests/root trials unchanged.
5. [ ] Last action: hc send t1qn "..." per brief.

Notes: adj_factors only 5 tickers (BVH/SSI/VCB/VIC/VNM) - split artifacts in other names poison short-reversal signals; knife guards (min ret20/ret5, dd252 floor) included. Rolling features use 80% min_periods (halt blackout bug lesson from strat-mom).
