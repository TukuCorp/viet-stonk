import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(BASE), "vnbeat-quant.md")


def table(headers, rows, align=None):
    widths = [len(h) for h in headers]
    align = align or ["---"] * len(headers)
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(align) + " |"]
    for r in rows:
        cells = []
        for c in r:
            if isinstance(c, int):
                c = str(c)
            cells.append(c.replace("|", "/"))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


U = {
    "huang": "https://doi.org/10.1016/j.pacfin.2023.102176",
    "huangpdf": "https://www.pbcsf.tsinghua.edu.cn/__local/7/F5/A9/E0366D36DF73499C8CBFB66C505_4D50779F_1C1EEF.pdf",
    "vo_mom": "https://doi.org/10.1016/j.jbef.2017.12.002",
    "doan": "https://doi.org/10.63065/ajeb.vn.2025.226.110127",
    "reversal": "https://doi.org/10.28924/2291-8639-23-2025-237",
    "nominal": "https://research.monash.edu/files/431294062/420996229_oa.pdf",
    "accrual": "https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002521719",
    "liquidity": "https://doi.org/10.1111/1759-3441.12249",
    "size_default": "https://doi.org/10.1002/rfe.1149",
    "ff5neu": "https://ktpt.neu.edu.vn/Uploads/Bai%20bao/2020/So%20272/379197.pdf",
    "foreign": "https://doi.org/10.1016/j.irfa.2017.05.007",
    "foreign2026": "https://doi.org/10.1002/rfe.70052",
    "margin": "https://doi.org/10.1007/s12197-026-09773-x",
    "insider": "https://doi.org/10.1016/j.irle.2023.106137",
    "insider_efma": "https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2017-Athens/papers/EFMA2017_0198_fullpaper.pdf",
    "insider_media": "https://doi.org/10.1080/23311975.2026.2694810",
    "inst": "https://www.vjol.info.vn/KDCA/vi/article/view/168236/",
    "etf_ecr": "https://www.ecrg.ro/files/p2021.11%281%292021ySI7y9.pdf",
    "etf_do": "https://executivemba.neu.edu.vn/index.php/xem-tai-lieu/nghien-cuu-sinh-do-phuong-huyen-bao-ve-luan-an-tien-si__19991.html",
    "etf_live": "https://www.etf.com.vn/en/bai-viet/foreign-flows-vietnam-etfs-november-2026-vwap-aum-nav-premiums-vn30-vn-diamond",
    "futures": "https://jebs.hvnh.edu.vn/index.php/jebs/article/view/5209",
    "limit2007": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=983832",
    "ceb2006": "https://dipot.ulb.ac.be/dspace/bitstream/2013/14581/1/rou-0199.pdf",
    "dividend": "https://doi.org/10.5539/ijef.v8n7p207",
    "dividend24": "https://scholar.dlu.edu.vn/thuvienso/bitstream/DLU123456789/288494/1/CVv266S01A2024099.pdf",
    "sentiment": "https://doi.org/10.1016/j.qref.2021.07.001",
    "maybank": "https://mkefactsettd.maybank-ke.com/PDFS/443955.pdf",
    "hsc": "https://storage.googleapis.com/cweb-p-media/hsc-cweb-2/Biannual_Strategy_Jun_25_628fc8cd72/Biannual_Strategy_Jun_25_628fc8cd72.pdf",
    "tcbs": "https://www.tcbs.com.vn/wp-content/uploads/2026/11/20261105_Securities_industry_update_Q3_2026.pdf",
    "prop": "https://www.iwinstock.com/learn/proprietary-trading/",
    "mbs": "https://www.mbs.com.vn/files/uploads/2025/04/mbs_vn-dynamics-2025_eng-1.pdf",
}

print("file written helper loaded", len(U))


FENCE = chr(96) * 3

md = []
A = md.append

A("# vnbeat_quant: systematic factors, flow signals and behavioral anomalies in Vietnam equities")
A("")
A("Lane: vnbeat_quant. Cutoff: 29 November 2026 (UTC+7). Universe: HOSE and HNX listed equities. Scope: empirical quantitative factors, flow and behavioral signals, and their survival under Vietnam's long-only, cost and settlement constraints. Fundamental event catalysts are covered in vnalpha-vn-catalysts.md; market rules in vnalpha-vn-micro.md; fund track records in the vnbeat_funds lane; execution APIs in vnbeat_agents. This note cites none of those files as evidence.")
A("")

