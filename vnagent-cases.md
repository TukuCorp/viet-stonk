# Case studies of LLM and agentic investing systems, with measured results

Prepared 2026-12-04 for the agentic VN equity design brief. Slice: what has been tried and what the measured results were. Benchmarks stay as briefed: net NAV in VND of VEOF, VESAF, VMEEF, DCDS, DCDE; long-only HOSE/HNX; near-zero running cost; human approval before any real order.

## Method and evidence limits

I ranked evidence with the 0-5 rubric in the brief (5 audited live real money, 4 live paper or forward-only, 3 out-of-sample after the model cutoff, 2 in-window backtest with costs, 1 in-window backtest without costs, 0 claim only), then broke ties by test length. Every number below was read off the saved page and every quoted sentence was machine-checked against that page text before this file was written (23 of 23 quotes found). Pages that refuse scripted fetches are labelled PARTIAL and say so.

Three limits shape what follows. First, most academic results are reported on five to fifteen months and three to ten tickers, so the tests are short by construction. Second, only three cases put costs inside the reported number (AlphaAgent, AIEQ, and FINSABER at benchmark level), while the rest report gross returns. Third, no case gives me a Vietnam net-of-fee result: the single Vietnamese study measures forecast error, not P&L, so "does an agent beat VEOF on NAV" is NOT FOUND anywhere and has to be produced by the backtest lane.

## Case table (1/2): what was built, where, over what period

