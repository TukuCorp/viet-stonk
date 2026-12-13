# strat-mom: Cross-Sectional Momentum, Trend Breakouts & Hysteresis Buffers

Date: 2026-12-13. Window: in-sample only, 2016-01-01 to 2024-12-31 (`touches_oos == False` on every row of `_vnstrat/strat-mom/trials.tsv`). Labels: **VERIFIED** = exact `vnq.trials.run()` (`_vnstrat/strat-mom/trials.tsv`, `config_hash` cited); **SCREENED** = fast in-memory screen (`_vnstrat/strat-mom/screen.py`, `_vnstrat/strat-mom/screen_results.tsv`).

## 1. Executive verdict

- **PENDING_FINAL**: count of VERIFIED strategies beating BOTH market (E1VFVN30 9.73% / VNINDEX 9.19%) and fund blend (15.56%) on `cost="ssi"` — to be finalized after candidates B/C, neighbors and cost sensitivity complete.
- Interim VERIFIED results: A `mom_blend_both_fixed` 9.75% / 0.57 / −48.3% (hash `b242be7e7ff8385d`); B `mom120_excllimit` **9.90%** / 0.53 / −51.2% (hash `5d15bb6dd69e7849`, current best CAGR) — both beat the market leg (9.73%) narrowly, neither beats funds (15.56%) or fund-blend MDD (−39.6%).
- SCREENED (158 configs): 12 beat the market leg (9.73%), **0 beat funds**. Best screened CAGR 11.98% (`mom120s0_n20_excllimit`). Cross-sectional momentum in this store/universe, net of VN frictions, does not reach the fund hurdle; the binding constraints are the 2022 momentum crash, split-adjustment gaps in `adj_factors` (Section 5), and turnover.

## 2. Verified strategy leaderboard

| strategy | params (summary) | cost | cagr | sharpe | mdd | turnover | beats_market | beats_funds | config_hash | label |
|---|---|---|---|---|---|---|---|---|---|---|
| mom_blend_both_fixed | blend 60/120/252 skip10, both filters, fixed slots, n20 top50 | ssi | 9.75% | 0.57 | −48.3% | 2.25 | yes (9.73) | no | b242be7e7ff8385d | VERIFIED |
| mom120_excllimit | mom120 skip0, excl. limit-up close, n20 top50 | ssi | 9.90% | 0.53 | −51.2% | 2.68 | yes (9.73) | no | 5d15bb6dd69e7849 | VERIFIED |
| mom_riskadj180_n20 | mom180/vol60 skip0, n20 top50 | ssi | 9.32% | 0.50 | −50.8% | 2.38 | no | no | f8ed76838c3ee134 | VERIFIED |
| best-of-above | same params | tcbs | TBD | TBD | TBD | TBD | TBD | TBD | TBD | VERIFIED (pending) |
| best-of-above | same params | retail | TBD | TBD | TBD | TBD | TBD | TBD | TBD | VERIFIED (pending) |

## 3. Candidate breakdowns

### A. `mom_blend_both_fixed` (VERIFIED ssi: 9.75% / 0.57 / −48.3%, hash `b242be7e7ff8385d`)

Rules: monthly; universe = 60d-ADTV top-50 HOSE/HNX (`market.universe`, excl. VNINDEX/E1VFVN30); score = mean pct-rank of 60/120/252d momentum (each skip-10d); absolute filters: mom120(skid10) > 0 **and** close > 200d MA; hold top 20 equal-weight at min(cap 0.20, 1/20) per slot — slots failing filters stay in cash (fixed-slot). Annual returns (VERIFIED): 2016 +0.91%, 2017 +43.59%, 2018 −7.23%, 2019 −5.00%, 2020 +35.46%, 2021 +74.67%, 2022 −24.53%, 2023 +9.12%, 2024 −7.19%. Sub-period CAGR: 2016–2019 **6.32%**, 2020–2024 **12.51%**. Trades: 1,562 fills. Ticker concentration (reconstructed from fills, Section 3.4 caveat): top contributor DIG ≈13.3% of positive contributions, FRT 10.7%, DGC 7.5%, SSI 7.5%, NKG 7.1% — **no single ticker >35%**. Screened twin `blend_both_fixed`: 9.71% / 0.56 / −49.5% (SCREENED) — screen/verified correspondence good (ΔCAGR +0.04pp).

