# vnstrat — strat-combo: Multi-Factor Composites, Core-Satellite & Adaptive Risk Tactics

Folder: `C:/Users/tukum/Downloads/viet-stonk`. In-sample only: **2016-01-01 to 2024-12-31**.
Every data query and backtest enforces `end <= 2024-12-31`; every row of
`_vnstrat/strat-combo/trials.tsv` has `touches_oos == False` (checked after merge).
No data from 2025-01-01 or later was loaded, inspected, or reasoned from.

Benchmarks to beat (brief-given, 2016-2024 IS, `cost="ssi"`): VNINDEX CAGR 9.19% (Sharpe 0.587, MDD -45.3%);
E1VFVN30 9.73% (0.491, -42.6%); active funds VEOF 13.13%, DCDS 14.79%, DCDE 11.44%, VESAF 16.11% (from 2017-04-25);
`blend_with_dcde` 14.79% (0.876, -41.2%); `blend_no_dcde` **15.56%** (0.948, -39.6%). Primary hurdle **CAGR > 15.56%** on `cost="ssi"`, ideally Sharpe > 0.95 and MDD better than -39.6%.

Labels: **VERIFIED** = exact `vnq.trials.run()` (`_vnstrat/strat-combo/trials.tsv`, `config_hash` cited);
**SCREENED** = fast in-memory `_vnstrat/strat-combo/screen.py` (`screen_results.tsv`, T+2 fills, ~0.50% round-trip drag, no lots/bands/ADTV caps).

## 1. Executive verdict

**0 of 3 VERIFIED (`cost="ssi"`) candidates beat BOTH the market (9.73%) and the fund blend (15.56%).**
The best verified candidate, `combo_compmom_tier` (multi-horizon momentum + efficiency-ratio composite
with a tiered VNINDEX MA100/MA50 throttle), reaches CAGR **11.01%** (Sharpe 0.628, MDD -37.84%) —
it beats both market legs and the fund-blend drawdown, but trails fund CAGR/Sharpe by ~4.6pp/0.32.
Candidate A (split-stability funnel momentum) verified at only **9.67%** despite screening at 16.40%:
the screened edge was substantially a screen artifact (union-calendar empty rows creating unintended
cash months; final-factor smoothing including VIC/FPT that exact PIT own-series logic excludes) —
diagnosed in §3a, not hidden. Candidate C (dynamic core-satellite) verified at **9.07%**, below even
VNINDEX. Across 87 screened configs only candidate-A neighbours beat 15.56% screened, and none
survives exact verification. As in the sibling momentum/regime lanes, multi-factor compositing here
buys drawdown control (tier gate: MDD -54% -> -38% verified) but not fund-beating return on
2016-2024 net of VN frictions in this store. This lane therefore reports **no fund-beating verified
strategy**; the deliverable is the verified evidence and the diagnosed screen artifacts below.

## 2. Verified strategy leaderboard

| strategy | params (summary) | cost | cagr | sharpe | mdd | turnover | beats_market | beats_funds | config_hash | label |
|---|---|---|---|---|---|---|---|---|---|---|
| combo_compmom_tier | compmom composite, n12, tier100_50 | ssi | 11.01% | 0.628 | -37.84% | 3.28 | yes (9.73) | no | 6068bc7b0fdaa68a | VERIFIED |
| combo_funnel_mom126_nosplit_dd50 | mom126, n10, nosplit, dd50 | ssi | 9.67% | 0.498 | -47.60% | 2.54 | no (VNINDEX only) | no | 05d6837ddb9421b6 | VERIFIED |
| combo_coresat_dyn_nosplit | dyn core-sat, nosplit | ssi | 9.07% | 0.536 | -42.52% | 3.02 | no | no | 5b8061eab00377dd | VERIFIED |
| combo_compmom_tier | same params | tcbs | 11.99% | 0.672 | -36.73% | 3.28 | yes (9.73) | no | 43a24c0c94b7635a | VERIFIED |
| combo_compmom_tier | same params | retail | 10.30% | 0.595 | -38.64% | 3.28 | yes (9.73) | no | 442a9d57448b2bd2 | VERIFIED |

`label=VERIFIED` means produced by exact `vnq.trials.run()` (`_vnstrat/strat-combo/trials.tsv`, hashes above; all `touches_oos=False`).

