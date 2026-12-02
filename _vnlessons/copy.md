# copy (unslopped by agy; all ## id, keys, numbers and [n] preserved)

## hero-title
Vietnam has crashed seven times since 2007, and the pattern repeats.

## hero-sub
Twenty years of VN-Index history, fund-house letters, broker targets and credit data turned into rules an agent can run.

## companion
Companion page: Vietnam Agent Alpha covers the agent design and signal stack.

## tile-dd
Worst fall: 2007-09 peak to trough

## tile-rec
Years to regain the 2007 peak

## tile-miss
Average miss on 2025 broker year-end targets

## tile-margin
Sessions of turnover to cover margin debt, up from 9 a year earlier

## act1-title
Lessons: what history taught

## act1-sub
Seven drawdowns across four repeating stages.

## chart-dd-title
Peak-to-trough fall per episode

## chart-dd-cap
Every domestic credit bust cut the index by more than a quarter. The 2025 bar uses Vietcap's 17% drop for 3-9 April [11].

## chart-rec-title
Months to trough and months back to the peak

## chart-rec-cap
External shocks healed in months, while credit busts took years. 2011, 2025 and 2026 lack a clean recovery date.

## rail-title
The cycle

## rail-cap
Credit outruns GDP, retail margin builds, a shock hits, and forced selling resets prices.

## lesson-1
title: Domestic credit busts take years to repair
body: The index dropped 79.9% from 1,170.67 in March 2007 to 235.50 in February 2009 [1,2] and did not clear that peak until March 2018 [3]. After the 2022 bond shock, recovery ran from November 2022 to July 2025 [9,10].
rule: IF a drawdown starts in bank or bond credit THEN size the recovery in years and scale in over 12 months, not weeks.
layer: T2

## lesson-2
title: External shocks heal in months
body: The Covid crash bottomed at 659.21 on 24 March 2020 [7], and the index returned near 1,000 by late November [76]. In April 2025, it fell 17% in five sessions to 1,094.3 before rebounding on the 90-day tariff pause [11].
rule: IF the shock is external and banks are sound THEN buy in tranches within the first month instead of waiting for confirmation.
layer: T2

## lesson-3
title: Credit outpacing GDP preceded the busts
body: Credit grew 17-18% a year in 2015-2017 against 6-7% GDP growth, and 13.6% in 2021 against 2.58% GDP [16]. The 2018 and 2022 drawdowns followed. In 2025, credit hit 19.01% against 8.02% GDP [16].
rule: IF credit growth exceeds GDP growth by more than 10 points for a year THEN cut gross exposure and tighten stops.
layer: T0

## lesson-4
title: Broker targets chase last year's move
body: Desks aimed at 1,450-1,700 for 2022, and the year closed at 1,007.09 [40,41,42,9]. For 2025 they aimed at 1,410-1,555, and the year closed at 1,784.49 [46,19].
rule: IF the consensus year-end target drives a call THEN treat it as a sentiment gauge, never as a price objective.
layer: T2

## lesson-5
title: Bottoms arrive alongside fund-house reassurance
body: VinaCapital wrote on 10 October 2022 that the market was "not in a crisis" [103]. Dragon Capital said "peak pessimism has subsided" at 9.4x forward P/E as foreigners bought USD 662mn in November [104]. The index bottomed on 15 November 2022 [9].
rule: IF fund houses publish reassurance while forward P/E sits below 10x THEN start scaling in and log the note as a sentiment marker.
layer: T2

## lesson-6
title: Buybacks alone do not close a fund discount
body: VOF bought back 63.2 million shares at an average 28.2% discount, yet its discount narrowed from 38.8% to 26.0% only during the 2013 rally [101]. VEIL now runs tenders near NAV and targets a discount below 10% [109].
rule: IF a closed-end fund trades above a 25% discount THEN score capital returned near NAV, not buyback volume.
layer: T2

## lesson-7
title: Small-cap specialists win slowly
body: VietNam Holding compounded 10.2% a year over 15 years against 8.7% for the index, but trailed at 4.2% against 12.8% over three years [116].
rule: IF a strategy bets against index heavyweights THEN judge it over five years or more.
layer: T3

## act2-title
Insights: what drives the market now

## act2-sub
Record margin debt and steady foreign selling meet low valuations.

## pulse-credit
Credit growth through October 2026, against the 15% full-year target

## pulse-foreign
VND net sold by foreign investors, 10M 2026

## pulse-pe
Trailing P/E, against a 13.47x five-year average

## pulse-margin
VND margin debt, a record

## chart-macro-title
Credit growth against GDP growth, 2011-2025

## chart-macro-cap
FiinRatings series [16]. The gap widened ahead of 2018 and 2022.

## chart-sb-title
Broker year-end target error by year

## chart-sb-cap
Error equals target versus actual close, using midpoints for ranges [40,41,42,43,44,45,46,49,9,80,19].

