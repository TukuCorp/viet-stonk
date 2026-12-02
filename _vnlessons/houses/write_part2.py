import sys, os
sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, "vnlessons-houses.md")
FENCE = chr(96) * 3

PART2 = '''
## 3. Table B - House views 2026-2028

Forecasts are claims about what the house expects, not outcomes. Each row carries the publish date and the exact figure as printed.

| id | house | date | metric | forecast figure | reasoning (short) | label | url |
|---|---|---|---|---|---|---|---|
| B1 | VinaCapital | 2026-06-02 | VN-Index forward P/E | 13x against 15% 2026 EPS growth | More than 70% of the market trades below 10x P/E | VERIFIED | https://vof.vinacapital.com/insights/article/vietnam-bifurcated-stock-market-primed-for-growth/ |
| B2 | VinaCapital | 2026-06-02 | VN-Index ex-Vingroup forward P/E | 10x against 16% EPS growth | Vingroup family is about 30% of index cap, so the headline multiple is distorted | VERIFIED | https://vof.vinacapital.com/insights/article/vietnam-bifurcated-stock-market-primed-for-growth/ |
| B3 | VinaCapital | 2026-06-02 | Vietnam GDP growth, 2026 | 7.0% | Assumes a US-Iran deal to reopen the Strait of Hormuz is imminent; high-tech exports up about 50% | VERIFIED | https://vof.vinacapital.com/insights/article/vietnam-bifurcated-stock-market-primed-for-growth/ |
| B4 | VinaCapital | 2026-10-12 | Vietnam GDP growth, 2027 | 8.0% | Softer US demand offset by fiscal and quasi-fiscal support, including infrastructure and housing incentives | VERIFIED | https://vof.vinacapital.com/insights/macro-report/vietnam-macroeconomic-commentary-sept-2026/ |
| B5 | VinaCapital | 2026-10-12 | Infrastructure spending, 2027 | Toward 10% of GDP, from about 6% in 9M26 | Infrastructure investment already up nearly 50% YoY | VERIFIED | https://vof.vinacapital.com/insights/macro-report/vietnam-macroeconomic-commentary-sept-2026/ |
| B6 | VinaCapital | 2026-10-12 | Vietnam GDP growth, 2026 | About 8.0% | 9M26 growth of 9%; exports doing most of the work | VERIFIED | https://vof.vinacapital.com/insights/macro-report/vietnam-macroeconomic-commentary-sept-2026/ |
| B7 | VinaCapital | 2026-11-10 | CPI inflation, 2026 average | 4.6% (headline 5.1% YoY in October) | War added about 3pp; electricity and petrol tax cuts to remove about 0.5pp | VERIFIED | https://wm.vinacapital.com/wp-content/uploads/2026/11/20261110_VinaCapital_Monthly_Macro_Commentary_October_2026.pdf |
| B8 | VinaCapital | 2026-11-12 | VOF portfolio EPS growth, 2026F | 49.8%, against 23.9% for the VN-Index; portfolio P/E 9.2x against 11.7x | Property and steel earnings recovery plus unlisted revaluations | VERIFIED | https://vof.vinacapital.com/wp-content/uploads/documents/VOF-Monthly_2026-10-final.pdf |
| B9 | Dragon Capital | 2026-10-31 | Vietnam GDP growth, 2026F | 9.3% | Industry and construction 10.5%, services 9.5%; public investment 74.1% of plan by October | VERIFIED | https://cdn.dragoncapital.com/media/2026/11/16045236/VU_MR_202610.pdf |
| B10 | Dragon Capital | 2026-10-31 | CPI inflation, 2026F | 4.6% | 10M average 4.57%; core inflation slowing to 1.5% on a three-month annualised basis | VERIFIED | https://cdn.dragoncapital.com/media/2026/11/16045236/VU_MR_202610.pdf |
| B11 | Dragon Capital | 2026-10-31 | VN-Index valuation | Trailing P/E 11.8x, near the November 2022 low of 11.0x | Q3 index profit +51.5% YoY, or +22.3% excluding the Vingroup family | VERIFIED | https://cdn.dragoncapital.com/media/2026/11/16045236/VU_MR_202610.pdf |
| B12 | Dragon Capital | 2026-11 (issue) | CPI inflation, H1 2027 | Below 4% if Brent holds near USD92 | War premium fading; 10-year US yield down to 4.9% from 5.3% | VERIFIED | https://cdn.dragoncapital.com/media/2026/11/16045236/VU_MR_202610.pdf |
| B13 | Dragon Capital | 2025-12-31 | FTSE Emerging Market inclusion | Likely September 2026; MSCI upgrade targeted by 2030 | December 2025 saw a USD90.5mn foreign inflow, the first positive month in a year | VERIFIED | https://cdn.dragoncapital.com/media/2026/01/14102621/VEF_MR_20251231.pdf |
| B14 | Dynam Capital | 2026-09-30 | Portfolio EPS growth 2026 / P/E | 21.9% and 10.0x | Banks and consumer compounders; 8.8% of holdings at foreign ownership limits | VERIFIED | https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf |
| B15 | Dynam Capital | 2026-09-30 | Portfolio EPS growth 2027F / P/E | 18.0% and 8.3x | Earnings growth sustained at a lower multiple than the index | VERIFIED | https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf |
| B16 | Dynam Capital | 2026-10-22 | El Nino 2026-27 exposure | About 350,000 ha of winter-spring rice at risk; coffee output fell about 10% in the 2015-16 analogue; potential 4,256 MW capacity shortfall by 2027 | Very strong El Nino forecast through 2026 into 2027 | VERIFIED | https://www.vietnamholding.com/media/nsqbyd4k/el_nino_2026-27_vnh_impact_assessment.pdf |
| B17 | Dynam Capital | 2025-04-30 | Portfolio EPS growth 2025/2026F, P/E | 23.0% and 17.9%; 9.5x and 7.9x | Diversified export base; 4M25 trade surplus USD3.8bn | VERIFIED | https://www.vietnamholding.com/media/tcpljtyj/vnh-investor-report-april-2025.pdf |

## 4. Table C - Fund track record

Windows are as the house reports them. VOF and VEF publish cumulative returns; VNH publishes CAGRs. Discount ranges are point observations or documented ranges, not full histories.

| id | fund | window | fund return | VN-Index return | discount range | label | url |
|---|---|---|---|---|---|---|---|
| C1 | VOF (VinaCapital) | 5 years to Oct 2026 | -10.0% cumulative, USD | +16.0% | -17.8% now; -20.6% average FY2026 | VERIFIED | https://vof.vinacapital.com/wp-content/uploads/documents/VOF-Monthly_2026-10-final.pdf |
| C2 | VOF | Since Dec 2003 | +823.9% cumulative, USD | +975.0% | -20.6% average FY2026 | VERIFIED | https://vof.vinacapital.com/wp-content/uploads/documents/VOF-Monthly_2026-10-final.pdf |
| C3 | VOF | 10 years to Oct 2026 | +115.2% cumulative, USD | +170.2% | -17.8% now | VERIFIED | https://vof.vinacapital.com/wp-content/uploads/documents/VOF-Monthly_2026-10-final.pdf |
| C4 | VEF (Dragon Capital) | 10 years to Dec 2025 | +192.9% cumulative, USD | +221.0% | Open-ended UCITS, no discount | VERIFIED | https://cdn.dragoncapital.com/media/2026/01/14102621/VEF_MR_20251231.pdf |
| C5 | VEF | 5 years to Dec 2025 | +55.0% cumulative, USD | +53.8% | Open-ended UCITS | VERIFIED | https://cdn.dragoncapital.com/media/2026/01/14102621/VEF_MR_20251231.pdf |
| C6 | VEIL (Dragon Capital) | FY2025 | +24.5% NAV, +36.1% share price, USD | +38.8% | Target below 10%; tenders at NAV less 3% | VERIFIED | https://veilrproduction.blob.core.windows.net/documents/Annual%20Report/VEIL%20AR%202025.pdf |
| C7 | VEIL | 3 years to Aug 2012 | -27.68% cumulative, USD | -30.86% | 13.7% against a 27.6% peer average | VERIFIED | https://veilrproduction.blob.core.windows.net/documents/20120914-Circular-to-Shareholders-Replacement.pdf |
| C8 | VEIL | FY2015 | +5.6% NAV, USD | +6.1% total return | 16.7% at year-end | VERIFIED | https://veilrproduction.blob.core.windows.net/documents/VEIL_AR_2015.pdf |
| C9 | VNH (Dynam Capital) | 10-year CAGR to Sep 2026 | +5.4% a year, USD | +8.6% | -10.6% now | VERIFIED | https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf |
| C10 | VNH | 15-year CAGR to Sep 2026 | +10.2% a year, USD | +8.7% | -10.6% now | VERIFIED | https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf |
| C11 | VNH | 3-year CAGR to Sep 2026 | +4.2% a year, USD | +12.8% | -10.6% now | VERIFIED | https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf |
| C12 | VNH | FY2022 | -4.36% NAV, USD | -16.5% | 25% peak in 2021, 12.3% by Sep 2022 | VERIFIED | https://www.vietnamholding.com/media/zpkaned5/vnh-report-2022-final-for-web.pdf |
| C13 | VOF | FY2013 | +17.6% NAV, USD | +13.9% | 38.8% in Jun 2012 to 26.0% in Jun 2013 | VERIFIED | https://vinacapital.com/wp-content/uploads/2022/07/201312-VOF-Annual-report-2013-06-Nov.pdf |

## 5. LESSONS

1. A discount is a price for illiquidity, not a signal by itself. VOF bought 19.5% of its register at a 28.2% average discount and the discount still only closed once the 2013 rally arrived (A4), while VEIL's 2025-26 tenders at NAV less 3% moved it faster (A22). Rule: score discount management by capital returned at or near NAV, not by open-market buyback volume; treat buybacks above a 25% discount as NAV accretion, not as a re-rating catalyst.
2. Management letters written at the bottom say "not a crisis". VinaCapital's 10 October 2022 note (A13) was correct that the banks were solvent and wrong about the equity price, which was down 28.7% year-to-date by October. Rule: log a "not a crisis" note as a sentiment marker, then require forward P/E below 10x and positive EPS revisions before adding exposure.
3. Index concentration destroys benchmark-relative logic. Vingroup grew to about 30% of index cap and rose 711% in 2025 (B2, C6), so the index return stopped describing the average stock. Rule: run every Vietnam screen on an ex-Vingroup index and reject any long-only alpha claim that lacks ex-VIC attribution.
4. Foreign flow is exogenous and persistent. Net outflows were USD5.2bn in 2025 and about USD2bn year-to-date in 2026 (A19, A23). Rule: model foreign flow as a liquidity drain, never as a valuation signal; require domestic turnover to absorb it before adding risk.
5. Earnings beats do not lift prices in a rate-driven tape. Q3 2026 index profit rose 51.5% while the index fell 0.9% in the month (A24). Rule: gate momentum entries on the direction of the policy rate, not on EPS alone.
6. Small-cap specialists win over fifteen years and lose over three. VNH compounded 10.2% against 8.7% over 15 years, but 4.2% against 12.8% over three (C10, C11). Rule: size small-cap sleeves to a five-year-plus horizon or demand a discount above 15% on entry.
7. Tariff shocks mean-revert within a year when the export base is diversified. April 2025 saw a 17% intraday drop and an 8.4% monthly fall, then a +38.8% year (A20, C6). Rule: buy the second week after a tariff headline if the PMI holds above 48 and the trade balance stays positive; exit if the negotiation window closes without a deal.
8. The closed-end structure is itself a risk. VEIL faced a continuation vote with more than 20% against and answered it with three tenders (A22). Rule: before buying a Vietnam closed-end fund, check the next continuation or tender date and the board's discount target; avoid positions into a vote with a dissident register above 15%.

## 6. INSIGHTS (current drivers, 2025-2026)

1. Growth accelerated into 2026: 9M26 GDP +9.0% after +8.0% in 2025, with Q3 at about +10% (A23, B6). Rule: use quarterly GDP nowcasts to time cyclical adds in banks and materials, not to justify index beta.
2. Earnings are booming but concentrated: Q1 2026 index profit +51% and Q3 +51.5%, or +22.3% excluding Vingroup (B11, A23). Rule: require an ex-Vingroup earnings bridge in every thesis.
3. Valuation is cheap against history and peers: 11.8x trailing, 13x forward, 10x ex-Vingroup (B1, B11). Rule: set a hard entry band of 9-12x forward for the ex-Vingroup basket.
4. The policy pivot started on 19 October 2026, when the SBV ordered lending-rate cuts of 1.5-2pp and deposit rates eased about 0.4pp (A24). Rule: treat the first rate cut as a signal for rate-sensitive sectors and a warning for bank net interest margins.
5. Inflation is the constraint: headline 5.1% and an average of 4.6% in 2026, with the war contributing about 3pp (B7). Rule: cap exposure when headline CPI is above 5% and the SBV is still buying dollars.
6. Foreign selling has been relentless, but the December 2025 inflow of USD90.5mn marked a possible turn ahead of FTSE inclusion (B13). Rule: confirm with two consecutive months of net inflow before treating it as a regime change.
7. Discounts remain wide where the asset base is illiquid: VOF at -17.8% against VNH at -10.6% and VEIL's sub-10% target (C1, C9, A22). Rule: prefer vehicles whose discount is narrowing on real capital returns, and haircut NAVs with unlisted exposure.

## 7. FORESIGHTS (2026-2028)

1. VinaCapital expects 8% GDP growth in 2027 (12 October 2026) on fiscal support and infrastructure toward 10% of GDP (B4, B5). What would prove it wrong: Q1 2027 growth below 7%, or public investment disbursement below 70% of plan by June 2027.
2. VinaCapital expects about 8% GDP growth for 2026 (12 October 2026), having started the year at 7% in June (B3, B6). What would prove it wrong: Q4 2026 growth below 7.5%, or exports turning negative year-on-year in December.
3. Dragon Capital expects 9.3% GDP growth in 2026 and CPI at 4.6% (31 October 2026) (B9, B10). What would prove it wrong: Q4 growth below 8.5%, or CPI above 5% for two more months.
4. Dragon expects CPI below 4% in the first half of 2027 if Brent holds near USD92 (B12). What would prove it wrong: Brent above USD110, or core inflation back above 2.5% on a three-month annualised basis.
5. Dragon calls the risk-reward attractive into 2027 at a trailing 11.8x (B11, A24). What would prove it wrong: the multiple staying below 10x while 2027 EPS revisions turn negative.
6. Dynam expects 21.9% EPS growth in 2026 and 18.0% in 2027, at 10.0x falling to 8.3x (B14, B15). What would prove it wrong: a consensus 2027 EPS cut of more than 5%, or a third year of NAV underperformance against the all-share index.
7. Dynam flags a very strong El Nino through 2026-27, with about 350,000 hectares of winter-spring rice at risk and a potential 4,256 MW power shortfall by 2027 (B16). What would prove it wrong: rainfall normalising by February 2027, or more than 3 GW of new generation commissioned.
8. VinaCapital and Dragon both expect the FTSE reclassification to pull foreign capital back (B13, A23). What would prove it wrong: net foreign outflows continuing for two quarters after inclusion, or index-tracking inflows below USD1bn in the first six months.

## 8. Chart-ready data

[FENCE]csv
fund,window,as_of,fund_pct,index_pct,source
VOF,5Y,2026-10,-10.0,16.0,S23
VOF,10Y,2026-10,115.2,170.2,S23
VOF,since_2003-12,2026-10,823.9,975.0,S23
VEF,5Y,2025-12,55.0,53.8,S26
VEF,10Y,2025-12,192.9,221.0,S26
VEIL,FY2025,2025-12,24.5,38.8,S25
VEIL,3Y,2012-08,-27.68,-30.86,S3
VNH,3Y_CAGR,2026-09,4.2,12.8,S27
VNH,10Y_CAGR,2026-09,5.4,8.6,S27
VNH,15Y_CAGR,2026-09,10.2,8.7,S27
[FENCE]

[FENCE]csv
fund,date_or_period,discount_pct,note,source
VOF,2012-06-30,38.8,fiscal year end,S2
VOF,2013-06-30,26.0,after 51.2mn share buyback,S2
VOF,2025-07_to_2026-06,20.6,average FY2026,S30
VOF,2026-10-31,17.8,current,S23
VEIL,2012-08-31,13.7,peer average 27.6,S3
VEIL,2015-12-31,16.7,year end,S29
VEIL,2025-12-31,10.0,target ceiling,S25
VNH,2021-09-30,25.0,peak before tender,S7
VNH,2022-09-29,12.3,after tender and buybacks,S7
VNH,2026-09-30,10.6,current,S27
[FENCE]

[FENCE]csv
house,as_of,metric,value,unit,source
VinaCapital,2026-06-02,GDP_2026,7.0,pct,S20
VinaCapital,2026-10-12,GDP_2026,8.0,pct,S21
VinaCapital,2026-10-12,GDP_2027,8.0,pct,S21
Dragon,2026-10-31,GDP_2026F,9.3,pct,S24
Dragon,2026-10-31,CPI_2026F,4.6,pct,S24
VinaCapital,2026-11-10,CPI_2026_avg,4.6,pct,S22
Dynam,2026-09-30,EPS_2026,21.9,pct,S27
Dynam,2026-09-30,EPS_2027,18.0,pct,S27
[FENCE]

## 9. Where sources agree and conflict

Agreement: all three houses describe 2026 earnings as exceptional (Dragon +51.5%, VinaCapital +51% in Q1), all three call the ex-Vingroup market cheap, and all three treat foreign selling as the main external constraint. They also agree that discount control is now a board-level commitment rather than a courtesy.

Conflict, GDP: Dragon forecasts 9.3% for 2026 while VinaCapital was at 7% in June and about 8% by October (B3, B6, B9). The gap is a timing difference - VinaCapital revised up as high-tech exports surprised - and it matters because Dragon's 9.3% sits above the government's own target.

Conflict, tone: VinaCapital and Dragon are constructive on 2027 (8% GDP; attractive risk-reward), while Dynam's numbers are the weakest of the three (3-year CAGR 4.2% against 12.8%) despite a similar valuation argument (C11). The likely cause is portfolio construction - Dynam is underweight the Vingroup complex that drove the index - which is itself the lesson about benchmark concentration.

Conflict, discounts: VOF trades at -17.8% with a -20.6% fiscal-year average while VEIL targets below 10% and VNH sits at -10.6% (C1, C9, A22). The VOF gap is consistent with its unlisted and private-equity exposure, so the two numbers are not directly comparable.

## 10. Sources

All accessed 2026-11-28.

1. S1 - VOF Annual Report 2008, VinaCapital Vietnam Opportunity Fund, https://vinacapital.com/wp-content/uploads/2022/07/200812-VOF.2008.annual.report.pdf, FY to 30 Jun 2008.
2. S2 - VOF Annual Report 2013, VinaCapital Vietnam Opportunity Fund, https://vinacapital.com/wp-content/uploads/2022/07/201312-VOF-Annual-report-2013-06-Nov.pdf, 6 Nov 2013.
3. S3 - Circular to Shareholders (replacement), Vietnam Enterprise Investments Limited, https://veilrproduction.blob.core.windows.net/documents/20120914-Circular-to-Shareholders-Replacement.pdf, 11 Sep 2012.
4. S4 - Note to Investors Regarding Current Market Developments, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/10/Note-to-Investors-10102022.pdf, 10 Oct 2022.
5. S5 - VOF Monthly Report October 2022, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/11/20221030-VOF-Monthly_October-2022.pdf, 30 Oct 2022.
6. S6 - Vietnam Monthly Report November 2022, Dragon Capital, https://cdn.dragoncapital.com/media/2023/02/13115632/MR_VEF_202211.pdf, 30 Nov 2022.
7. S7 - VietNam Holding Annual Report 2022, https://www.vietnamholding.com/media/zpkaned5/vnh-report-2022-final-for-web.pdf, 30 Sep 2022.
8. S8 - COVID's Economic Impact on Vietnam, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/08/COVIDs-Economic-Impact-on-Vietnam-06-APRIL-2020.pdf, 6 Apr 2020.
9. S9 - Vietnam Monthly Report April 2020, Dragon Capital, https://cdn.dragoncapital.com/media/2020/04/13115935/MR_VEF_202004.pdf, 30 Apr 2020.
10. S10 - Vietnam's Covert Stock Market Rally is Set to Continue in 2021, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/08/Vietnams-Covert-Stock-Market-Rally-is-Set-to-Continue-in-2021.pdf, 8 Dec 2020.
11. S11 - VOF Monthly Report December 2021, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/07/202112-VOF-Monthly_December-2021.pdf, 31 Dec 2021.
12. S12 - Vietnam Monthly Report December 2021, Dragon Capital, https://cdn.dragoncapital.com/media/2022/03/13115747/MR_VEF_202112.pdf, 31 Dec 2021.
13. S13 - Looking ahead at 2024, VinaCapital, https://vof.vinacapital.com/insights/article/looking-ahead-at-2024/, 9 Jan 2024.
14. S14 - Vietnam Monthly Report December 2023, Dragon Capital, https://cdn.dragoncapital.com/media/2024/01/13115104/MR_VEF_202312.pdf, 31 Dec 2023.
15. S15 - VESAF Quarterly Update December 2018, VinaCapital, https://vinacapital.com/wp-content/uploads/2022/07/20201105-quarterly-update-vesaf-dec-2018.pdf, 31 Dec 2018.
16. S16 - VOF Monthly Report April 2025, VinaCapital, https://wm.vinacapital.com/wp-content/uploads/2025/05/20250430VOF-Monthly_2025-04_final.pdf, 30 Apr 2025.
17. S17 - Monthly Macroeconomic Summary April 2025, VinaCapital, https://vinacapital.com/wp-content/uploads/2025/05/20250508-Monthly-Macro-Summary-April-2025.pdf, 8 May 2025.
18. S18 - Vietnam Update April 2025, Dragon Capital, https://cdn.dragoncapital.com/media/2025/05/13114905/VEF_April_2025_Update.pdf, 30 Apr 2025.
19. S19 - VNH Investor Report April 2025, VietNam Holding, https://www.vietnamholding.com/media/tcpljtyj/vnh-investor-report-april-2025.pdf, 30 Apr 2025.
20. S20 - Priced for Crisis, Primed for Growth, VinaCapital, https://vof.vinacapital.com/insights/article/vietnam-bifurcated-stock-market-primed-for-growth/, 2 Jun 2026.
21. S21 - Vietnam Macroeconomic Commentary: September 2026, VinaCapital, https://vof.vinacapital.com/insights/macro-report/vietnam-macroeconomic-commentary-sept-2026/, 12 Oct 2026.
22. S22 - Vietnam Macroeconomic Commentary: October 2026, VinaCapital, https://wm.vinacapital.com/wp-content/uploads/2026/11/20261110_VinaCapital_Monthly_Macro_Commentary_October_2026.pdf, 10 Nov 2026.
23. S23 - VOF Monthly Report October 2026, VinaCapital, https://vof.vinacapital.com/wp-content/uploads/documents/VOF-Monthly_2026-10-final.pdf, 12 Nov 2026.
24. S24 - Vietnam Update October 2026, Dragon Capital, https://cdn.dragoncapital.com/media/2026/11/16045236/VU_MR_202610.pdf, November 2026 issue.
25. S25 - VEIL Annual Report 2025, Vietnam Enterprise Investments Limited, https://veilrproduction.blob.core.windows.net/documents/Annual%20Report/VEIL%20AR%202025.pdf, FY2025, data to 28 Apr 2026.
26. S26 - VEF Monthly Report December 2025, Dragon Capital, https://cdn.dragoncapital.com/media/2026/01/14102621/VEF_MR_20251231.pdf, 31 Dec 2025.
27. S27 - VNH Investor Report September 2026, VietNam Holding, https://www.vietnamholding.com/media/siterlzr/vnh-investor-report-september-2026.pdf, 30 Sep 2026.
28. S28 - El Nino 2026-2027 Impact Assessment, Dynam Capital, https://www.vietnamholding.com/media/nsqbyd4k/el_nino_2026-27_vnh_impact_assessment.pdf, 22 Oct 2026.
29. S29 - VEIL Annual Report 2015, Vietnam Enterprise Investments Limited, https://veilrproduction.blob.core.windows.net/documents/VEIL_AR_2015.pdf, 4 May 2016.
30. S30 - VOF Annual Results FY2026 presentation, VinaCapital, https://vof.vinacapital.com/wp-content/uploads/documents/VOF-FY2026-Annual-Results-IMC-Webinar.pdf, 27 Oct 2026.
'''

PART2 = PART2.replace("[FENCE]", FENCE)
with open(OUT, "a", encoding="utf-8") as f:
    f.write(PART2)
print("total bytes", os.path.getsize(OUT))
