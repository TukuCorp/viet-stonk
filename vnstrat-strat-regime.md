# vnstrat — strat-regime: Market-Regime Switching, Breadth, Vol-Targeting & Defensive Rotation

Folder: `C:/Users/tukum/Downloads/viet-stonk`. In-sample only: **2016-01-01 to 2024-12-31**.
Every data query and backtest enforces `end <= 2024-12-31`; every row of
`_vnstrat/strat-regime/trials.tsv` has `touches_oos == False` (checked below).
No data from 2025-01-01 or later was loaded, inspected, or reasoned from.

Benchmarks to beat (brief-given, 2016-2024 IS): VNINDEX CAGR 9.19% (Sharpe 0.587, MDD −45.3%);
E1VFVN30 9.73% (0.491, −42.6%); active funds VEOF 13.13%, DCDS 14.79%, DCDE 11.44%, VESAF 16.11% (from 2017-04-25);
`blend_with_dcde` 14.79% (0.876, −41.2%); `blend_no_dcde` **15.56%** (0.948, −39.6%). Primary hurdle **CAGR > 15.56%** on `cost="ssi"`.

## 1. Executive verdict

**0 of 3 VERIFIED (`cost="ssi"`) candidates beat BOTH the market (9.73%) and the fund blend (15.56%).**
The best verified candidate, `regime_tier_mom126`, reaches CAGR **11.44%** (Sharpe 0.647, MDD -39.46%)
— it beats the market and roughly matches the fund blend's drawdown (−39.6%) but trails its CAGR/Sharpe by ~4.1pp/0.30.
The screened leader (weekly calm-half hybrid, SCREENED 15.08%) **fails exact verification badly (7.37%)**:
the fast screen ignored weekly drift-rebalancing trades that the exact engine executes every week
(turnover 4.82, 3,806 trades). Regime gating itself works as insurance — tier/blend15 were positive in 2018 and hybrid was roughly flat
(VNINDEX −9.3%), and all three materially cushioned 2022 — but on 2016-2024 it does not add enough
return over simply holding through, because the same gates miss much of the 2019 and 2023-2024 recoveries.
This lane therefore reports **no fund-beating verified strategy**; the honest deliverable is the verified
regime-insurance evidence below, not a hurdle pass.

## 2. Verified Strategy Leaderboard

| strategy | cost | cagr | sharpe | mdd | turnover | beats_market_9.73 | beats_funds_15.56 | config_hash | label |
|---|---|---|---|---|---|---|---|---|---|
| regime_tier_mom126 | retail | 10.68% | 0.612 | -40.41% | 3.26 | yes | no | 57d6059ff47881ea | VERIFIED |
| regime_tier_mom126 | ssi | 11.44% | 0.647 | -39.46% | 3.26 | yes | no | 9a1ee7fae2321977 | VERIFIED |
| regime_tier_mom126 | tcbs | 12.29% | 0.686 | -38.26% | 3.26 | yes | no | dc0577e0ded1b6f2 | VERIFIED |
| regime_ma150_blend15 | ssi | 10.26% | 0.613 | -33.60% | 2.59 | yes | no | c03a3841baf28c7d | VERIFIED |
| regime_hybrid_calmhalf | ssi | 7.37% | 0.466 | -49.95% | 4.82 | no | no | 7d876d104ab746a3 | VERIFIED |

Params (from `params_json` in trials.tsv):
- `regime_tier_mom126`: gate_mode=tier, gate_ma=100, gate_ma_lo=50, tier_mid_exp=0.5, off_exp=0.0, sel=mom, mom_window=126, req_ma=200, n_hold=12, top_n=50, weight_mode=equal.
- `regime_ma150_blend15`: gate_mode=ma, gate_ma=150, off_exp=0.0, sel=momblend, req_ma=200, n_hold=15, top_n=50, weight_mode=equal.
- `regime_hybrid_calmhalf`: gate_mode=calmhalf, gate_ma=150, gate_ma_lo=50, calm_vol_pct=15.0, off_exp=0.0, sel=momblend, req_ma=0, n_hold=15, top_n=50, weight_mode=equal. Weekly cadence (§3).

`label=VERIFIED` means produced by exact `vnq.trials.run()` (`_vnstrat/strat-regime/trials.tsv`, hashes above).

## 3. Verified candidates in detail

Selection common core (all three): monthly (hybrid: weekly exposure over monthly selection) equal-weight
top-N names from `market.universe(on, 50)` (60-day ADTV rank, delisted names eligible while trading),
ranked by momentum (126d, or the 63/126/252d rank blend for `momblend`), each name additionally required
to trade above its own 200d MA when `req_ma=200`. Features are computed per-ticker on its own observation
series (`dropna` tail windows from `market.returns`), zero lookahead. Remainder is cash.

