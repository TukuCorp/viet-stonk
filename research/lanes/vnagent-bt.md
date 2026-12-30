# Backtest and validation protocol for a VN long-only agentic strategy

Lane: bt. Folder: viet-stonk. Date: 2026-12-04 (UTC+7). Output: this file.
Scope: how to test an agentic, long-only HOSE/HNX strategy honestly against five domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on net NAV in VND, plus the Vietnam market frictions a simulator must model. No trading code was written and no existing file was edited.

## Method and evidence limits

I ran 38 web searches and fetched pages with two Python helpers (HTML text extraction with a reader-proxy fallback, and PDF text extraction). Quotes below are copied from the fetched text, not from memory. Where a site returned 403 to the fetcher (thuvienphapluat.vn, exchange PDFs behind bot protection, Taylor and Francis, ScienceDirect abstract pages, OECD HTML), I used the crawl excerpt returned by the search backend and labelled the row PARTIAL; the original URL is still given. No number in this file is invented.

Labels: VERIFIED means I saw the sentence on the cited page, or on the page as crawled by the search backend on 2026-12-04. PARTIAL means the rule is documented but the exact current wording, date or scope was not fully confirmed. CLAIMED means it is the subject's own forecast or marketing. NOT FOUND means I looked and did not find a public rule.

Three assumptions are stated rather than verified, and are used only in the power section: (a) monthly strategy-to-fund return differences have 4-10 percent annualised volatility; (b) the five funds are treated as one benchmark with roughly 0.7 annual Sharpe; (c) the strategy and the benchmark are 0.9 correlated month to month. Each is varied in a sensitivity table so the reader can substitute their own.

## 1. Vietnam frictions table

Prices in VND. "Model" means what the backtester should do, not what a broker does.