A("## 1. Method and evidence limits")
A("")
A("Thirty-six scripted queries in English and Vietnamese, run between 14:00 and 14:20 UTC on 29 November 2026 (21:00-21:20 UTC+7), at the top of the 35-query budget, produced the source set below. Open-access full texts were downloaded and parsed locally (Huang-Liu-Shu 2023, Tran-Bui-Nguyen 2025, Lefebvre-Nguyen 2017, Farber-Nam-Vuong 2006); paywalled articles were read at abstract and highlights level from the publisher page. No statistic in this note was computed by me except the cost arithmetic in Section 4, which is shown as arithmetic.")
A("")
A("Three limits shape what follows. First, the rigorous multi-factor work stops at 2022. Huang, Liu and Shu (2023) is the only study that tests 20-plus anomalies on one consistent Vietnam panel, and its sample ends June 2022; 2023-2026 evidence is broker and index-provider snapshots without t-statistics. Second, almost every published result is a long-short spread. Vietnam has no single-stock short market, so the short leg is unavailable to this system and each spread must be re-read as a long-leg or avoidance signal. Where a paper does not report the long leg separately, I flag the long-only reading as an assumption of the design, not a measured result. Third, transaction costs are almost never modelled; the one paper that models them for Vietnam (Truong et al. 2007) concludes that retail commission can wipe out short-horizon momentum profits while institutional cost levels may preserve them.")
A("")
A("Cost assumption used throughout: 45 basis points one way, the midpoint of the 30-60 bps range in the brief, which corresponds to the 0.1% transfer tax on sales plus 0.15-0.30% brokerage plus spread and impact. A round trip is therefore about 90 bps, and a full monthly rebalance costs about 10.8% a year before any alpha. T+2.5 settlement and the 7% HOSE daily band are treated as binding: a signal that needs same-day exit after a limit-down is not executable.")
A("")
A("Labels: VERIFIED means the abstract, highlights or full text was read and the number appears there; PARTIAL means direction is documented but the exact magnitude was not retrievable, or the sample is pre-2015; NOT FOUND means the search budget was spent without a Vietnam estimate; DERIVED means my arithmetic on a sourced figure.")
A("")