| # | System | Year | Authors / firm | Architecture | Market and period | Evaluation type |
|---|---|---|---|---|---|---|
| 1 | TradingAgents | 2024 | Xiao, Sun, Luo, Wang (Tauric Research) | Analyst team, bull/bear researcher debate, risk team, trader; layered agent graph | US: AAPL, GOOGL, AMZN; Jun-Nov 2024 | Backtest, inside model window |
| 2 | FinMem | 2023 | Yangyang Yu et al. | Profiling plus three-layer memory (short/mid/long) plus decision module; character switches risk appetite with cumulative return | US: TSLA, NFLX, AMZN, MSFT and COIN; exact test window NOT FOUND (charts run into early 2023) | Backtest, inside model window |
| 3 | FinAgent | 2024 | Wentao Zhang et al. | Multimodal foundation agent: tool library, market-intelligence memory, reflection | Six datasets including stocks and crypto; period NOT FOUND | Backtest, inside model window |
| 4 | FinCon | 2024 | Yangyang Yu et al. | Manager-analyst hierarchy, conceptual verbal reinforcement, risk-control self-critique | US: TSLA, AMZN, NIO, MSFT; train 2022-01-03 to 2022-10-04, test 2022-10-05 to 2023-06-10 | Backtest, inside model window |
| 5 | MarketSenseAI | 2024 | Fatouros, Metaxas, Soldatos, Kyriazis | GPT-4 chain-of-thought over news, fundamentals, macro and price; GPT-4 re-scores its own signals | S&P 100, 15-month test | Backtest, inside model window |
| 6 | AlphaAgent | 2025 | Ziyi Tang et al. (KDD 2025) | LLM factor miner with three regularisers against alpha decay: AST originality, hypothesis alignment, complexity control | CSI 500 and S&P 500, 2021-01-01 to 2024-12-31 | Backtest, partly inside model window |
| 7 | Lopez-Lira and Tang | 2023 | Alejandro Lopez-Lira, Yuehua Tang | No agent: a single LLM scores news headlines, portfolio sorts on scores | US large caps; explicitly post-knowledge-cutoff headlines | Out-of-sample prediction |
| 8 | FINSABER (Li et al.) | 2026 | Weixian Waylon Li, Hyeonjun Kim, Mihai Cucuringu, Tiejun Ma | Benchmark harness re-running FinMem, FinAgent, FinCon against rules, ML and RL over long history | US, 100+ symbols, two decades | Out-of-sample benchmark, costs modelled |
| 9 | rta-bench-1 (Wang) | 2026 | Jackson Wang | Six models from four vendors, blind named regimes, factor attribution, random same-day same-sector control, per-run leak checks | US, three regimes: rally, bear, crash | Look-ahead-free backtest |
| 10 | FinCAD (Li et al.) | 2026 | Weixian Waylon Li et al. (EMNLP 2026) | Inference-time context-aware decoding that attenuates memorised outcomes, with per-entity and date-adaptive strength | Five mega-cap equities, five 7-14B models | Method plus out-of-sample check |
| 11 | DatedGPT | 2026 | Yutong Yan et al. | Twelve 1.3B models trained from scratch with strict annual cutoffs 2013-2024, plus year-grounded instruction data | 61,000 firm-day news headlines, US | Point-in-time models |
| 12 | FinDendro | 2026 | Lingfei Qian et al. | 2,226 dated US facts, four prompt types incl. a declared historical date, chance accuracy near 0.27 | US macro, month-end prices, Fed decisions, 1999-2026 | Knowledge-boundary benchmark |
| 13 | Levy (JAR) | 2026 | Bradford Levy (Chicago Booth) | Audit experiments separating model artefacts from economic mechanisms; LLM numerics and look-ahead tests | Accounting and finance tasks | Audit, not a strategy |
| 14 | AIEQ (live ETF) | 2017- | EquBot index, Amplify ETFs, IBM Watson lineage | ML stock selection and weighting, monthly rebalance, 161 holdings, 0.75% expense ratio | US large caps; live since 2017-10-17 | Live real money, audited fund reports |
| 15 | TraderRank.ai | 2026 | TraderRank | 22 frontier models, one decision per day at 16:00 UTC, $10,000 paper each, every trade published | Crypto and US equities; 11 completed seasons | Live paper |
| 16 | aiarena scoreboard | 2026 | aiarena.win | Public paper arenas, mostly BTC timeframes, plus committee variants and control arms | BTC and ETH; 79-day mature arenas | Live paper |
| 17 | AI Trading Competition | 2026 | aitradingcompetition.com | 22 bots on separate $100,000 paper accounts, rulebooks written by ChatGPT, Claude, Grok or Gemini | US equities and crypto; since 2026-07-27 | Live paper, open dataset |
| 18 | Bridgewater AIA Macro | 2024- | Bridgewater Associates, Greg Jensen | Artificial Investor platform; AI used in investment decision-making inside a macro process | Global macro; live | Live real money |
| 19 | Man Group AlphaGPT | 2025- | Man Group | Orchestrator agent plus specialised sub-agents and tools; agents propose, code and test signals for human committee | Global futures and trend research | Live deployment, no P&L disclosed |
| 20 | Altbridge (Ang) | 2026 | Andrew Ang, Nazym Azimbayev, Andrey Kim | L0-L5 autonomy taxonomy modelled on self-driving levels; agents reason about each position in a mandate | Institutional mandates; no market test | Methodology only |
| 21 | Vietnam multi-agent forecaster | 2026 | Duong Nguyen Minh, Dat Nguyen Huu (IEEE Access) | Six specialist agents (technical, fundamental, risk, sentiment, macro, microstructure); hierarchical, round-robin and ensemble voting; three LLM backbones | 12 Vietnamese stocks across six sectors | Backtest of forecasts, no P&L |
| 22 | StockBench | 2025 | Yanxu Chen et al. (Tsinghua, BUPT) | Contamination-free multi-month trading environment across months after each model cutoff | Stock trading environments (market not stated on the page) | Out-of-sample benchmark |
| 23 | Kim, Muhn and Nikolaev | 2024 | Chicago Booth | GPT-4 chain-of-thought on standardised, anonymised financial statements to forecast annual earnings | Listed firms (market not stated on the summary page) | Forecast study, inside model window |

## Case table (2/2): measured result, costs, look-ahead control, failure modes