| # | Friction | Value (as of 2026) | Effective | How to model | Label | Evidence, URL, date |
|---|---|---|---|---|---|---|
| F1 | Settlement cycle | T+2 for stocks, fund certificates and covered warrants; T+1 for listed corporate bonds | 29 Aug 2022 (VSD decisions 109 and 110/QD-VSD, 19 Aug 2022) | Cash and shares both land at T+2. No same-day cash recycling. Charge funding for two business days on every buy. | VERIFIED | Q: "Settlement is carried out according to the results of multilateral clearing with a settlement time of T+1 for listed corporate bond transactions and T+2 for stock, fund certificate, and secured warrant transactions." vsdc.vn/en/sd [S1], accessed 2026-12-04 |
| F2 | Earliest resale of a bought position | Shares and cash are credited before 13:00 on T+2, so a position bought on T can be sold in the T+2 afternoon session. There is no true T+0 round trip. | 29 Aug 2022 | A signal computed at close on day T can execute at the earliest in the afternoon of T+2. Add a two-session lag between signal and fill, and do not allow buy-then-sell inside the same two sessions. | VERIFIED | Q: "Nhà đầu tư giao dịch mua/bán chứng khoán ngày 25/08/2022 (ngày T+0) sẽ nhận được chứng khoán/tiền trước 13h ngày 29/08/2022 (ngày T+2) để có thể thực hiện mua/bán chứng khoán trong phiên giao dịch buổi chiều cùng ngày." dnse.com.vn [S2], published 2022-08, accessed 2026-12-04 |
| F3 | T+0 and T+1 roadmap | Not operational in 2026. KRX gives "the infrastructure for intraday trading"; brokers forecast a T+1 cycle and a T+0 pilot in 2026. | Planned, no effective date | Do not credit same-day turnover. Keep the 2026-27 test period on T+2 and treat any future T+0 as a separate regime with its own out-of-sample block. | PARTIAL | Q: "Shortening the settlement cycle to T+1. ... Testing and official launch of T+0 (intraday trading)." vndirect.com.vn/Navigating2026 [S17b], 2026; OECD: KRX "provides the infrastructure for intraday trading" [S12], Nov 2026 |
| F4 | Daily price bands | HOSE plus or minus 7 percent, HNX 10 percent, UPCoM 15 percent, against the reference price | Long-standing; unchanged 2016-2026 | Clamp each stock's daily return to the band before computing portfolio returns. A strategy that needs a 12 percent move in one day is untradeable on HOSE. | VERIFIED | Q: "The daily price limit for stocks is ±7% on HOSE, ±10% on HNX and ±15% on UPCoM, relative to the reference price." shinhansec.com.vn/en/support/faq/securities-trading [S4], accessed 2026-12-04 |
| F5 | First-day and post-suspension bands | HOSE 20 percent, HNX 30 percent, UPCoM 40 percent on the first trading day or after a 25-session halt | Current rule | New listings and re-listings need a separate band. Most backtests silently apply the normal 7 percent and misprice IPO-day returns. | VERIFIED | Q: "Different limits apply on the first trading day of a newly listed stock or a stock resuming trading after 25 sessions (±20% on HOSE, ±30% on HNX, ±40% on UPCoM)." [S4] |
| F6 | Limit lock and the ceiling queue | At the ceiling there may be no sellers, so a buy order can sit unfilled all session even though the screen shows a price | Structural | Do not fill at the ceiling or floor unless volume at that price is positive. If the model assumes a fill, haircut the next-day return by the band and add an unfilled-order probability that rises with the size of the move. | PARTIAL | Q: "Ceiling price (Max price) = Reference price x (100% + Price range)" ssi.com.vn/en/individual-customer/transaction-regulation-on-hsx [S3], accessed 2026-12-04 (band mechanics verified; queue behaviour is structural and not published) |
| F7 | Lot size | Board lot 100 shares, maximum 500,000 shares per order; odd lots 1-99 shares, limit orders only | 4 Jan 2021, HOSE decision 894/QD-SGDHCM (previously 10 shares) | Round every order to 100 shares. For a 20,000 VND stock the minimum ticket is 2 million VND, which binds small portfolios and makes equal-weighting impossible below roughly 50 names with a 1 billion VND book. | VERIFIED | Q: "In addition to round lots (100 shares or more, in multiples of 100), you can trade odd lots of 1–99 shares on all three exchanges" [S4]; lot change from 10 to 100 units on 4 January 2021: hsc.com.vn notice [S7], 2020-12-31 (page crawl; direct fetch blocked) |
| F8 | Maximum order size | 500,000 shares, closed-end fund certificates, ETFs and warrants per board-lot order | Current HOSE rule | Cap order size and split large trades, which adds market impact for size above roughly 500,000 shares. | VERIFIED | Q: "The maximum volume of a board-lot order placed cannot exceed 500,000 shares, closed-end fund certificates, ETF funds and warrants" fpts.com.vn HOSE trading regulations [S5], accessed 2026-12-04 |
| F9 | Tick sizes | HOSE: 10 VND under 10,000; 50 VND from 10,000 to 49,950; 100 VND at 50,000 and above. HNX and UPCoM 100 VND. ETFs and covered warrants 10 VND at all levels. | Current | Round limit prices to the tick grid. Ignore the rounding and a mean-reversion model will "buy" at prices that cannot exist. | VERIFIED | Q: "1. Stocks, Closed-end fund certificates ... < 10.000 ... 10 VND ... 10.000 - 49.950 ... 50 VND ... >= 50.000 ... 100 VND" shinhansec.com.vn/en/support/margin-products/underlying-securities-trading-rules [S6], accessed 2026-12-04 |
| F10 | Trading sessions | ATO call auction 09:00-09:15; continuous 09:15-11:30 and 13:00-14:30; ATC call auction 14:30-14:45 | Current HOSE rule | Use the ATC print as the official close, not the last continuous trade. Model ATO/ATC as auctions where the fill price is the auction clearing price and the order cannot be amended. | VERIFIED | Q: "9:00 - 9:15" ATO, "13:00 - 14:30" continuous, "14:30 - 14:45" ATC: fpts.com.vn HOSE trading regulations [S5]; SSI shows "9h00 - 9h15" and "14h30 - 14h45" [S3] |
| F11 | Retail commission | Roughly 0.15-0.35 percent per side, falling with account size; 0.12 percent is quoted at the top tier and 0.35 percent at the bottom | Varies by broker; schedules effective 2025-2026 | Use 0.25 percent per side as the base case and 0.15 percent as the best case. On monthly 30 percent turnover that is about 1.8 percent a year of cost. | VERIFIED | Q: "Domestic customer" ... "0.25%" ... "0.15%" (rate table, cells separated on the page) shinhansec.com.vn/en/customer-support/fee.html [S8], effective 2026-09-10; Maybank tariff: "0.12%" ... "0.22%" ... "0.25%" [S9], accessed 2026-12-04 |
| F12 | Personal income tax on sales | 0.1 percent of gross sale proceeds, not of profit | 0.1 percent rate unchanged since 2013 (Circular 111/2013); reconfirmed in PIT Law 109/2025 passed 10 Dec 2025 | Charge 0.1 percent of sale value on every sell, win or lose. A losing trade still pays tax, which makes high-turnover strategies worse than the commission line suggests. | VERIFIED | Q: "Personal income tax on income from securities transfer shall be determined as the transfer price multiplied (x) by the tax rate of 0.1% for each transfer." english.luatvietnam.vn, Law 109/2025/QH15 [S10], accessed 2026-12-04 |
| F13 | Dividend tax | 5 percent on cash dividends for resident individuals; stock dividends taxed when the shares are later sold | Circular 111/2013, Article 10 | Net cash dividends by 5 percent in the total-return series. Do not tax stock dividends at receipt. | VERIFIED | Q: "Residential individuals 5% (Clause 2, Article 10, Circular 111)" ssiam.com.vn prospectus [S11], 2024 |
| F14 | Foreign ownership limits | Banking 30 percent (49 percent for weak banks in mandatory transfers); conditional sectors default 50 percent; other sectors have no statutory cap but companies may fix a charter cap | Decree 01/2014 as amended; Decree 155/2020; 2020 Investment Law negative list | Irrelevant to a domestic retail book's ability to buy, but it drives foreign flow and index events. Do not let a model buy a name whose foreign room is zero if the strategy is meant to mimic foreign flow. | VERIFIED | Q: "a residual default limit of 50% for business lines subject to conditional market access for foreign investors where no specific foreign ownership limit is prescribed" and "Banking 30% (up to 49% ...)" oecd.org Capital Market Review of Viet Nam 2026 [S12], Nov 2026 (HTML crawl) |
| F15 | Effect of FOL reform | Average FOL across HOSE-listed issuers rose from 41.7 to 44.6 percent after the 2024-25 reform | Reform implemented 2024-2025 | Treat FOL changes as a slow-moving flow factor. A rising aggregate room is a small tailwind for large caps and should not be mistaken for alpha. | VERIFIED | Q: "the average FOL across HOSE-listed issuers rose from 41.7% to 44.6% in the months following its implementation" [S12] |
| F16 | Margin trading | Initial margin at least 50 percent; maintenance margin at least 30 percent under the SSC decision; brokers in practice call at higher maintenance levels | SSC Decision 87/QD-UBCK, 25 Jan 2017 | If the strategy uses margin, model the broker's call level (commonly 80 percent of the initial ratio) rather than the regulatory floor, and force liquidation in a gap-down. For the base case, run unlevered. | PARTIAL | Q: "The broker shall regulate the initial margin ratio which shall not be less than 50%." and "The broker shall regulate the maintenance margin ratio which shall not be less than 30%." ssc.gov.vn, Decision 87/QD-UBCK English translation [S13], 2017 (not re-verified as still in force in 2026) |
| F17 | Short selling | Not allowed for ordinary investors; the only short exposure is covered warrants and index futures | Current | Long-only is a rule, not a preference. No negative weights, no pair trades that short the loser. | VERIFIED | Q: "Short-selling of securities is currently not allowed" Deutsche Bank, Navigating ASEAN-6 Capital Markets 2025 [S14], 2025 |
| F18 | KRX system go-live | New trading system live 5 May 2025, replacing the overloaded legacy platform; adds order types and capacity | 5 May 2025 | Any backtest spanning May 2025 crosses a microstructure break: throughput, order types and closing-auction behaviour changed. Estimate the strategy separately before and after. | VERIFIED | Q: "On the morning of May 5, 2025, the new information technology system (KRX System) was officially launched" ssc.gov.vn [S15], 2025-05-05 |
| F19 | FTSE Russell upgrade | Vietnam reclassified from Frontier to Secondary Emerging, effective at the open on Monday 21 September 2026; confirmed 7 April 2026 | 21 Sep 2026 | Index-driven foreign buying starts in September 2026. Keep 2026 as a separate out-of-sample block and do not extrapolate pre-2026 liquidity to post-inclusion. | VERIFIED | Q: "Vietnam reclassified from Frontier to Secondary Emerging market status." lseg.com press release [S16], Sep 2026; effective date in FTSE country classification paper: "effective from the open on Monday 21 September 2026" [S17] |
| F20 | MSCI status | Still Frontier; the 2026 Global Market Accessibility Review keeps Vietnam in the Frontier bucket and flags foreign ownership and information flow | June 2026 review | The MSCI upgrade is not a 2026 catalyst. Do not build a trade around it. | VERIFIED | Q: "MSCI Emerging Market classification remains outstanding, with the MSCI 2026 Global Market Accessibility Review retaining Viet Nam in the Frontier bucket" [S12] |
| F21 | Fund fee drag | VEOF management fee 1.75 percent a year plus administration; DCDS up to 2.0 percent of NAV a year | Current prospectuses | Compare net to net: the benchmark NAVs already carry these fees, so the agent starts roughly 1.75-2.0 percent a year ahead before any skill. Do not also subtract the fund fee from the benchmark. | VERIFIED | Q: "Management fee 1.75% per annum" vinacapital.com VEOF factsheet [S18], Jan 2026; "Management Fee Up to 2%/NAV/year" masvn.com DCDS factsheet [S19], Sep 2025 |
| F22 | Fund liquidity and ADTV thresholds | No public numeric ADTV cap found in the VEOF or DCDS material. The funds describe liquidity risk qualitatively; Circular 98/2020 constrains concentration and fund-of-fund holdings instead | n/a | Do not claim a fund ADTV rule. For capacity, apply an explicit assumption such as 20 percent of 20-day ADTV per day per name, label it an assumption, and test sensitivity. | NOT FOUND | Searched fund factsheets and Circular 98/2020 [S20]; no numeric ADTV threshold located |
| F23 | Other rule changes 2016-2026 | 2019 Securities Law effective 1 Jan 2021 (single national exchange, VNX); lot size 10 to 100 on 4 Jan 2021; settlement T+3 to T+2 on 29 Aug 2022; KRX 5 May 2025; FTSE 21 Sep 2026 | See each item | Split the 2016-2026 sample at these dates when estimating turnover, fill rates and liquidity. Pooling across them overstates the pre-2021 tradable universe. | PARTIAL | Dates from [S2], [S7], [S15], [S16]; the 2019 Law and VNX date from [S12] |

