# Vietnam market microstructure and Catalyst Bench adaptation

Lane: vn-micro. Cutoff: 27 November 2026 (UTC+7). Scope: HOSE, HNX, UPCoM market structure, execution constraints, liquidity, factor structure, and how Catalyst Bench v0.5 must change for Vietnam.

## 1. Method and evidence limits

This note uses primary regulatory texts and exchange rules where they were retrievable, and dated broker, index-provider and multilateral reports otherwise. Each row carries one label: VERIFIED (primary or independent source seen), PARTIAL (direction confirmed, exact value or current status incomplete), DERIVED (my arithmetic from a sourced figure), CLAIMED (subject's own page only), NOT FOUND, or UNVERIFIED.

Two evidence limits matter. First, LSEG's FTSE pages and the HNX announcement page blocked direct scripted fetches; their content was read through search-index extracts and reproduced in two independent reports (BSC and GTJAS), so the dates and tranche weights are marked VERIFIED with that caveat. Second, the liquidity breadth in Section 3 is my own computation from VNDirect's public price API for 60 trading sessions (4 September to 27 November 2026). It includes every HOSE, HNX and UPCoM ticker with a price record, including listed funds and ETFs, and includes put-through value. Stock-only counts are therefore slightly lower than the ticker counts shown. The computation script and raw rows are in _vnalpha/.

FX conversions use the State Bank central rate of VND 25,687 per USD on 27 November 2026 [S44].

## 2. Verified 2026 market rules and infrastructure

### 2.1 Trading rules and frictions

| Item | Status as of late November 2026 | Label | Source, date |
|---|---|---|---|
| Venues and listings | HOSE 395 listed companies, HNX 306, UPCoM 888 at end-2025 (1,589 total). From 28 December 2026 all HNX-listed stocks trade at HOSE; HNX retains government/corporate bonds, derivatives and UPCoM. | VERIFIED for 2025 counts and migration; PARTIAL for the exact post-migration count | [S31] 2025; [S6] Oct 2026; [S7] 23 Nov 2026 |
| Daily price bands | HOSE +/-7%, HNX +/-10%, UPCoM +/-15% versus the reference price. | VERIFIED | [S13] accessed 27 Nov 2026; [S8] Art. 4 |
| Price-limit lockup ("tran/san") | At the ceiling there are only buyers and no guaranteed sellers; at the floor there are only sellers and no guaranteed buyers. A stock can sit locked for part or all of a session, and the ATC auction is an additional exit window, not a guarantee. The 7% HOSE band can make a one-day information shock a multi-day trading problem. | VERIFIED for mechanism; PARTIAL for frequency and fill probability | [S13] accessed 27 Nov 2026; [S41] Oct 2024 |
| Trading unit and ticks | Standard lot 100 shares; odd lots 1-99; put-through minimum 20,000 shares on HOSE and 5,000 on HNX. HOSE tick 10 VND below 10,000, 50 VND from 10,000-49,950, 100 VND at 50,000 and above; HNX and UPCoM 100 VND; ETFs and covered warrants 10 VND. | VERIFIED | [S13] accessed 27 Nov 2026 |
| Trading hours | Equities: ATO 09:00-09:15, continuous 09:15-11:30 and 13:00-14:30, ATC 14:30-14:45. Derivatives: ATO 08:45-09:00, continuous 09:00-11:30 and 13:00-14:30, ATC 14:30-14:45. | VERIFIED | [S14] accessed 27 Nov 2026 |
| Settlement | T+2 since 29 August 2022. Purchased shares are sellable in the afternoon session of T+2; sale proceeds are available on T+2. | VERIFIED | [S45] 19 Aug 2022; [S15] 2026 |
| Short selling, single stocks | Not available. No single-stock short sale or securities-lending market for investors. VSDC's securities borrowing and lending (SBL) is a settlement-shortage facility for depository members, not an investor shorting facility. | VERIFIED | [S10] 2025; [S9] accessed 27 Nov 2026 |
| Secured short sale and day trading | Circular 120/2020 contains a legal framework for "secured short sale" (Art. 11) and "day trading" (Art. 10), but both depend on a VSDC lending system and SSC guidance. Neither is operational for ordinary investors as of this cutoff; a short-selling pilot is discussed for 2026-2028. No fixed T+0 date was found. | PARTIAL; T+0 date NOT FOUND | [S8] 31 Dec 2020; [S38] Nov 2025; [S39] 11 Jun 2026 |
| Margin trading | Domestic investors only; foreign investors may not margin trade. Initial margin ratio at least 50%, maintenance at least 40%, force-sell around 35% at major brokers. Maximum leverage is therefore about 1:1, not US-style 2:1 or more. | VERIFIED for rule; PARTIAL for broker-specific ratios | [S8] Art. 9; [S11] 25 Jan 2017; [S12] accessed 27 Nov 2026 |
| Margin debt | VND 457,500bn at 30 September 2026 across 78 brokers covering 99.6% of industry equity, a record and equal to about 31 sessions of market turnover; up 14.1% from end-2025, implying about VND 401,000bn at end-2025. A separate estimate puts the market-wide balance near VND 440,000bn. Average margin lending rate about 11.5% per year at the top 10 brokers. | VERIFIED for 457,500bn; DERIVED for the 2025 base; PARTIAL for the 440,000bn alternative | [S21] 30 Sep 2026 data; [S22] Nov 2026; [S28] 5 Nov 2026 |
| Transaction tax | Personal income tax on securities transfer: 0.1% of the transfer price on each sale. No tax on the buy leg for individuals. | VERIFIED | [S16] 30 Jun 2026; [S15] 2026 |
| Dividend tax | 5% personal income tax on cash dividends for resident individuals. Foreign institutional treatment differs (20% CIT where profit has not been taxed). | VERIFIED for individuals; PARTIAL for foreign institutions | [S15] 2026; [S47] 2024 |
| Brokerage commission | Domestic online 0.15%-0.30% per side depending on broker and ticket size; foreign clients 0.10%-0.40%. Some brokers offer lower promotional rates, but 0.15% is the common institutional floor. | VERIFIED for published schedules; PARTIAL for negotiated rates | [S27] effective 27 Mar 2026 |
| Foreign ownership limits | Aggregate cap 30% for joint-stock commercial banks; 50% for non-bank credit institutions; 50% residual default for conditional sectors without a specific cap; unrestricted for many other sectors. Within banks, a single investor is normally capped at 5%, a bank investor at 10%, and a strategic investor at 15%. | VERIFIED for aggregate caps; PARTIAL for charter-level variation | [S42] 2026; [S30] 2026; [S15] 2026 |
| Retail and foreign participation | Domestic individuals have consistently been more than 80% of trading value since 2016. Foreign investors were 14.39% of total trading value in October 2026 and net sold VND 23,705bn that month. 11.8m securities accounts at end-2025, about 11% of the population. | VERIFIED for >80% and October foreign share; PARTIAL for the 70% alternative discussed in Section 7 | [S29] Apr 2025; [S23] Nov 2026; [S40] 2025 |

### 2.2 Infrastructure, access and index events

| Milestone | Verified status and exact dates | Label | Source, date |
|---|---|---|---|
| KRX trading system | Officially live at 09:00 on 5 May 2025 across HOSE, HNX and VSDC. The KRX platform is the infrastructure base for intraday trading, short selling, single-stock options and CCP-cleared cash trading, but those products are not enabled yet. | VERIFIED | [S1] 5 May 2025; [S30] 2026 |
| Circular 68/2024/TT-BTC (non-prefunding) | Issued 18 September 2024, effective 2 November 2024. Foreign institutional investors may buy shares without depositing 100% of the purchase value before trading; the broker assesses settlement risk and assumes the settlement obligation if the client fails. The circular explicitly keeps the old settlement regime until CCP is implemented. | VERIFIED | [S2] 18 Sep 2024 |
| Circular 08/2026/TT-BTC (NPF update) | Issued 3 February 2026. Further eases foreign-investor trading and NPF disclosure, explicitly to support FTSE inclusion by September 2026. | VERIFIED | [S37] 3 Feb 2026; [S46] Mar 2026 |
| CCP | Not live as of this cutoff. The SSC says launching the central counterparty clearing mechanism is a near-term priority, expected in Q1 2027. Until then VSDC operates the settlement fund and the pre-CCP regime. | VERIFIED (target, not delivery) | [S3] 2 Jun 2026; [S30] 2026 |
| FTSE Russell | Vietnam reclassified from Frontier to Secondary Emerging. Announced 7 October 2025, confirmed 7 April 2026, effective at the open on 21 September 2026. Inclusion is phased over four tranches: 10% at September 2026, 20% at March 2027, 35% at June 2027, 35% at September 2027. The March 2026 review confirmed Vietnam met all classification criteria; the reform package around NPF and market access was the enabling work. | VERIFIED | [S4] 2026; [S5] 2026; [S51] Oct 2026; [S52] Mar 2026 |
| MSCI | Vietnam remains a Frontier Market. MSCI's 2026 review acknowledges reform progress but still cites foreign ownership limits, foreign room and unequal rights for foreign investors. | VERIFIED | [S36] 2026; [S5] 2026 |
| VN30F1M index futures | Contract multiplier VND 100,000; initial margin 17%; the only liquid hedging instrument. October 2026: 197,205 contracts/day, notional VND 37,073bn/day, open interest 34,884 contracts. Ten-month 2026 average: 228,869 contracts/day, VND 44,671bn/day. | VERIFIED | [S25] 9 Nov 2026; [S50] accessed 27 Nov 2026 |
| VN100 index futures | Launched with contract list effective 19 June 2026, but effectively unusable for hedging: 179 contracts/day and open interest of 80 contracts in October 2026. | VERIFIED | [S43] effective 19 Jun 2026; [S25] 9 Nov 2026 |
| Covered warrants | 258 covered warrants listed at end-2025, from 14 issuers. Only call warrants are available; put warrants are not available in Vietnam. This is a long-volatility or replacement-long tool, not a shorting tool: a call cannot express a negative view, and the put that would is not issued. | VERIFIED | [S26] 3 Jun 2026; [S48] 22 Dec 2025; [S49] accessed 27 Nov 2026 |
| HNX-to-HOSE migration | Circular 139/2025/TT-BTC dated 30 December 2025. Last trading day for all HNX-listed stocks is 23 December 2026; trading is suspended on 24-25 December; first HOSE trading day is 28 December 2026. After that, all listed stocks trade at HOSE. | VERIFIED | [S6] Oct 2026; [S7] 23 Nov 2026 |
| Post-migration trading rules | VNX says trading at HOSE follows current HOSE rules. That implies the HOSE +/-7% band, 100-share lot and HOSE tick table will apply to migrated HNX stocks, but no separate official statement spelling out the band change was found. | PARTIAL | [S6] Oct 2026; [S13] accessed 27 Nov 2026 |

The practical reading is simple. An agent can trade liquid large caps long-only, settle T+2, hedge net exposure with VN30 futures, and express a negative view only by holding cash, underweighting, or buying a call warrant on something else. There is no single-stock short, no put warrant, no liquid VN100 hedge, and no CCP yet. The 2026 reforms improved foreign access and the trading engine, but they did not create a shortable market.

## 3. Universe, liquidity and sector concentration

### 3.1 How many names are actually investable

Sixty-session average daily traded value (ADTV), 4 September to 27 November 2026, all tickers with price records:

| Measure | HOSE | HNX | UPCoM | Total |
|---|---:|---:|---:|---:|
| Tickers with data | 437 | 299 | 818 | 1,554 |
| Average daily traded value | VND 15,493bn | VND 758bn | VND 615bn | VND 16,865bn |
| Median ticker ADTV | VND 1.03bn | VND 0.05bn | VND 0.01bn | - |
| Tickers >= VND 10bn ADTV | - | - | - | 154 |
| Tickers >= VND 20bn ADTV | 97 | 8 | 7 | 112 |
| Tickers >= VND 50bn ADTV | 66 | 5 | 1 | 72 |
| Tickers >= VND 100bn ADTV | - | - | - | 50 |

Source: [S19], computed. Market ADTV of VND 16,865bn is about USD 657m at the 27 November central rate. This is consistent with HSC's Q3 2026 figure of VND 18.5tn per day on HOSE and VND 25.5tn for the first nine months [S20], and with the more recent VND 14.8tn-per-day figure cited in the margin-debt coverage [S21].

The threshold that matters for a USD 1m desk is VND 20bn (about USD 0.78m) per day: 112 tickers clear it. At VND 50bn (about USD 1.95m), only 72 clear it. The commonly cited "VND 10bn liquid" universe is 154 tickers, but many of those are too small for a 5% position with a 10%-of-ADV cap.

UPCoM is a separate breadth pool but not a substitute: 838 companies and VND 1,352tn of market capitalization in May 2026, with average daily traded value of only VND 1,087bn for the whole venue [S24]. On HOSE, 51 companies had a market capitalization above USD 1bn at 30 October 2026, and only four were above USD 10bn [S23]. That is the realistic large-cap hunting ground.

### 3.2 Turnover concentration

| Cut | Share of total market turnover |
|---|---:|
| Top 10 tickers | 31.4% |
| Top 20 | 48.9% |
| Top 50 | 76.1% |
| Top 100 | 90.5% |

Source: [S19], computed. The top 20 names are mostly banks, real estate and a handful of consumer/industrial large caps: VIC, VHM, TCB, HDB, LPB, VIX, VPB, SHB, FPT, SSI, HPG, MSN, STB, BSR, MWG, GEX, VCB, MSB, MCH, MBB. Only one UPCoM name (MSR) enters the top 30.

This is the first hard constraint on Catalyst Bench. A 320-stock benchmark assumes breadth; Vietnam's liquid market is effectively 100-120 names and the top 50 carry three quarters of the turnover.

### 3.3 Sector concentration

HOSE VNAllshare free-float adjusted weights, 30 September 2026:

| Sector | Companies | Free-float market cap (VND bn) | Weight |
|---|---:|---:|---:|
| Financials | 46 | 1,351,502 | 43.77% |
| Real estate | 45 | 846,631 | 27.42% |
| Industrials | 82 | 212,269 | 6.88% |
| Consumer staples | 26 | 206,054 | 6.67% |
| Materials | 46 | 150,535 | 4.88% |
| Other (IT, utilities, energy, health care, discretionary, communication) | 70 | 320,610 | 10.38% |

Source: [S17], 16 Oct 2026 factsheet, data as of 30 Sep 2026. The "Other" row is the residual; the factsheet lists only the top five sectors explicitly.

Financials plus real estate are 71.2% of the free-float index. The top 10 names are 52.57% of VNAllshare; the largest single name (VIC) is 17.19%. Within VN30, the top 10 are 69.71% and the largest is 22.79% [S17]. The April 2026 factsheet showed VNAllshare top-10 at 47.49% [S18], so concentration rose through 2026.

Full VNAllshare market capitalization was VND 8,097,601bn, of which free-float adjusted capitalization was VND 3,087,444bn, a free-float ratio of about 38% [S17]. Capacity is therefore much smaller than headline market cap suggests.

### 3.4 Why eight equal sectors of 40 cannot work

Catalyst Bench v0.5 needs 320 stocks in eight sectors of 40. Vietnam has 112 tickers above VND 20bn ADTV and 154 above VND 10bn. Even if every liquid name were used, eight sectors of 40 would require 320 liquid names, roughly three times the actual supply. Sector composition makes it worse: the two largest sectors by weight have 46 and 45 listed companies in total, not 40 liquid ones each, and the "other" sectors (IT, utilities, energy, health care) are thin and dominated by one or two names.

A workable Vietnam structure is four desks of 25-30 names, or three desks of 35:

| Desk | Coverage | Target names | Why |
|---|---|---:|---|
| Financials | Banks, brokers, insurance, fintech | 30 | 43.8% of index weight; deepest liquidity |
| Real estate and construction | Developers, industrial parks, construction | 25 | 27.4% of weight; second-deepest |
| Industrials and materials | Steel, chemicals, logistics, capital goods | 30 | 82 industrial companies but only 6.9% of weight; enough names, lower liquidity |
| Consumer, technology, utilities and health | Retail, food, IT, power, pharma | 27 | Diversifies away from the two dominant sectors |

This gives 112 names, matches the liquid universe, and keeps each desk large enough for cross-sectional scoring while small enough to trade. A 3 x 35 design is also defensible if the evaluation is lengthened to two or three quarters; a 5 x 22 design is better for sector neutrality but weaker for statistical power.

## 4. Catalyst Bench US versus Vietnam adaptation matrix

Severity for Agent Alpha: 1 = cosmetic, 5 = changes whether fundamental alpha can be expressed at all. Workaround Feasibility: 1 = no practical workaround, 5 = easy and cheap to adapt.

| # | Dimension | Catalyst Bench v0.5 (US) | Vietnam constraint (late 2026) | Severity (1-5) | Feasibility (1-5) | Concrete agent design adaptation |
|---:|---|---|---|---:|---:|---|
| 1 | Universe size | 320 stocks, 40 per sector, 8 sectors | 112 tickers >= VND 20bn ADTV; 154 >= VND 10bn; 72 >= VND 50bn | 5 | 4 | Run 4 desks x 25-30 names (112 total). Evaluate over 2-3 quarters, not one. Report bootstrap confidence intervals on IR. |
| 2 | Sector desks | 8 equal sectors of 40 | Financials 43.8% and real estate 27.4% of index weight; eight equal sectors impossible | 5 | 4 | Use four desks: Financials 30, Real estate 25, Industrials/materials 30, Consumer/tech/utilities/health 27. Cap each desk at equal capital. |
| 3 | Shorting and negative views | Up to 5% short per stock; 30bp annual borrow | No single-stock short, no put warrants; only VN30 futures and call warrants | 5 | 2 | Long-only book. Express negative views as zero weight or underweight. Use VN30F overlay to cut net exposure. Score "avoided losers" separately from long alpha. |
| 4 | Rebalance cadence | Weekly, Monday 15:00 New York, filled at Monday close | Weekly is feasible, but signals arrive after close and execution is T+2 with an ATC window | 2 | 5 | Generate weights after Monday close; execute Tuesday/Wednesday with limit orders or VWAP. Model T+2 settlement and cash availability. |
| 5 | Execution and fill risk | Deep liquidity, 5bp half-spread, close fill | +/-7% price bands, 100-share lots, ATC concentration, ceiling/floor lockups, 10%-ADV capacity | 4 | 3 | Cap orders at 10% of ADTV; slice over 2-3 days for size; skip names locked at ceiling/floor; use put-through above 20,000 shares; track fill rates by name. |
| 6 | One-way trading cost | 5bp half-spread + 1bp fee + sqrt impact + 30bp/yr borrow | 15-40bp commission + 10bp sell tax + 20-50bp half-spread + impact; no borrow | 4 | 4 | Cost model at 30-60bp one-way for liquid names and 60-120bp for mid-caps. Score net-of-cost IR. Cut turnover; a 100% weekly turnover book loses roughly 16-31% a year to costs. |
| 7 | Benchmark and scoring | Equal-weight 40-stock sector basket | VN-Index is cap-weighted, 43.8% financials, top 10 = 52.6% | 3 | 5 | Primary score against an equal-weight liquid sector basket of the same 25-30 names. Use VN-Index only as a beta and drawdown reference, never as the sole baseline. |
| 8 | Factor attribution | 20 Barra/JKP factors | 20 factors are not estimable with Vietnam breadth and data; the workable model is VN-4 plus industry | 4 | 3 | Regress weekly returns on market, size, earnings-to-price and turnover, plus industry dummies. Report alpha and t-stat. Neutralize size and turnover explicitly. |
| 9 | Liquidity and capacity | USD 1m per desk; 5% positions | USD 1m per desk is feasible in >= VND 20bn names; USD 2m needs the top 50-70 only | 4 | 4 | Position cap = min(5% of desk, 10% of ADTV). Desk size <= 2x median ADTV of its names. Monitor days-to-liquidate at 20% of ADTV. |
| 10 | Market-structure alpha traps | Clean closing auction, no price limits, no foreign room | Limit-up/limit-down lockups, ATC games, T+2, foreign room, margin-call cascades, index rebalancing | 4 | 3 | Build an event calendar: price-limit hits, ATC/ETF rebalance dates, foreign-room exhaustion, margin calls. Exclude names in lockup or crowded rebalance trades from new entries. |
| 11 | Information environment | Real-time EDGAR, English, standardized | Vietnamese filings, PDF/OCR, disclosure lag, limited point-in-time consensus | 4 | 3 | Timestamp every filing at dissemination, not period-end. Use Vietnamese-language extraction and a conservative trade delay. Exploit post-earnings drift rather than assuming immediate pricing. |
| 12 | Corporate actions and halts | Rare suspensions; clean delisting | Long suspensions, UPCoM delisting risk, stock dividends, capital changes | 3 | 4 | Exclude suspended and delisting-risk names. Adjust for stock dividends and rights. Monitor trading halts daily. |
| 13 | Evaluation window and noise | 13 weeks, 320 stocks | 13 weeks with 112 stocks raises sampling error by about 1.7x versus 320 | 4 | 4 | Evaluate 26-39 weeks. Bootstrap the cross-section. Treat a single-quarter IR above 1.0 as suggestive, not decisive. |
| 14 | FX and foreign access | USD, no ownership room | VND, 30% bank cap, 50% default cap, foreign room, NPF broker setup | 3 | 3 | Track foreign room by name; prefer names with room; use an NPF-enabled broker; include FX hedge cost and VND liquidity in the cost model. |

The 5/2 shorting row and the two 5/4 rows on universe and sector desks are the real breakpoints. Without single-stock shorting, a Catalyst-style agent can only express half its information set. Without 320 liquid names, the benchmark cannot separate skill from luck in one quarter. Everything else is an execution or measurement problem that can be engineered around.

## 5. Vietnam factor structure and benchmarking design

### 5.1 What the evidence says

| Factor | Vietnam evidence | Direction | Implication for an agent |
|---|---|---|---|
| Market and beta | The market premium is about 9.01% per year in the 2007-2022 sample, with a t-statistic of 1.38, so it is statistically indistinguishable from zero because of high volatility. | Weak / noisy | Do not treat beta as a reliable source of return. Hedge net exposure with VN30F if the mandate allows. |
| Size | Small caps earn significantly higher future returns than large caps; size is one of the robust local factors. | Positive | A long-only book drifts into small caps unless constrained. Neutralize size or size-cap the universe deliberately. |
| Value | Earnings-to-price beats book-to-market in capturing the value effect in Vietnam. | Positive for EP | Build value controls on EP, not P/B. Do not import a US book-to-market model unchanged. |
| Momentum | Evidence is mixed: some studies find 6-9 month momentum, others find none after controlling for standard factors. | Weak / contested | Do not rely on 12-1 momentum as a core signal. Treat momentum as a timing overlay at most. |
| Short-term reversal | One-month reversal is strong; the VN-4 model still leaves two one-month reversal anomalies unexplained. | Negative | Avoid buying last month's winners at the open. Execution timing matters; reversal is a cost and a signal. |
| Turnover and liquidity | High turnover predicts lower future returns. The effect is strongest in small, low-institutional-ownership stocks and looks like speculative overpricing, not a liquidity premium. | Negative | Penalize high-turnover names. Do not mistake a high-turnover small cap for a liquidity beneficiary. |
| Profitability and investment | Profitability and investment anomalies are largely absorbed by the VN-4 model. | Weak | Do not build a US-style quality or investment factor without local validation. |
| Volatility and idiosyncratic volatility | Mostly absorbed; no robust independent relation in the Vietnam evidence. | Neutral | Avoid low-volatility optimization as a primary alpha source. |
| Institutional ownership | Institutional ownership is about 20% of shares. A 1 percentage-point increase in institutional ownership is associated with about 0.21% higher weekly returns. | Positive for changes | Track ownership changes, not just levels. This is a usable slow signal. |
| Post-earnings drift | Post-earnings-announcement drift exists in Vietnam, consistent with under-reaction to earnings surprises. | Positive | A catalyst agent should trade after the filing is public and expect drift over weeks, not minutes. |
| State ownership | State-owned enterprises are about 16% of listed firms and 30% of market capitalization, but state ownership has no significant relation with returns. | Neutral | Do not treat SOE status as a return factor. It matters for governance and float, not for alpha directly. |

The core reference is Huang, Liu and Shu, "Factors and anomalies in the Vietnamese stock market", Pacific-Basin Finance Journal 82 (2023) 102176 [S32]. Their VN-4 model uses market, size, earnings-to-price and twelve-month turnover. It explains most of the 11 anomaly families they test, with one-month reversal the main survivor. The paper also documents the negative size-turnover correlation (-0.09) and argues that retail speculation, not liquidity, drives the turnover effect. Momentum evidence is reviewed as mixed, with studies finding 6-9 month momentum, one-week momentum, or none [S32]. The post-earnings drift result is from a 2024 Vietnam study [S34]; the momentum thesis covering 2010-2023 is [S33]; the liquidity-return literature includes a 2016 Vietnam study that finds a positive, not negative, liquidity-return relation [S35].

### 5.2 Benchmark hierarchy

The VN-Index is a poor primary baseline for a catalyst strategy. It is cap-weighted, 43.8% financials and 27.4% real estate, and the top 10 names are 52.6% of the free-float index. An agent that simply underweights banks will look like a genius in a bank-led drawdown and a failure in a bank-led rally, without any stock-selection skill.

Use this hierarchy instead:

| Role | Benchmark | Why |
|---|---|---|
| Primary IR | Equal-weight basket of the same 25-30 liquid names in each desk, rebalanced on the same weekly schedule | Matches Catalyst Bench's equal-weight sector baseline and removes the cap-weight sector bet |
| Beta and drawdown | VN-Index | Familiar to allocators; useful for market exposure and drawdown reporting |
| Broad opportunity set | VNAllshare or VN100 | Tests whether the agent adds value beyond large-cap beta; VN100 is more investable than VNAllshare |
| Sector-neutral long-only | Long-only book with sector weights matched to the equal-weight liquid universe | Isolates stock selection from sector allocation; the cleanest test of whether the agent can pick winners inside banks and real estate |
| Style attribution | VN-4 plus industry dummies | Separates market, size, value and turnover exposure from stock-specific alpha |
| Capacity check | Median ADTV and days-to-liquidate | Prevents an IR that cannot be traded |

### 5.3 Measuring true IR

Compute weekly active returns against the equal-weight desk basket, not against VN-Index. Annualize with the square root of 52. Then run a weekly regression:

Ri - Rf = alpha + b1(Market) + b2(Size) + b3(EP) + b4(Turnover) + industry dummies + error

The alpha from that regression is the candidate fundamental alpha. Report it with a t-statistic and a bootstrap confidence interval. A raw IR of 1.5 that collapses to an alpha t-statistic of 0.8 after size and turnover controls is a style bet, not skill.

Three practical rules follow from the Vietnam evidence. First, neutralize size and turnover before claiming alpha; both are strong and both are easy to acquire accidentally. Second, use EP rather than book-to-market for value. Third, do not rely on 12-1 momentum; if momentum is used at all, treat it as a short-horizon timing signal and expect reversal.

### 5.4 Statistical power and cost drag

The Catalyst design's 320 stocks give it enough cross-sectional breadth that only about 5% of random portfolios reach an IR of 1.0. With 112 liquid names, the sampling error is roughly sqrt(320/112) = 1.7 times larger. A 13-week IR of 1.0 in Vietnam is therefore about as informative as an IR of 1.7 in the US design (derived from sqrt(N) scaling). The practical fix is more time: 26-39 weeks, or a panel that includes 10-20bn names with explicit capacity caps.

Cost drag is the second power problem. At 30bp one-way, a 100% weekly turnover book loses about 15.6% a year before alpha; at 50% weekly turnover, about 7.8%; at 25%, about 3.9%. US Catalyst costs are 6bp before market impact, so the same turnover costs roughly 3-5 times less. A Vietnam agent that trades every name every week will spend most of its alpha on commissions, the 0.1% sell tax and spreads. The design should target 20-40% weekly turnover, not 100%.

Capacity math for a USD 1m desk (VND 25.7bn): a 5% position is VND 1.28bn. In a VND 20bn-ADTV stock that is 6.4% of daily volume, inside a 10%-ADV cap. A USD 2m desk would put 12.9% of daily volume into the same position, so it needs VND 50bn-ADTV names or a multi-day build. This is why the 112-name universe supports one desk size, not arbitrary scale.

## 6. What the sources agree on

- Vietnam is a retail-dominated market. FiinGroup puts domestic individuals above 80% of trading value since 2016 [S29]; the OECD repeats the >80% figure [S30]. HNX's 2025 annual report gives a lower "approximately 70%" figure [S40], but the direction is the same: retail flow sets the marginal price.
- Single-stock short selling is not available. The Deutsche Bank guide states it plainly [S10], and VSDC's SBL page describes a settlement-shortage facility, not an investor lending market [S9]. The only practical hedges are VN30 index futures and call warrants [S25][S26].
- The market is concentrated in financials and real estate. VNAllshare free-float weights are 43.8% financials and 27.4% real estate, with the top 10 names at 52.6% [S17]. Any cap-weighted Vietnam benchmark is a sector bet on these two groups.
- Turnover is concentrated. The top 50 tickers carry 76.1% of market turnover and the top 100 carry 90.5%; only 112 tickers clear VND 20bn ADTV [S19]. A 320-stock benchmark has no Vietnamese equivalent.
- The 2024-2026 reforms are real but phased. KRX is live [S1], NPF is live [S2], FTSE inclusion started on 21 September 2026 [S4], and CCP is targeted for Q1 2027 [S3]. None of these has yet created a shortable single-stock market.

## 7. Where sources conflict or are thin

- Retail share: FiinGroup and the OECD say more than 80% of trading value; HNX's 2025 annual report says approximately 70%. The difference may be denominator (all venues vs HOSE, value vs accounts) or timing. Use "70-80%+" rather than a single point.
- Margin debt: FiinTrade's bottom-up figure is VND 457,500bn at 30 September 2026; a VietnamNews estimate puts the market-wide balance near VND 440,000bn. The 457,500bn figure is the more transparent one (78 brokers, 99.6% of industry equity), but it is still a broker-reported number, not a regulator series.
- Momentum: the literature disagrees. Some Vietnam studies find 6-9 month momentum, some find only one-week momentum, and some find none. The VN-4 paper treats momentum as one of several anomaly families rather than a robust local factor [S32].
- Liquidity and returns: a 2016 Vietnam study finds a positive relation between liquidity and returns, which contradicts the standard illiquidity-premium story [S35]. The VN-4 paper argues that turnover, not spread, drives the effect and that it reflects speculative overpricing [S32]. Treat "liquidity premium" claims with caution.
- CCP timing: Q1 2027 is an SSC target, not a delivered date. The mechanism has slipped before, and Circular 68 still contains pre-CCP settlement language [S2][S3]. Do not build a 2027 strategy that assumes CCP is live.
- NPF usage: Circular 68 and Circular 08/2026 are verified, but no public series reports what share of foreign institutional flow uses NPF. Mark NOT FOUND. The same applies to the size of passive FTSE inflow; the tranche weights are known, the dollar flow is not.
- Institutional share of trading value: no clean public series separates domestic institutions from retail flow. The closest verified figure is institutional ownership of about 20% of shares [S32], which is a holdings measure, not turnover. Treat "institutional share of daily trading" as NOT FOUND.
- Post-migration price band: VNX says HOSE rules apply after 28 December 2026, which implies +/-7% for migrated HNX stocks. No separate official statement confirms the band change, so mark PARTIAL. This matters for any backtest that splices HNX history into a HOSE-style universe.
- Short-selling status: the legal framework for secured short sale exists in Circular 120/2020, but the operational market does not. A reader who only sees the circular could wrongly conclude that shorting is permitted. The correct label is "legally enabled on paper, not operational".
- Spread and impact: broker commissions are published, but half-spreads and market impact are not available as a clean public series. The 20-50bp half-spread and 30-60bp one-way cost ranges in this note are planning assumptions, not measured constants. Mark PARTIAL.
- Liquidity breadth: the computed counts include listed funds/ETFs and put-through value, and the 60-session window is one quarter. Stock-only counts are slightly lower; a different window would move the VND 20bn count by a few names.

## 8. Sources

[S1] State Securities Commission, "The new information technology system of the securities market has been officially launched", 5 May 2025. https://ssc.gov.vn/webcenter/portal/ssc/pages_r/l/chitit?dDocName=APPSSCGOVVN1620154581

[S2] Ministry of Finance, Circular 68/2024/TT-BTC (English translation), issued 18 September 2024, effective 2 November 2024. https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&dDocName=APPSSCGOVVN1620148240&dID=153343&filename=Circular+No.68.pdf

[S3] State Securities Commission, "Roundtable discussion on Viet Nam's capital market development policies", 2 June 2026. https://ssc.gov.vn/webcenter/portal/ssc/pages_r/l/chitit?dDocName=APPSSCGOVVN1620167337

[S4] LSEG/FTSE Russell, "Reclassification of Vietnam from Frontier to Secondary Emerging Market Status - FAQ", 2026. https://www.lseg.com/content/dam/ftse-russell/en_us/documents/policy-documents/ftse-faq-document-vietnam-reclassification.pdf

[S5] BSC, "The March 2026 Market Classification Review and Key Highlights", 2026. https://www.bsc.com.vn/en/Report/ReportFile/15528

[S6] VnEconomy, "Chot ngay toan bo co phieu dung giao dich tren HNX, chuyen sang niem yet tren HoSE ngay 28/12/2026", October 2026. https://vneconomy.vn/chot-ngay-toan-bo-co-phieu-dung-giao-dich-tren-hnx-chuyen-sang-niem-yet-tren-hose-ngay-28122026.htm

[S7] Tuoi Tre, "Toan bo co phieu tren HNX se chuyen sang HOSE tu ngay 28-12", 23 November 2026. https://tuoitre.vn/toan-bo-co-phieu-tren-hnx-se-chuyen-sang-hose-tu-ngay-28-12-so-luu-y-nha-dau-tu-100261123182145525.htm

[S8] Ministry of Finance, Circular 120/2020/TT-BTC on trading of listed securities, issued 31 December 2020, effective 15 February 2021. https://english.luatvietnam.vn/circular-no-120-2020-tt-btc-dated-december-31-2020-of-the-ministry-of-finance-on-transaction-of-listed-shares-registration-of-transactions-and-fund-196778-doc1.html

[S9] Vietnam Securities Depository and Clearing Corporation, "Securities borrowing and lending", accessed 27 November 2026. https://vsdc.vn/en/sd/PAlmuS5bbQC4uNivUFsvDg

[S10] Deutsche Bank, "Navigating ASEAN 6 Capital Markets 2025 - Vietnam", 2025. https://corporates.db.com/files/documents/publications/2025/Deutsche-Bank-Corporate-Bank-Navigating-ASEAN-6-Capital-Markets-2025.pdf

[S11] State Securities Commission, Decision 87/QD-UBCK on margin trading, 25 January 2017. https://www.ssc.gov.vn/webcenter/contentattachfile/idcplg?IdcService=GET_FILE&IsAttachment=1&Rendition=87%2FQD-UBCK&allowInterrupt=1&dDocName=APPSSCGOVVN162118538&dID=36872&filename=Dn87mf25Jan17RegsSecuritiesMarginTrading+%28Unamended%29.pdf

[S12] Shinhan Securities Vietnam, "Margin & Products - Frequently Asked Questions", accessed 27 November 2026. https://shinhansec.com.vn/en/support/faq/margin-products

[S13] Shinhan Securities Vietnam, "Trading rules for underlying securities", accessed 27 November 2026. https://shinhansec.com.vn/en/support/margin-products/underlying-securities-trading-rules

[S14] SSI, "Terms of Use & Environments - Trading Hours", accessed 27 November 2026. https://developers.ssi.com.vn/en/docs/getting-started/terms-and-environments

[S15] SBSC, "Vietnam Investment Guide 2026", 2026. https://sbsc.com.vn/wp-content/uploads/2025/09/Vietnam-Investment-Guide-Final-2026.pdf

[S16] Government of Vietnam, Decree 253/2026/ND-CP detailing the Law on Personal Income Tax, 30 June 2026. https://english.luatvietnam.vn/decree-no-253-2026-nd-cp-dated-june-30-2026-of-the-government-detailing-a-number-of-articles-and-providing-measures-to-organize-and-guide-the-imple-439303-doc1.html

[S17] HOSE, "VNAllshare factsheet", 16 October 2026 (data as of 30 September 2026). https://static2.vietstock.vn/vietstock/2026/10/16/form_factsheet_mcindices_vn_t10_2026.pdf

[S18] HOSE, "HOSE-Index Series factsheet", April 2026. https://staticfile.hsx.vn/Uploads/UploadDocuments/2452173/Form_Factsheet_MCIndices_Eng_T04.2026.pdf

[S19] VNDirect finfo public price API, 60 trading sessions 4 September-27 November 2026, computed in _vnalpha/liquidity_stats.py. https://api-finfo.vndirect.com.vn/v4/stock_prices

[S20] HSC, "Q3 2026 earnings results", November 2026. https://storage.googleapis.com/cweb-p-media/hsc-cweb-2/HSC_Earnings_Results_Q3_2026_a900909de4/HSC_Earnings_Results_Q3_2026_a900909de4.pdf

[S21] Nha Dau Tu, "Du no margin lap ky luc moi", data as of 30 September 2026, October 2026. https://nhadautu.srtc.org.vn/p/du-no-margin-lap-ky-luc-moi

[S22] VietnamNews, "Top ten securities firms hold $10.6 billion in margin loans", November 2026. https://vietnamnews.vn/economy/1802920/top-ten-securities-firms-hold-10-6-billion-in-margin-loans.html

[S23] State Securities Commission, October 2026 market bulletin, November 2026. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620175175&dID=184440

[S24] State Securities Commission, "UPCoM Market in May 2026", 2 June 2026. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620167289

[S25] HNX, "TTCK phai sinh thang 10/2026", 9 November 2026. https://www.hnx.vn/vi-vn/m-tin-tuc-hnx/HNX%20Derivatives%20market%20in%20October%202026%20Index%20Futures%20trading%20declines%20compared%20to%20the%20previous%20month-60023819-0.html

[S26] SSI, "Covered warrant prospectus FPT3M-1", 3 June 2026. https://www.ssi.com.vn/upload/files/KHCN/Phat-trien-san-pham/Covered%20Warrant/2026/03.06.2026/FPT3M-1/FPT%203M-1%20ENG.pdf

[S27] Shinhan Securities Vietnam, service fee schedule, effective 27 March 2026. https://shinhansec.com.vn/uploads/notification/Service_fees_V_01_04_2026_-update_Phai_sinh.pdf

[S28] TCBS Research, "Cap nhat Nganh Chung khoan Q3/2026", 5 November 2026. https://www.tcbs.com.vn/wp-content/uploads/2026/11/20261105_Cap_nhat_nganh_chung_khoan_Q3_2026.pdf

[S29] FiinGroup, "Navigating a Retail-Dominated Market: Strategic Considerations for Foreign Investors", April 2025. https://fiingroup.vn/upload/docs/RE_Sector-Brief_Vietnam-Securities-Sector_%20April-2025.pdf

[S30] OECD, "OECD Capital Market Review of Viet Nam 2026 - Assessment and recommendations", 2026. https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html

[S31] VLCA, "2025 Vietnam Listed Company Corporate Governance Assessment Report", 2025. https://staticfile.hsx.vn/Uploads/UploadDocuments/2421948/VLCA%202025%20-%20Corporate%20Governance%20Assessment%20Report%20Vietnam%20Listed%20Companies%202025%20-%20EN.pdf

[S32] X. Huang, C. Liu, T. Shu, "Factors and anomalies in the Vietnamese stock market", Pacific-Basin Finance Journal 82 (2023) 102176, online 12 October 2023. https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf

[S33] UEH, "Momentum existence, characteristics and determinants in Vietnam Market", 2024. https://digital.lib.ueh.edu.vn/handle/UEH/72267

[S34] "The impact of insider ownership and institutional ownership on post-earnings-announcement-drift: Evidence from Vietnam", Research in International Business and Finance, 2024. https://www.sciencedirect.com/science/article/pii/S0275531924001454

[S35] UEH, "Liquidity, liquidity risk and stock returns: evidence from Vietnam", International Journal of Monetary Economics and Finance, 2016. https://www.ueh.edu.vn/en/research/international-publication/liquidity-liquidity-risk-and-stock-returns-evidence-from-vietnam-56403

[S36] MSCI, "2026 Global Market Accessibility Review", 2026. https://www.msci.com/downloads/web/msci-com/indexes/index-resources/market-classification/MSCI%202026%20GLOBAL%20MARKET%20ACCESSIBILITY%20REVIEW%20REPORT.pdf

[S37] State Securities Commission, "Introduction to key contents of Circular 08/2026/TT-BTC", 3 February 2026. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620163834

[S38] GTJAS, "Vietnam Securities Sector: Embracing New Horizons", November 2025. https://gtht.com.vn/wp-content/uploads/2025/11/EN-GTJASVN-Research_Vietnam-Securities-Sector_EMBRACING-NEW-HORIZONS-REACHING-REGIONAL-PROMINENCE_Nov-2025.pdf

[S39] Nguoi Quan Sat, "Lanh dao VSDC tiet lo thoi diem trien khai T+0 va ban khong", 11 June 2026. https://nguoiquansat.vn/lanh-dao-vsdc-tiet-lo-thoi-diem-trien-khai-t-0-va-ban-khong-297283.html

[S40] HNX, "Annual Report 2025", 2025. https://owa.hnx.vn/ftp/cims/2026/4_W3/000000016151382_EN_Annual_Report_2025.pdf

[S41] Vietnam Business Forum, "VBF meeting with NAEC, 3 October 2024", October 2024. https://vbf.org.vn/wp-content/uploads/2024/10/Eng-FINAL_ban-de-in.pdf

[S42] WTO, "Trade Policy Review of Viet Nam", 2026. https://www.wto.org/english/news_e/news_docs/S490.pdf

[S43] VSDC, "List of VN30 and VN100 index futures contracts effective 19 June 2026", accessed 27 November 2026. https://vsdc.vn/en/thong-tin-san-pham

[S44] VNSignal, "Ty gia trung tam USD/VND", 27 November 2026. https://vnsignal.vn/vi-mo/ty-gia-trung-tam

[S45] HSC, "Notice of shortening the settlement time for securities with T+2 settlement cycle", 19 August 2022. https://www.hsc.com.vn/en/notice-of-shortening-the-settlement-time-for-securities-with-t-2-settlement-cycle

[S46] Baker McKenzie, "Vietnam: New Securities Trading Rules for Foreign Investors", March 2026. https://www.bakermckenzie.com/en/insight/publications/2026/03/vietnam-new-securities-trading-rules-for-foreign-investors

[S47] SSI Asset Management, "VLGF fund information and tax table", 2024. https://ssiam.com.vn/upload/files/QuanLyQuy/Tai-lieu-quy/VLGF/Thong-tin-quy/VLGF%20052024_ENG.pdf

[S48] Ministry of Finance, Circular 122/2025/TT-BTC providing guidance on covered warrants, 22 December 2025. https://english.luatvietnam.vn/circularno122-2025-tt-btcdateddecember222025oftheministryoffinanceprovidingguidanceoncoveredwarrants-422278-doc1.html

[S49] Phu Hung Securities, "FAQ - Frequently Asked Questions About Covered Warrants", accessed 27 November 2026. https://cw.phs.vn/faq?lang=en

[S50] HSC, "Futures margin requirement", accessed 27 November 2026. https://www.hsc.com.vn/en/futures-margin-requirement

[S51] FTSE Russell, "FTSE Equity Country Classification Process, v3.5", October 2026. https://www.lseg.com/content/dam/ftse-russell/en_us/documents/country-classification/ftse-equity-country-classification-paper.pdf

[S52] LSEG/FTSE Russell, "FTSE Russell announces results of March 2026 semi-annual country classification review for equities and fixed income", March 2026. https://www.lseg.com/en/media-centre/press-releases/ftse-russell/2026/ftse-russell-announces-results-march-2026-semi-annual-country-classification-review-equities-fixed-income
