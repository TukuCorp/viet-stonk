"""Build the 48-item manifest for the vnopt --horde research run."""

from pathlib import Path

ITEMS = [
    # Pillar 1: Systematic & Event-Driven VN Equity Edges (16)
    ("strat_vndiamond_etf_trend", "Pillar1_Alpha", "VNDiamond ETF (FUEVFVND) + cash trend filter vs E1VFVN30/VEOF"),
    ("strat_vnfinlead_etf_rot", "Pillar1_Alpha", "VN sector ETF rotation (E1VFVN30, FUEVFVND, FUESSVFL, FUEKIV30)"),
    ("strat_dual_momentum_vn", "Pillar1_Alpha", "Antonacci Dual Momentum adapted to VN30/VNDiamond/VN bond fund"),
    ("strat_short_term_mom", "Pillar1_Alpha", "HOSE short-term 4-week momentum / 1-week hold net of TCBS 0.03%+0.1% tax"),
    ("strat_earnings_surprise_pead", "Pillar1_Alpha", "Post-Earnings Announcement Drift (PEAD) on HOSE quarterly earnings"),
    ("strat_cash_dividend_yield", "Pillar1_Alpha", "High cash dividend yield + payout stability basket on HOSE"),
    ("strat_ep_quality_c3", "Pillar1_Alpha", "Earnings-to-Price (E/P) + ROE/low-leverage quality (C3 on PIT filings)"),
    ("strat_low_ivol", "Pillar1_Alpha", "Low idiosyncratic volatility (IVOL) anomaly on HOSE"),
    ("strat_foreign_flow_froom", "Pillar1_Alpha", "Foreign net-buying & FOL (foreign ownership limit) room-fill signal"),
    ("strat_insider_buy_ssc", "Pillar1_Alpha", "SSC insider / major shareholder buy-registration event strategy"),
    ("strat_index_rebal_vn30", "Pillar1_Alpha", "VN30 / VNDiamond / FTSE Secondary EM index inclusion event trade"),
    ("strat_rights_bonus_arb", "Pillar1_Alpha", "Stock dividend / rights issue ex-date & post-dilution mean reversion"),
    ("strat_bank_pb_roe", "Pillar1_Alpha", "Vietnam banking sector P/B-vs-ROE valuation dispersion (VN30 ~45% banks)"),
    ("strat_margin_overhang_rev", "Pillar1_Alpha", "Broker margin-call / forced-liquidation washout reversal on HOSE"),
    ("strat_macro_credit_regime", "Pillar1_Alpha", "SBV policy rate / credit growth / USD-VND macro regime equity timing"),
    ("strat_multi_factor_blend", "Pillar1_Alpha", "Equal-risk monthly blend of Momentum + Value(E/P) + Quality + Low-Vol"),
    # Pillar 2: Data, Tooling & Execution Upgrades (10)
    ("data_fiinpro_x", "Pillar2_DataExec", "FiinPro-X / FiinTrade subscription (PIT financials & corp actions ROI at 100-500m VND)"),
    ("data_wichart", "Pillar2_DataExec", "WiChart / WiGroup financial & macro API (cost vs edge at 100-500m VND)"),
    ("data_fireant_pro", "Pillar2_DataExec", "FireAnt Pro / API (intraday, foreign flow, alerts cost vs ROI)"),
    ("data_simplize_stockbiz", "Pillar2_DataExec", "Simplize / Vietstock / CafeF paid tiers (full adj_factors & financials)"),
    ("data_ssc_pdf_pipeline", "Pillar2_DataExec", "Self-built free SSC/HOSE/HNX quarterly PDF parser for zero-cost PIT C3"),
    ("exec_tcbs_iflash_zero", "Pillar2_DataExec", "TCBS iFlash 0% commission (0.03% exchange fee) vs SSI 0.15% net return impact"),
    ("exec_dnse_entradex", "Pillar2_DataExec", "DNSE EntradeX / Lightspeed API (fees, margin, API stability for retail)"),
    ("exec_vn30f1m_hedge", "Pillar2_DataExec", "VN30F1M index futures overlay for drawdown hedging at 100-500m VND"),
    ("exec_covered_warrants", "Pillar2_DataExec", "HOSE Covered Warrants (CW) convexity sleeve (spread/cost reality check)"),
    ("tool_vnquant_open", "Pillar2_DataExec", "Existing VN open-source quant stacks (vnstock, vnquant, quantstats) vs vnq"),
    # Pillar 3: Core-Satellite & Hybrid Portfolio Architectures (10)
    ("hybrid_80_etf_20_sat", "Pillar3_Hybrid", "80% E1VFVN30/FUEVFVND core + 20% systematic or event satellite"),
    ("hybrid_70_veof_30_etf", "Pillar3_Hybrid", "70% VEOF/VESAF active funds + 30% low-cost VNDiamond/VN30 ETF"),
    ("hybrid_barbell_etf_bond", "Pillar3_Hybrid", "VN equity ETF + VN bond fund (TCBF/VFF/DCBF) dynamic rebalancing"),
    ("hybrid_etf_gold_sjc", "Pillar3_Hybrid", "VN equity ETF + Vietnam gold / SJC inflation hedge allocation"),
    ("hybrid_vol_target_etf", "Pillar3_Hybrid", "Volatility-targeted VN30/VNDiamond ETF (scale exposure by 20d realized vol)"),
    ("hybrid_drawdown_dca", "Pillar3_Hybrid", "Value-averaging / drawdown-weighted DCA into E1VFVN30 + VEOF"),
    ("hybrid_vn_plus_global", "Pillar3_Hybrid", "VN domestic core + global/US ETF (VWRA/VOO) via legal VN channels"),
    ("hybrid_midcap_vesaf_sat", "Pillar3_Hybrid", "E1VFVN30 large-cap core + VESAF small/midcap satellite"),
    ("hybrid_div_income_core", "Pillar3_Hybrid", "High-dividend VN blue-chip basket (0% TER) + VEOF growth sleeve"),
    ("hybrid_vnq_as_risk_overlay", "Pillar3_Hybrid", "Keep vnq strictly as macro/drawdown alert & rebalance discipline tool"),
    # Pillar 4: Passive / Active Fund & Stop-Building Benchmarks (12)
    ("bench_e1vfvn30_dca", "Pillar4_StopDCA", "Pure DCA into DCVFMVN30 ETF (E1VFVN30)"),
    ("bench_fuevfvnd_dca", "Pillar4_StopDCA", "Pure DCA into DCVFMVN Diamond ETF (FUEVFVND)"),
    ("bench_fuessvfl_dca", "Pillar4_StopDCA", "Pure DCA into SSIAM VNFIN Lead ETF (FUESSVFL)"),
    ("bench_fuemav30_kiv30", "Pillar4_StopDCA", "Mirae Asset / KIM VN30 ETFs (FUEMAV30, FUEKIV30) lowest TER comparison"),
    ("bench_veof_dca", "Pillar4_StopDCA", "Pure DCA into VinaCapital Equity Opportunity Fund (VEOF)"),
    ("bench_vesaf_dca", "Pillar4_StopDCA", "Pure DCA into VinaCapital Equity Special Access Fund (VESAF)"),
    ("bench_vmeef_dca", "Pillar4_StopDCA", "Pure DCA into VinaCapital Modern Economy Equity Fund (VMEEF)"),
    ("bench_dcds_dca", "Pillar4_StopDCA", "Pure DCA into Dragon Capital Dynamic Securities Fund (DCDS)"),
    ("bench_ssisca_dca", "Pillar4_StopDCA", "Pure DCA into SSI Sustainable Competitive Advantage Fund (SSI-SCA)"),
    ("bench_vcbf_bcf", "Pillar4_StopDCA", "Pure DCA into VCBF Blue Chip Fund (VCBF-BCF) and VCBF-MGF"),
    ("bench_vn_term_deposit", "Pillar4_StopDCA", "Vietnam bank 12m term deposit / money market hurdle rate (2025-2026)"),
    ("bench_offshore_vn_etf", "Pillar4_StopDCA", "Offshore VN ETFs/CEFs (VNM, XFVT, VEIL London discount) vs onshore"),
]