## 2. Validation protocol table

The test object is a strategy family, not a single model. Every configuration tried, including prompt variants, is a trial and enters the multiplicity count.

| # | Method | Guards against | How to apply with 10 years of daily VN data and five fund NAVs | Minimum data | Label | Source |
|---|---|---|---|---|---|---|
| P1 | Rolling walk-forward, re-optimised each year and traded the next 12 months | Regime drift and in-sample tuning | 2016-2018 warm-up, then optimise on 36 months, trade 12, roll. Report the concatenated out-of-sample equity curve only. | 3 years warm-up plus 5 years test | PARTIAL | Pardo, The Evaluation and Optimization of Trading Strategies, Wiley 2008 [S21] |
| P2 | Anchored (expanding) walk-forward | Losing information in short windows | Same as P1 with the training window starting fixed at 2016 and expanding. Compare to P1; if the anchored version is much better, the edge lives in early data. | 3 years warm-up | PARTIAL | Same literature [S21]; standard practice |
| P3 | Purged K-fold cross-validation | Leakage from overlapping labels (a 20-day forward return overlaps the next fold) | Purge all training observations whose label window overlaps the test fold, then embargo 5-10 trading days after it. | Daily prices with a label horizon | PARTIAL | Lopez de Prado, Advances in Financial Machine Learning, Wiley 2018, ch. 7 [S22] |
| P4 | Embargo period | Serial correlation and slow-moving features leaking across the fold boundary | After each test fold, drop the next 5-10 sessions from training. For monthly rebalancing, use one full month. | Daily data | PARTIAL | Same [S22] |
| P5 | Combinatorial purged cross-validation | A single path estimate of out-of-sample performance | With 6 blocks choose 2 as test: 15 paths. Report the distribution of Sharpe across paths, not the mean alone. | At least 6 blocks, so 6 years | PARTIAL | [S22] ch. 12 |
| P6 | Deflated Sharpe ratio | Selection bias from many trials, plus fat tails and skew | Count every configuration tried (N), compute the expected maximum Sharpe under the null, then deflate the observed Sharpe by N and by skew and kurtosis. | Return series plus a trial count | VERIFIED | Bailey and Lopez de Prado, "The Deflated Sharpe Ratio", Journal of Portfolio Management 40(5), 2014 [S23] |
| P7 | Probability of backtest overfitting (CSCV) | Choosing the configuration that looks best in-sample | Split the performance matrix into S=16 combinations, compute the out-of-sample rank of the in-sample winner; report PBO. | A matrix of T observations by N configurations | VERIFIED | Bailey, Borwein, Lopez de Prado and Zhu, "The Probability of Backtest Overfitting", Journal of Computational Finance 20(4), 2016 [S24] |
| P8 | Minimum track record length and probabilistic Sharpe | Claiming skill from a short, lucky record | Compute MinTRL for the observed Sharpe against a benchmark Sharpe of 0.7 (the fund blend). If the record is shorter than MinTRL, the claim is not established. | Return series plus a benchmark Sharpe | VERIFIED (formula), PARTIAL (paper text) | Bailey and Lopez de Prado, "The Sharpe Ratio Efficient Frontier", Journal of Risk 15(2), 2012 [S25] |
| P9 | White's reality check | Data snooping across the whole strategy universe | Bootstrap the maximum performance statistic across all strategies tested and compare it with the observed best. | 10 years of daily or monthly returns for all candidates | VERIFIED | White, "A Reality Check for Data Snooping", Econometrica 68(5), 2000, pp. 1097-1126 [S26] |
| P10 | Hansen's superior predictive ability test | The reality check being too conservative when many bad models are included | Studentise and recentre the bootstrap; report the SPA p-value alongside the reality check. | Same as P9 | PARTIAL | Hansen, "A Test for Superior Predictive Ability", JBES 23(3), 2005, DOI 10.1198/073500105000000063 [S27] |
| P11 | Multiple-testing haircut | Treating a t-statistic of 2 as discovery after hundreds of trials | Require a t-ratio above 3.0 for any new signal; for a small search of 10-20 variants, apply the Harvey-Liu-Zhu cutoff table rather than 1.96. | At least 10 years | VERIFIED | Harvey, Liu and Zhu, ". . . and the Cross-Section of Expected Returns", NBER w20592, 2014, published RFS 2016 [S28] |
| P12 | Pre-registration and trial ledger | Silent p-hacking and prompt tweaking | Write the signal, universe, costs and decision rule before the run; log every prompt and parameter variant with a timestamp. The ledger count is the N in P6. | None beyond discipline | PARTIAL (practice) | Consistent with [S23], [S24], [S28] |
| P13 | Knowledge-cutoff split | LLM look-ahead bias, the model recalling outcomes | Backtest only on dates after the model's training cutoff, or use an open-weight model with a published cutoff and verify with a canary set of post-cutoff events. | A model with a known cutoff | VERIFIED | "Summoning the Oracle to Slay It: Mitigating Look-Ahead Bias in Financial Backtesting with Large Language Models", arXiv 2605.24564, 2026 [S29] |
| P14 | Entity and date masking | Memorised tickers and event dates rather than reasoning | Replace tickers and company names with random IDs, strip years, and rerun. A 20-point Sharpe drop means the model was recalling, not analysing. | Same data, one masking pass | VERIFIED | arXiv 2611.18934, "Short Windows, Unmodelled Costs, Unknown Cutoffs", 2026: among 51 papers not known to be post-cutoff, "98% neither test after the cutoff, nor evaluate live, nor use a chronologically consistent model" [S30] |
| P15 | Inference-time memory suppression | Parametric look-ahead that survives masking | Use a contrastive decoding scheme that suppresses the model's prior over historical outcomes (FinCAD) and report results with and without it. | Same data | VERIFIED | [S29] |
| P16 | Non-determinism controls | Treating one run as the strategy | Temperature 0 does not make hosted LLM APIs deterministic. Run each decision 5 times, report the dispersion, and use the run-to-run spread as the noise floor for any claimed improvement. | 5 repeated runs | VERIFIED | Thinking Machines Lab, "Defeating Nondeterminism in LLM Inference", 10 Sep 2025 [S31] |
| P17 | Majority vote and flip-rate accounting | A single stochastic path flattering the strategy | For each decision, take the majority across 5 runs and record how often the vote flips. A flip rate above roughly 20 percent means the signal is noise. | 5 repeated runs | PARTIAL (practice) | Consistent with [S31] and [S29] |
| P18 | Survivorship-correct universe | Only current listings, which biases returns upward | Rebuild the HOSE/HNX universe point in time, including delisted, suspended and transferred names on each date. Test whether the edge survives when dead tickers are added. | Full listing and delisting history | PARTIAL (analogue) | Elton, Gruber and Blake, "Survivor Bias and Mutual Fund Performance", RFS 9(4), 1996, pp. 1097-1120 [S32] |
| P19 | Benchmark survivorship check | Comparing against five funds that survived by construction | Note that the five funds are survivors; a fair comparison would include closed VN equity funds. Report the comparison with and without a survivorship caveat. | Fund universe history | PARTIAL | [S32] |
| P20 | Locked final holdout | Any residual tuning after seeing results | Hold back 2025-2026 entirely, including the FTSE window, and run it once at the end. Publish the result whatever it is. | 24 months | PARTIAL (practice) | Consistent with [S21], [S24] |