Params (from `params_json` in trials.tsv):

- `combo_funnel_mom126_nosplit_dd50` (Candidate A): score=mom126, n_hold=10, top_n=50, weighting=equal, max_weight=0.20, min_hist=100, nosplit=True, dd_min=0.5.
- `combo_compmom_tier` (Candidate B): score=compmom (mom63/126/252 ranks 0.2/0.3/0.3 + efficiency-ratio 0.2), n_hold=12, tier100_50 regime, equal weight.
- `combo_coresat_dyn_nosplit` (Candidate C): dynamic core-satellite, split-filtered (core top-20 mom126 + own-MA200; satellite top-8 mom126; bull/mid/bear fractions 40/60, 50/30, 30/0).

## 3. Verified candidates in detail

Selection common core: monthly rebalance; universe = `market.universe(on, 50)` (60d ADTV HOSE/HNX,
PIT, delisted names eligible while trading) minus VNINDEX/E1VFVN30; features on each ticker's own
dropna'd adjusted series (adj close = close x PIT adj_factor); one `market.bars` call per rebalance
incl. VNINDEX for regime MAs. Remainder is cash. E1VFVN30 is never held, so its 2017-12 data gap
cannot assist any result here.

### 3a. Candidate A — `combo_funnel_mom126_nosplit_dd50` (sequential funnel + split-stability filter)

Rules: Step 1 (stability funnel): exclude any ticker with a PIT-known split-like event — a
single-day adjusted return < -18%, impossible under VN price bands (+/-7% HOSE, +/-10% HNX), i.e. an
unadjusted split/stock dividend in this store (only BVH/SSI/VCB/VIC/VNM carry `adj_factors`; 27 of
52 tickers show such events, e.g. MWG -50% on 2017-05-22, TCB -65% on 2018-07-05). Step 2: keep
names within 50% of their 252d adjusted high (hp252 >= 0.5). Step 3: rank survivors by 126d momentum,
hold top 10 equal-weight (cap 0.20). The split flag accumulates on the strategy instance across
monthly calls (reset per trial), so exclusion is strictly PIT.

**VERIFIED (ssi): CAGR 9.67%, Sharpe 0.498, MDD -47.60%, turnover 2.54, hash `05d6837ddb9421b6`** —
beats VNINDEX (9.19%) only; below E1VFVN30 (9.73%) and far below funds (15.56%).
**Screened→verified gap is abnormally large (16.40% screened) and was investigated, not hidden:**
(i) the screen's union-calendar `pct_change(126)` is all-NaN on 2016-01-03 / 2016-05-03 / 2016-11-01
(a mostly-empty union row 126 rows back), so the screen sat in unintended cash those months;
(ii) exact PIT split-flagging excludes VIC permanently (a -28.6% PIT adjusted drop inside the first
2016 window; `_vnstrat/strat-combo/probe2.py`), whereas the final-factor screen includes VIC —
zero VIC/FPT trades in the exact run (`probe3.py` selection diff); (iii) own-series vs union-calendar
momentum ranking differs at the top-10 boundary. The exact own-series logic is the decision-grade
implementation; the screened 16.40% is upward-biased by these artifacts and must not be quoted as
expected performance. Annual verified returns in §3d.

### 3b. Candidate B — `combo_compmom_tier` (orthogonal composite + tiered regime throttle)

Rules: score = 0.2*rank(mom63) + 0.3*rank(mom126) + 0.3*rank(mom252) + 0.2*rank(efficiency ratio 126d,
|net move| / total path — trend smoothness); top 12 equal-weight. Exposure throttle from VNINDEX:
above MA100 -> 100%, else above MA50 -> 50%, else cash.

**VERIFIED (ssi): CAGR 11.01%, Sharpe 0.628, MDD -37.84%, turnover 3.28, hash `6068bc7b0fdaa68a`** —
beats both market legs (9.19% / 9.73%), MDD better than the fund blend (-39.6%), but CAGR/Sharpe trail
funds (15.56% / 0.948). Screened twin: 13.63% / 0.751 / -36.5% — a normal screened→verified drag
(~2.6pp CAGR; bands/lots/ADTV caps/PIT adj), MDD matches. This is currently the best VERIFIED
candidate in the lane. Annual verified returns in §3d.

### 3c. Candidate C — `combo_coresat_dyn_nosplit` (dynamic core-satellite)

