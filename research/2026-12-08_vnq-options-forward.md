# Options Forward for `vnq` vs `E1VFVN30` and `VEOF` (48-Option Horde Screen)

Prepared: 2026-12-08 (ICT) · Constraint profile: **VND 100m–500m own account, spot equities/ETFs/funds, low weekly maintenance, zero/low data spend** · Inputs: 5-lane `/necro --horde --goal` screen (`vnopt-s01`–`vnopt-s05`, 48/48 merged cleanly with 0 flags in `research/lanes/vnopt-merged.tsv`, 0% `opencode-go` quota burned). All labels preserved verbatim from shards (`VERIFIED` / `PARTIAL` / `CLAIMED`).

## Executive Verdict (Decision-First)

**Stop trying to beat `E1VFVN30` + `VEOF` with 100% active trend/momentum stock-picking.** At VND 100m–500m, the evidence strongly favors a **3-way decision**:

1. **Recommended Path (Core-Satellite, lowest regret):** Put **70–80% in a low-cost VN30 ETF core** (`FUEKIV30` at **0.55%/yr** or `E1VFVN30` at **0.65%/yr** mgmt / ~0.82% TER, executed via **TCBS Zero Fee** at 0.03% exchange fee). Put **20–30%** into either:
   - **Zero-effort active leg:** `VEOF` (1.75%/yr, hold ≥ 2 years to avoid redemption fee) + bank term deposit cash buffer (5.2–6.8%/yr), **OR**
   - **Targeted `vnq` quant satellite:** test **E/P + Quality (`c3_quality_value`, Score 7.5)** and/or **quarterly PEAD (`strat_earnings_surprise_pead`, Score 7.0)** on IS data first; keep `vnq` as a zero-cost macro/drawdown & rebalance discipline tool (`hybrid_vnq_as_risk_overlay`, Score 6.0).
2. **Clean "Stop Building" Path:** Pure DCA into **`FUEKIV30` / `E1VFVN30`** (70–80%) + **`VEOF`** or **12m term deposit** (20–30%). Notice that in 2025 (VN-Index `+40.9%`), *every* major active VN fund trailed the index (`VEOF` +13.6%, `VESAF` +6.3%, `SSI-SCA` +11.99%, `DCDS` +32.9%) while charging 1.75–2.1% TER.
3. **Hard Rejects (Zero ROI at VND 100m–500m):** All paid VN data feeds (`FiinPro-X` 130.8m/yr, `WiChart` 6.9–16.9m/yr, `FireAnt Pro` 3.83m/yr, `Simplize Pro` 4.79m/yr), `VN30F1M` futures (1 contract ≈ VND 175m notional), Covered Warrants (5% spreads), SJC gold (16% avg premium over world price), direct offshore ETFs (Decree 135 / Circular 34 friction), and weekly momentum (8.3%/yr fee drag).

## Top Ranked Options (Score ≥ 6.0 / 10)

| Rank | Option (`id`) | Pillar | Score | Verdict | Label | Key Evidence & Cost |
|---:|---|---|---:|---|---|---|
| 1 | `strat_ep_quality_c3` | Alpha | **7.5** | `PURSUE` | VERIFIED | Huang et al. (2023): VN E/P subsumes B/M, **+5.78%/yr EP premium**; 0% fund fee, quarterly PIT rebalance. |
| 2 | `exec_tcbs_iflash_zero` | Data/Exec | **7.5** | `PURSUE` | VERIFIED | TCBS **0% commission + 0.03% exchange fee** vs SSI 0.15% → saves **~0.24pp round-trip**. |
| 3 | `bench_e1vfvn30_dca` | Stop/DCA | **7.5** | `BENCHMARK_ONLY` | VERIFIED | 0.65%/yr mgmt (~0.82% TER), +17.22% OOS 2025–26; the primary hurdle to beat. |
| 4 | `bench_fuemav30_kiv30` | Stop/DCA | **7.0** | `PURSUE` | VERIFIED | `FUEKIV30` **0.55%/yr** / `FUEMAV30` 0.60%/yr — same VN30 exposure for 10–27 bps/yr less. |
| 5 | `strat_earnings_surprise_pead` | Alpha | **7.0** | `HYBRID` | VERIFIED | Ho et al. (2024, 20,491 VN firm-quarters): **+3.70% (30d) / +6.50% (60d)** long-short SUE; long-only spot satellite. |
| 6 | `strat_bank_pb_roe` | Alpha | **6.5** | `HYBRID` | PARTIAL | VinaCapital (2025-01): VN banks at 1.3x P/B vs 16% ROE; satellite overweight only (VN30 already bank-heavy). |
| 7 | `bench_veof_dca` | Stop/DCA | **6.5** | `HYBRID` | VERIFIED | 1.75%/yr mgmt, 0% sub, 0% redemp ≥ 2y; 2024 +24.4% vs +12.1%, 2025 +13.6% vs +40.9%. |
| 8 | `bench_vn_term_deposit` | Stop/DCA | **6.5** | `BENCHMARK_ONLY` | VERIFIED | **5.2–6.8%/yr** (12m), 0% fee; clean risk-free hurdle & cash sleeve. |
| 9 | `hybrid_80_etf_20_sat` | Hybrid | **6.0** | `HYBRID` | PARTIAL | 80% VN30 ETF core caps satellite damage; 20% = VND 20m–100m (fits 100-share lots). |
| 10 | `hybrid_vnq_as_risk_overlay` | Hybrid | **6.0** | `HYBRID` | CLAIMED | Zero-cost macro/drawdown alert & rebalance discipline using existing `vnq` stack (no stock-picking). |
| 11 | `hybrid_barbell_etf_bond` | Hybrid | **6.0** | `HYBRID` | PARTIAL | VFF bond fund (+7.1% in 2025, 0.95%/yr fee) smooths equity vol; annual rebalance only. |

## Bottom / Clear `SKIP` List (Score ≤ 4.0)

- **Paid data feeds:** `data_fiinpro_x` (0.5 — VND 130.8m/yr), `data_wichart` (2.0 — 6.9–16.9m/yr), `data_fireant_pro` (3.0 — 3.83m/yr), `data_simplize_stockbiz` (3.0 — 4.79m/yr).
- **Legal / FX friction:** `hybrid_vn_plus_global` (2.0 — Decree 135 individual limits), `bench_offshore_vn_etf` (3.0 — 0.66–1.50% TER + FX/Circular 34 friction).
- **High-turnover / unproven tactics:** `strat_short_term_mom` (2.5 — 8.3%/yr fee drag), `strat_margin_overhang_rev` (2.5 — intraday monitoring, no reversal proof), `strat_foreign_flow_froom` (3.5 — next-day mean reversion), `strat_low_ivol` (4.0 — failed in C2), `hybrid_vol_target_etf` (4.0 — JFE 2020 fails OOS), `exec_vn30f1m_hedge` (4.0 — VND 175m/contract too coarse), `exec_covered_warrants` (4.0 — 5% spread, no abnormal return), `hybrid_etf_gold_sjc` (4.0 — 16% avg domestic premium).

## Full Data & Audit Trail

- Full 48-row merged table with primary URLs and dates: `research/lanes/vnopt-merged.tsv`
- Merge integrity report (0 flags): `research/lanes/vnopt-merge-report.md`
- Per-shard 25-row verification sample ready for optional verifier lane: `research/lanes/vnopt-sample.tsv`