Note on P16-P17: repeated runs do not fix strategy-selection bias. A 2026 review makes exactly this point: "using dated inputs does not guarantee that a pretrained model lacked knowledge of future events, and repeated experimental runs do not correct for strategy-selection bias" (arXiv 2611.24133 [S33]).

## 3. Statistical power (COMPUTED)

All arithmetic below is computed, not quoted. It assumes monthly returns and a paired comparison of the strategy against the fund benchmark.

The test statistic for a difference in mean return is the paired t-statistic:

    t = (mean difference per month) / (standard deviation of the difference / sqrt(n))

Over Y years with an annualised difference D and annualised volatility of the difference (tracking error) s, this becomes

    t = D / (s / sqrt(Y)) = D * sqrt(Y) / s

so the difference needed for significance at 5 percent (two-sided, t critical 1.96) is

    D* = 1.96 * s / sqrt(Y)

With Y = 10 and s in the 4-10 percent range:

| Tracking error s (percent a year) | D* needed for t = 1.96 (percent a year) |
|---|---|
| 4 | 2.48 |
| 6 | 3.72 |
| 8 | 4.96 |
| 10 | 6.20 |

A 10-year record can only establish an edge of roughly 2.5-6.2 percent a year, depending on how closely the strategy tracks the funds. A strategy that beats the blend by 2 percent a year with 6 percent tracking error produces t = 2.0 * sqrt(10) / 6 = 1.05, which is not evidence.