### 3a. `regime_tier_mom126` — monthly tiered MA gate (best VERIFIED, ssi CAGR 11.44% → see §2)
Exposure: VNINDEX > MA100 → 100%; else VNINDEX > MA50 → 50%; else cash. Leaders: top-12 by 126d momentum
among names above own MA200. Exact rules in `strategies.py: RegimeGateMom` with `gate_mode="tier"`.

### 3b. `regime_ma150_blend15` — monthly MA150 binary gate
Exposure: VNINDEX > MA150 → 100%, else cash. Leaders: top-15 by 63/126/252d momentum-rank blend, above own MA200.
(`RegimeGateMom`, `gate_mode="ma"`.)

### 3c. `regime_hybrid_calmhalf` — monthly selection + weekly calm-half gate (screened leader, exact failure)
Monthly leaders as in 3b (no per-stock MA200 filter) are recomputed deterministically as of each month's
first trading day (cached; `HybridWeeklyRegimeMom`); exposure is re-evaluated **weekly**: VNINDEX > MA150 → 100%;
else if > MA50 → `min(1, 15% / realized_vol_60d)`; else cash. In the exact engine this churns: weekly
drift trades plus exposure flips produce turnover 4.82 vs 3.25 screened, and CAGR collapses 15.08% → 7.37%.
Weekly selection+exposure also screened poorly (1.9-7.4%); weekly *exposure-only* looked free in the screen
only because the screen charged costs on target deltas and ignored drift rebalancing. Do not deploy this cadence.

### Annual returns 2016-2024 (VERIFIED NAVs; VNINDEX = close-to-close reference, 2016 = first-to-last obs.)

| year | tier_mom126 (best VERIFIED) | ma150_blend15 | hybrid_calmhalf | VNINDEX ref |
|---|---|---|---|---|
| 2016 | 3.54% | -9.61% | -5.07% | 15.75% |
| 2017 | 42.94% | 43.24% | 38.56% | 48.03% |
| 2018 | 10.91% | 12.51% | -0.98% | -9.32% |
| 2019 | -17.25% | -12.64% | -10.02% | 7.67% |
| 2020 | 55.53% | 51.21% | 20.36% | 14.87% |
| 2021 | 70.32% | 79.44% | 77.89% | 35.73% |
| 2022 | -26.18% | -16.11% | -12.47% | -32.78% |
| 2023 | 8.35% | -6.36% | -6.46% | 12.20% |
| 2024 | -7.93% | -11.27% | -7.73% | 12.11% |

Bear-year behaviour:
- **2018** (VNINDEX −9.3%): tier +10.9% and blend15 +12.5% positive, hybrid roughly flat at −1.0% — the MA gates were mostly off and leaders were above-MA200 names. Protection works here.
- **2020** (COVID crash then rally; VNINDEX +14.9% full-year): tier +55.5%, blend15 +51.2%, hybrid +20.4%. Full-year figures hide the March drawdown; sub-period MDDs (§3d) are the crash measure. Hybrid lagged because the calm-half scalar cut exposure during the volatile rebound.
- **2022** (VNINDEX −32.8%): hybrid −12.5% (best protection), blend15 −16.1%, tier −26.2% (worst — its 50% MA50 tier kept half exposure into the crash). Lesson: partial-exposure tiers soften the exit; binary MA150 exits protected 2022 better.

### 3d. Sub-period split

| candidate | 2016-2019 CAGR | 2016-2019 MDD | 2020-2024 CAGR | 2020-2024 Sharpe | 2020-2024 MDD |
|---|---|---|---|---|---|
| regime_tier_mom126 | 7.97% | -34.72% | 14.31% | 0.697 | -30.99% |
| regime_ma150_blend15 | 6.22% | -29.27% | 13.60% | 0.700 | -33.60% |
| regime_hybrid_calmhalf | 4.05% | -36.05% | 10.10% | 0.551 | -29.13% |

All three earn most of their return in 2020-2024; 2016-2019 is weak everywhere (hybrid 4.05% CAGR) because
2016 is a warm-up year (VNINDEX history in the store starts 2016-01-04, so MA150/200 gates sit in cash for
months) and 2019 gates miss the recovery (hybrid −10.0%, blend15 −12.6%, tier −17.3% vs VNINDEX +7.7%).

### 3e. Ticker concentration audit