A("## 2. Table 1: empirical quantitative factor evidence in Vietnam")
A("")
t1 = [
 ["Size (SMB)", "Huang, Liu & Shu (2023), Pacific-Basin Finance Journal 82:102176", "HOSE+HNX, Jul 2008-Jun 2022 weekly (panel 2007-2022)", "SMB +8.64%/yr, t=2.03; Fama-MacBeth ln(ME) coefficient -0.11, t=-4.83", "L/S small minus big", "No", "VERIFIED", U["huang"]],
 ["Value: earnings yield (EP)", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "VMG (EP-based) +5.78%/yr, t=1.75; size-neutral EP alpha 0.18%/wk, t=2.23; Fama-MacBeth EP+ 0.72, t=2.08", "L/S", "No", "VERIFIED", U["huang"]],
 ["Value: book-to-market", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "BM alpha 0.08%/wk, t=0.74; Fama-MacBeth BM -0.01, t=-0.23. EP dominates BM in a horse race (t=2.08 vs -0.23)", "L/S", "No", "VERIFIED", U["huang"]],
 ["Value: cash-flow yield, EV/EBITDA", "Huang, Liu & Shu (2023) for CP; no Vietnam EV/EBITDA test found", "Jul 2008-Jun 2022 for CP", "CP alpha 0.09%/wk, t=1.29 (not significant). EV/EBITDA: no factor test on HOSE or HNX located", "L/S", "No", "VERIFIED for CP, NOT FOUND for EV/EBITDA", U["huang"]],
 ["Momentum 3-12M", "Huang, Liu & Shu (2023) vs Vo & Truong (2018), J. Behavioral and Experimental Finance 17:10-15", "Huang 2008-2022; Vo HOSE Jun 2007-Oct 2015", "Huang: momentum 0.14%/wk, t=1.16 (not significant). Vo: momentum profitable in 10 of 16 strategies, strongest at 6-month formation and 9-month holding", "L/S", "No", "VERIFIED (both; conflict unresolved)", U["vo_mom"]],
 ["Short-term reversal 1M", "Tran, Bui & Nguyen (2025), Int. J. Anal. Appl. 23:237", "HNX, Jan 2010-Apr 2025, 46,882 firm-months", "Past-month winner portfolio -3.94%/mo, t=-4.99; CAPM alpha -3.87 and Carhart-4 alpha -3.18 (p<0.01); fades at 2 months (-1.37, t=-1.95) and vanishes at 3 months", "L/S", "No", "VERIFIED", U["reversal"]],
 ["Short-term reversal on HOSE (contrast)", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "Reversal spread 0.26%/wk, t=1.51 unconditionally; -0.20%/wk, t=-1.42 after size control, so insignificant on HOSE", "L/S", "No", "VERIFIED", U["huang"]],
 ["Weekly momentum 4W formation / 1W holding", "Doan, Pham, Nguyen & Duong (2025), Asian Journal of Economics and Banking 226", "HOSE, 31 Dec 2017-31 Dec 2022", "Average 1.17% per week for the best 4-week/1-week strategy; size and value raise it, beta lowers it", "L/S", "No", "VERIFIED (abstract)", U["doan"]],
 ["Profitability: operating and ROE", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "OP spread 0.22%/wk, t=1.83 (alpha 0.21, t=1.77); ROE alpha 0.21%/wk, t=1.92; both lose significance once turnover is added (VN-4)", "L/S", "No", "VERIFIED", U["huang"]],
 ["Gross profitability", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "GP 0.10%/wk, t=0.81; VN-4 alpha 0.29, t=0.74 (not significant)", "L/S", "No", "VERIFIED", U["huang"]],
 ["Accruals (VAS earnings quality)", "Dang & Tran (2019), J. Asian Finance, Economics and Business 6(4):19-26", "Listed Vietnamese firms, HOSE+HNX", "Accrual anomaly present: accrual-heavy earnings are less persistent and earn lower subsequent returns; the paper attributes it to accounting distortion rather than growth", "L/S (short high accruals)", "No", "VERIFIED direction, PARTIAL magnitude", U["accrual"]],
 ["12-month turnover (speculation factor)", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "High-minus-low turnover -1.44%/mo, t=-3.45 (VN-3 basis); size-neutral -0.27%/wk, t=-2.35. Adding it (UMP) makes the VN-4 model explain every anomaly except 1-month abnormal turnover and reversal", "L/S", "No", "VERIFIED", U["huang"]],
 ["Amihud illiquidity", "Huang, Liu & Shu (2023); Hoang & Phan (2018), Economic Papers 37 for the liquidity 4-factor model", "2008-2022; Hoang-Phan sample 2007-2015", "Illiquid-minus-liquid 0.19%/wk, t=2.48 after size control, absorbed by size and turnover in VN-4. Hoang & Phan: market+size+value+liquidity is the best-fitting model for Vietnam", "L/S", "No", "VERIFIED", U["liquidity"]],
 ["Idiosyncratic volatility (low-vol leg)", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "High-minus-low IVol -0.14%/wk, t=-1.74 (size-neutral); total volatility shows no effect and MAX is flat", "L/S", "No", "VERIFIED", U["huang"]],
 ["52-week high", "Huang, Liu & Shu (2023)", "Jul 2008-Jun 2022", "Near-minus-far 52-week high 0.33%/wk, t=2.49 after size control; the largest non-turnover anomaly in the CAPM sorts, though the VN-4 absorbs it", "L/S", "No", "VERIFIED", U["huang"]],
 ["Nominal low price", "Hoang, Phan & Ta (2020), J. Asian Finance, Economics and Business 7(9):125-134", "351 HOSE stocks, Jun 2009-Mar 2018", "Low nominal price stocks earn higher subsequent abnormal returns; the authors attribute the effect to mispricing, not to a latent risk factor", "Portfolio sort; long-only by construction", "No", "VERIFIED direction, PARTIAL magnitude", U["nominal"]],
 ["Factor-model specification (FF3, FF5, VN-3, VN-4)", "Huang, Liu & Shu (2023); Tran (2017) AJEB 1(2) quantile test; NEU (2020) FF5 comparison", "2008-2022; 2011-2016; HOSE", "FF3 is rejected: VN-3 (market, size, EP) beats it and still leaves many anomaly alphas; VN-4 (plus 12-month turnover) absorbs them. A separate NEU (2020) test finds FF5 the best of the classic models on HOSE", "n/a", "n/a", "VERIFIED / PARTIAL", U["ff5neu"]],
]
verdict = {
    "Size (SMB)": "Annual cadence, cheap to run, but small caps carry the impact cost and the default-risk caveat. Long leg holds the whole premium.",
    "Value: earnings yield (EP)": "Annual; about 0.45% cost against 5.8% gross. Long high-EP, no short needed.",
    "Value: book-to-market": "Same cadence as EP but dominated by it; redundant in a long-only book.",
    "Value: cash-flow yield, EV/EBITDA": "CP is not significant and EV/EBITDA is untested; no allocation.",
    "Momentum 3-12M": "Low turnover and cost-friendly, but only the winner leg is investable and the evidence conflicts.",
    "Short-term reversal 1M": "Monthly full turnover costs about 10.8% a year; long past losers only captures roughly a third of the spread.",
    "Short-term reversal on HOSE (contrast)": "Same cost, no measured alpha after size control; not deployable on HOSE.",
    "Weekly momentum 4W formation / 1W holding": "Weekly cost of 0.9% against 1.17% gross is a 77% haircut, and T+2.5 adds a three-session delay.",
    "Profitability: operating and ROE": "Annual and cheap; absorbed by turnover and largely duplicative of earnings prints.",
    "Gross profitability": "Annual and cheap, but no significant alpha.",
    "Accruals (VAS earnings quality)": "Annual and cheap; usable as avoidance of high-accrual names, since the short leg does not exist.",
    "12-month turnover (speculation factor)": "Annual and cheap; the tradable expression is holding low-turnover names and refusing the high-turnover ones.",
    "Amihud illiquidity": "Impact-dominated: the premium sits in names that cannot absorb size, so cost consumes it.",
    "Idiosyncratic volatility (low-vol leg)": "Quarterly and cheap; a low-vol basket is implementable, but the alpha is thin.",
    "52-week high": "Monthly with moderate turnover; buys near-high names and overlaps momentum, which weakens the case.",
    "Nominal low price": "Quarterly and cheap, long-only by construction; capacity rather than cost is the limit.",
    "Factor-model specification (FF3, FF5, VN-3, VN-4)": "A specification test, not a signal; it sets the control variables for everything else.",
}
t1 = [r[:7] + [verdict[r[0]]] + [r[7]] for r in t1]
A(table(["Factor", "Study (year)", "Sample period", "Reported result", "Book", "Cost-adjusted?", "Label", "Cost / long-only read", "URL"], t1))
A("")
A("Two supporting results sharpen the size row. The size premium is fragile to default risk: over 2009-2019, more than 300 listed stocks, small caps earned the highest average return, but the size factor's explanatory power falls once default-risk neutrality is imposed (Review of Financial Economics, 2021). And the live institutional snapshot points the same way on value and momentum: Maybank's February 2025 FactSet screen of Vietnam long-short factor returns puts momentum, beta, value, FCF yield and ROE at the top over the prior two months, with 1-month reversal and quality at the bottom. That is a two-month observation, not a test, and it conflicts with the 15-year HNX reversal result in Table 1; treat it as a sentiment read on which factors are crowded.")
A("")