The Sharpe comparison is harsher because the two return series are correlated. Using the Jobson-Korkie variance with the Memmel correction,

    Var(SR1 - SR2) = (1/T) * [2(1 - rho) + 0.5 * (SR1^2 + SR2^2)]

with T = 120 months, rho = 0.9, fund Sharpe 0.70 and strategy Sharpe 0.90 (monthly values 0.202 and 0.260):

    Var = (1/120) * [0.2 + 0.5 * (0.0676 + 0.0408)] = 0.002118
    sd = 0.0460
    observed difference = 0.0577
    t = 1.25

To reach t = 1.96 the monthly Sharpe gap would have to be 0.090, or 0.31 a year. A 0.9 versus 0.7 Sharpe advantage is not distinguishable from luck in 10 years of monthly data. The formula is from Jobson and Korkie (1981) and Memmel (2003): label PARTIAL for the citation, COMPUTED for the numbers.

Forward paper trading has the same arithmetic. The number of months needed for 80 percent power to detect an annual difference D with annual tracking error s is

    n_months = 12 * ((1.96 + 0.84) * s / D)^2

With s = 6 percent a year:

| True edge D (percent a year) | Months for 80 percent power | Years |
|---|---|---|
| 3 | 377 | 31.4 |
| 4 | 212 | 17.7 |
| 6 | 94 | 7.9 |
| 10 | 34 | 2.8 |

A 6-12 month paper-trading period can detect only gross breakage. At 12 months and 6 percent tracking error, the detectable difference at 80 percent power is about 16 percent a year. That is enough to catch a broken execution loop, a data error or a fee surprise; it is not enough to establish a 3 percent edge.

Practical consequence: the statistical claim has to come from the 2016-2026 walk-forward with cross-sectional breadth (hundreds of stocks and 120 months, giving far more independent observations than 120 portfolio months), a pre-registered trial count and a deflated Sharpe ratio. Paper trading should be positioned as operational validation with a pre-set failure rule, for example: stop if drawdown exceeds 12 percent or tracking error exceeds 10 percent annualised, not "go live when Sharpe beats 1".

## 4. Vietnam factor evidence