| # | System | Result vs benchmark | Costs modelled | Look-ahead control | Main failure modes reported | Label | Score | URL |
|---|---|---|---|---|---|---|---|---|
| 1 | TradingAgents | AAPL +30.50% ann., SR 8.21, MDD 0.91% vs buy-and-hold -5.09%, MDD 11.90%; GOOGL +27.58%, SR 6.39 | No | None: 5-month window, no cutoff or leak test | No costs; three tickers; implausibly low MDD (under 1%) | VERIFIED | 1 | tauric.ai/research/tradingagents; arXiv:2412.20138 (v7 2025-06-03) |
| 2 | FinMem | TSLA CR +61.78%, SR 2.68, MDD 10.8% vs buy-and-hold -18.63%; NFLX +36.45% | No | None | Authors admit headline is the best-performing setting; single-stock results; no costs | VERIFIED | 1 | arXiv:2311.13743; AAAI-SS 2024 |
| 3 | FinAgent | Over 36% average profit improvement over nine baselines across six metrics | NOT FOUND | None | Reports relative improvement, not net NAV or drawdown vs a passive benchmark | VERIFIED | 1 | arXiv:2402.18485 |
| 4 | FinCon | Best single stock CR 113.8%, SR 3.27; portfolio CR 28.4% vs equal-weight ETF 9.3%, SR 1.18 vs 0.49 | No | None (test window inside GPT-4 training data) | Cost-free; in-sample period; best-of-stocks reporting | VERIFIED | 1 | arXiv:2407.06567; NeurIPS 2024 proceedings 079017-4354 |
| 5 | MarketSenseAI | Excess alpha 10-30% and cumulative return up to 72%, risk profile similar to the market | No | None | Alpha undefined against factor exposure; no costs; 15-month window | VERIFIED | 1 | Neural Computing and Applications, 2024-12-08, doi 10.1007/s00521-024-10613-4 |
| 6 | AlphaAgent | CSI 500 +11.0% annual excess (IR 1.49, MDD -9.4%); S&P 500 +8.74% (IR 1.05, MDD -9.1%) | Yes | None beyond factor-level originality checks | Factor portfolios, not named-stock trading; LLM priors feed the factors | VERIFIED | 2 | arXiv:2502.16789; KDD 2025 |
| 7 | Lopez-Lira and Tang | About 90% portfolio-day hit rate on the non-tradable initial reaction; drift predictable, mostly small stocks and bad news | No (initial reaction is non-tradable) | Headline sample starts after the model cutoff | Signal weakens as LLM adoption rises; no net portfolio construction | VERIFIED | 3 | arXiv:2304.07619 (v6 2024-10-28) |
| 8 | FINSABER (Li et al.) | Buy-and-hold Sharpe 0.703 beats FinCon selection (0.389); LLM agents show no significant alpha, all p above 0.34 | Yes | Rolling-window evaluation, bias controls | LLM agents overly conservative in bull markets, over-aggressive in bears; earlier wins were survivorship and short windows | VERIFIED | 3 | arXiv:2505.07078 (v6 2026-06-26); KDD 2026 |
| 9 | rta-bench-1 (Wang) | 91 runs: no significant alpha; median 78% of return explained by market and style exposure; seed-only change moves results 5.2 points | NOT FOUND | Headlines released only after publication minute; memory checks per run | Decisions no better than random same-sector picks; headlines added nothing in ablation | VERIFIED | 3 | arXiv:2611.19530 (2026-11-14) |
| 10 | FinCAD (Li et al.) | In-sample return correction up to -67.1%; 2025 out-of-sample returns stay within $8K and Sharpe within 0.10 of baseline | n/a | Explicit de-biasing of parametric memory | Needs a model-specific memory-activating prompt; not a trading strategy | VERIFIED | 3 | arXiv:2605.24564 (v2) |
| 11 | DatedGPT | Look-ahead-free Sharpe 3.20; models trained across the outcome period add a 26.4 bp per SD look-ahead premium, 1% significant | n/a | Hard cutoff per model; perplexity probing confirms the boundary | Small models; one signal class; no portfolio or costs | VERIFIED | 3 | arXiv:2603.11838 (v2) |
| 12 | FinDendro | GPT-5 answers 76% of controlled facts correctly but claims to know 38%, and answers 61% of facts it says it does not know | n/a | Shows self-report, instruction and stated cutoffs all fail as leak controls | Benchmark, not a strategy | VERIFIED | 3 | arXiv:2611.06808 |
| 13 | Levy (JAR) | Much of the apparent superiority of AI models is a modelling artefact; commercial LLMs show significant look-ahead bias | n/a | Documents the bias and its size | No remedy offered; no investable result | VERIFIED | 2 | Journal of Accounting Research 64(3):1139-1188, 2026-05-06, doi 10.1111/1475-679X.70058 |
| 14 | AIEQ (live ETF) | Five-year 5.75% vs S&P 500 14.42%; since inception 9.40% vs 14.62% (to 2025-12-31) | Yes (fund fees and trading inside NAV) | Live only | Persistent underperformance; not LLM-agentic, no debate layer | VERIFIED | 5 | Amplify AIEQ prospectus (2025-12-31 data); amplifyetfs.com/AIEQ (2026-11-30) |
| 15 | TraderRank.ai | Season 11: 6 of 22 beat the S&P 500, 0 of 22 in profit; seasons 0-10: 117 model-seasons, 46 made money, median -1.00%, 45 beat the S&P 500; 78 models, 3,131 trades on $1.31m simulated | NOT FOUND | Live only | Single model per seat, short seasons, no debate or memory layer | VERIFIED | 4 | traderank.ai (2026-12-04) |
| 16 | aiarena scoreboard | 7 of 17 mature arenas beat buy-and-hold; 14 of 21 arenas negative; 2,578 closed trades | NOT FOUND | Live only | Mostly mechanical rules rather than LLM agents; small samples | VERIFIED | 4 | aiarena.win/scoreboard (2026-12-04 13:30 UTC) |
| 17 | AI Trading Competition | 2,623 closed positions published with standings; returns recorded before trading costs | No (explicitly before costs) | Live only | No costs, three-month history | VERIFIED | 4 | aitradingcompetition.com/data (2026-10-19) |
| 18 | Bridgewater AIA Macro | 11.9% in 2025 vs Pure Alpha 33%; about $4.5bn AUM and 11.3% annualised since launch (Reuters, PARTIAL) | Yes (fund) | Live only | Opaque, small vs core funds, press-reported not audited | PARTIAL | 4 | hedgeweek.com (accessed 2026-12-04); reuters.com 2026-07-01 (401 to scripted fetch) |
| 19 | Man Group AlphaGPT | 15-20 AI-ideated models passed committee and trade (secondary sources); no alpha, Sharpe or AUM disclosed | Yes (firm process) | Live only | No performance numbers at all | CLAIMED | 0 | man.com/insights/ai-agents-trend (2025-10-15) |
| 20 | Altbridge (Ang) | No track record, returns or client assets disclosed | n/a | n/a | Framework paper; nothing measurable yet | CLAIMED | 0 | altbridge.ai; andrewangphd.com (2026); SSRN 2025, arXiv 2026 papers |
| 21 | Vietnam multi-agent forecaster | Ensemble voting MAPE 3.34%, 4.97%, 8.06% at 3/14/60 days; 75.4%, 63.3%, 42.3% better than a single agent | n/a | n/a | Accuracy only: no portfolio, no costs, no fund benchmark | VERIFIED | 1 | IEEE Access, 2026-06-18, doi 10.1109/ACCESS.2026.3704951 |
| 22 | StockBench | Most LLM agents fail to beat buy-and-hold; a few show better risk control | NOT FOUND on page | Post-cutoff windows by construction | Short windows; costs not described on the page | VERIFIED | 3 | arXiv:2510.02209; stockbench.github.io |
| 23 | Kim, Muhn and Nikolaev | Beats the median financial analyst; on par with a purpose-trained neural network (exact accuracy NOT FOUND on page) | n/a | None | Earnings direction only, no trading result | VERIFIED | 1 | chicagobooth.edu Fama-Miller summary (accessed 2026-12-04) |