def main() -> None:
    out_dir = Path("_vnopt")
    out_dir.mkdir(parents=True, exist_ok=True)
    header = "id\tpillar\tdescription\n"
    lines = [header] + [f"{i}\t{p}\t{d}\n" for i, p, d in ITEMS]
    (out_dir / "items.tsv").write_text("".join(lines), encoding="utf-8")
    # 3-row pilot covering 3 distinct pillars
    pilot_rows = [ITEMS[0], ITEMS[16], ITEMS[36]]
    pilot_lines = [header] + [f"{i}\t{p}\t{d}\n" for i, p, d in pilot_rows]
    (out_dir / "pilot.tsv").write_text("".join(pilot_lines), encoding="utf-8")
    tpl = (out_dir / "brief-template.md").read_text(encoding="utf-8")
    filled = (
        tpl.replace("{{LANE}}", "pilot")
        .replace("{{SHARD_FILE}}", "_vnopt/pilot.tsv")
        .replace("{{OUT_FILE}}", "vnopt-pilot.tsv")
        .replace("{{CALLER}}", "t1bh")
        .replace("{{N_ITEMS}}", str(len(pilot_rows)))
        .replace("{{REPORT_BACK}}", 'hc send t1bh "vnopt-pilot finished: 3 rows, file vnopt-pilot.tsv"')
    )
    Path("vnopt-brief-pilot.md").write_text(filled, encoding="utf-8")
    print(f"Wrote {len(ITEMS)} items, {len(pilot_rows)} pilot rows, and vnopt-brief-pilot.md")


if __name__ == "__main__":
    main()