| # | Paper | Sample | Result | Label | URL, date |
|---|---|---|---|---|---|
| E1 | "Hiệu ứng momentum thị trường chứng khoán Việt Nam", Asian Journal of Economics and Banking | HOSE, 31 Dec 2017 to 31 Dec 2022 | Best momentum portfolio is 4-week formation, 1-week holding, average weekly return 1.17 percent | VERIFIED | vjol.info.vn/DHNHTPHCM/article/view/110127 [S34], 2024 |
| E2 | "Hiệu ứng Momentum trên thị trường chứng khoán Việt Nam", Journal of Economics and Development no. 280 | Weekly returns, Jan 2007 to Dec 2019 | Short-term momentum exists; market, size and value factors do not explain the strategy's return | VERIFIED | ktpt.neu.edu.vn/tap-chi/so-280 [S35], 2020 |
| E3 | "Does momentum work? Evidence from Vietnam stock market", Journal of Behavioral and Experimental Finance | HOSE and HNX listed stocks; sample period NOT FOUND | Returns of most momentum strategies are positive except the 12/9 and 12/12 formations | PARTIAL | sciencedirect.com/science/article/pii/S2214635017300965 [S36], 2017 |
| E4 | "Overreaction and momentum in the Vietnamese stock market" | Weekly, 2009-2019, more than 300 non-financial stocks | Momentum exists and is explained by investor overreaction | VERIFIED | sciencedirect.com S0307435822000490 [S37], 2022 |
| E5 | "The Fama-French Factors: Evidence from the Vietnamese Stock Market" | HOSE; sample period NOT FOUND | SMB loading 0.54 and HML 0.35; the three-factor model explains about 35 percent more return variation than CAPM | PARTIAL | papers.ssrn.com/abstract_id=2610588 [S38], 2014-2015 |
| E6 | "Factors and anomalies in the Vietnamese stock market", Pacific-Basin Finance Journal | 2007-2022 | Size effect is significant; earnings-to-price beats book-to-market for the value effect; eleven anomaly families tested | VERIFIED | pbcsf.tsinghua.edu.cn paper PDF [S39], 2023 |
| E7 | "The size effect and default risk: Evidence from the Vietnamese stock market", Review of Financial Economics | Sample period NOT FOUND | Size premium is partly a default-risk premium; its explanatory power falls when default risk is neutralised | PARTIAL | doi.org/10.1002/rfe.1149 [S40], 2020 |
| E8 | "Foreign ownership and stock return volatility - Evidence from Vietnam", Journal of Multinational Financial Management | Sample period NOT FOUND | Higher foreign ownership lowers firm-level stock return volatility | PARTIAL | sciencedirect.com S1042444X15000225 [S41], 2015 |
| E9 | "Risk and returns of different foreign ownership portfolios: Evidence from Vietnam stock market", Cogent Economics and Finance | Sample period NOT FOUND | Portfolios sorted on foreign ownership ratio have different risk-return profiles | PARTIAL | tandfonline.com/doi/full/10.1080/23322039.2019.1589412 [S42], 2019 |
| E10 | "Abnormal returns and idiosyncratic volatility puzzle: An empirical investigation in Vietnam stock market", Cogent Economics and Finance | Sample period NOT FOUND | Idiosyncratic volatility is priced: high-IVOL stocks earn lower returns | PARTIAL | tandfonline.com/doi/full/10.1080/23322039.2020.1735196 [S43], 2020 |

Momentum is the best-documented anomaly in Vietnam, but it is short-horizon (weeks), which collides with the T+2 resale lag and with 0.25 percent per side costs. Value works better through earnings-to-price than book-to-market. Size is real but partly a distress premium, so a small-cap tilt carries default risk that a 2016-2026 backtest will understate if delisted names are missing.

## 5. Implications for the design

- Signals must be computed on data available before the close and executed no earlier than the T+2 afternoon session (F1, F2). Any strategy whose edge decays inside two sessions is not implementable as designed; the shortest viable rebalance is weekly, which matches the momentum evidence in E1 and E2.
- Daily returns must be clamped to plus or minus 7 percent on HOSE (F4), with first-day exceptions (F5) and no fill at a locked ceiling (F6). This alone removes the most common source of inflated backtest returns in thin Vietnamese names.
- The optimiser must work in 100-share lots with 500,000-share order caps and tick-rounded prices (F7, F8, F9). Below roughly 1 billion VND per name, equal weighting across 30 names is infeasible; use 20-30 names with weight bands and a cash buffer.
- All-in round-trip cost is about 0.5-0.8 percent: 0.15-0.35 percent commission per side (F11), 0.1 percent tax on sales (F12) and 5 percent on dividends (F13). At 30 percent monthly turnover that is 1.8-2.9 percent a year, the same order as the entire claimed edge.
- The benchmark already pays 1.75-2.0 percent a year in management fees (F21). The comparison should be net to net, and the extra fee advantage should not be presented as skill.
- The max-drawdown constraint, not CAGR, is the binding test. Since the strategy cannot short (F17) and should run unlevered (F16), drawdown control must come from cash allocation and position limits, which the simulator has to model explicitly.
- 2026 is a structural break: KRX in May 2025 (F18), FTSE inclusion in September 2026 (F19) and MSCI still Frontier (F20). The honest split is 2016-2024 in-sample, 2025-2026 locked out of sample.
- Every LLM decision is stochastic and possibly contaminated by pre-training knowledge (P13-P17). A backtest that runs an LLM over 2016-2024 without a cutoff split and masking is measuring recall, not skill.

## 6. What the sources agree on