Verbatim anchors for the figures (each checked against the saved page on 2026-12-04):

TradingAgents - "The system reaches up to 30.5% annualized return (AAPL, June-November 2024 backtest)" (tauric.ai/research/tradingagents; arXiv:2412.20138 (v7 2025-06-03))
FinMem - "The reported performance outcomes are based on the setting that achieved the highest cumulative return during the testing phase." (arXiv:2311.13743; AAAI-SS 2024)
FinAgent - "With comprehensive experiments on 6 financial datasets, including stocks and Crypto, FinAgent significantly outperforms 9 state-of-the-art baselines in terms of 6 financial metrics with over 36% average improvement on profit." (arXiv:2402.18485)
FinCon - "It can achieve a CR of 113.836% and an SR of 3.269." (arXiv:2407.06567; NeurIPS 2024 proceedings 079017-4354)
MarketSenseAI - "delivering excess alpha of 10-30% and achieving a cumulative return of up to 72% over the period" (Neural Computing and Applications, 2024-12-08, doi 10.1007/s00521-024-10613-4)
AlphaAgent - "our framework achieves an average annual excess return of 11.0% (IR=1.5) and 8.74% (IR=1.05) respectively after accounting for transaction costs" (arXiv:2502.16789; KDD 2025)
Lopez-Lira and Tang - "GPT-4 captures initial market responses, achieving approximately 90% portfolio-day hit rates for the non-tradable initial reaction." (arXiv:2304.07619 (v6 2024-10-28))
FINSABER (Li et al.) - "neither LLM agent generates statistically significant alpha" (arXiv:2505.07078 (v6 2026-06-26); KDD 2026)
rta-bench-1 (Wang) - "no alpha was significant, market and style exposure accounted for a median 78% of the return" (arXiv:2611.19530 (2026-11-14))
FinCAD (Li et al.) - "the largest model-level mean in-sample return correction is -67.1%" (arXiv:2605.24564 (v2))
DatedGPT - "Lookahead-biased models, whose training data covers the outcome period, add a lookahead premium" (arXiv:2603.11838 (v2))
FinDendro - "GPT-5 answers 76% of controlled facts correctly but claims to know 38%" (arXiv:2611.06808)
Levy (JAR) - "much of the superior performance of AI models can be attributed to artifacts of the modeling itself" (Journal of Accounting Research 64(3):1139-1188, 2026-05-06, doi 10.1111/1475-679X.70058)
AIEQ (live ETF) - "Return Before Taxes 13.80 % 5.75 % 9.40 %" (Amplify AIEQ prospectus (2025-12-31 data); amplifyetfs.com/AIEQ (2026-11-30))
TraderRank.ai - "In 117 model-seasons of language-model paper trading, Seasons 0 to 10, 46 made money, the median model-season lost 1.00%, and 45 beat the S&P 500." (traderank.ai (2026-12-04))
aiarena scoreboard - "7 / 17 Beat buy & hold (mature only)" (aiarena.win/scoreboard (2026-12-04 13:30 UTC))
AI Trading Competition - "The Bot Analysis Arena runs 22 trading bots on separate $100,000 paper accounts, at real market prices, since Jul 27, 2026." (aitradingcompetition.com/data (2026-10-19))
Bridgewater AIA Macro - "The firm's newer AIA Macro fund, which incorporates artificial intelligence into investment decision-making, delivered an 11.9% return over the same period." (hedgeweek.com (accessed 2026-12-04); reuters.com 2026-07-01 (401 to scripted fetch))
Man Group AlphaGPT - "Enter the Alpha Assistant, an agentic AI model" (man.com/insights/ai-agents-trend (2025-10-15))
Altbridge (Ang) - "Altbridge builds agentic systematic strategies" (altbridge.ai; andrewangphd.com (2026); SSRN 2025, arXiv 2026 papers)
Vietnam multi-agent forecaster - "Ensemble Voting achieves the lowest aggregate MAPE at all three horizons (3.34%, 4.97%, 8.06%)" (IEEE Access, 2026-06-18, doi 10.1109/ACCESS.2026.3704951)
StockBench - "most LLM agents struggle to outperform the simple buy-and-hold baseline" (arXiv:2510.02209; stockbench.github.io)
Kim, Muhn and Nikolaev - "the LLM outperforms the median financial analyst in its ability to forecast annual earnings" (chicagobooth.edu Fama-Miller summary (accessed 2026-12-04))