| candidate | top-1 ticker (share of positive contrib.) | top-5 contributors (ticker: share) | flag >35%? |
|---|---|---|---|
| regime_tier_mom126 | FRT (12.5%) | FRT: 12.5%, VND: 11.8%, NKG: 9.7%, DGC: 7.7%, SSI: 7.5% | no |
| regime_ma150_blend15 | FRT (13.5%) | FRT: 13.5%, DGC: 10.0%, VND: 7.2%, NKG: 7.1%, DIG: 6.9% | no |
| regime_hybrid_calmhalf | FRT (15.2%) | FRT: 15.2%, DGC: 9.5%, NKG: 7.7%, VND: 7.7%, DIG: 7.6% | no |

Method: shares reconstructed from exact-engine trades, daily P&L vs adjusted close, costs from trades
(`audit.py` → `audit_summary.tsv`). No single ticker exceeds 35% of positive contribution (top-1 FRT at
12-15%) — **no flag**. Caveat: `market.universe` includes `E1VFVN30` (the engine excludes only VNINDEX),
so candidates occasionally held the ETF as 1 of 12-15 names: tier only 2017-02→03 (+~0.4bn VND cashflow,
pre-gap, negligible); blend15 held 5,700 shares 2017-03→2018-02 through the Dec-2017 gap week
(~+32bn VND ≈ 3% of initial NAV cumulative); hybrid similar episodes (~+16bn). None uses E1VFVN30 as the
sole asset (per brief), but blend15/hybrid numbers are mildly gap-assisted and are **not** ex-gap clean.
The screening engine excluded E1VFVN30 from holdings, so screened↔exact deltas include this universe difference.

### 3f. Parameter stability (SCREENED neighbourhood)

| group | variant | cagr | sharpe | mdd | beats market? |
|---|---|---|---|---|---|
| breadth_br3_100_mom126 | br3_100_mom126_top12 | 10.89% | 0.660 | -36.92% | yes |
| breadth_br3_100_mom126 | ma150+br3_100_mom126_top12 | 10.67% | 0.686 | -25.71% | yes |
| breadth_br3_100_mom126 | brlin_100_mom126_top12 | 9.94% | 0.644 | -33.16% | yes |
| breadth_br3_100_mom126 | br3_200_mom126_top12 | 9.74% | 0.585 | -35.10% | yes |
| breadth_br3_100_mom126 | brpos60_mom126_top12 | 9.26% | 0.578 | -38.20% | no |
| breadth_br3_100_mom126 | br3_50_mom126_top12_reqMA200 | 7.88% | 0.513 | -31.91% | no |
| hybrid_calmhalf_blend15 | calmhalf150_50_v15_momblend_top15_MselWexp | 15.08% | 0.841 | -32.30% | yes |
| hybrid_calmhalf_blend15 | calmre150_50_v15_momblend_top15_reqMA200_MselWexp | 14.82% | 0.843 | -32.31% | yes |
| hybrid_calmhalf_blend15 | ma150_momblend_top15_reqMA200_MselWexp | 13.60% | 0.798 | -28.65% | yes |
| hybrid_calmhalf_blend15 | calmre150_50_v15_momblend_top15_reqMA200 | 13.03% | 0.729 | -33.52% | yes |
| hybrid_calmhalf_blend15 | ma150_momblend_top15_reqMA200 | 12.23% | 0.705 | -30.80% | yes |
| hybrid_calmhalf_blend15 | calmhalf150_50_v20_momblend_top15_reqMA200 | 12.14% | 0.664 | -39.49% | yes |
| ma150_blend15_req200_monthly | ma150_momblend_top15_reqMA200_MselWexp | 13.60% | 0.798 | -28.65% | yes |
| ma150_blend15_req200_monthly | momblend_top20_ma150_reqMA200 | 12.45% | 0.738 | -28.81% | yes |
| ma150_blend15_req200_monthly | ma150_momblend_top15_reqMA200 | 12.23% | 0.705 | -30.80% | yes |
| ma150_blend15_req200_monthly | ma100_momblend_top12_reqMA200 | 12.06% | 0.672 | -40.55% | yes |
| ma150_blend15_req200_monthly | momblend_top25_ma150_reqMA200 | 12.04% | 0.742 | -29.08% | yes |
| ma150_blend15_req200_monthly | ma150_momblend_top12_reqMA200 | 11.67% | 0.669 | -35.00% | yes |
| ma150_blend15_req200_monthly | ma150_mom126_top12_reqMA200 | 11.25% | 0.647 | -30.50% | yes |
| tier100_50_mom126_req200 | tier100_50_mom126_top12_reqMA200 | 12.70% | 0.700 | -39.09% | yes |
| tier100_50_mom126_req200 | ma100_mom126_top12_reqMA200 | 11.80% | 0.663 | -40.20% | yes |
| tier100_50_mom126_req200 | mao100_30_mom126_top12_reqMA200 | 11.62% | 0.641 | -41.06% | yes |
| tier100_50_mom126_req200 | tier150_50_mom126_top12_reqMA200 | 11.56% | 0.650 | -32.22% | yes |
| tier100_50_mom126_req200 | ma150_mom126_top12_reqMA200 | 11.25% | 0.647 | -30.50% | yes |
| tier100_50_mom126_req200 | mao150_30_mom126_top12_reqMA200 | 11.24% | 0.632 | -35.80% | yes |