## matrix-title
Where the houses agree

## matrix-cap
VinaCapital, Dragon Capital, Dynam Capital and broker desks across five themes, from their latest notes.

## insight-1
title: Margin debt sits at a record
body: Margin debt hit VND 457,460bn [59], equal to about 30 sessions of turnover compared with 9 a year earlier [52].
rule: IF margin debt exceeds 20 sessions of turnover THEN cap position size and stop buying breakouts.
layer: T0

## insight-2
title: Foreign investors keep selling
body: Foreigners net sold VND 113,997bn in the first ten months of 2026 [56], while domestic accounts climbed to 14.33 million [57].
rule: IF foreign net selling persists THEN treat it as a liquidity drain and wait for domestic turnover to absorb it before adding risk.
layer: T2

## insight-3
title: Multiples sit well below history
body: The index trades at 10.26x trailing earnings against a 13.47x five-year average [33]. Dragon Capital puts it at 11.8x with Q3 index profit up 51.5% [114].
rule: IF trailing P/E sits more than 20% below the five-year average while earnings rise THEN favour adding over cutting.
layer: T2

## insight-4
title: One group skews the index
body: The Vingroup family accounts for about 30% of index value [110]. Q3 index profit jumped 51.5%, but only 22.3% without it [114].
rule: IF a signal relies on the headline VN-Index THEN rerun it ex-Vingroup before acting.
layer: T0

## insight-5
title: Bond stress is easing
body: Bond default rates fell from 13.8% in 2023 to 5.5% in 2024 and 2.8% in 2025 [25]. About VND 93 trn still matures in Q4 2026 [29].
rule: IF quarterly bond maturities rise while default rates climb again THEN cut real-estate and bank exposure.
layer: T2

## insight-6
title: Credit growth stays hot
body: Credit grew 12.27% through October [58], against a 15% full-year target [21].
rule: IF credit growth nears the SBV target before December THEN expect tighter quotas and price in slower bank loan growth.
layer: T2

## act3-title
Foresights: what the houses expect

## act3-sub
2027 targets, macro calls and the dates that will test them.

## chart-views-title
VN-Index targets for 2027

## chart-views-cap
Targets of 1,940 to 2,280 imply 17-38% upside from the 27 November close of 1,653.90 [51,52,54,55,13].

## lane-title
Catalyst calendar

## foresight-1
title: Brokers expect a 2027 rally
body: SSI targets 1,940 [51], SHS 1,900-2,000 [52], HSC 2,055 over 12 months [55] and Vietcap 2,280 [54].
watch: Index still below 1,750 by mid-2027.
rule: IF the index lags the lowest target by more than 10% at mid-year THEN mark consensus wrong and drop it from the model.
layer: T3

## foresight-2
title: VinaCapital sees 8% GDP growth in 2027
body: Fiscal support and infrastructure spending moving toward 10% of GDP drive the call [111].
watch: Q1 2027 GDP growth below 7%.
rule: IF quarterly GDP comes in below 7% THEN cut the weight of infrastructure and materials names.
layer: T3

## foresight-3
title: Dragon Capital sees inflation below 4% in early 2027
body: The call holds if Brent stays near USD 92 [114]. VinaCapital puts the 2026 average at 4.6% [112].
watch: Brent above USD 110 or headline CPI above 5%.
rule: IF headline CPI stays above 5% for two months THEN assume no further rate cuts.
layer: T3

## foresight-4
title: FTSE inclusion arrives in four steps
body: Tranches of 10%, 20%, 35% and 35% run from September 2026 to September 2027 [73]. SSI expects USD 2.7bn of inflows [51].
watch: Net foreign selling continuing two quarters after inclusion.
rule: IF two straight months of net foreign buying follow a tranche THEN treat the flow regime as changed.
layer: T3

## foresight-5
title: Dynam expects 18% EPS growth in 2027
body: Its portfolio would trade at 8.3x 2027 earnings [116]. It also warns of an El Niño power shortfall of up to 4,256 MW [117].
watch: Consensus 2027 EPS cut by more than 5%.
rule: IF 2027 EPS forecasts are cut twice in a row THEN stop using valuation as an entry signal.
layer: T3

## foresight-6
title: Rating upgrade and US tariff risk landed in the same week
body: Moody's upgraded Vietnam to Ba1 [31] two days after the USTR Section 301 determinations [14].
watch: Final US tariff above 20% on Vietnamese exports.
rule: IF US tariff headlines move the index more than 3% in a day THEN pause new entries for five sessions.
layer: T0

## act4-title
The rulebook

## act4-sub
Every rule on this page. Filter by layer: T0 guardrails, T2 signals, T3 forecast checks.

## sources-note
Every figure was checked against its cited page on 28 November 2026. Labels other than verified are shown.