- Settlement is T+2 for equities and fund certificates, and a bought position cannot be resold until the T+2 afternoon; there is no T+0 round trip (F1, F2).
- Daily bands are 7 percent HOSE, 10 percent HNX, 15 percent UPCoM, with wider first-day bands (F4, F5).
- Retail all-in costs are dominated by a 0.1 percent sale tax and 0.15-0.35 percent commission, with 5 percent dividend tax (F11-F13).
- The market infrastructure changed materially inside the test window: lot size in 2021, settlement in 2022, KRX in 2025, FTSE in 2026 (F7, F1, F18, F19).
- The backtest-overfitting literature converges on the same remedy: count trials, deflate the Sharpe, and require t above 3 for a new signal (P6, P7, P11).
- The 2026 LLM trading literature is uniformly critical of reported Sharpes: most papers do not test after the model cutoff and do not adjust for multiplicity (P13, P14).

## 7. Where sources conflict or are thin

- ADTV thresholds used by funds: NOT FOUND in public fund material. Circular 98/2020 constrains concentration, not daily volume. Any capacity rule in the simulator is an assumption and must be labelled.
- T+0 and T+1: broker research forecasts a 2026 pilot, but no exchange rule was found making either operational. Treat as CLAIMED.
- Maintenance margin: the SSC decision says at least 30 percent while brokers commonly quote an 80 percent "margin ratio". These are different definitions (regulatory floor versus broker call threshold). The row is PARTIAL because I did not confirm the 2017 decision is still the operative text in 2026.
- Fund performance and Sharpe: factsheet tables extracted as plain text lose column alignment, so I did not use fund return or Sharpe figures. Only fees are quoted. A proper comparison needs the monthly NAV series from the fund distributors.
- Survivorship in Vietnamese universes: no public point-in-time delisting file was located in this lane. Without it, P18 cannot be fully implemented and small-cap results stay optimistic.
- LLM cutoff dates: vendors do not publish exact training cutoffs, so P13 can only be approximated. The 2026 audit of 91 papers found only a small minority combine cost deduction, leakage control and a reported trial count.
- Sample periods for five factor papers could not be fetched (publisher paywalls and bot protection). They are marked NOT FOUND rather than guessed.
- The 0.1 percent tax rate is settled, but the legal basis for the 2013 date comes from Circular 111/2013, which I saw only as cited in fund prospectuses, not in its own text.

## Sources