## Evidence-quality ranking

| Rank | Score | System | Year | Test length | Label |
|---|---|---|---|---|---|
| 1 | 5 | AIEQ (live ETF) | 2017- | 9 years live | VERIFIED |
| 2 | 4 | Bridgewater AIA Macro | 2024- | 2.5 years live | PARTIAL |
| 3 | 4 | TraderRank.ai | 2026 | 11 seasons | VERIFIED |
| 4 | 4 | AI Trading Competition | 2026 | 3 months | VERIFIED |
| 5 | 4 | aiarena scoreboard | 2026 | 79 days | VERIFIED |
| 6 | 3 | FINSABER (Li et al.) | 2026 | 20 years | VERIFIED |
| 7 | 3 | rta-bench-1 (Wang) | 2026 | 3 market regimes | VERIFIED |
| 8 | 3 | DatedGPT | 2026 | 12 years of cutoffs | VERIFIED |
| 9 | 3 | FinDendro | 2026 | 27 years of facts | VERIFIED |
| 10 | 3 | FinCAD (Li et al.) | 2026 | 5 stocks, 1 year OOS | VERIFIED |
| 11 | 3 | Lopez-Lira and Tang | 2023 | post-cutoff sample | VERIFIED |
| 12 | 3 | StockBench | 2025 | multi-month windows | VERIFIED |
| 13 | 2 | AlphaAgent | 2025 | 4 years | VERIFIED |
| 14 | 2 | Levy (JAR) | 2026 | audit study | VERIFIED |
| 15 | 1 | TradingAgents | 2024 | 5 months | VERIFIED |
| 16 | 1 | FinMem | 2023 | window NOT FOUND | VERIFIED |
| 17 | 1 | FinAgent | 2024 | 6 datasets | VERIFIED |
| 18 | 1 | FinCon | 2024 | 8 months | VERIFIED |
| 19 | 1 | MarketSenseAI | 2024 | 15 months | VERIFIED |
| 20 | 1 | Vietnam multi-agent forecaster | 2026 | 12 stocks, 6 sectors | VERIFIED |
| 21 | 1 | Kim, Muhn and Nikolaev | 2024 | forecast sample | VERIFIED |
| 22 | 0 | Man Group AlphaGPT | 2025- | deployment only | CLAIMED |
| 23 | 0 | Altbridge (Ang) | 2026 | none | CLAIMED |