Rules: Core = top-20 mom126 among split-clean names above their own 200d MA. Satellite = top-8
mom126 among split-clean names. Fractions by VNINDEX regime: >MA100 core 40% / satellite 60%;
>MA50 core 50% / satellite 30%; else core 30% / satellite 0% (70% cash). Merged weights capped at 0.20.

**VERIFIED (ssi): CAGR 9.07%, Sharpe 0.536, MDD -42.52%, turnover 3.02, hash `5b8061eab00377dd`** —
below VNINDEX (9.19%). Screened twin: 11.70% / 0.656 / -41.7% (drag ~2.6pp, MDD similar). The dynamic
fractions did not protect 2022 (-38.1% verified that year): in bear regime the core still holds 30%
in top-20 mom126 names above MA200, which fall with the market, and satellite re-entry lags recoveries
(2023 +10.3% vs VNINDEX +12.2%, 2024 -6.8% vs +12.1%). Core-satellite as specified here adds complexity
without verified benefit over candidate B's simpler composite+throttle.

### 3d. Annual returns and sub-period split (VERIFIED NAVs; `_vnstrat/strat-combo/audit.py`)

| year | A funnel (9.67%) | B compmom_tier (11.01%) | C coresat_dyn (9.07%) | VNINDEX ref* |
|---|---|---|---|---|
| 2016 | -4.81% | +6.57% | +1.46% | +15.75% |
| 2017 | +51.20% | +38.47% | +43.63% | +48.03% |
| 2018 | -4.46% | +6.48% | +0.01% | -9.32% |
| 2019 | -8.15% | -12.15% | -12.65% | +7.67% |
| 2020 | +56.39% | +62.74% | +44.24% | +14.87% |
| 2021 | +73.39% | +72.87% | +87.00% | +35.73% |
| 2022 | -41.95% | -29.72% | -38.14% | -32.78% |
| 2023 | +12.01% | -0.04% | +10.31% | +12.20% |
| 2024 | +2.98% | -6.19% | -6.80% | +12.11% |

*Index ref from the regime lane audit (same store/NAV convention).

Sub-period split (VERIFIED):

| candidate | 2016-2019 CAGR | 2016-2019 Sharpe | 2016-2019 MDD | 2020-2024 CAGR | 2020-2024 Sharpe | 2020-2024 MDD |
|---|---|---|---|---|---|---|
| A funnel | 6.02% | 0.390 | -41.82% | 12.40% | 0.561 | -47.60% |
| B compmom_tier | 8.41% | 0.605 | -33.06% | 13.15% | 0.659 | -35.80% |
| C coresat_dyn | 6.24% | 0.464 | -36.49% | 11.36% | 0.588 | -42.52% |

All three earn most return in 2020-2024. B is the only candidate positive in the 2018 bear year
(+6.5% vs VNINDEX -9.3%) — the tier throttle at work — but it pays for it in 2019 (-12.2% vs +7.7%)
and 2024 (-6.2% vs +12.1%) when the gate lags the recovery. A and C have no gate protection in 2022
(-41.9% / -38.1%, worse than VNINDEX -32.8%).

### 3e. Ablation vs simplest single-component baseline (SCREENED matched pairs)

| pair | baseline | composite/hybrid | delta CAGR | note |
|---|---|---|---|---|
| A split filter | mom126_n12 11.48% / 0.56 / -53.4% | mom126_n12_nosplit 13.09% / 0.63 / -48.9% | +1.61pp | same n=12 |
| A +dd50/n10 | mom126_n12_nosplit 13.09% | mom126_n10_nosplit_dd50 16.40% / 0.74 / -45.1% | +3.32pp | candidate A screened |
| B tier throttle | compmom_n12 12.10% / 0.59 / -54.4% | compmom_n12_tier 13.63% / 0.75 / -36.5% | +1.53pp | candidate B screened |
| B composite alone | mom126_n12 11.48% | compmom_n12 12.10% | +0.62pp | composite without gate: small gain, worse MDD |
| comp4 composite | mom126_n12 11.48% | comp4_n12 7.99% / 0.44 / -56.6% | -3.49pp | volconf/lowvol ranks dilute momentum — rejected |
| C core-sat nosplit | coresat_dyn 10.92% / 0.63 / -37.3% | coresat_dyn_nosplit_tierfix 11.70% / 0.66 / -41.7% | +0.77pp | candidate C screened |
| monthly exit filter | comp4_n12_nosplit 7.99% | +exit50/dd20 6.68% | -1.31pp | monthly asymmetric exit hurts (see §4) |

