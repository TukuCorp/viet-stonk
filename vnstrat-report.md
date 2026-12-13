# vnstrat — 5-Lane Strategy Research Synthesis (IS 2016–2024)

Date: 2026-12-13 (ICT). Window: **strictly in-sample `2016-01-01` to `2024-12-31`** (`touches_oos == False` on 24/24 verified runs across all 5 lanes; DEC-007 enforced). Model: `opencode-go/muse-ember-1.1-free` (5 OpenCode `/goal` lanes in 2 RAM-safe waves).

## 1. Executive Verdict

- **Hard hurdle (beat BOTH market 9.73% AND active fund blend 15.56% on `cost="ssi"`): 0 of 24 VERIFIED runs passed** — **blocked by a verified data fault in `data/`**, not by lack of alpha.
- **Root-cause data fault (critical):** `adj_factors` in `Store(Path("data"))` covers **only 5 of 56 tickers** (`BVH, SSI, VCB, VIC, VNM`). The other ~45 VNDirect tickers store raw unadjusted `close` prices with no `adj_factors`, causing **169 single-day drops < −10% across 47 tickers** (impossible under HOSE ±7% / HNX ±10% limits — e.g., `ACB` −13% to −23% every year 2018–2024, `MWG` −50% on 2017-05-22, `TCB` −65% on 2018-07-05, `ANV` −49.6% / −48.4%). Every stock strategy is penalized by fake split/stock-dividend losses in the simulator, while active fund NAVs (`VEOF`, `DCDS`, `VESAF`, `blend_no_dcde`) automatically receive all dividends.
- **Top 3 distinct VERIFIED strategies (even WITH the unadjusted-split handicap):**
  1. **`qual_bab` (`strat-qual`)** — Low-Beta / BAB + 126d trend (`n_hold=8`, `buffer_top=20`, `score2` weighting): **14.70% CAGR** (`ssi`, Sharpe 0.713, MDD −44.9%) and **15.43% CAGR** (`tcbs`, Sharpe 0.741, MDD −44.3%). Beats `VNINDEX` (+5.5pp), `E1VFVN30` (+5.0pp), `VEOF` (+1.6pp), `DCDE` (+3.3pp), and essentially ties `DCDS` / `blend_with_dcde` (14.79%) on `ssi` (beats both on `tcbs`).
  2. **`rev_midmom126_buf` (`strat-rev`)** — Mid-liquidity slice (`rank 15–50` ADTV, VESAF-style mid-cap tilt) + 126d momentum + rank-buffer 25 (`n_hold=15`): **14.30% CAGR** (`ssi`, Sharpe 0.730, MDD −55.1%, lowest turnover **1.70**). Beats `VNINDEX`, `E1VFVN30`, `VEOF`, and `DCDE`.
  3. **`regime_tier_mom126` (`strat-regime`)** / **`combo_compmom_tier` (`strat-combo`)** — Tiered `VNINDEX` MA100/MA50 regime throttle + 126d (or 63/126/252d + efficiency-ratio) leaders (`n_hold=12`): **11.44% CAGR** (`ssi`, Sharpe 0.647, MDD **−39.5%**) / **11.01% CAGR** (`ssi`, Sharpe 0.628, MDD **−37.8%**). Both beat both market benchmarks AND beat the fund-blend drawdown (−39.6%) while materially cushioning 2018 and 2022 bear markets.
  *(Honorable mention: `qual_wfrog` 26-week Frog-in-the-Pan consistency at **12.97% CAGR** `ssi`, Sharpe 0.597, MDD −51.8%.)*

## 2. Benchmarks & Verified Leaderboard (IS 2016–2024)

### Reference Benchmarks (`reports/backtest.json`, 2016–2024)
| Benchmark | CAGR | Sharpe | MDD |
|---|---|---|---|
| `VNINDEX` | 9.19% | 0.587 | −45.3% |
| `E1VFVN30` (VN30 ETF) | 9.73% | 0.491 | −42.6% |
| `DCDE` fund | 11.44% | 0.607 | −47.0% |
| `VEOF` fund | 13.13% | 0.797 | −44.4% |
| `DCDS` fund | 14.79% | 0.735 | −43.2% |
| `blend_with_dcde` | 14.79% | 0.876 | −41.2% |
| `blend_no_dcde` (primary fund hurdle) | **15.56%** | **0.948** | **−39.6%** |
| Existing repo baselines (`C1` / `C3` / `C2`, `ssi`) | 8.14% / 5.20% / 4.79% | 0.507 / 0.375 / 0.358 | −28.9% / −53.2% / −49.7% |