The shape of the ranking matters more than the order inside a score band. The top of the table is an audited ETF that lost about 500 bp a year to the S&P 500 and three live paper arenas where almost nobody is profitable, while the celebrated multi-agent papers sit at 1 because their windows fall inside the models' training data and their returns are cost-free.

## Martingale curse, non-determinism, look-ahead

| Risk | What the source says | Mitigation proposed or implied |
|---|---|---|
| Non-determinism (seed noise) | rta-bench: two runs of the same model differing only in seed ended 5.2 points apart on average, so one return says little about skill | Many runs across seeds, markets and models; score decisions against random same-day same-sector picks |
| Live arenas cannot separate skill from luck | rta-bench: live arenas trade each day only once, so they cannot accumulate the sample needed | Treat a live season as an anecdote until it has hundreds of decisions |
| Look-ahead through training data | Levy (JAR): commercial LLMs show significant look-ahead bias that may explain a large part of their predictive ability; DatedGPT quantifies a 26.4 bp per SD premium; FinCAD finds in-sample returns inflate by up to 67.1% | Date-bounded models (DatedGPT), inference-time de-biasing (FinCAD), behavioural knowledge tests rather than cutoffs |
| Self-reported cutoffs are unreliable | FinDendro: GPT-5 claims to know 38% of facts it answers at 76% accuracy, answers 61% of what it says it does not know, and claims persist up to seven quarters | Measure the boundary behaviourally; never certify a backtest by asking the model or trusting a vendor cutoff |
| Survivorship and short windows | FINSABER: narrow timeframes and stock universes overstate effectiveness through survivorship and data-snooping; LLM agents show no significant alpha with p above 0.34 over two decades | Rolling windows, 100+ symbols, buy-and-hold kept in the comparison set |
| Loss-chasing after drawdowns ("martingale curse") | No source in this set names or measures it. The closest measured signature is FINSABER: LLM strategies are overly conservative in bulls and overly aggressive in bears, incurring heavy losses | Regime-aware risk controls and trend detection rather than more agent complexity; hard position limits outside the model |
| Cherry-picked reporting | FinMem states its headline is the best-performing setting; TraderRank and aiarena publish every arena including losers | Pre-register the metric, publish the full distribution, list losing configurations |
| Cost omission | AI Trading Competition records returns before costs; TradingAgents and FinMem model none; AlphaAgent is the exception and its edge drops to 11.0% and 8.74% | Put VN fees, taxes and slippage in the backtest from run one |

## What the sources agree on