### 3f. Ticker concentration audit (from exact trades; `audit.py`)

| candidate | top-1 ticker (share of positive contrib.) | top-5 contributors (ticker: share) | flag >35%? |
|---|---|---|---|
| A funnel | SSI (12.8%) | SSI 12.8%, DIG 11.9%, VND 10.6%, PDR 9.4%, GVR 9.2% | no |
| B compmom_tier | FRT (14.5%) | FRT 14.5%, VND 12.7%, NKG 10.7%, DGC 8.9%, DPM 8.0% | no |
| C coresat_dyn | DIG (17.4%) | DIG 17.4%, SSI 11.0%, VND 9.3%, GVR 8.0%, DGC 7.0% | no |

Method: per-ticker cashflow from exact fills (sells net of cost minus buys incl. cost) plus residual
shares x last raw close <=2024-12-31. No single ticker exceeds 35% of positive contribution — **no flag**.
Caveat (as in sibling lanes): residual share counts ignore engine split-scaling for the five
`adj_factors` tickers (BVH/SSI/VCB/VIC/VNM), so those rows are approximate. Trades: A 1,149 fills,
B 1,190, C 1,427.

### 3g. Parameter stability (SCREENED neighbourhood)

Candidate A family (mom126 + nosplit): n8 12.72%, n9 13.43%, **n10 15.85%**, n11 14.39%, n12 13.09%,
n15 12.03%, n20 9.38% (Sharpe 0.59-0.72, MDD -45% to -54% across n8-n15) — the whole family beats the
market screened, n10 is a local peak but not a knife-edge (n9/n11 within ~1.5pp). Horizon neighbours
at n10: mom63 15.11%, mom84 9.61%, mom168 12.23% — mom84 dip shows horizon sensitivity is real.
dd50 filter adds at both n10 (+0.56pp vs plain n10) and n12 (+0.45pp). Inverse-vol weighting at n10:
15.93% / 0.75 / -40.3% (screened; not chosen — its n12 twin is worse than equal-weight n12).
Rank-buffer hysteresis **destroys** candidate A screened (n10 buf20: 6.66% vs 15.85%) — stale winners;
not used. Candidate B family: compmom_n12_tier 13.63%, compmom_n10_tier 13.24%, ungated 12.10%,
nosplit+tier 11.61% — tier helps compmom without nosplit, hurts with it (interaction, see §4).

### 3h. Cost sensitivity (best VERIFIED candidate `combo_compmom_tier`)

| cost | cagr | sharpe | mdd | turnover | config_hash |
|---|---|---|---|---|---|
| tcbs (0.03%/side + 0.10% sale tax) | 11.99% | 0.672 | -36.73% | 3.28 | 43a24c0c94b7635a |
| ssi (0.15%/side + 0.10% sale tax) | 11.01% | 0.628 | -37.84% | 3.28 | 6068bc7b0fdaa68a |
| retail (0.25%/side + 0.10% sale tax) | 10.30% | 0.595 | -38.64% | 3.28 | 442a9d57448b2bd2 |

TCBS→retail spread is ~1.7pp CAGR at turnover ~3.28 — material but not decisive; no cost case
approaches 15.56%. Even at the cheapest broker the best candidate trails the fund blend by ~3.6pp.

## 4. Stage 1 screening summary (87 configs + VNINDEX reference, SCREENED)

`_vnstrat/strat-combo/screen.py` loads `bars_daily`/`adj_factors` once from `Store(Path("data"))`
(PIT view 2024-12-31, dates <=2024-12-31, 2015 warm-up), precedence-resolves, builds final-factor
adjusted prices, and screens monthly (weekly only for stop variants) with T+2 fills and
buy 0.20% / sell 0.30% drag. **87 configs: 45 beat the market (9.73%), 3 beat the fund blend (15.56%)**
— all three are candidate-A neighbours (mom126_n10_nosplit_dd50 16.40%, mom126_n10_nosplit_invvol
15.93%, mom126_n10_nosplit 15.85%). Full table: `_vnstrat/strat-combo/screen_results.tsv`;
family/ablation/neighbourhood tables: `_vnstrat/strat-combo/tables_screen.md.txt`.