S1. VSDC, Clearing and Settlement, https://vsdc.vn/en/sd/XAz40d2Q-9j569TvBgLQaQ, accessed 2026-12-04.
S2. DNSE, "Thông báo rút ngắn thời gian thanh toán chứng khoán (áp dụng từ 29/08/2022)", https://www.dnse.com.vn/tin-tuc/thong-bao-rut-ngan-thoi-gian-thanh-toan-chung-khoan-ap-dung-tu-29-08-2022, 2022-08.
S3. SSI, Transaction Regulation on HSX, https://www.ssi.com.vn/en/individual-customer/transaction-regulation-on-hsx, accessed 2026-12-04.
S4. Shinhan Securities Vietnam, Securities Trading FAQ, https://shinhansec.com.vn/en/support/faq/securities-trading, accessed 2026-12-04.
S5. FPTS, HOSE Trading Regulations, https://fpts.com.vn/customer-service/securities-trading/stock-trading-guide/trading-regulations/hose-trading-regulations/, accessed 2026-12-04.
S6. Shinhan Securities Vietnam, Trading rules for underlying securities, https://shinhansec.com.vn/en/support/margin-products/underlying-securities-trading-rules, accessed 2026-12-04.
S7. HSC, Notice of increase in trading units of board lot on HOSE, https://www.hsc.com.vn/en/notice-of-increase-in-trading-units-of-board-lot-on-hose, 2020-12-31 (crawl only).
S8. Shinhan Securities Vietnam, Service Fee, https://shinhansec.com.vn/en/customer-support/fee.html, effective 2026-09-10.
S9. Maybank Securities Vietnam, Securities Brokerage Service Tariff, https://www.maybank-kimeng.com.vn/securities/customer-support/faqs/11-10093/en, accessed 2026-12-04.
S10. Law on Personal Income Tax No. 109/2025/QH15, https://english.luatvietnam.vn/law-on-personal-income-tax-no-109-2025-qh15-dated-december-10-2025-of-the-national-assembly-422733-doc1.html, 2025-12-10.
S11. SSI Asset Management, VLGF prospectus, https://ssiam.com.vn/upload/files/QuanLyQuy/Tai-lieu-quy/VLGF/Thong-tin-quy/VLGF%20052024_ENG.pdf, 2024.
S12. OECD, Capital Market Review of Viet Nam 2026, https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html, Nov 2026.
S13. SSC, Decision 87/QD-UBCK on margin trading (English translation), https://www.ssc.gov.vn/webcenter/contentattachfile/idcplg?IdcService=GET_FILE&Rendition=87%2FQD-UBCK&dDocName=APPSSCGOVVN162118538&filename=Dn87mf25Jan17RegsSecuritiesMarginTrading+(Unamended).pdf, 2017-01-25.
S14. Deutsche Bank, Navigating ASEAN-6 Capital Markets 2025, https://corporates.db.com/files/documents/publications/2025/Deutsche-Bank-Corporate-Bank-Navigating-ASEAN-6-Capital-Markets-2025.pdf, 2025.
S15. SSC, KRX system official launch, https://ssc.gov.vn/webcenter/portal/ssc/pages_r/l/chitit?dDocName=APPSSCGOVVN1620154581, 2025-05-05.
S16. LSEG/FTSE Russell, September 2026 country classification review, https://www.lseg.com/en/media-centre/press-releases/ftse-russell/2026/ftse-country-classification-review-september-2026, Sep 2026.
S17. FTSE Russell, Reclassification of Vietnam FAQ, https://www.lseg.com/content/dam/ftse-russell/en_us/documents/policy-documents/ftse-faq-document-vietnam-reclassification.pdf, 2026; and Country Classification Process v3.5, https://www.lseg.com/content/dam/ftse-russell/en_us/documents/country-classification/ftse-equity-country-classification-paper.pdf, Oct 2026.
S17b. VNDirect, Navigating 2026 market outlook, https://www.vndirect.com.vn/Navigating2026_VNDIRECT.pdf, 2026.
S18. VinaCapital, VEOF monthly factsheet, https://vinacapital.com/wp-content/uploads/2026/02/20260212-VINACAPITAL-VEOF_Monthly-Factsheet_Jan-2026-EN.pdf, Jan 2026.
S19. Dragon Capital, DCDS factsheet, https://masvn.com/api/attachment/file/1763619169225-DCDS-202509-ENG.pdf, Sep 2025.
S20. Circular 98/2020/TT-BTC on securities investment funds, https://english.luatvietnam.vn/circular-no-98-2020-tt-btc-dated-november-16-2020-of-the-ministry-of-finance-providing-guidelines-on-operation-and-management-of-securities-investme-196328-doc1.html, 2020.
S21. R. Pardo, The Evaluation and Optimization of Trading Strategies, Wiley, 2008.
S22. M. Lopez de Prado, Advances in Financial Machine Learning, Wiley, 2018, ch. 7 and 12.
S23. D. Bailey and M. Lopez de Prado, "The Deflated Sharpe Ratio", Journal of Portfolio Management 40(5), 2014, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551.
S24. D. Bailey, J. Borwein, M. Lopez de Prado and Q. Zhu, "The Probability of Backtest Overfitting", Journal of Computational Finance 20(4), 2016, https://doi.org/10.21314/jcf.2016.322.
S25. D. Bailey and M. Lopez de Prado, "The Sharpe Ratio Efficient Frontier", Journal of Risk 15(2), 2012.
S26. H. White, "A Reality Check for Data Snooping", Econometrica 68(5), 2000, pp. 1097-1126, https://doi.org/10.1111/1468-0262.00152.
S27. P. Hansen, "A Test for Superior Predictive Ability", Journal of Business and Economic Statistics 23(3), 2005, https://doi.org/10.1198/073500105000000063.
S28. C. Harvey, Y. Liu and H. Zhu, ". . . and the Cross-Section of Expected Returns", NBER Working Paper 20592, 2014, https://www.nber.org/papers/w20592.
S29. "Summoning the Oracle to Slay It: Mitigating Look-Ahead Bias in Financial Backtesting with Large Language Models", arXiv 2605.24564, 2026, https://arxiv.org/abs/2605.24564.
S30. "Short Windows, Unmodelled Costs, Unknown Cutoffs: A Pre-Registered Evidence Audit of 91 LLM Trading Papers", arXiv 2611.18934, 2026, https://arxiv.org/abs/2611.18934.
S31. Thinking Machines Lab, "Defeating Nondeterminism in LLM Inference", 2025-09-10, https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/.
S32. E. Elton, M. Gruber and C. Blake, "Survivor Bias and Mutual Fund Performance", Review of Financial Studies 9(4), 1996, pp. 1097-1120, https://doi.org/10.1093/rfs/9.4.1097.
S33. "Evaluating LLM Trading Agents: A Critical Review of Backtesting Validity and Reporting Practices", arXiv 2611.24133, 2026, https://arxiv.org/abs/2611.24133.
S34. "Hiệu ứng momentum thị trường chứng khoán Việt Nam", https://vjol.info.vn/DHNHTPHCM/vi/article/view/110127/, 2024.
S35. "Hiệu ứng Momentum trên thị trường chứng khoán Việt Nam", Tạp chí Kinh tế và Phát triển no. 280, https://ktpt.neu.edu.vn/tap-chi/so-280/muc-luc-194/hieu-ung-momentum-tren-thi-truong-chung-khoan-viet-nam.379371.aspx, 2020.
S36. "Does momentum work? Evidence from Vietnam stock market", https://www.sciencedirect.com/science/article/pii/S2214635017300965, 2017.
S37. "Overreaction and momentum in the Vietnamese stock market", https://www.sciencedirect.com/org/science/article/abs/pii/S0307435822000490, 2022.
S38. "The Fama-French Factors: Evidence from the Vietnamese Stock Market", https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2610588, 2015.
S39. "Factors and anomalies in the Vietnamese stock market", https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf, 2023.
S40. "The size effect and default risk: Evidence from the Vietnamese stock market", https://doi.org/10.1002/rfe.1149, 2020.
S41. "Foreign ownership and stock return volatility - Evidence from Vietnam", https://www.sciencedirect.com/science/article/pii/S1042444X15000225, 2015.
S42. "Risk and returns of different foreign ownership portfolios: Evidence from Vietnam stock market", https://www.tandfonline.com/doi/full/10.1080/23322039.2019.1589412, 2019.
S43. "Abnormal returns and idiosyncratic volatility puzzle: An empirical investigation in Vietnam stock market", https://www.tandfonline.com/doi/full/10.1080/23322039.2020.1735196, 2020.