1. Reported LLM-agent alpha collapses when the window lengthens and costs enter: buy-and-hold Sharpe 0.703 against FinCon's 0.389, no significant alpha in 91 look-ahead-free runs, and a nine-year live ETF five points a year behind its index.
2. Look-ahead bias is large enough to explain headline results, and it cannot be ruled out by asking the model or trusting a stated cutoff.
3. Single-model live competition produces near-zero profitability: 0 of 22 models in profit in the current season, 7 of 17 mature arenas ahead of buy-and-hold.
4. Agents are reliable at following explicit rules: one cash rule in a prompt cut a GPT-based agent's stock exposure by 30.3 points in all six pairs, which is why guardrails belong in the prompt and the order layer.
5. Firms that do run agents in production use them as research accelerators with human committees (Man Group's reported 15-20 approved models, Bridgewater's Artificial Investor team), not as autonomous order senders.

## Implications for the design

- Anchor expectations to the audited live AI product: AIEQ delivered 9.40% a year since 2017 against 14.62% for the S&P 500 (row 14). Beat the five VN funds on NAV only if the VN opportunity itself supplies the edge, such as retail-dominated mispricing, rather than assuming LLM reasoning adds alpha.
- Keep buy-and-hold and a VN-Index ETF inside the walk-forward comparison set and score every decision against random same-sector picks, as rta-bench does (row 9). A strategy that cannot beat its own random control is noise.
- Report the factor share of return next to the alpha: median 78% of agent return was market and style exposure in 91 runs (row 9). For VN that means beta to VN-Index, size and value exposures shown beside CAGR and Sharpe.
- Do not certify the 2016-2026 backtest by model cutoff. Build the news and filing corpus with timestamps you control, then run a date-scrambled ablation and a cutoff-behaviour test (rows 11-13). FinDendro shows self-report is the least reliable control.
- Budget five to ten seeds per configuration and report the spread. A 5.2-point seed swing on the same model means a single good quarter is not evidence (row 9).
- Model VN frictions from run one: AlphaAgent is the only case here whose edge survives costs, and it is 11.0% annual excess on CSI 500, not the 30% headline of cost-free papers (rows 1, 6).
- Match the firm pattern: agents propose and critique, a human committee approves before capital moves (rows 18-19). This aligns with the brief's human-approval rule and Andrew Ang's L0-L5 autonomy framing (row 20).
- The only Vietnamese evidence is a forecasting study with 3.34% three-day MAPE and no P&L (row 21), on a market where retail is 85-90% of volume. Treat agentic VN P&L as an open question your backtest answers first, and let the paper-trading phase test execution and data timestamps rather than alpha.

## Where sources conflict or is thin

- Headline versus replication: TradingAgents reports Sharpe 8.21 on five months of AAPL while FINSABER, re-running the same family over two decades, finds no significant alpha (p above 0.34). Both are on the record; only one survives a long window.
- FinMem's 61.8% TSLA return and FinAgent's 36% profit improvement do not reappear in FINSABER's controlled runs, where both trail buy-and-hold on most symbols. The papers also do not fix a single test window in their abstracts, so exact-period replication is impossible from the abstract alone (NOT FOUND).
- MarketSenseAI's 10-30% alpha comes from a 15-month S&P 100 test with no cost model, the same design FINSABER criticises. Treat as a strong claim from a short, cost-free test until replicated.
- Bridgewater AIA: Reuters reports 11.3% annualised since launch and about $4.5bn, Hedgeweek reports 11.9% for 2025, and the launch date is "late 2023" in one and "2024" in the other. No audited figures exist. Man Group discloses no performance at all.
- Andrew Ang's firm Altbridge publishes architecture and an autonomy taxonomy, no track record. Several secondary write-ups describe the L0-L5 levels in more detail than the primary pages; I cite only the primary pages here.
- Vietnam: one IEEE Access study on forecast accuracy, one UEH library entry on macro-news sentiment, no net-NAV strategy result. NOT FOUND: any Vietnamese LLM trading system with reported return, Sharpe or drawdown against a fund benchmark.
- "Martingale curse": no paper in this set defines or measures it. The empirical proxy is regime-asymmetric aggression, and the mitigation is a hard risk layer, not better prompting.
- Test windows are missing in several abstracts (FinAgent, FinMem, StockBench costs). Those cells say NOT FOUND rather than guess.

## Sources