### B. `mom120_excllimit` (VERIFIED ssi: 9.90% / 0.53 / −51.2%, hash `5d15bb6dd69e7849`)

Rules: monthly; mom120 (skip 0) ranking, top 20 equal-weight, top-50 ADTV universe; exclude names whose raw close return on the signal day is at the band (≥+6.9% HOSE / +9.9% HNX) — locked-ceiling buys cannot fill in the exact simulator. Annual returns (VERIFIED): 2016 +13.11%, 2017 +43.07%, 2018 −4.21%, 2019 −7.99%, 2020 +52.65%, 2021 +70.21%, 2022 −43.55%, 2023 +17.43%, 2024 −4.84%. Sub-period CAGR: 2016–2019 **9.31%**, 2020–2024 **10.15%**. Trades: 2,068. Ticker concentration: top NKG ≈11.7% of positive contributions, SSI 8.4%, DGC 8.2% — **no single ticker >35%**. SCREENED twin: 11.98% / 0.60 / −51.1% — verified CAGR is ~2.1pp lower (lots, locked-band fills, 10% ADTV caps, PIT adj), MDD matches (−51.2% vs −51.1% screened).

### C. `mom_riskadj180_n20` (VERIFIED ssi: 9.32% / 0.50 / −50.8%, hash `f8ed76838c3ee134`)

Rules: monthly; score = 180d momentum (skip 0) / 60d realized vol; top 20 equal-weight, top-50 universe. Annual returns (VERIFIED): 2016 +11.66%, 2017 +42.90%, 2018 −5.09%, 2019 −6.73%, 2020 +44.69%, 2021 +66.65%, 2022 −44.47%, 2023 +19.30%, 2024 −1.25%. Sub-period CAGR: 2016–2019 **9.04%**, 2020–2024 **9.38%**. Trades: 2,003. Top ticker FRT ≈9.2% of positive contributions — none >35%. SCREENED twin: 10.71% / 0.55 / −51.2% (verified ~1.4pp lower CAGR, MDD matches). Risk adjustment did **not** rescue the strategy vs plain mom120 (B) — vol scaling re-ranks toward the same crowded winners.

### 3.4 Audit notes (all candidates)

- Ticker concentration from trades: cash reconstructed per ticker as Σ sells(price·shares−cost) − Σ buys(price·shares+cost) + residual shares × last raw close ≤2024-12-31. Residual share counts ignore engine split-scaling for the five `adj_factors` tickers (BVH/SSI/VCB/VIC/VNM), so those rows are approximate. Full top-10 per run in `_vnstrat/strat-mom/audit.json`.
- Parameter neighborhood (SCREENED, fixed screen): mom120s0 plain (10.85%), mom120s0_both_fixed_excllimit (10.68%), mom150s0_both_fixed (8.45%), mom120s5_both_fixed (9.28%), blend_n20_ma200_fixed (see tsv) — the family beats the market leg screened across neighbors but **not** funds; exact neighbor runs: PENDING_FINAL.
- Cost sensitivity: PENDING_FINAL (best ssi candidate rerun at `tcbs`/`retail`).

## 4. Stage-1 screening summary (158 configs, SCREENED)