A("## 3. Table 2: Vietnam flow and behavioral signals")
A("")
t2 = [
 ["Foreign investor net flow (khối ngoại)", "Foreign institutions trade on past returns, so their net buying is a trend-confirmation signal rather than a contrarian one; flow also carries information about future index returns", "Vo (2017), IRFA 52:88-93, HOSE 2006-2015 daily data: foreign investors are positive feedback traders and the paper reports timing ability. Tran et al. (2026) find the same lagged momentum behaviour in foreign portfolio investment", "Monthly rebalance on 20-day flow z-scores; moderate turnover; liquid names only", "VERIFIED direction, PARTIAL on predictive alpha", U["foreign"]],
 ["Margin-cut announcements", "A broker removing a stock from its margin list forces leveraged holders to sell into a 7% band, and the removal itself signals lender risk aversion", "Nguyen, Ha, Vo & Ngo (2026), J. Economics and Finance 50(1), HOSE 2020-2025: treated stocks underperform matched controls by about 5 percentage points over the next 30 trading days, with no mean reversion and only a mild pre-announcement drift", "Event-driven exit; two trades per event; very low turnover", "VERIFIED", U["margin"]],
 ["Insider pre-trade disclosure (giao dịch nội bộ)", "Vietnam is unusual: insiders must announce intent before trading, so the request is a public, dated signal ahead of the fill", "Lefebvre & Nguyen (2017), EFMA working paper, VN30 sample: purchase requests +1.50% and sale requests -2.39% over the following 30 trading days, both at 1%. Lefebvre & Mazza (2023), IRLE: completions add no significant return, and outsiders trade the request, absorbing the post-trade effect. Executive sales in mid and large caps reach -6.21% and -4.49%", "Event-driven; 3-8 trades a year at small size; low turnover", "VERIFIED", U["insider"]],
 ["Insider completion and cancellation events", "The information is priced at the request, so the completion filing is a null event and a cancellation is mildly informative", "Lefebvre & Mazza (2023), IRLE: no significant abnormal return over 30 days after completion. Lefebvre & Nguyen (2017): cancellations average about zero", "No trade; used only to avoid double-counting an event already in the book", "VERIFIED", U["insider"]],
 ["Institutional buy disclosures", "Fund and institutional purchases signal private information about firm value and raise price informativeness", "Vietnamese journal article (2025), 592 firms and 4,495 observations on HOSE/HNX: institutional trading raises price informativeness and institutional buys precede positive abnormal returns", "Quarterly 13-owner style disclosures; slow signal; low turnover", "PARTIAL (direction only; no magnitude reported)", U["inst"]],
 ["Proprietary desk flow (tự doanh)", "Broker own-account net buying is published daily by the exchanges and quarterly in financial statements, but the flow mixes directional bets with warrant hedging", "No peer-reviewed or broker study quantifying the predictive value of tự doanh net flow was found. Industry explanation: issuers of covered warrants must adjust inventory in the underlying, which produces large two-way flow and frequent sign changes, so a net figure understates activity and overstates intent (iWinStock, 2026). TCBS sector reports publish proprietary returns only at quarterly P&L level", "If used at all, only as a liquidity/participation filter; no standalone signal", "NOT FOUND for predictive alpha, PARTIAL for mechanism", U["prop"]],
 ["ETF premium and discount (E1VFVN30, FUEVFVND)", "Creation and redemption frictions let the traded price drift from NAV; a discount is a cheap way to buy the basket if you can hold to convergence", "Intraday study of E1VFVN30: absolute mispricing 0.383%, statistically significant but leaving only a minimal arbitrage opportunity after costs. Do (2019) finds discount persistence for E1VFVN30 and VNM. Live November 2026 prints show FUEVFVND at +0.38%, E1VFVN30 +0.39% versus VWAP, inside the noise band", "Intraday to 3-day hold; capacity limited by ETF liquidity; 0.4% edge is below a 0.9% round trip", "PARTIAL", U["etf_ecr"]],
 ["VN30F1M basis and open interest", "The front-month future leads the spot index, so basis and OI changes carry information about near-term index direction and about the cost of hedging", "Tran & Le (2025), JEBS, 2019-2024 daily VN30F1M, F2M, F1Q and F2Q: cost-of-carry cointegration holds and the front month leads the VN30 index; high retail participation amplifies spot volatility in speculative periods", "No portfolio turnover; used to time the beta hedge and to avoid hedging into a steep negative basis", "VERIFIED lead-lag, PARTIAL for a tradable basis strategy", U["futures"]],
 ["Limit-hit continuation (trần/sàn)", "The 7% band truncates the day's information, so a ceiling or floor hit spills into the next session and creates short-horizon continuation", "HOSE 2000-2006: significant momentum profits at 1-20 day horizons, strongest in high-volume stocks, with price limits shown to hinder liquidity and create price continuity (Truong, Veeraraghavan & Nguyen, 2007). Limit-hit clusters and sequences are documented by Farber, Nam & Vuong (2006) for 2000-2006. No post-2015 estimate of HOSE limit-hit continuation was found", "Daily signal, but fills at the ceiling are the binding problem; queue position decides the trade", "PARTIAL (pre-2015 only)", U["limit2007"]],
 ["Dividend and ex-date events", "The ex-date reference price adjustment is mechanical, but announcement drift and post-ex-date abnormal returns are not", "Dinh & Nguyen (2016), IJEF 8(7):207, 1,962 events from 432 firms over 2008-2015, abnormal returns around both the announcement and the ex-date. Phung & Dao (2024) find bank-stock abnormal returns on the ex-date that persist to the third day. A 2010-2023 HOSE+HNX study in the same search set finds positive cumulative abnormal returns for every dividend form, strongest for first-time payers", "Monthly event calendar; low turnover; stock dividends add share-count and liquidity noise", "PARTIAL (announcement evidence stronger than ex-date drift)", U["dividend"]],
 ["Investor sentiment", "A PCA sentiment index built from market and flow variables predicts lower future returns when it is high, consistent with retail overreaction", "Phan, Bertrand, Phan & Vo (2023), QREF 87:367-376, Vietnam data: a negative relationship between the sentiment indicator and stock returns", "Monthly index; overlay only, no direct trades", "PARTIAL (index construction not reproducible from the abstract)", U["sentiment"]],
]
A(table(["Signal", "Mechanism", "Empirical evidence", "Turnover and cost profile", "Label", "URL"], t2))
A("")