Top screened:

| variant (SCREENED) | cagr | sharpe | mdd | turnover |
|---|---|---|---|---|
| mom126_n10_nosplit_dd50 | 16.40% | 0.742 | -45.13% | 2.76 |
| mom126_n10_nosplit_invvol | 15.93% | 0.747 | -40.30% | 3.48 |
| mom126_n10_nosplit | 15.85% | 0.720 | -45.60% | 2.86 |
| mom63_n10_nosplit | 15.11% | 0.699 | -52.51% | 4.10 |
| mom63_n12_nosplit | 14.46% | 0.690 | -51.79% | 3.59 |
| mom126_n11_nosplit | 14.39% | 0.676 | -45.62% | 2.67 |
| mom126_n12_nosplitrecent | 13.84% | 0.637 | -50.53% | 3.26 |
| compmom_n12_tier | 13.63% | 0.751 | -36.48% | 3.10 |
| mom126_n12_nosplit_dd50 | 13.54% | 0.651 | -46.73% | 2.51 |
| compmom_n10_tier | 13.24% | 0.726 | -37.62% | 3.23 |

What worked (screened):
- **Split-stability funnel** (exclude PIT-known unadjusted-split tickers): +1.61pp at matched n12
  (11.48% -> 13.09%), +2.25pp on the triple ensemble, +0.77pp on core-satellite. It removes both
  fake NAV losses when a held name splits and the whipsawed momentum signals after ex-dates.
- **Multi-horizon momentum composite + tier throttle** (candidate B): 13.63% / 0.75 / -36.5% — best
  risk-adjusted screened family; the tier gate adds +1.53pp and cuts MDD by ~18pp vs ungated compmom.
- **Regime gates on weak composites**: comp4 ungated 7.99% / -56.6% -> MA150 binary gate 12.12% / 0.71 / -30.4%.
- **Dynamic core-satellite** (10.9-11.7% screened) beats its static version (5.19%) decisively:
  static 45/55 all-weather satellite weights hold concentrated momentum through 2022.

What failed (screened):
- **Classic quality funnels hurt**: dropping worst-40% vol60 then mom126 rank = 4.72%; dvol50/dd
  funnel on mom252 = 7.47%; double funnel + MA200 = 1.54%. VN winners are high-vol; filtering them
  out removes the return. Only the split-stability funnel (a data-integrity filter, not a vol filter) helps.
- **comp4 orthogonal composite** (mom + ER + lowvol + volume-confirmation ranks): 7.99% vs plain
  mom126_n12 11.48% — volume/lowvol ranks dilute momentum in this universe. comp3: 7.25%.
- **Asymmetric exits, monthly form**: comp4+exit50/dd20 fixed-slot 6.68% vs 7.99% without; it exits
  into the same momentum crashes it should catch (monthly check is too late / re-entry whipsaws).
  mom126 exit100/dd15 is roughly neutral screened (11.53% vs 11.48%; nosplit version 12.87% at n10 vs 15.85% plain — hurts).
- **Weekly drift-preserved stops**: 3.8-6.9% screened with turnover 6.8-7.8 — even with drift-preserved
  targets the stop churn (sell stops, miss rebounds, monthly re-entry at worse prices) destroys return.
  Not taken to exact verification.
- **Rank-buffer hysteresis**: buf20/25 cuts candidate A screened CAGR from 15.85% to 6.66% (turnover
  halves, winners go stale). Rejected despite the turnover saving.
- **Equal-weight baskets**: ew_top20 8.88%, ew_top50 7.40%, ew_nosplit_top20 8.18% — below market leg.
- **Interactions are real**: tier/MA150 gates help comp4/compmom but *hurt* mom126_nosplit
  (ma150bin 10.14% vs 13.09% ungated at n12; tier at n10 10.98% vs 15.85%) — the split-clean universe
  is already defensive enough that gating mostly forfeits recovery upside (2019, 2023-24).

Family medians/maxima (screened CAGR): mom126 (27 configs, median 12.37%, max 16.40%), mom63 (3, 14.46%),
compmom (8, 12.07% median, 13.63% max), comp4 (21, 7.40% median, 12.12% max), coresat (5, 10.27% median,
11.70% max), ens (5, 9.68% median, 11.62% max), ew (3, max 8.88%), wstop (3, max 6.88%).