Most adjacent gates/windows/holdings beat the market screened (9.73%; the two weakest breadth neighbours do not) — the regime effect is not a knife-edge
parameter — but **none** beats the fund blend screened. Treat stability as "robust market-beating insurance",
not as evidence of fund-beating edge.

### 3g. Cost sensitivity (best candidate `regime_tier_mom126`)

| cost | cagr | sharpe | mdd | turnover | config_hash |
|---|---|---|---|---|---|
SSI (0.15%/side + 0.10% sale tax) | 11.44% | 0.647 | -39.46% | 3.26 | 9a1ee7fae2321977 |
TCBS (0.03%/side + tax) | 12.29% | 0.686 | -38.26% | 3.26 | dc0577e0ded1b6f2 |
Retail (0.25%/side + tax) | 10.68% | 0.612 | -40.41% | 3.26 | 57d6059ff47881ea |

TCBS→retail spread is ~1.6pp CAGR at turnover ~3.26 — material but not decisive; no cost case approaches 15.56%.

## 4. Stage 1 screening summary (SCREENED)

`_vnstrat/strat-regime/screen.py` loads `bars_daily`/`adj_factors` once from `Store(Path("data"))`
(PIT view at 2024-12-31, dates ≤2024-12-31; 2015 stock history included for warm-up), replicates the
T+2 fill lag and ~0.30% one-way cost on traded weight, and ignores lot/band/ADTV-cap frictions
(exact engine in Stage 2). **112 variants** were screened across the brief's sub-tactics:
(a) VNINDEX MA/drawdown gates × leader selection, (b) breadth 3-state/linear/positive-60d scaling,
(c) Moreira-Muir vol-targeting on VNINDEX realized vol, (d) dual-momentum (absolute + vs-VNINDEX) filters,
(e) weekly exposure-only hybrids and full-weekly cadences, plus broad-equal-weight universes,
tiered/fast-re-entry/calm-vol gates (rounds 2-4). Results: **112 screened, 65 beat the market
(9.73%), 0 beat the fund blend (15.56%)**. Full table: `_vnstrat/strat-regime/screen_results.tsv`.

Top screened:

| variant (SCREENED) | cagr | sharpe | mdd | turnover | beats funds? |
|---|---|---|---|---|---|
| calmhalf150_50_v15_momblend_top15_MselWexp | 15.08% | 0.841 | -32.30% | 3.25 | no |
| calmre150_50_v15_momblend_top15_reqMA200_MselWexp | 14.82% | 0.843 | -32.31% | 2.63 | no |
| calmre150_50_v15_mom63_top12 | 13.81% | 0.749 | -35.68% | 3.46 | no |
| calmre150_50_v18_momblend_top15_reqMA200 | 13.61% | 0.754 | -33.52% | 2.62 | no |
| ma150_mom63_top12_MselWexp | 13.60% | 0.780 | -31.92% | 3.39 | no |
| ma150_momblend_top15_reqMA200_MselWexp | 13.60% | 0.798 | -28.65% | 2.49 | no |
| calmre150_50_v15_momblend_top20_reqMA200 | 13.10% | 0.754 | -33.06% | 2.29 | no |
| calmre150_50_v15_momblend_top15_reqMA200 | 13.03% | 0.729 | -33.52% | 2.51 | no |
| momre150_5_momblend_top15_reqMA200 | 12.83% | 0.709 | -38.83% | 2.66 | no |
| ma150_mom63_top12_M | 12.77% | 0.718 | -30.38% | 3.26 | no |
| ma150_mom126_top12_reqMA200_MselWexit | 12.71% | 0.739 | -30.04% | 2.70 | no |
| ma150_mom126_top12_reqMA200_MselWexp | 12.71% | 0.739 | -30.04% | 2.70 | no |

Family medians/maxima (screened CAGR):