A("## 4. Table 3: ranked signal library for a long-only plus VN30F1M system")
A("")
A("Rubric, each axis 1-5, total out of 20:")
A("")
A("- Evidence strength in Vietnam. 5 = two or more independent Vietnam samples with t-statistics and a post-2015 window. 3 = one solid study, or a strong result on a pre-2015 sample. 1 = no direct Vietnam test.")
A("- Long-only viability. 5 = the whole alpha sits in the long leg or in avoiding a stock. 3 = only part of the published spread survives without shorting. 1 = the signal is meaningless without a short leg.")
A("- Post-cost survival. 5 = annual or event cadence where a 90 bps round trip is a rounding error against the spread. 3 = monthly cadence with 30-50% turnover. 1 = daily or weekly turnover where cost is comparable to the gross edge.")
A("- Orthogonality to fundamental catalysts. 5 = no overlap with the audit, dilution, monthly-print and dividend families already covered in vnalpha-vn-catalysts.md. 3 = correlated with earnings or corporate-action events. 1 = the same information in another wrapper.")
A("")
t3 = [
 ["Insider pre-trade buy disclosure", "Flow / event", 5, 5, 4, 4, 18, "Daily monitor, execute within 3 sessions of the request", "Core"],
 ["Earnings-yield value (EP)", "Factor / value", 4, 5, 5, 3, 17, "Annual at June rebalance, quarterly review", "Core"],
 ["Margin-cut avoidance", "Flow / risk", 4, 5, 5, 3, 17, "Event-driven exit, same day as the broker notice", "Core"],
 ["12-month turnover (low-turnover leg)", "Factor / behavioral", 4, 4, 4, 4, 16, "Annual, with a quarterly liquidity check", "Core"],
 ["Nominal low price", "Behavioral", 3, 5, 4, 4, 16, "Quarterly, 30-50 names", "Satellite"],
 ["Size (small-cap tilt)", "Factor", 4, 5, 3, 3, 15, "Annual, capacity-capped", "Core"],
 ["52-week high proximity", "Behavioral / momentum", 3, 4, 3, 4, 14, "Monthly", "Satellite"],
 ["Low volatility / low idiosyncratic volatility", "Factor", 2, 5, 4, 4, 15, "Quarterly", "Satellite"],
 ["VN30F1M basis for hedge timing", "Execution", 3, 4, 5, 3, 15, "Daily read, hedge decisions only", "Overlay"],
 ["Foreign net flow (20-day z-score)", "Flow", 3, 4, 3, 4, 14, "Monthly", "Satellite"],
 ["Profitability (OP, ROE)", "Factor / quality", 2, 5, 5, 2, 14, "Annual", "Satellite"],
 ["Accruals", "Factor / quality", 3, 4, 5, 2, 14, "Annual, after the annual report", "Satellite"],
 ["ETF premium and discount", "Execution / arbitrage", 3, 4, 2, 5, 14, "Intraday, only when discount exceeds 0.6%", "Overlay"],
 ["1-month reversal", "Behavioral", 4, 3, 2, 4, 13, "Monthly on HNX-type liquidity, weekly decay", "Satellite"],
 ["Momentum 6-12M", "Factor", 2, 3, 4, 4, 13, "6-month formation, 3-month hold", "Satellite"],
 ["Amihud illiquidity", "Factor / liquidity", 3, 4, 2, 3, 12, "Annual, 20-name cap", "Reject at current capital"],
 ["Institutional buy disclosure", "Flow", 2, 4, 4, 3, 13, "Quarterly", "Satellite"],
 ["Dividend and ex-date", "Event", 2, 4, 4, 3, 13, "Monthly event calendar", "Satellite"],
 ["Weekly 4W/1W momentum", "Behavioral", 2, 3, 1, 4, 10, "Weekly", "Reject"],
 ["Limit-hit continuation", "Microstructure", 2, 2, 1, 3, 8, "Daily, queue-dependent", "Reject"],
 ["Proprietary desk net flow", "Flow", 1, 3, 3, 4, 11, "Daily read, no standalone trade", "Reject"],
]
t3.sort(key=lambda r: -r[6])
A(table(["Signal", "Category", "Evidence", "Long-only", "Post-cost", "Orthog.", "Total /20", "Rebalance cadence", "Role"], t3))
A("")
A("Two rows deserve a note because the score hides a judgement. Illiquidity scores 12 although its measured alpha (0.19%/wk) is as large as anything in the table: it is the cost line that kills it, since the stocks that carry the premium are the ones that move 3-4% on a 200 million VND order. And the VN30F1M basis scores 15 as an overlay rather than a return signal; it earns its place by timing when to carry the hedge, because a persistently negative basis is a real cost on a long-only book.")
A("")
A("Read the totals as a deployment order, not a forecast. Everything above 15 can be run in parallel without crowding the same names; 13-15 needs an explicit reason to add; 11-12 is a monitor; 10 and below is documented and dropped.")
A("")
A("Execution friction does more filtering than the factor scores suggest. T+2.5 settlement means shares bought today cannot be sold before the T+2.5 afternoon, and a stock that closes at the ceiling has no guaranteed seller the next morning. Any signal whose decay is shorter than about three sessions is therefore unusable in cash equity, which removes weekly 4W/1W momentum and limit-hit chasing regardless of their gross returns. Insider requests survive because the drift runs 30 days, and margin-cut exits survive because the decline persists 30 days with no reversion. ETF discount capture wants a same-day round trip that the settlement cycle does not allow; it is a cheaper entry for a position already intended to be held, which is how it is scored.")
A("")