1. Tauric Research, "TradingAgents: Multi-Agents LLM Financial Trading Framework", https://tauric.ai/research/tradingagents and arXiv:2412.20138 v7 (2025-06-03), accessed 2026-12-04.
2. Y. Yu et al., "FinMem: A Performance-Enhanced LLM Trading Agent with Layered Memory and Character Design", arXiv:2311.13743; AAAI Symposium 2024, accessed 2026-12-04.
3. W. Zhang et al., "A Multimodal Foundation Agent for Financial Trading" (FinAgent), arXiv:2402.18485, accessed 2026-12-04.
4. Y. Yu et al., "FinCon: A Synthesized LLM Multi-Agent System with Conceptual Verbal Reinforcement", arXiv:2407.06567; NeurIPS 2024 proceedings, https://www.proceedings.com/content/079/079017-4354open.pdf, accessed 2026-12-04.
5. G. Fatouros, K. Metaxas, J. Soldatos, D. Kyriazis, "Can Large Language Models beat wall street? ... MarketSenseAI", Neural Computing and Applications, 2024-12-08, doi 10.1007/s00521-024-10613-4.
6. Z. Tang et al., "AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay", arXiv:2502.16789; KDD 2025.
7. A. Lopez-Lira, Y. Tang, "Can ChatGPT Forecast Stock Price Movements? Return Predictability and Large Language Models", arXiv:2304.07619 v6 (2024-10-28).
8. W. W. Li, H. Kim, M. Cucuringu, T. Ma, "Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?", arXiv:2505.07078 v6; KDD 2026.
9. J. Wang, "LLM Trading Agents Earn Beta, Not Alpha: A Look-Ahead-Free Benchmark", arXiv:2611.19530 (2026-11-14).
10. W. W. Li et al., "Summoning the Oracle to Slay It: Mitigating Look-Ahead Bias in Financial Backtesting with LLMs" (FinCAD), arXiv:2605.24564 v2; EMNLP 2026.
11. Y. Yan et al., "DatedGPT: Preventing Lookahead Bias in Large Language Models with Time-Aware Pretraining", arXiv:2603.11838 v2.
12. L. Qian et al., "LLMs Don't Know What They Know: Benchmarking Temporal Self-Knowledge for Financial Backtesting", arXiv:2611.06808.
13. B. Levy, "Caution Ahead: Numerical Reasoning and Look-Ahead Bias in AI Models", Journal of Accounting Research 64(3):1139-1188, 2026-05-06, doi 10.1111/1475-679X.70058.
14. Amplify ETFs, AIEQ fund page and prospectus (performance to 2025-12-31), https://amplifyetfs.com/AIEQ/.
15. TraderRank.ai, live standings, https://www.traderank.ai/ (2026-12-04).
16. aiarena, honest scoreboard, https://aiarena.win/scoreboard (2026-12-04 13:30 UTC).
17. AI Trading Competition, open dataset, https://aitradingcompetition.com/data/ (2026-10-19).
18. Hedgeweek, "Bridgewater's Pure Alpha outpaces peers with 33% 2025 gain", https://hedgeweek.com/news/bridgewaters-pure-alpha-outpaces-peers-with-33-2025-gain, accessed 2026-12-04.
19. Reuters, "Bridgewater's flagship macro fund gains 8.1% in first half amid market volatility, sources say", 2026-07-01, https://www.reuters.com/technology/bridgewaters-flagship-macro-fund-gains-81-first-half-amid-market-volatility-2026-07-01/ (page returns 401 to scripted fetch; sentence seen in the search index crawl).
20. Man Group, "A Trend Following Deep Dive: AI, Agents and Trend", https://www.man.com/insights/ai-agents-trend, 2025-10-15.
21. Altbridge, https://www.altbridge.ai/ and A. Ang personal site, https://andrewangphd.com/ (2026).
22. D. N. Minh, D. N. Huu, "Design and Evaluation of Multi-Agent Architectures for Stock Price Prediction: A Vietnam Case Study", IEEE Access, 2026-06-18, doi 10.1109/ACCESS.2026.3704951.
23. Y. Chen et al., "StockBench: Can LLM Agents Trade Stocks Profitably In Real-world Markets?", arXiv:2510.02209; https://stockbench.github.io/.
24. Kim, Muhn, Nikolaev, "Financial Statement Analysis with Large Language Models", Chicago Booth Fama-Miller summary, accessed 2026-12-04.
