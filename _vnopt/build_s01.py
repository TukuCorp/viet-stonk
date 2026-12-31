import csv, pathlib

out = pathlib.Path(r"C:\Users\tukum\Downloads\viet-stonk\research\lanes\vnopt-s01.tsv")
header = ["id","label","url","date","pillar","annual_cost","evidence_metric","vn_fit_at_100_500m","score_0_10","verdict","rationale"]

rows = [
["strat_vndiamond_etf_trend","PARTIAL","https://masvn.com/api/attachment/file/1720492911352-VFMVNDIAMONDFUND%E2%80%93FUNDPERFORMANCE_JUNE.pdf","2024-06","Pillar1_Alpha",
"0.80%/yr management fee (1.05% TER in Dragon monthly report found via search) plus TCBS 0.03% per switch and 0.1% sale tax",
"No independent VN trend-filter study found; FUEVFVND fee is 0.80%/yr management so trend timing must overcome about 1%/yr all-in cost",
"Fits VND100-500m as a liquid ETF position and a monthly trend check is low effort but T+2 settlement and the HOSE 7% band delay exits and cash drag hurts",
"4.5","BENCHMARK_ONLY",
"Trend filter has no VN evidence and the owner's C1 ETF trend (+5.63% OOS) failed G0 vs E1VFVN30 (+17.22%) in the brief so hold FUEVFVND plain or not at all."],
["strat_vnfinlead_etf_rot","VERIFIED","https://ssiam.com.vn/en/fund-information-vnfinlead","2026-12-07","Pillar1_Alpha",
"FUESSVFL 0.65%/yr management fee; VN30 ETFs 0.55%/yr (SSIAM/KIM fund pages) plus TCBS 0.03% per switch and 0.1% sale tax",
"SSIAM: FUESSVFL tracks VNFIN Lead with 24 holdings and commercial banks 78.39% of assets at 31/10/2026; fund NAV VND625.3bn at 07/12/2026 and YTD -12.46% vs VN-Index -7.93%",
"Rotation is easy at VND100-500m in principle but FUESSVFL is a concentrated bank bet and E1VFVN30/FUEKIV30 duplicate the same VN30 basket so switching among them adds cost without diversification",
"4.0","BENCHMARK_ONLY",
"Sector rotation among near-identical VN30 ETFs and one bank-heavy ETF (0.65%/yr) has no VN timing evidence and FUESSVFL at -12.46% YTD trails VN-Index at -7.93% so static E1VFVN30+VEOF is cleaner."],
["strat_dual_momentum_vn","PARTIAL","https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2042750","2016-10","Pillar1_Alpha",
"Equity ETF 0.55-0.80%/yr when invested; SSIAM bond fund SSIBF 1.3%/yr when defensive (official page snippet) plus TCBS 0.03% per switch",
"Antonacci (2016 SSRN): absolute and relative momentum both enhance returns and absolute momentum does far more to lessen volatility and drawdown; no VN30/VNDiamond plus VN bond fund test found",
"Monthly dual-momentum check fits low weekly effort at VND100-500m but the VN bond fund 1.3%/yr fee drags defensive periods and T+2 plus 7% bands reduce gate precision",
"5.0","HYBRID",
"US dual-momentum evidence (Antonacci 2016) does not transfer automatically to VN and the owner's C1 trend (+5.63% OOS) failed G0 so use it only as a risk-gate satellite if at all."],
["strat_short_term_mom","VERIFIED","https://ideas.repec.org/a/eee/beexfi/v17y2018icp10-15.html","2018","Pillar1_Alpha",
"TCBS 0.03% per side plus 0.1% sale tax equals 0.16% per round trip before spread/impact; weekly full turnover costs about 8.3%/yr",
"Vo and Truong (2018) HOSE June 2007-Oct 2015: momentum with 6-month formation held 9 months was significantly profitable; that horizon is not 4-week formation with 1-week hold",
"Weekly trading contradicts the low-maintenance constraint; T+2 settlement and the HOSE 7% band make a clean 1-week exit unreliable and spreads at 100-share lots add drag",
"2.5","SKIP",
"The cited VN momentum profit is 6-month formation and 9-month hold (Vo-Truong 2018) not 4-week/1-week and weekly turnover at 0.16% round trip costs about 8.3%/yr before spread."],
["strat_earnings_surprise_pead","VERIFIED","https://www.sciencedirect.com/science/article/pii/S0275531924001454","2024","Pillar1_Alpha",
"No fund fee; TCBS 0.03% per side plus 0.1% sale tax equals 0.16% per round trip with quarterly turnover",
"Ho et al. (2024) Vietnam 2009-2020 with 20491 firm-quarters: long high-SUE short low-SUE earns 3.70% over 30 days and 6.50% over 60 days after earnings announcement",
"Quarterly long-only high-SUE basket fits VND100-500m and low weekly effort if PIT filing dates are used; the short leg is unavailable in VN spot so only part of the long-short spread is capturable and 7% bands can delay entry",
"7.0","HYBRID",
"PEAD is real in VN (6.50% long-short over 60 days Ho et al. 2024) but the short leg cannot be traded in spot VN so pair a long-only satellite with the E1VFVN30+VEOF core."],
["strat_cash_dividend_yield","PARTIAL","https://ideas.repec.org/a/eee/pacfin/v82y2023ics0927538x23002470.html","2023","Pillar1_Alpha",
"No fund fee for a self-built basket; TCBS 0.03% per side plus 0.1% sale tax and 5% tax on cash dividends received",
"No VN HOSE cash-dividend-yield portfolio anomaly found in allowed sources; Huang et al. (2023) document an earnings-to-price value premium in VN but not a dividend-yield strategy",
"Annual rebalance fits VND100-500m and low weekly effort; the 5% dividend tax and value-trap risk (high yield often reflects a falling price) reduce net benefit versus VEOF",
"5.0","BENCHMARK_ONLY",
"No independent VN dividend-yield return evidence was found and 5% dividend tax applies so income exposure is better met by the VEOF/E1VFVN30 core than a home-made yield basket."],
["strat_ep_quality_c3","VERIFIED","https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf","2023","Pillar1_Alpha",
"No fund fee; uses public PIT filings plus TCBS 0.03% per side and 0.1% sale tax on quarterly rebalance",
"Huang et al. (2023) VN 2007-2022: earnings-to-price subsumes book-to-market for the value effect; VN-3 EP factor premium 5.78%/yr and size premium 8.64%/yr",
"Quarterly 15-25 name long-only basket fits VND100-500m (100-share lots fine) and low weekly effort; requires strict PIT discipline so trades occur only after filing publication",
"7.5","PURSUE",
"EP is the documented VN value measure (Huang et al. 2023: EP premium 5.78%/yr and EP subsumes BM) and profitability is significant so E/P plus quality is the strongest vnq upgrade candidate."],
["strat_low_ivol","PARTIAL","https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf","2023","Pillar1_Alpha",
"No fund fee; TCBS 0.03% per side plus 0.1% sale tax on monthly/quarterly rebalance",
"Huang et al. (2023) VN anomaly table: IVOL long-short CAPM alpha about -0.21%/month (t=-2.75) i.e. high-IVOL underperforms; owner C2 momentum+low-vol +3.34% OOS failed G0 vs +17.22% in brief",
"Low-vol screen is cheap to run at VND100-500m but as a standalone engine it already failed in vnq C2 and low-vol tilts to illiquid defensives with 7% band exit risk",
"4.0","SKIP",
"Low-IVOL evidence is a long-short spread (about -0.21%/month for high IVOL) and the owner's C2 low-vol version returned only +3.34% OOS vs E1VFVN30 +17.22% so do not pursue it standalone."],
["strat_foreign_flow_froom","PARTIAL","https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6601759","","Pillar1_Alpha",
"No fund fee; acting on daily flows would pay TCBS 0.03% per side plus 0.1% sale tax repeatedly",
"SSRN VN tiered-market study (10-year daily panel of 403 stocks): lagged foreign net buying has a robust negative relation to next-day domestic trading; no clean capturable return magnitude retrieved",
"FOL room does not constrain a domestic own account (it binds foreigners and FUEVFVND exists for that access) and daily flow monitoring violates low weekly effort at VND100-500m",
"3.5","SKIP",
"Foreign-flow signals in VN mean-revert the next day in the SSRN panel and FOL room is irrelevant to a domestic buyer so this needs daily effort for no documented capturable edge."],
["strat_insider_buy_ssc","VERIFIED","https://ideas.repec.org/a/eee/irlaec/v74y2023ics0144818823000157.html","2023","Pillar1_Alpha",
"No fund fee or subscription; TCBS 0.03% per side plus 0.1% sale tax equals 0.16% per round trip",
"Lefebvre and Mazza (2023) abstract: abnormal returns are large and significant after the pre-trade insider announcement in VN and insignificant after the actual-trade or cancellation announcement",
"Event-driven trades fit VND100-500m sizing but require monitoring SSC/HOSE disclosures so effort is irregular rather than low and weekly; the advance-disclosure window is partly competed away and 7% bands can block entry",
"5.5","HYBRID",
"Insider pre-announcements move VN prices significantly (Lefebvre-Mazza 2023) but only around announcement so this is an opportunistic satellite not a core system."],
]

# resume rule: skip ids already present
existing = []
if out.exists():
    existing = [l.split("\t")[0] for l in out.read_text(encoding="utf-8").strip().splitlines()[1:]]
rows = [r for r in rows if r[0] not in existing]

with out.open("a", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    if not out.exists() or out.stat().st_size == 0:
        w.writerow(header)
    for r in rows:
        assert len(r) == 11, (r[0], len(r))
        for c in r:
            assert "\t" not in c and "\n" not in c and "\r" not in c, r[0]
        w.writerow(r)
print("wrote", len(rows), "new rows; existing skipped:", existing)