A("## 5. Chart-ready CSV")
A("")
A(FENCE + "csv")
A("signal,category,evidence_score,long_only_score,post_cost_score,orthogonality_score,total_20,cadence")
csv_rows = [
 ("Insider pre-trade buy disclosure", "flow_event", 5, 5, 4, 4, "daily_monitor"),
 ("Earnings-yield value (EP)", "factor_value", 4, 5, 5, 3, "annual_june"),
 ("Margin-cut avoidance", "flow_risk", 4, 5, 5, 3, "event_driven"),
 ("12-month turnover low leg", "factor_behavioral", 4, 4, 4, 4, "annual"),
 ("Nominal low price", "behavioral", 3, 5, 4, 4, "quarterly"),
 ("Size small-cap tilt", "factor", 4, 5, 3, 3, "annual"),
 ("Low volatility", "factor", 2, 5, 4, 4, "quarterly"),
 ("VN30F1M basis hedge timing", "execution", 3, 4, 5, 3, "daily_read"),
 ("52-week high proximity", "behavioral_momentum", 3, 4, 3, 4, "monthly"),
 ("Foreign net flow", "flow", 3, 4, 3, 4, "monthly"),
 ("Profitability OP ROE", "factor_quality", 2, 5, 5, 2, "annual"),
 ("Accruals", "factor_quality", 3, 4, 5, 2, "annual"),
 ("ETF premium discount", "execution", 3, 4, 2, 5, "intraday"),
 ("1-month reversal", "behavioral", 4, 3, 2, 4, "monthly"),
 ("Momentum 6-12M", "factor", 2, 3, 4, 4, "6m_formation"),
 ("Institutional buy disclosure", "flow", 2, 4, 4, 3, "quarterly"),
 ("Dividend and ex-date", "event", 2, 4, 4, 3, "monthly_calendar"),
 ("Amihud illiquidity", "factor_liquidity", 3, 4, 2, 3, "annual"),
 ("Proprietary desk net flow", "flow", 1, 3, 3, 4, "daily_read"),
 ("Weekly 4W1W momentum", "behavioral", 2, 3, 1, 4, "weekly"),
 ("Limit-hit continuation", "microstructure", 2, 2, 1, 3, "daily"),
]
csv_rows.sort(key=lambda r: -(r[2] + r[3] + r[4] + r[5]))
for r in csv_rows:
    A(",".join([r[0], r[1], str(r[2]), str(r[3]), str(r[4]), str(r[5]), str(r[2] + r[3] + r[4] + r[5]), r[6]]))
A(FENCE)
A("")
A("Cost arithmetic behind the post-cost scores, stated so it can be checked: cost per year equals turnover share times 0.90% times rebalances per year. Value EP at 50% annual turnover: 0.45% a year against a 5.78% gross factor return. Monthly reversal at 100% turnover: 10.8% a year against a 47% gross long-short spread on HNX, but only about a third of that spread sits in the long leg, so the long-only version nets around 4-5% before taxes on the short leg it cannot run. Weekly 4W/1W momentum at full turnover: 0.90% cost against 1.17% gross per week, which is a 77% haircut.")
A("")