What worked (screened, `fill_method=None`, T+2 fills, buy 0.20% / sell 0.30% drag):
- **Broad + long + no-skip** beats concentrated/short: n20/top50 mom120 skip0 10.85% vs n10/top30 variants mostly ≤5%; mom60 configs negative (short-term reversal dominates); skip-10/21 generally **hurt** at monthly cadence (the simulator's first-trading-day signal + T+2 fill already lags).
- **Fixed-slot absolute filters** (mom>0 and/or close>200d MA, slots left in cash) cut worst years (blend both-fixed worst −25.0% vs −44.2% unfiltered blend) at similar CAGR.
- **Limit-up exclusion** gave the best screened CAGR (11.98%) — consistent with locked-ceiling fills failing in the exact simulator.
- Risk-adjusted (mom/vol) and Sortino 180d broad: ~10.7% screened, similar MDD to plain mom (no free lunch).

What failed:
- Concentrated n5–n12 top20/30 momentum (often negative CAGR, MDD −55% to −77%): 2022 crash amplification + unfillable limit-locked buys.
- Donchian-55 and 126d-high breakouts without trend filters (−4% to −5% CAGR); 52w-high only works broad + MA200-filtered.
- Weekly rebalance (turnover 6.8–7.8×/yr, worse); ADTV weighting (1.5% — concentrates in pumped illiquid names); vol-exclusion (−70% tail filter: 4.7%); ultra-long 375/500d momentum (~3%); rank-buffer hysteresis at n8 (turnover halves, CAGR still ~0–2% — stale winners); IR-vs-VNINDEX ranking (below plain mom).
- Reference: C2-like short momentum screened 5.50% / 0.36 / −61.9% (VERIFIED C2 in repo: 4.79%).

## 5. Code pointers, data faults and risks

- Code: `_vnstrat/strat-mom/screen.py` (Stage 1), `_vnstrat/strat-mom/strategies.py` (Stage-2 classes, `market.universe/bars/series` only), `_vnstrat/strat-mom/verify.py` (exact `vnq.trials.run()` registration + audit), `_vnstrat/strat-mom/screen_results.tsv`, `_vnstrat/strat-mom/trials.tsv`, `_vnstrat/strat-mom/audit.json`.
- **Data fault 1 (material):** `adj_factors` covers only 5 tickers (BVH, SSI, VCB, VIC, VNM). Splits/stock dividends in ~22 other tickers appear as −25%…−65% single-day raw-price drops (e.g. MWG 2017-05-22 −50%, TCB 2018-07-05 −65%) in both screen and simulator NAVs, understating every stock strategy vs true fund NAV benchmarks and whipsawing momentum signals around ex-dates. No strategy in this lane can correct it from `Market` alone (no corporate-action feed beyond `adj_factor`).
- **Data fault 2:** delisted BCG/TCD have 0 rows in the store ≤2024-12-31 (ROS/AMD present); `delistings` table is empty at the 2024 PIT view, so delisting exits rely on bars ceasing (ROS ends 2022-08-12). Universe is the store's 54 tickers.
- **Screen bug found & fixed 2026-12-13:** pandas rolling defaults blacked out MA/vol windows (any halted day → NaN for a full window). Screen now uses 80% `min_periods`; stage-2 uses own-series tails. Pre-fix screen overstated filtered configs (e.g. blend both-fixed MDD −31.2% pre-fix vs −49.5% post-fix, matching VERIFIED −48.3%). All SCREENED numbers in this report are post-fix.
- Multiple-testing: 158 configs screened + post-hoc family selection; screened winners are optimistically biased. Verified numbers are the decision-grade ones, and even they are in-sample with selection.
- E1VFVN30 2017-12 gap: not used for selection (excluded from universe); VNINDEX used only for IR-mode scores in screen.
- Risks: in-sample only (no OOS touched); 100-share lots / locked bands / 10% ADTV cap bind hardest on concentrated variants (a reason broad n20 was preferred); fixed-slot cash drag in bull years (2017/2021 participation <100%).

## 6. Done-when checklist

- [x] ≥20 variants screened: 158 rows in `_vnstrat/strat-mom/screen_results.tsv`.
- [ ] Top 2–3 verified via exact `vnq.trials.run()` with `touches_oos == False` — PENDING_FINAL.
- [ ] `git status` clean for `src/`, `tests/`, root `trials.tsv` — to confirm at close-out.