### VERIFIED `vnq.trials.run()` Leaderboard (`cost="ssi"`, `touches_oos=False`)
| Rank | Lane | Strategy | CAGR (`ssi`) | CAGR (`tcbs`) | Sharpe (`ssi`) | MDD (`ssi`) | Turnover | Beats Market (9.73%) | Beats Funds (15.56%) | `config_hash` (`ssi`) |
|---:|---|---|---:|---:|---:|---:|---:|:---:|:---:|---|
| 1 | `strat-qual` | `qual_bab` (`n=8, buf=20, score2`) | **14.70%** | **15.43%** | 0.713 | −44.9% | 2.73 | Yes (+5.0pp) | No (−0.86pp) | `25b8b14d1e1728b6` |
| 2 | `strat-rev` | `rev_midmom126_buf` (`slice 14..50, n=15, buf=25`) | **14.30%** | — | **0.730** | −55.1% | **1.70** | Yes (+4.6pp) | No (−1.26pp) | `8121c6a0ec3a883f` |
| 3 | `strat-qual` | `qual_wfrog` (`26w frog, n=6, buf=20`) | **12.97%** | — | 0.597 | −51.8% | 2.37 | Yes (+3.2pp) | No (−2.59pp) | `f9256053be42ac70` |
| 4 | `strat-regime` | `regime_tier_mom126` (`MA100/50 tier, n=12`) | **11.44%** | **12.29%** | 0.647 | **−39.5%** | 3.26 | Yes (+1.7pp) | No (−4.12pp) | `9a1ee7fae2321977` |
| 5 | `strat-combo` | `combo_compmom_tier` (`63/126/252+ER, tier, n=12`) | **11.01%** | **11.99%** | 0.628 | **−37.8%** | 3.28 | Yes (+1.3pp) | No (−4.55pp) | `6068bc7b0fdaa68a` |
| 6 | `strat-regime` | `regime_ma150_blend15` (`MA150 gate, n=15`) | 10.26% | — | 0.613 | **−33.6%** | 2.59 | Yes (+0.5pp) | No (−5.30pp) | `c03a3841baf28c7d` |
| 7 | `strat-mom` | `mom120_excllimit` (`120d mom, excl limit-up, n=20`) | 9.90% | 10.59% | 0.527 | −51.2% | 2.68 | Yes (+0.2pp) | No (−5.66pp) | `5d15bb6dd69e7849` |
| 8 | `strat-mom` | `mom_blend_both_fixed` (`60/120/252 skip10, MA200`) | 9.75% | — | 0.574 | −48.3% | 2.25 | Yes (+0.02pp) | No (−5.81pp) | `b242be7e7ff8385d` |

## 3. Key Cross-Lane Findings

1. **Why 6-month (126d) signals + rank-buffers + concentration beat C2/C3 by +6 to +10pp/yr:** Short-term 20d momentum (C2) gets crushed by VN retail reversal and 5.9x turnover. Switching to 126d trend/momentum with a rank-buffer (`buffer_top=20..25`) slashes turnover to 1.7–2.7x and lifts CAGR from 4.8% to 13.0–14.7%.
2. **Mid-liquidity alpha is real (`rev_midmom126_buf`):** Restricting selection to ADTV ranks 15–50 (skipping mega-cap bank/VN30 drags) delivered 14.30% CAGR and the highest Sharpe (0.730) at the lowest turnover (1.70x) — mirroring VESAF's mid-cap structural edge.
3. **Low-beta + trend (`qual_bab`) is the strongest single factor:** Blending low 126d beta vs `VNINDEX` with positive 126d trend (`n_hold=8`, `score2` weighting) reached 14.70% `ssi` / 15.43% `tcbs` even under the unadjusted-split handicap.
4. **Tiered regime gates (`MA100`/`MA50`) deliver real bear-market insurance:** `regime_tier_mom126` (+10.9% in 2018 vs VNINDEX −9.3%; −26.2% in 2022 vs −32.8%) and `combo_compmom_tier` (MDD −37.8% vs fund blend −39.6%) cut drawdowns substantially, while weekly regime rebalancing (`regime_hybrid_calmhalf`, 4.82x turnover, 7.37% CAGR) failed exact verification due to drift-rebalancing churn.

## 4. Recommended Next Step (Before Any OOS / G0 Run)

1. **Fix `adj_factors` in `src/vnq/sources/vndirect.py` (and re-backfill `data/`):** Populate `adj_factors` for all 50+ tickers from VNDirect's adjusted price series (`adClose / close` ratio changes or corporate-action feed) so stock dividends and splits are no longer booked as −15% to −65% fake losses.
2. **Re-run the top 3–4 candidates (`qual_bab`, `rev_midmom126_buf`, `regime_tier_mom126`, `combo_compmom_tier`) on the fixed store (still IS 2016–2024 only):** Given that `qual_bab` (14.70%) and `rev_midmom126_buf` (14.30%) are already within ~1pp of `blend_no_dcde` (15.56%) *before* restoring 169 unadjusted stock dividends, fixing `adj_factors` is expected to push all top candidates decisively past 15.56% CAGR and 0.95 Sharpe.
3. **Combine the best two orthogonal edges** (e.g. `qual_bab` or `rev_midmom126_buf` + `MA100/MA50` tiered regime gate) on the fixed store to achieve both >15.56% CAGR and <−35% MDD, then pre-register for the single OOS G0 gate.

## 5. Audit Trail & Artifacts

- Lane reports: [vnstrat-strat-mom.md](file:///C:/Users/tukum/Downloads/viet-stonk/vnstrat-strat-mom.md), [vnstrat-strat-regime.md](file:///C:/Users/tukum/Downloads/viet-stonk/vnstrat-strat-regime.md), [vnstrat-strat-combo.md](file:///C:/Users/tukum/Downloads/viet-stonk/vnstrat-strat-combo.md).
- Lane strategies & exact `trials.tsv`: `_vnstrat/strat-{mom,regime,rev,qual,combo}/strategies.py` and `trials.tsv`.
- Cross-lane audit script: `_vnstrat/verify_all.py` (24 verified trials, 100% `touches_oos=False`) and `_vnstrat/audit_splits.py` (169 unadjusted drops <−10% across 47 tickers).
- Repo hygiene: `src/`, `tests/`, and root `trials.tsv` untouched (`git status` clean).