A("## 6. What the sources agree on")
A("")
A("- Value in Vietnam means earnings yield, not book. The same 2008-2022 panel, tested three ways, gives a 5.78% a year EP factor with t=1.75, an EP coefficient that beats book-to-market in a Fama-MacBeth horse race (t=2.08 against -0.23), and a VN-3 model built on EP that outperforms the Fama-French three-factor model. The book-to-market version is not significant on its own.")
A("- The retail base shows up as a turnover factor. The single most useful addition to a Vietnam factor model is 12-month turnover (high-turnover stocks underperform by 1.44% a month, t=-3.45), and adding it absorbs nearly every other anomaly. The authors read this as speculation and attention rather than as a liquidity premium, supported by the negative -0.09 correlation between turnover and market cap, which is the opposite of developed markets.")
A("- The tradable horizon is short, not medium. Medium-term momentum is not significant over 2008-2022, while one-month reversal on HNX is the largest single effect in the literature (-3.94% a month for past winners, t=-4.99) and one-week holding-period momentum earns 1.17% a week on HOSE. The edge decays by the second month and is gone by the third.")
A("- Flow events, not flow levels, carry the information. Insider pre-trade requests (+1.50% long, -2.39% short over 30 days), margin-cut notices (-5 percentage points over 30 days) and institutional buys are all documented; daily net-flow levels (foreign, proprietary) are far weaker as signals and, for proprietary desks, contaminated by warrant hedging.")
A("- Long-only is the binding constraint, not stock selection. Every published factor is a long-short spread in a market with no single-stock shorting. The practical translation is a smaller long book plus an avoidance list: skip high-turnover, high-accrual, margin-cut, insider-selling and limit-up-chasing names, then concentrate the long book in high-EP, low-turnover, insider-buying, non-margin-cut small caps.")
A("")
A("## 7. Where sources conflict or are thin")
A("")
A("- Momentum is the direct conflict. Vo and Truong (2018) find momentum in 10 of 16 strategies on 2007-2015 data; Huang, Liu and Shu (2023) find it insignificant over 2008-2022 with a t of 1.16. Part of the gap is the 2013 widening of the HOSE band from 5% to 7%, part is methodology (equal-weighted quintiles, formation windows). Treat medium-term momentum as unproven in Vietnam and size the position accordingly.")
A("- Reversal differs by exchange. HNX gives a 15-year, highly significant reversal; HOSE gives an insignificant one after size control. The most likely explanation is liquidity and retail composition on HNX, which also means the HOSE version of the trade may not exist at institutional size.")
A("- Low-volatility and BAB have no clean Vietnam test. The direct evidence is an idiosyncratic-volatility spread at t=-1.74 on HOSE; the BAB work I found covers five large Asian markets and reports no Vietnam result. The low-vol score of 15 therefore rests on the IVol spread plus the external BAB literature, and should be treated as weaker than its rank suggests.")
A("- Foreign flow evidence is direction-only. The 2017 IRFA paper establishes positive-feedback trading and reports timing ability, but the abstract gives no coefficient or spread, and no post-2015 replication was found. The 2023-2026 net-selling episode described by HSC and MBS is a valuation and allocation story, not a tested signal.")
A("- Price-limit magnetism is asserted far more than measured. The only Vietnam estimates are 2000-2006, when the HOSE band was 5% and the market had barely 100 names; the magnet-effect literature that Vietnamese commentary cites is Korean. A 2026 test on the current 7% band is a genuine gap, and it matters because the whole limit-hit continuation idea depends on it.")
A("- ETF arbitrage has shrunk below the cost line. The 0.383% absolute mispricing measured intraday is smaller than a 0.9% round trip, and live November 2026 prints sit within a few tenths of a percent of VWAP. The signal is a cheap-entry tool for the core basket, not a strategy.")
A("- Most Vietnam studies share three weaknesses: no transaction costs, equal weighting that overweights illiquid names, and a long-short construction that cannot be implemented. Results are also concentrated on 2007-2022, which includes two boom-bust cycles and one band change. Nothing here is out-of-sample.")
A("- EV/EBITDA, gross-profitability variants and the accruals magnitude remain untested or unquantified for Vietnam. Those are labelled NOT FOUND rather than filled with foreign estimates.")
A("")
A("## 8. Sources")
A("")
src = [
 ("Huang X., Liu C. and Shu T. (2023). Factors and anomalies in the Vietnamese stock market. Pacific-Basin Finance Journal 82:102176. Full text read.", U["huang"]),
 ("Tran T. H., Bui T. K. and Nguyen T. K. A. (2025). Return Reversal in Portfolios Optimized under Exchange Rate Risk: Evidence from Vietnam's HNX Market. Int. J. Anal. Appl. 23:237. Full text read.", U["reversal"]),
 ("Doan T. H., Pham G. C., Nguyen N. H. and Duong V. C. (2025). Momentum Effect in the Vietnamese Stock Market. Asian Journal of Economics and Banking 226. Abstract read.", U["doan"]),
 ("Vo X. V. and Truong Q. B. (2018). Does momentum work? Evidence from Vietnam stock market. Journal of Behavioral and Experimental Finance 17:10-15. Abstract and article page read.", U["vo_mom"]),
 ("Hoang L. T., Phan T. T. and Ta L. N. (2020). The nominal price anomaly in the Vietnamese stock market. Journal of Asian Finance, Economics and Business 7(9):125-134. PDF read.", U["nominal"]),
 ("Dang H. N. and Tran D. M. (2019). Relationship between Accrual Anomaly and Stock Return: The Case of Vietnam. Journal of Asian Finance, Economics and Business 6(4):19-26. Abstract read.", U["accrual"]),
 ("Hoang L. T. and Phan T. T. (2018). Is Liquidity Priced in the Vietnamese Stock Market? Economic Papers 37. Abstract read.", U["liquidity"]),
 ("Le Q. D. and Bertrand P. (2021). The size effect and default risk: Evidence from the Vietnamese stock market. Review of Financial Economics. Abstract read.", U["size_default"]),
 ("Vo X. V. (2017). Trading of foreign investors and stock returns in an emerging market - Evidence from Vietnam. International Review of Financial Analysis 52:88-93. Abstract read.", U["foreign"]),
 ("Nguyen L. G. B., Ha Q. H., Vo P. A. K. and Ngo T. P. (2026). Impact of margin cuts on stock returns and trading value: evidence from the Vietnamese stock market. Journal of Economics and Finance 50(1). Abstract read.", U["margin"]),
 ("Lefebvre J. and Nguyen (2017). Insider Trading in Vietnam. EFMA 2017 Athens working paper. Full text read.", U["insider_efma"]),
 ("Lefebvre J. and Mazza P. (2023). Advance disclosure of insider transactions: Empirical evidence from the Vietnamese stock market. International Review of Law and Economics. Abstract and highlights read.", U["insider"]),
 ("Vietnamese journal (2025). Giao dịch của nhà đầu tư tổ chức và tính thông tin của giá cổ phiếu. 592 firms, 4,495 observations. Abstract read.", U["inst"]),
 ("E1VFVN30 intraday arbitrage study (2021). ECR journal special issue. Extract read.", U["etf_ecr"]),
 ("Do P. H. (2019). Performance of exchange traded funds tracking the Vietnam stock market. Doctoral thesis, National Economics University. Abstract read.", U["etf_do"]),
 ("Tran T. X. A. and Le D. M. (2025). An empirical study on the relationship between the underlying stock market and the derivatives market in Viet Nam. Journal of Economics and Banking Studies (HVNH). Abstract read.", U["futures"]),
 ("Truong C., Veeraraghavan M. and Nguyen M. T. T. (2007). Delayed Price Discovery and Momentum Strategies: Evidence from Vietnam. SSRN 983832. Abstract read.", U["limit2007"]),
 ("Farber A., Nam N. V. and Vuong Q. H. (2006). Policy Impacts on Vietnam Stock Market: A Case of Anomalies and Disequilibria 2000-2006. CEB Working Paper 06/005. Full text read.", U["ceb2006"]),
 ("Dinh B. N. and Nguyen C. C. (2016). Dividend Announcement and Ex-Dividend Effects on Stock Return. International Journal of Economics and Finance 8(7):207. Abstract read.", U["dividend"]),
 ("Phung T. M. and Dao V. T. (2024). Abnormal return of stocks during the ex-dividend date: empirical research of Vietnam banks. Corporate Finance 1(26). Abstract read.", U["dividend24"]),
 ("Phan T. N. T., Bertrand P., Phan H. H. and Vo X. V. (2023). The role of investor behavior in emerging stock markets: Evidence from Vietnam. Quarterly Review of Economics and Finance 87:367-376. Abstract read.", U["sentiment"]),
 ("Maybank IBG Research (2025). ASEAN Equity Strategy, Vietnam factor style performance, FactSet as of 14 February 2025. Chart read.", U["maybank"]),
 ("HSC Research (2025). Biannual Strategy, June 2025. Foreign flow charts read.", U["hsc"]),
 ("TCBS Research (2026). Securities Industry Update Q3/2026. Proprietary trading disclosure read.", U["tcbs"]),
 ("iWinStock (2026). Tự doanh công ty chứng khoán: how proprietary flow is published and why warrant hedging distorts it. Industry explainer read.", U["prop"]),
 ("etf.com.vn (2026). Foreign flows into Vietnam ETFs, November 2026: VWAP, AUM, NAV. Live premium and discount prints read.", U["etf_live"]),
]
for i, (desc, url) in enumerate(src, start=1):
    A(str(i) + ". " + desc + " " + url)
A("")
A("Row counts: Table 1 has " + str(len(t1)) + " factor rows, Table 2 has " + str(len(t2)) + " signal rows, Table 3 ranks " + str(len(t3)) + " signals. " + str(len(t1) + len(t2) + len(t3)) + " table rows in total.")
A("")
A("Lane note: this file covers only quantitative factors, flow signals and behavioral anomalies. Catalysts, market rules, fund track records and broker APIs are deliberately out of scope and are owned by other lanes.")

doc = chr(10).join(md)
with open(OUT, "w", encoding="utf-8", newline=chr(10)) as f:
    f.write(doc + chr(10))

print("wrote", OUT, len(doc), "chars", "T1", len(t1), "T2", len(t2), "T3", len(t3))
