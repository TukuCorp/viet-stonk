# strat-combo plan (2026-12-13, in-sample 2016-01-01..2024-12-31 only)

Goal: >=3 distinct multi-factor/core-satellite/adaptive tactics beating BOTH
VNINDEX/E1VFVN30 (9.19%/9.73%) and fund blend_no_dcde (15.56%) on cost=ssi;
ideal Sharpe>0.95, MDD>-39.6%. Honest negative results allowed.

Stage 1 screen.py: load bars+adj once <=2024-12-31, precedence-resolved,
final adj for 5 adj tickers. Features: mom63/126/252, vol60, dvol60/126,
efficiency ratio 126, volume-confirmation (ADV20/ADV126), close/MA50/100/200,
drawdown-from-126d-high, 252d-high proximity, beta60, split_ever
(single-day adj return < -18%: impossible under VN bands => unadjusted
split/stock-dividend; 27/52 tickers affected, only 5 have adj_factors).
Configs (~40): orthogonal rank composites, quality funnels, core-satellite
(static+dynamic), monthly asymmetric exits + weekly drift-preserved stops,
multi-horizon/subportfolio ensembles, split-aware universe ablation,
regime throttles (MA100/150 tier, breadth). Monthly signals, T+2 fills,
buy 0.20%/sell 0.30% drag (~0.50% RT). Label SCREENED.

Stage 2 strategies.py+verify.py: top 2-3 distinct -> Market-only classes
(single bars call incl VNINDEX, own-series dropna features, no
vnq.store/vnq.sim imports), register in STRATEGIES, exact vnq.trials.run
ssi/tcbs/retail 2016-2024, trials.tsv in this folder, touches_oos False.

Audit: annual returns, 2016-19 vs 2020-24, ablation vs single-component,
ticker concentration from trades, parameter neighborhood, cost sensitivity.
Report vnstrat-strat-combo.md; last action hc send t1qn "...".
Never touch >=2025-01-01; never edit src/tests/root trials.tsv.