Screening correction disclosed: features use union-calendar rolling windows with 80% `min_periods`
(the mom-lane fix for halted-day NaN blackout, reused here); exact strategies use own-series tails,
so screened vs verified deltas of 1-3pp CAGR are expected (bands/lots/ADTV caps/PIT adj).

## 5. Code pointers, evidence map, risks & limitations

Code (all under `_vnstrat/strat-combo/`; nothing in `src/`, `tests/`, root `trials.tsv`, `data/`,
`docs/`, `research/` or other lanes' files was modified):
- `screen.py` -> `screen_results.tsv` (88 rows: 87 configs + VNINDEX reference, SCREENED), `screen_log3.txt`
- `strategies.py` — `ComboFunnelMom`, `ComboCompositeTier`, `ComboCoreSatDyn` (Market-only; no `vnq.store`/`vnq.sim` imports)
- `verify.py` -> per-candidate `trials_*.tsv` (parallel runs, merged by `merge_trials.py` into `trials.tsv`), `nav_*.csv`, `trades_*.csv`, `verify_*.json`
- `audit.py` -> `audit_summary.tsv`, `audit_detail.json`; `make_tables.py` -> `tables_screen.md.txt`; `probe.py` (split-event census)

Evidence labels: VERIFIED = exact `vnq.trials.run()` rows in `_vnstrat/strat-combo/trials.tsv` (hashes §2);
SCREENED = fast in-memory screen (approx costs, no band/lot/ADTV frictions). Benchmarks in the header
are brief-given; VNINDEX screened reference recomputed here: 9.19% CAGR / -45.3% MDD (matches brief).

Risks & limitations:
- **Data fault 1 (central)**: `adj_factors` covers only BVH/SSI/VCB/VIC/VNM. For the other 47 tickers,
  splits/stock dividends print as single-day drops of -18% to -65% and the exact engine marks NAV
  through them (no share scaling, no cash credit for unadjusted cash dividends either). Candidate A's
  split filter exploits PIT-known split propensity; on correctly-adjusted production data the filter
  should be roughly neutral-to-mildly-positive (it would still exclude chronic stock-dividend names),
  but the +1.6pp screened edge partly measures store-fault avoidance, not tradable alpha. Do not deploy
  the nosplit screen blindly on adjusted/clean data without re-screening.
- **Screened winner's curse**: 87 configs screened on the same 2016-2024 window; candidate A's n10
  peak (15.85-16.40%) sits above a coherent n8-n15 family (12.0-14.4%), but selection bias inflates the
  top cell. Verified numbers are the decision-grade ones, and even they are in-sample with selection.
- Universe is only 52 stocks + VNINDEX/E1VFVN30 in this store; `market.universe(...,50)` is nearly the
  whole dataset early on, so "liquid universe" selection is weak and results may not generalise to the
  full HOSE/HNX listing. Delisted BCG/TCD have no bars; ROS/AMD remain tradeable while bars print.
- Exact-engine runtime is ~30 min/trial (engine ADV/band queries per fill); only 3 candidates + cost
  sensitivity on the best were exact-verified. Screened-only mechanisms (weekly stops, breadth regime,
  inv-vol variant of A) were not exact-verified — they screened below the chosen three or are
  documented failures above.
- E1VFVN30 is excluded from all holdings (2017-12 gap cannot assist); VNINDEX (own bars, no gap) drives
  regime throttles. Cash dividends on non-adj tickers are uncredited in NAV for every strategy here,
  symmetrically understating stock strategies vs fund NAVs.
- No OOS (>=2025) data was touched at any stage (DEC-007); `touches_oos == False` on every row.

## 6. Done-when checklist

- [x] >=20 variants screened: 87 configs in `_vnstrat/strat-combo/screen_results.tsv`.
- [x] Top 3 candidates verified via exact `vnq.trials.run()` (5 rows in `_vnstrat/strat-combo/trials.tsv` incl. cost sensitivity), `touches_oos == False` on every row (asserted by `merge_trials.py`).
- [x] `git status` clean for `src/`, `tests/`, root `trials.tsv` — checked at close-out (see below); only `_vnstrat/strat-combo/` and `vnstrat-strat-combo.md` are new/modified by this lane.