| family (prefix) | n | median cagr | max cagr |
|---|---|---|---|
| calm | 12 | 12.82% | 15.08% |
| ma150 | 29 | 11.12% | 13.60% |
| momre | 3 | 12.00% | 12.83% |
| tier | 2 | 12.13% | 12.70% |
| other | 8 | 11.43% | 12.45% |
| ma100 | 12 | 11.24% | 12.06% |
| fastre | 2 | 9.33% | 11.89% |
| dd | 7 | 8.07% | 11.50% |
| ma50 | 2 | 11.06% | 11.36% |
| br | 7 | 9.26% | 10.89% |
| broad | 12 | 7.45% | 10.72% |
| ng_ | 3 | 7.57% | 10.25% |
| ma200 | 8 | 7.48% | 9.56% |
| momvn | 1 | 9.47% | 9.47% |
| vt | 4 | 8.72% | 9.30% |

Findings that survived exact verification: MA150-family gates + above-own-MA200 leaders protect 2018/2022
at modest cost drag; vol-targeting alone captures 2023 (+18-29% screened) but fails 2022 (−42% to −53%);
drawdown gates re-enter too late; full-weekly selection whipsaws; defensive low-vol rotation in bear regimes
destroyed return (screened 4-8%) because VN "defensives" crashed with the market in 2022. Findings that did
**not** survive: weekly exposure-only hybrids (see §3c).

Screening correction disclosed: round 1 used union-calendar rolling windows (`min_periods=w`), which voided
MA200 for all of 2016 after any single missing day and inflated the best screened CAGR to 15.51%. Features were
rebuilt on a per-ticker observation basis (matching the exact strategies' `dropna`-tail definitions) and all
112 variants re-screened; corrected best is 15.08% (still below hurdle). The round-1 artefact is documented
here so no number in this report depends on it.

## 5. Code pointers, evidence map, risks & limitations

Code (all under `_vnstrat/strat-regime/`; nothing in `src/`, `tests/`, root `trials.tsv`, `data/`, `docs/`, `research/` was modified):
- `screen.py` → `screen_results.tsv` (112 SCREENED variants), `screen_log.txt`
- `_vnstrat/strat-regime/strategies.py` — `RegimeGateMom`, `BreadthMom`, `VolTargetMom`, `HybridWeeklyRegimeMom` (Market-only; no `vnq.store`/`vnq.sim` imports)
- `verify.py` → `trials.tsv` (5 VERIFIED rows, all `touches_oos == False`), `nav_*.csv`, `trades_*.csv`, `verify_summary.json`
- `audit.py` → `audit_summary.tsv`, `audit_detail.json`; `neighborhood.py` → `neighborhood.tsv`; `make_report.py` (this file's generator)

Evidence labels: VERIFIED = exact `vnq.trials.run()` rows in `_vnstrat/strat-regime/trials.tsv` (hashes §2);
SCREENED = fast in-memory `screen.py` (approx costs, no band/lot/ADTV frictions). Benchmarks in the header
are brief-given; VNINDEX CAGR/MDD were independently recomputed in `audit.py` (9.19% / −45.3%, matches).

Risks & limitations:
- **Hurdle failure is the headline**: no verified or screened regime variant beats the 15.56% fund blend. Regime gating bought drawdown insurance (2018/2022) at the price of 2019/2023-24 participation.
- Exact-engine runtime is ~16-44 min per trial (Market re-reads per fill day); only 3 candidates + 2 cost cases were exact-verified. Breadth (`breadth_br3_mom126`, screened 10.89%) and vol-target (screened ≤9.3%) mechanisms were screened but not exact-verified — they were not top-3 screened, and both trail the verified three screened.
- Universe is only 52 stocks + VNINDEX/E1VFVN30 in this store; `market.universe(...,50)` ≈ the whole dataset, so "liquid universe" selection is nearly vacuous and results may not generalise to the full HOSE/HNX listing.
- `adj_factors` exist for only 5 tickers (BVH, SSI, VCB, VIC, VNM); other names' returns are price returns (dividends/splits missing) in both screen and exact engine. `delistings` table is empty in the PIT view; delisted names (e.g. AMD, ROS) remain tradeable while bars print and can strand positions at last close.
- E1VFVN30-in-universe episodes (§3e): best candidate unaffected by the Dec-2017 gap; the other two are mildly gap-assisted. A clean re-run excluding E1VFVN30 from `market.universe` picks is the obvious follow-up before any capital use.
- 112 variants were selected on the same 2016-2024 window — selection bias is real; the neighbourhood table mitigates but does not remove it. No OOS (≥2025) data was touched at any stage (DEC-007).
- Screened↔exact drag for monthly candidates was ~1-2pp CAGR (band locks, ADTV caps, lot rounding, E1 universe difference); for the weekly hybrid it was ~7.7pp. Never extrapolate screened weekly-hybrid numbers.
