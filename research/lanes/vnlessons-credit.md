# Vietnam credit, banking and crisis history

**Lane:** credit (FiinRatings/FiinGroup, corporate bonds, banking, crisis data). **Prepared:** 28 Nov 2026 (UTC+7). **Scope:** lessons 2007-2026, current drivers 2025-2026, outlook 2026-2028, each with a rule for an AI-agent fundamental-alpha strategy.

## 1. Method and evidence limits

Read in full: FiinRatings' 2026 banking outlook (22 pages), its 1H2026 banking update, its 2026 corporate bond outlook, its 21 April 2026 market commentary, the 148-page Vietnam C-Bond Forum 2026 deck, FiinGroup's December 2025 bond report page, VIS Rating's 2H2026 residential real-estate outlook, OpenBDS's 27 November 2026 drawdown note, and Capital Times' 28 November 2026 note on Moody's.

Weaker evidence, flagged in the tables:

- There is no single public annual table of SBV policy rates. Year-end refinancing-rate values for 2007-2018 are reconstructed from BIDV's rate chart and SBV decision dates; treat that column as PARTIAL.
- Credit growth for 2008-2023 uses a broker compilation of SBV data (NHSV); 2024-2025 uses FiinRatings. Differences of 0.1-1.0 percentage points versus SBV's own releases are normal.
- VSDC account counts before 2020 were not found in one consistent table. The account column starts in 2020.
- Market P/E is available only at scattered dates because vendors rebase earnings. The column is a set of dated observations, not a continuous series.
- FiinRatings' complete monthly bond reports for 2022-2024 were not all retrievable as PDFs. Default values come from the April 2023 report, the July 2024 default study and the 2026 forum deck.
- The 2026 drawdown is ongoing. Its trough may move after 27 November 2026.
- Pre-2018 sovereign rating actions were not reconstructed from agency releases; Table E starts in 2018. A complete 2023-2025 and 2027 corporate bond maturity ladder was not found in one consistent, dated table. Verified maturities are the 2025 remainder (VND 106.5 trn in July 2025), the 2026 total (VND 324.1 trn) and Q4 2026 (VND 93 trn).
- Broker index targets belong to the brokers lane and are excluded here.

Definitions: headline NPL is FiinRatings' 30-bank sample, excluding banks under special control. Broad NPL is the IMF measure including SCB and other special-control banks. VN-Index levels are closing prices unless marked intraday. A forecast is a claim about what the institution expects, not an outcome.

## 2. Tables

### Table A - Crisis episodes

| ID | Episode | Peak (date, level) | Trough (date, level) | Drawdown | Months to trough | Months to regain peak | Trigger | Policy response | Label | URL (publish date) |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 2007-09 global crisis | 12 Mar 2007, 1,170.67 | 24 Feb 2009, 235.50 | -79.9% | 23.4 | 132 (22 Mar 2018) | Global financial crisis; SBV tightening, refinancing rate to 15% in mid-2008; margin and liquidity squeeze | Refinancing rate cut to 7% by early 2009; interest-rate subsidy and stimulus | VERIFIED levels; PARTIAL policy | [S21](https://cafef.vn/cach-day-tron-11-nam-vnindex-lap-dinh-lich-su-1170-diem-20180311220200119.chn) 11 Mar 2018; [S22](https://vnexpress.net/7-diem-nhan-chung-khoan-2009-2702897.html) 2009; [S43](https://baochinhphu.vn/dau-moc-lich-su-khi-chung-khoan-lap-ky-luc-moi-102236293.htm) 23 Mar 2018 |
| A2 | 2011-12 inflation and property bust | 9 Feb 2011, 522.59 | 30 Dec 2011, 351.55 | -32.7% | 10.7 | about 24-30 (2013 high 533; exact date NOT FOUND) | CPI averaged 18.58%, refinancing rate 15%, credit growth 10.9%, real-estate bust, weak banks | Resolution 11/2011 tightened policy; rate cuts from 2012; VAMC created 2013 | VERIFIED levels; PARTIAL regain | [S23](https://jelb.hvnh.edu.vn/index.php/jelb/article/view/5226) 2012; [S17](https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2019/07/bao-cao-tinh-hinh-kinh-te-xa-hoi-nam-2015/) 2015; [S57](https://nhsv.vn/uploadfile/source/Chi%E1%BA%BFn%20l%C6%B0%E1%BB%A3c%20%C4%91%E1%BA%A7u%20t%C6%B0/Macro%20Investment%20strategy%203Q2024.pdf) 2024; [S20](https://aristock.vn/vi-mo/vn-refi-rate) accessed 28 Nov 2026 |
| A3 | 2018 trade-war de-rating | 9 Apr 2018, 1,204.33 | 3 Jan 2019, 878.22 | -27.1% | 8.8 | 35.7 (1 Apr 2021) | Fed hikes, US-China trade war, margin and derivatives unwind | Refinancing rate held at 6.25%; credit quotas; no crisis facility | VERIFIED | [S43](https://baochinhphu.vn/dau-moc-lich-su-khi-chung-khoan-lap-ky-luc-moi-102236293.htm) 23 Mar 2018; [S67](https://www.aseansc.com.vn/ban-tin-ngay-09-04-2018-vn-index-437-diem-1-20433/) 9 Apr 2018; [S44](https://www.vietnamplus.vn/dong-tien-lon-ho-tro-vn-index-thiet-lap-dinh-lich-su-vuot-1200-diem-post703667.vnp) 1 Apr 2021 |
| A4 | 2020 Covid crash | 22 Jan 2020, 991.46 | 24 Mar 2020, 659.21 | -33.5% | 2.1 | 10.1 (24 Nov 2020) | Covid-19 lockdowns and global risk-off | Refinancing rate 5.0% to 4.0%; credit support package; debt forbearance | VERIFIED levels; PARTIAL policy | [S65](https://countryeconomy.com/stock-exchange/vietnam?dr=2020-01) Jan 2020; [S66](https://countryeconomy.com/stock-exchange/vietnam?dr=2020-03) Mar 2020; [S45](https://baomoi.com/khoi-ngoai-mua-rong-5-phien-lien-tiep-vn-index-tien-sat-1-000-diem-c37130641.epi) 24 Nov 2020 |
| A5 | 2022 bond and property credit shock | 6 Jan 2022, 1,528.57 | 15 Nov 2022, 911.90 | -40.3% | 10.3 | 42.6 (25 Jul 2025) | Van Thinh Phat [Vạn Thịnh Phát] and Tan Hoang Minh [Tân Hoàng Minh] bond fraud, SCB deposit run, Fed hikes, SBV tightening | Decree 65/2022 tightened private placements; Decree 08/2023 allowed extensions; refinancing rate 6.0% to 4.5% | VERIFIED levels; PARTIAL policy | [S69](https://www.nso.gov.vn/wp-content/uploads/2025/03/Sach-dong-thai-va-thuc-trang-KTXH-2021-2023-1.pdf) 2025; [S42](https://www.dnse.com.vn/senses/tin-tuc/tien-do-manh-vao-thi-truong-vn-index-vuot-dinh-lich-su-35100057) 25 Jul 2025; [S10](https://www.reuters.com/world/asia-pacific/vietnam-tycoon-sentenced-death-12-billion-fraud-case-state-media-reports-2024-04-11/) 11 Apr 2024 |
| A6 | 2025 reciprocal-tariff shock | Mar 2025, 1,343 | 9 Apr 2025, 1,094.3 | -18.5% | 1.2 | 3.7 (late Jun 2025) | US 46% reciprocal tariff announced 2 Apr 2025 | 90-day tariff pause; negotiations; SBV held the refinancing rate at 4.5% | VERIFIED levels; PARTIAL regain | [S46](https://en.sggp.org.vn/vn-index-hits-new-2025-peak-post118011.html) 2025; [S25](https://www.vndirect.com.vn/en/vietnam-daily-market-recap-april-9-2025-acb-agm/) 9 Apr 2025; [S55](https://www.vietcap.com.vn/en/research-center/market-recap-april-2025-vni-retreats-as-reciprocal-tariff-hits-investor-sentiment) May 2025 |
| A7 | 2026 Section 301 drawdown | 18 May 2026, 1,927.94 | 26 Nov 2026, 1,629.68 | -15.5% | 6.3 | Not regained; 27 Nov close 1,653.90 | USTR proposal of up to 35% Section 301 tariff on 25 Nov 2026; rising rates; foreign selling; VIC index concentration | Government trade-balance resolution 21 Nov 2026; refinancing rate held at 4.5% | VERIFIED levels; PARTIAL trigger | [S26](https://tuoitre.vn/chung-khoan-viet-bat-ngo-lap-dinh-giua-luc-chau-a-do-lua-20260518153857642.htm) 18 May 2026; [S68](https://www.sggp.org.vn/co-phieu-dau-khi-tang-manh-vn-index-thiet-lap-dinh-moi-post853232.html) 18 May 2026; [S27](https://openbds.com.vn/tai-chinh/thi-truong-co-phieu-lao-doc-chuyen-gi-dang-xay-ra-va-cach-doc-so-lieu) 27 Nov 2026; [S28](https://www.ustr.gov/about/policy-offices/press-office/press-releases/2026/november/ustr-makes-determinations-and-proposes-actions-14-section-301-investigations-relating-structural) 25 Nov 2026 |

Notes: A1 regain is the 22 March 2018 close above 1,170.67. A2 regain date is not verified; the 2013 high was 533. A6 peak month is from SGGP, exact session not found. A7 trough is the lowest close so far, not a confirmed cycle low.

### Table B - Macro series, 2007-2026

Refi is the SBV refinancing rate at year-end (%/year; 2008 and 2011 are peak-year values). CPI is the annual average (%). Credit is system credit growth (%). GDP is real growth (%); the 2011-2025 vintage is the one in S1, and later revisions differ by up to 0.4 pp. VNI is the year-end close. P/E is trailing market P/E at the stated date (x). CB is corporate bond issuance (VND trillion). Acct is VSDC securities accounts (million). Source codes map to the numbered Sources list, where each URL and publish date is given.

| ID | Year | Refi % | CPI % | Credit % | GDP % | VNI close | P/E x | CB VND trn | Acct m | Label | Sources |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B2007 | 2007 | 6.5 | 8.30 | NOT FOUND | 7.13 | 927.02 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S62 |
| B2008 | 2008 | 9.5 | 22.97 | 23.4 | 5.66 | 315.62 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S57, S62 |
| B2009 | 2009 | 7.0 | 6.88 | 37.5 | 5.40 | 494.77 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S57, S62 |
| B2010 | 2010 | 7.0 | 9.19 | 31.2 | 6.42 | 484.66 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S57, S62 |
| B2011 | 2011 | 15.0 | 18.58 | 10.9 | 6.24 | 351.55 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S57, S62 |
| B2012 | 2012 | 9.0 | 9.21 | 7.0 | 5.25 | 413.73 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S57, S62 |
| B2013 | 2013 | 7.0 | 6.60 | 12.5 | 5.42 | 504.63 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1 |
| B2014 | 2014 | 6.5 | 4.09 | 14.2 | 5.98 | 545.63 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1 |
| B2015 | 2015 | 6.5 | 0.63 | 17.3 | 6.68 | 579.03 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1 |
| B2016 | 2016 | 6.5 | 2.66 | 18.7 | 6.21 | 664.87 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1, S62 |
| B2017 | 2017 | 6.25 | 3.53 | 18.0 | 6.81 | 984.24 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1, S62 |
| B2018 | 2018 | 6.25 | 3.54 | 14.0 | 7.08 | 892.54 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1, S62 |
| B2019 | 2019 | 6.0 | 2.79 | 13.5 | 7.02 | 960.99 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S60, S57, S1, S62 |
| B2020 | 2020 | 4.0 | 3.23 | 12.1 | 2.91 | 1,103.87 | NOT FOUND | NOT FOUND | 2.77 | PARTIAL | S60, S57, S1, S62, S64 |
| B2021 | 2021 | 4.0 | 1.84 | 14.0 | 2.58 | 1,498.28 | NOT FOUND | 637.0 | 4.30 | PARTIAL | S60, S57, S1, S32, S56, S70 |
| B2022 | 2022 | 6.0 | 3.15 | 14.5 | 8.02 | 1,007.09 | NOT FOUND | 337.0 | 6.84 | PARTIAL | S58, S57, S1, S33, S69 |
| B2023 | 2023 | 4.5 | 3.25 | 13.5 | 5.05 | 1,129.93 | NOT FOUND | 334.1 | 7.25 | PARTIAL | S58, S57, S1, S61, S53 |
| B2024 | 2024 | 4.5 | 3.63 | 15.09 | 7.09 | 1,266.78 | 13.2 | 443.5 | 9.30 | PARTIAL | S1, S30, S34, S63, S71 |
| B2025 | 2025 | 4.5 | 3.31 | 19.01 | 8.02 | 1,784.49 | 14.7 | 644.3 | 11.19 | VERIFIED | S1, S3, S20, S29, S31, S40, S72 |
| B2026 | 2026 YTD | 4.5 | 4.39 H1 | 7.7 H1 | 9.0 9M | 1,653.90 on 27 Nov | 10.26 | 509.1 10M | 14.38 Oct | PARTIAL | S2, S9, S27, S47, S51, S53 |

Derived values: B2023 CB issuance is 2024 issuance divided by 1.327, from the 32.7% growth reported with the 2024 figure; label PARTIAL. B2025 P/E is the VCBF reading in October-November 2025, not 31 December. B2026 CPI is the first-half average; the October year-on-year print was 5.09%. B2026 credit is 7.7% in the first half of 2026 against a 15% full-year target. B2025 is verified against: S1 (13 Apr 2026), S3 (14 Jan 2026), S20 (accessed 28 Nov 2026), S29 (31 Dec 2025), S31 (Oct 2025), S40 (Jan 2026), S72 (Nov 2025). Refi column: S59 for 2007-2012, S58 for 2019-2023 step dates, S20 for the current level and later changes. GDP 2007-2010 is GSO's annual series; 2011-2025 is the S1 exhibit. VNI closes: S62 for 2007-2020, S70 for 2021, S69 for 2022, S63 for 2023-2024, S29 for 2025. Accounts: 9.30m at end-2024 (S71), 10.07m in May 2025 (S52), 11.19m in October 2025 (S31).

### Table C - Credit outlook 2026-2028

| ID | Who | Date | Metric | Figure | Label | URL |
|---|---|---|---|---|---|---|
| C1 | FiinRatings | 14 Jan 2026 | 2025 corporate bond issuance and 2026 supply | VND 644.3 trn (+35.5% YoY); 2026 supply to rise and credit quality to improve | VERIFIED | [S3](https://fiinratings.vn/en/news-fg/2026-outlook-for-vietnam-s-corporate-bond-market--more-positive-and-active--with-an-improving-credit-quality-trend-id2663997.html) |
| C2 | FiinGroup | 30 Jan 2026 | 2026 corporate bond repayment obligations | About VND 324.1 trn including interest (+28.3% YoY) | VERIFIED | [S4](https://fiingroup.vn/en/news-fg/vietnam-corporate-bond-market-report-2025-id2681158.html) |
| C3 | FiinRatings | 13 Apr 2026 | 2026 bank credit growth and margins | Growth below 2025's about 19%; NIM 2.9% in FY2025 from 3.5% in 2024; NPL about 1.9% | VERIFIED | [S1](https://fiinratings.vn/Data/2026/Report/FiinRatings_Vietnam-Banking-2026-Outlook.pdf) |
| C4 | FiinRatings | 21 Apr 2026 | 2026 corporate bond issuance growth | Plus 20% to 30% | VERIFIED | [S5](https://fiinratings.vn/en/news-fg/vietnam-corporate-bond-market-progress-and-challenges-id2800953.html) |
| C5 | FiinRatings | 2 Apr 2026 | Default rate trend | 2023 13.8%, 2024 5.5%, 2025 2.8% | VERIFIED | [S6](https://fiinratings.vn/Data/pdf/FR/Event/Event-Presentations-Vietnam-C-Bond-Forum-2026.pdf) |
| C6 | FiinRatings | 9 Oct 2026 | 1H2026 credit, NPL and liquidity | Credit +7.7% YTD to VND 20.03 quadrillion; NPL 1.9%; LLR coverage about 80%; NIM 2.8% | VERIFIED | [S2](https://fiinratings.vn/en/news-fg/vietnam-banking-sector-spotlight-1h2026-update-credit-growth-accelerates-as-liquidity-pressures-mount-id2940024.html) |
| C7 | VIS Rating | 6 Oct 2026 | Residential real-estate credit quality, 2H2026 | Weakens; developer leverage highest since 2022 | VERIFIED | [S7](https://cms.visrating.com/research/residential-real-estate-sector-2h2026-outlook.365.html) |
| C8 | S&I Ratings | Oct 2026 | Q3 2026 issuance and Q4 maturities | Q3 VND 179.4 trn (-26% QoQ); 9M VND 464.1 trn (+6.7% YoY); Q4 maturities about VND 93 trn, nearly half real estate | VERIFIED | [S8](https://sniratings.com.vn/en/corporate-bonds/3q2026-corporate-bond-bulletin/) |
| C9 | SBV | 12 Jan 2026 | 2026 credit growth target | 15%, from a 16% target for 2025; 2025 actual 19.1% | VERIFIED | [S18](https://vietnamnews.vn/economy/1763602/credit-growth-plans-at-15-in-2026-focusing-on-macroeconomic-stability.html); [S19](https://www.reuters.com/world/asia-pacific/vietnam-central-bank-cuts-credit-growth-target-15-after-warnings-asset-bubbles-2026-01-12/) |
| C10 | Moody's | 27 Nov 2026 | Sovereign rating and debt path | Ba1 from Ba2, stable; government debt about 30% of GDP in 2026 to about 35% by 2030 | PARTIAL (Moody's action reported by Capital Times) | [S39](https://capitaltimes.asia/markets/bonds/moodys-upgrades-vietnam-ba1-one-notch-investment-grade/) |
| C11 | Fitch | 20 Jun 2025 | Sovereign rating | BB+ stable, affirmed | VERIFIED | [S38](https://assets.fitchratings.com/downloadFile?reportType=doddFrank&sfReport=false&slug=sovereigns%2Ffitch-affirms-vietnam-at-bb-outlook-stable-20-06-2025) |

### Table D - Bank and bond stress indicators, 2022-2026

| ID | Year | Indicator | Figure and date | Label | URL |
|---|---|---|---|---|---|
| D1 | 2022 | SCB and Van Thinh Phat [Vạn Thịnh Phát] | SBV took control of SCB in October 2022; the fraud was VND 304 trn (12.5 bn USD); more than VND 1,000 trn was disbursed to the VTP group, 93% of SCB loans | VERIFIED | [S10](https://www.reuters.com/world/asia-pacific/vietnam-tycoon-sentenced-death-12-billion-fraud-case-state-media-reports-2024-04-11/) 11 Apr 2024; [S14](https://www.elibrary.imf.org/view/journals/002/2025/283/article-A001-en.xml) 2025; [S76](https://media.chinhphu.vn/toa-tuyen-tu-hinh-bi-cao-truong-my-lan-102240411172004704.htm) 11 Apr 2024 |
| D2 | 2022 | VTP affiliate bond debt | VND 52.4 trn across affiliated issuers, more than 30% overdue | VERIFIED | [S11](https://vietnamnews.vn/economy/1654892/van-thinh-phat-group-affiliated-companies-accumulate-over-2b-in-bond-debt.html) 2024 |
| D3 | 2022 | Broad NPL | 2.3% at end-2022, including special-control banks | VERIFIED | [S14](https://www.elibrary.imf.org/view/journals/002/2025/283/article-A001-en.xml) 2025 |
| D4 | 2023 | Broad NPL peak | 5.9% in September 2023; the Vietcap system series was 4.5% for 2023 | VERIFIED | [S14](https://www.elibrary.imf.org/view/journals/002/2025/283/article-A001-en.xml) 2025; [S15](https://www.vietcap.com.vn/api/cms-api/uploads/froala/files/VAD%202025%20-Master%20Class%20Banking.pdf) 2025 |
| D5 | 2023 | Bond late payments | VND 128 trn by May 2023, 16.3% of outstanding non-bank bonds | VERIFIED | [S77](https://fiinratings.vn/upload/docs/fiinratings-monthly-report-april-2023.pdf) Apr 2023 |
| D6 | 2024 | Bond late payments | VND 145 trn in the first five months, 14.1% of outstanding and 25.8% of issuers | VERIFIED | [S74](https://fiinratings.vn/upload/docs/FiinRatings_Report%20on%20Yield%20Curve%20and%20Historical%20Default%20by%20Domestic%20Rating%20Scale_Vietnam%20Corporate%20Bonds_Jul%202024_EN%20version.pdf) Jul 2024 |
| D7 | 2025 | NPL and coverage | 1.9% headline for 30 banks; 5.3% broad in March 2025; LLR coverage about 80% | VERIFIED | [S1](https://fiinratings.vn/Data/2026/Report/FiinRatings_Vietnam-Banking-2026-Outlook.pdf) 13 Apr 2026; [S14](https://www.elibrary.imf.org/view/journals/002/2025/283/article-A001-en.xml) 2025; [S2](https://fiinratings.vn/en/news-fg/vietnam-banking-sector-spotlight-1h2026-update-credit-growth-accelerates-as-liquidity-pressures-mount-id2940024.html) 9 Oct 2026 |
| D8 | 2025 | Bond late payments | VND 72.2 trn, 5.2% of outstanding; real estate 67.8% of the total | VERIFIED | [S49](https://baomoi.com/72-2-nghin-ty-dong-trai-phieu-doanh-nghiep-cham-tra-trong-nam-2025-chu-yeu-nhom-bat-dong-san-c54343574.epi) Jan 2026 |
| D9 | 2025 | Novaland restructuring | VND 15,319 bn repaid, about 44% of the total; bonds down to VND 19,559 bn at 30 September 2025; the 24 inspected packages were VND 34,878 bn at 30 June 2023 | VERIFIED | [S12](https://baochinhphu.vn/novaland-thong-tin-viec-khac-phuc-sau-ket-luan-thanh-tra-da-tat-toan-hon-15000-ty-dong-trai-phieu-10225101721293721.htm) 17 Oct 2025; [S13](https://baodautu.vn/novaland-phan-hoi-thong-tin-vi-pham-trai-phieu-neu-trong-ket-luan-thanh-tra-d414890.html) 2025 |
| D10 | 2026 | Novaland debt mix | Bonds VND 22,069 bn at 30 September 2026, 30% of VND 61,900 bn total borrowings; bank loans 45% | VERIFIED | [S75](https://static1.vietstock.vn/edocs/23101/20261113_NVL_Bao_cao_cap_nhat_KQKD_Quy_3_Nam_2026.pdf) 13 Nov 2026 |
| D11 | 2026 | New bond delinquencies | 10 filings by 6 issuers across 8 bonds in Q3 2026; later filings in Q4 | VERIFIED | [S50](https://www.tcbs.com.vn/wp-content/uploads/2026/10/20261028_Vietnam_Bond_Market_Report_Q3_2026.pdf) 28 Oct 2026 |

### Table E - Sovereign rating actions, 2018-2026

| ID | Date | Agency | Action | Rating and outlook | Label | URL |
|---|---|---|---|---|---|---|
| E1 | 10 Aug 2018 | Moody's | Upgrade from B1 to Ba3 | Ba3, stable | VERIFIED | [S41](https://www.vietcombank.com.vn/upload/2018/09/10/Nguoi-Dan-Dau-3-2018.pdf) Sep 2018 |
| E2 | 26 May 2022 | S&P Global Ratings | Upgrade from BB to BB+ | BB+, stable | VERIFIED | [S36](https://fiingroup.vn/upload/docs/sp-vietnam-upgraded-bbb-improved-govemance-guaranteed-debt.pdf) 26 May 2022 |
| E3 | 6 Sep 2022 | Moody's | Upgrade from Ba3 to Ba2 | Ba2, stable | VERIFIED | [S35](https://mof.gov.vn/mof/press-release-2/mofucm243688) 6 Sep 2022 |
| E4 | 8 Dec 2023 | Fitch Ratings | Upgrade from BB to BB+ | BB+, stable | VERIFIED | [S37](https://en.vdb.gov.vn/news12241/fitch-upgrades-vietnam-to-bb-outlook-stable) Dec 2023 |
| E5 | 20 Jun 2025 | Fitch Ratings | Affirmation | BB+, stable | VERIFIED | [S38](https://assets.fitchratings.com/downloadFile?reportType=doddFrank&sfReport=false&slug=sovereigns%2Ffitch-affirms-vietnam-at-bb-outlook-stable-20-06-2025) 20 Jun 2025 |
| E6 | 27 Nov 2026 | Moody's | Upgrade from Ba2 to Ba1 | Ba1, stable | PARTIAL (reported by Capital Times) | [S39](https://capitaltimes.asia/markets/bonds/moodys-upgrades-vietnam-ba1-one-notch-investment-grade/) 28 Nov 2026 |

## 3. LESSONS

- A credit boom that outruns deposits ends in a property or bank accident, and the index pays for it. A1 (-79.9%), A2 (-32.7%) and A5 (-40.3%) all followed credit growth above 25% or a bond-market stop. B2009-B2010 show the peak (37.5% and 31.2%). Rule: when system credit growth exceeds 25% and the SBV is tightening, cut bank and property beta before the first default headline.
- The 2011 episode was an inflation-and-rates crisis, not a growth crisis. CPI averaged 18.58% and the refinancing rate 15% (A2, B2011). Rule: if CPI is above 15% and the refinancing rate is above 12%, hold cash and defensives; do not buy the first 10% rebound.
- External shocks hit Vietnam through margin and foreign flows, not earnings. A3 lost 27.1% in nine months on Fed hikes and the trade war while GDP grew 7.08% (B2018). Rule: when the Fed is hiking and foreign investors are net sellers for four straight weeks, cut margin-dependent small caps first.
- Liquidity shocks are recoverable; solvency shocks are not. Covid took the index down 33.5% in two months and it regained the peak in ten (A4). The 2022 bond/SCB shock took 40.3% and 42.6 months to regain (A5). Rule: buy index-level drawdowns when the trigger is exogenous and policy has room; wait for the default rate to peak when the trigger is domestic credit.
- Policy support compresses the drawdown but not the cause. The 2025 tariff shock was -18.5% and regained in about four months (A6), while the 2026 Section 301 proposal produced a slower six-month grind (A7). Rule: trade policy shocks with a hard stop and a time stop; do not average down while the final tariff rate is unknown.
- Headline NPL understates the problem. FiinRatings reports 1.9% for its 30-bank sample (C3, C6), while the IMF's broad measure including SCB peaked at 5.9% in September 2023 and was 5.3% in March 2025 (S14). Rule: trigger on loan-loss coverage and restructured loans, not the headline NPL; a coverage ratio near 80% is a warning, not comfort.
- Bond-market recovery is a bank Tier-2 story, not a broad corporate revival. Banks were 66% of 2025 issuance and real estate 23%, with 91.4% privately placed (C1). Rule: treat corporate bond issuance growth as a bank funding signal; demand a separate, issuer-level test before buying non-bank bond-heavy equities.
- Index concentration makes drawdowns look milder than the median stock's experience. VIC rose 736.5% in 2025 and contributed 280.6 of the index's 40.9% gain (S29). Rule: measure breadth and median-stock drawdown alongside VN-Index; cap single-name contribution in any long basket.
- Sovereign upgrades are tradeable events with a short half-life. S&P moved to BB+ in May 2022, Fitch to BB+ in December 2023, and Moody's from Ba3 in August 2018 to Ba2 in September 2022 and Ba1 in November 2026 (C10, C11, E1-E6, S35, S36, S37, S41). Rule: size up into a scheduled rating review when the fiscal trend is improving, and take profit within one to two quarters of the announcement.

## 4. INSIGHTS (current drivers, 2025-2026)

- The bank-led growth model is near its limit. Credit grew 19.01% in 2025 against a 16% target, pushing credit/GDP above 140%; the SBV cut the 2026 target to 15%, and credit was up 3.18% in Q1 2026 before reaching 7.7% by June (B2025, C9, [S54](https://en.vietnamplus.vn/bank-credit-supports-high-gdp-growth-in-q1-2026-post341106.vnp), C6). This is the first explicit slowdown signal since 2022.
- Asset quality is being managed through write-offs and loan growth, not organic recovery. NPL held at 1.9% while coverage fell to about 80%, the lowest in five years, and restructured loans were still about VND 74 trn in January 2025 (C3, C6, S16). The buffer is thinner than the headline suggests.
- The corporate bond market recovered in size but not in breadth. Outstanding bonds reached VND 1,413 trn, or 11.4% of GDP, still below the 18.3% peak of 2020-2021; 91.4% is private placement and tenors are short (C1, S6). Defaults fell to 2.8% in 2025 from 13.8% in 2023 (C5).
- The 2026 maturity wall is the main refinancing test. About VND 324.1 trn of principal and interest falls due, up 28.3%, because Decree 08 pushed 2023-2024 problem bonds into 2026 (C2, S49). Real estate is nearly half of Q4 maturities (C8).
- Issuance momentum has already faded. Ten-month 2026 issuance was VND 509.1 trn, up only 1.4% year-on-year, and Q3 fell 26% QoQ as coupon rates rose to 10% or more (C8, S9, [S48](https://theinvestor.vn/vietnam-corporate-bond-market-slows-as-interest-rates-rise-d20270.html)). FiinRatings' plus 20-30% forecast for 2026 is running well ahead of the data.
- Liquidity is tighter than the 4.5% refinancing rate implies. Credit grew 7.7% YTD by late June against 5.02% customer-funding growth in 1H2026, the credit-deposit gap widened to VND 1,673 trn, and the stable funding ratio fell to 95% (C6). Interbank overnight reached 8.45% at end-2025 (S29).
- The sovereign story improved sharply. Moody's moved Vietnam to Ba1 on 27 November 2026, putting all three major agencies one notch below investment grade, while Hanoi considers its first offshore bond since 2014 (C10). This supports bank capital and foreign flows but also raises expectations.
- Equity valuation has reset. The VN-Index closed at 1,653.90 on 27 November 2026, 14.2% below the 18 May peak and 7.3% below end-2025; trailing P/E was 10.26x against a five-year average of 13.47x (A7, B2026, S51). The de-rating is real, but earnings quality is the question.

## 5. FORESIGHTS (2026-2028 house views)

- FiinRatings (13 April 2026): 2026 credit growth will be lower than 2025's 19%, NIM will stay under pressure and asset-quality risk will rise. Figure: no numeric target; the report projects deceleration from about 19%, with NIM 2.9% in FY2025. What would prove it wrong: full-year credit above 17% with NPL below 2% and coverage above 90%.
- FiinRatings (21 April 2026): primary corporate bond issuance will grow 20-30% in 2026. Figure: plus 20% to 30%. What would prove it wrong: ten-month issuance is up only 1.4%; a full year below 10% falsifies the call.
- FiinGroup (30 January 2026): 2026 bond repayment obligations will reach about VND 324.1 trn including interest, up 28.3%. What would prove it wrong: early buybacks and rollovers cut actual maturities below VND 280 trn.
- FiinRatings (14 January 2026): the 2026 cohort will be higher quality because the amended Enterprise Law caps liabilities-to-equity below 5x and ratings become mandatory for retail placements. What would prove it wrong: speculative-grade share rises above 30% or the default rate exceeds 5%.
- VIS Rating (6 October 2026): residential real-estate credit quality will weaken in 2H2026 as leverage sits at its highest since 2022 and presales soften. What would prove it wrong: two consecutive quarters of presales growth above 20% and a 100 bp narrowing in developer bond spreads.
- Moody's (27 November 2026): Ba1 stable, with government debt rising from about 30% of GDP in 2026 to about 35% by 2030. What would prove it wrong: the fiscal deficit exceeds 5% of GDP or a bank NPL shock pushes contingent liabilities above 10% of GDP.
- SBV (12 January 2026): 2026 credit growth target of 15%. What would prove it wrong: actual growth above 17% after quota expansion, or below 12% if the property workout stalls.
- S&I Ratings (October 2026): about VND 93 trn of bonds mature in Q4 2026, nearly half real estate. What would prove it wrong: buybacks and successful extensions cut Q4 maturities below VND 70 trn.

## 6. Chart-ready data

Crisis episodes (levels are index points; months are decimal):

~~~csv
episode,peak_date,peak_level,trough_date,trough_level,drawdown_pct,months_to_trough,months_to_regain,source_id
2007-09,2007-03-12,1170.67,2009-02-24,235.50,-79.9,23.4,132,A1
2011-12,2011-02-09,522.59,2011-12-30,351.55,-32.7,10.7,,A2
2018,2018-04-09,1204.33,2019-01-03,878.22,-27.1,8.8,35.7,A3
2020-Covid,2020-01-22,991.46,2020-03-24,659.21,-33.5,2.1,10.1,A4
2022,2022-01-06,1528.57,2022-11-15,911.90,-40.3,10.3,42.6,A5
2025-tariff,2025-03-01,1343.00,2025-04-09,1094.30,-18.5,1.2,3.7,A6
2026-S301,2026-05-18,1927.94,2026-11-26,1629.68,-15.5,6.3,,A7
~~~

Macro series (percent except VNI in points and CB in VND trillion):

~~~csv
year,refi_pct,cpi_pct,credit_growth_pct,gdp_growth_pct,vni_close,cb_issuance_vnd_trn,source_id
2007,6.5,8.30,,7.13,927.02,,B2007
2008,9.5,22.97,23.4,5.66,315.62,,B2008
2009,7.0,6.88,37.5,5.40,494.77,,B2009
2010,7.0,9.19,31.2,6.42,484.66,,B2010
2011,15.0,18.58,10.9,6.24,351.55,,B2011
2012,9.0,9.21,7.0,5.25,413.73,,B2012
2013,7.0,6.60,12.5,5.42,504.63,,B2013
2014,6.5,4.09,14.2,5.98,545.63,,B2014
2015,6.5,0.63,17.3,6.68,579.03,,B2015
2016,6.5,2.66,18.7,6.21,664.87,,B2016
2017,6.25,3.53,18.0,6.81,984.24,,B2017
2018,6.25,3.54,14.0,7.08,892.54,,B2018
2019,6.0,2.79,13.5,7.02,960.99,,B2019
2020,4.0,3.23,12.1,2.91,1103.87,,B2020
2021,4.0,1.84,14.0,2.58,1498.28,637.0,B2021
2022,6.0,3.15,14.5,8.02,1007.09,337.0,B2022
2023,4.5,3.25,13.5,5.05,1129.93,334.1,B2023
2024,4.5,3.63,15.09,7.09,1266.78,443.5,B2024
2025,4.5,3.31,19.01,8.02,1784.49,644.3,B2025
2026,4.5,4.39,7.7,9.0,1653.90,509.1,B2026
~~~

Bond stress and market structure:

~~~csv
year,issuance_vnd_trn,default_rate_pct,late_payment_vnd_trn,outstanding_vnd_trn,source_id
2021,637.0,,,,S32
2022,337.0,,,1400.0,S73
2023,334.1,13.8,,,C5
2024,443.5,5.5,145.0,1276.0,S74;S79
2025,644.3,2.8,72.2,1413.0,S49
2026,509.1,,,1540.0,S8
~~~

Note: the 2024 late-payment figure is for the first five months, not the full year; the 2024 outstanding figure is FiinProX's year-end number (S79); the 2022 outstanding figure is the approximately VND 1.4 quadrillion reported by SHS (S73); the 2026 outstanding figure is S&I's end-Q3 estimate.

## 7. Where sources agree and conflict

Agreement:

- 2025 issuance was about VND 644 trn, up 35%: FiinRatings says 644.3 trn and +35.5%, FiinGroup says 644.1 trn and +35.4% (C1, C2).
- The market recovered in 2025 but remains below its 2020-2021 size relative to GDP: 11.4% versus 18.3% (C1).
- Default pressure eased sharply from 2023 to 2025: 13.8% to 2.8% (C5).
- Bank credit growth is slowing in 2026 and the SBV target is 15% (C9).
- All three agencies now put Vietnam one notch below investment grade after Moody's Ba1 move (C10, C11).

Conflicts:

- Outstanding bonds: FiinRatings says VND 1,413 trn (11.4% of GDP); FiinGroup says VND 1,383 trn (+10.9%). The 30 trn gap is about 2% and likely reflects public versus private placement coverage or year-end adjustment.
- Nine-month 2026 issuance: S&I says VND 464.1 trn, up 6.7% year-on-year; VBMA's compilation is VND 428.5 trn ([S78](https://saigonratings.com/en/unlocking-long-term-capital-flows-for-economic-growth-part-2/)); The Investor reports cumulative issuance 20% below 2025 ([S48](https://theinvestor.vn/vietnam-corporate-bond-market-slows-as-interest-rates-rise-d20270.html)). These cannot all describe the same universe. S&I appears to include all corporate issuance; VBMA excludes some categories; The Investor may be comparing a narrower segment.
- NPL: FiinRatings' 1.9% headline versus the IMF's 5.3% broad measure in March 2025. The gap is definitional, mainly SCB and other special-control banks, and it is the single most important number to reconcile before trusting bank book value.
- 2021 issuance base: the World Bank reports a VND 637 trn peak in 2021, while the 2022 MOF comparison (VND 337 trn, down 44.3%) implies a 2021 base of about VND 605 trn. The table uses 637 with a PARTIAL label; the gap is likely coverage of public versus private deals.
- 2026 issuance forecast: FiinRatings expects plus 20-30%, but ten-month actual is plus 1.4%. Either the forecast is early-cycle optimistic or Q4 would need a very large acceleration.
- 2022 peak and trough: 1,528.57 was the 6 January 2022 close, while 1,536.45 was the 10 January intraday high ([S24](https://www.vietnamplus.vn/cong-bo-10-su-kien-chung-khoan-noi-bat-trong-nam-2022/838315.vnp)). The closing low was 911.90 on 15 November 2022; 873.78 was an intraday low on 16 November, when the index closed at 942.90. Mixing intraday and closing levels overstates the drawdown (42-43% versus 40.3% on closes).
- 2025 trough: 1,094.3 close on 9 April; intraday levels differed, and the table uses the close.

## 8. Sources

Accessed 28 November 2026. All URLs are the pages or PDFs read.

1. S1 - Banking Sector: FY2025 recap and 2026 outlook. FiinRatings. https://fiinratings.vn/Data/2026/Report/FiinRatings_Vietnam-Banking-2026-Outlook.pdf. 13 Apr 2026.
2. S2 - Vietnam Banking Sector Spotlight, 1H2026 Update. FiinRatings. https://fiinratings.vn/en/news-fg/vietnam-banking-sector-spotlight-1h2026-update-credit-growth-accelerates-as-liquidity-pressures-mount-id2940024.html. 9 Oct 2026.
3. S3 - 2026 Outlook for Vietnam's Corporate Bond Market. FiinRatings. https://fiinratings.vn/en/news-fg/2026-outlook-for-vietnam-s-corporate-bond-market--more-positive-and-active--with-an-improving-credit-quality-trend-id2663997.html. 14 Jan 2026.
4. S4 - Vietnam Corporate Bond Market Report, December 2025. FiinGroup. https://fiingroup.vn/en/news-fg/vietnam-corporate-bond-market-report-2025-id2681158.html. 30 Jan 2026.
5. S5 - Vietnam Corporate Bond Market: Progress and Challenges. FiinRatings. https://fiinratings.vn/en/news-fg/vietnam-corporate-bond-market-progress-and-challenges-id2800953.html. 21 Apr 2026.
6. S6 - Vietnam C-Bond Forum 2026 presentation. FiinRatings and S&P Global Ratings. https://fiinratings.vn/Data/pdf/FR/Event/Event-Presentations-Vietnam-C-Bond-Forum-2026.pdf. 2 Apr 2026.
7. S7 - Residential Real Estate Sector, 2H2026 Outlook. VIS Rating. https://cms.visrating.com/research/residential-real-estate-sector-2h2026-outlook.365.html. 6 Oct 2026.
8. S8 - 3Q2026 Vietnam Corporate Bond Bulletin. S&I Ratings. https://sniratings.com.vn/en/corporate-bonds/3q2026-corporate-bond-bulletin/. Oct 2026.
9. S9 - Corporate bond issuance reaches 19.3 billion USD in 10M. VnEconomy. https://en.vneconomy.vn/corporate-bond-issuance-reaches-193b-in-10m.htm. 25 Nov 2026.
10. S10 - Vietnam tycoon sentenced to death in 12.5 billion USD fraud case. Reuters. https://www.reuters.com/world/asia-pacific/vietnam-tycoon-sentenced-death-12-billion-fraud-case-state-media-reports-2024-04-11/. 11 Apr 2024.
11. S11 - Van Thinh Phat affiliated companies accumulate over 2 billion USD in bond debt. Vietnam News. https://vietnamnews.vn/economy/1654892/van-thinh-phat-group-affiliated-companies-accumulate-over-2b-in-bond-debt.html. 2024.
12. S12 - Novaland has settled more than VND 15,000 bn of bonds. Baochinhphu. https://baochinhphu.vn/novaland-thong-tin-viec-khac-phuc-sau-ket-luan-thanh-tra-da-tat-toan-hon-15000-ty-dong-trai-phieu-10225101721293721.htm. 17 Oct 2025.
13. S13 - Novaland response on bond violations. Baodautu. https://baodautu.vn/novaland-phan-hoi-thong-tin-vi-pham-trai-phieu-neu-trong-ket-luan-thanh-tra-d414890.html. 2025.
14. S14 - Vietnam 2025 Article IV Consultation. IMF. https://www.elibrary.imf.org/view/journals/002/2025/283/article-A001-en.xml. 2025.
15. S15 - Banking sector master class, VAD 2025. Vietcap. https://www.vietcap.com.vn/api/cms-api/uploads/froala/files/VAD%202025%20-Master%20Class%20Banking.pdf. 2025.
16. S16 - OECD Economic Surveys: Viet Nam 2025. OECD. https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/06/oecd-economic-surveys-viet-nam-2025_f2511b78/fb37254b-en.pdf. Jun 2025.
17. S17 - Socio-economic report 2015, CPI annex. General Statistics Office. https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2019/07/bao-cao-tinh-hinh-kinh-te-xa-hoi-nam-2015/. 2015.
18. S18 - Credit growth plans at 15% in 2026. Vietnam News. https://vietnamnews.vn/economy/1763602/credit-growth-plans-at-15-in-2026-focusing-on-macroeconomic-stability.html. 12 Jan 2026.
19. S19 - Vietnam central bank cuts credit growth target to 15%. Reuters. https://www.reuters.com/world/asia-pacific/vietnam-central-bank-cuts-credit-growth-target-15-after-warnings-asset-bubbles-2026-01-12/. 12 Jan 2026.
20. S20 - Refinancing rate series. AriStock. https://aristock.vn/vi-mo/vn-refi-rate. Accessed 28 Nov 2026.
21. S21 - 11 years ago, VN-Index set its 1,170 peak. CafeF. https://cafef.vn/cach-day-tron-11-nam-vnindex-lap-dinh-lich-su-1170-diem-20180311220200119.chn. 11 Mar 2018.
22. S22 - Seven stock-market milestones of 2009. VnExpress. https://vnexpress.net/7-diem-nhan-chung-khoan-2009-2702897.html. 2009.
23. S23 - Factors affecting VN-Index in 2011 and the 2012 outlook. JELB. https://jelb.hvnh.edu.vn/index.php/jelb/article/view/5226. 2012.
24. S24 - Ten notable securities events of 2022. VietnamPlus. https://www.vietnamplus.vn/cong-bo-10-su-kien-chung-khoan-noi-bat-trong-nam-2022/838315.vnp. Dec 2022.
25. S25 - Vietnam daily market recap, 9 April 2025. VNDirect. https://www.vndirect.com.vn/en/vietnam-daily-market-recap-april-9-2025-acb-agm/. 9 Apr 2025.
26. S26 - Vietnam stocks unexpectedly set a record amid an Asian sell-off. Tuoi Tre. https://tuoitre.vn/chung-khoan-viet-bat-ngo-lap-dinh-giua-luc-chau-a-do-lua-20260518153857642.htm. 18 May 2026.
27. S27 - VN-Index 14.2% below its peak. OpenBDS. https://openbds.com.vn/tai-chinh/thi-truong-co-phieu-lao-doc-chuyen-gi-dang-xay-ra-va-cach-doc-so-lieu. 27 Nov 2026.
28. S28 - USTR determinations in 14 Section 301 investigations. USTR. https://www.ustr.gov/about/policy-offices/press-office/press-releases/2026/november/ustr-makes-determinations-and-proposes-actions-14-section-301-investigations-relating-structural. 25 Nov 2026.
29. S29 - Market Radar, 31 December 2025. Shinhan Securities. https://shinhansec.com.vn/uploads/report/Market_Rader_2025_12_31_EN.pdf. 31 Dec 2025.
30. S30 - 2025 investment themes. VNDirect. https://www.vndirect.com.vn/vndirect-resource/nextcom/attachment/2025-01-14/BCCL_2025.pdf. 14 Jan 2025.
31. S31 - VSDC member conference 2025. VSDC. https://vsdc.vn/vi/ad/189174. Oct 2025.
32. S32 - Vietnam bond market diagnostic. World Bank. https://documents1.worldbank.org/curated/en/099145408232417063/pdf/IDU1dc8e9b8a11b4714a291af17167d8f89b52a5.pdf. 2023.
33. S33 - Outstanding corporate bonds reach VND 1.1 quadrillion. VietnamNet. https://vietnamnet.vn/en/outstanding-corporate-bonds-reach-vnd1-1-quadrillion-report-2150530.html. 2023.
34. S34 - Corporate bond issuance in 2024 surpassed 17.47 billion USD. VnEconomy. https://en.vneconomy.vn/corporate-bond-issuance-in-2024-surpassed-17-47-billion.htm. Jan 2025.
35. S35 - Moody's upgrades Vietnam to Ba2. Ministry of Finance. https://mof.gov.vn/mof/press-release-2/mofucm243688. 6 Sep 2022.
36. S36 - Vietnam upgraded to BB+/B. S&P Global Ratings. https://fiingroup.vn/upload/docs/sp-vietnam-upgraded-bbb-improved-govemance-guaranteed-debt.pdf. 26 May 2022.
37. S37 - Fitch upgrades Vietnam to BB+, outlook stable. Vietnam Development Bank. https://en.vdb.gov.vn/news12241/fitch-upgrades-vietnam-to-bb-outlook-stable. Dec 2023.
38. S38 - Fitch affirms Vietnam at BB+, outlook stable. Fitch Ratings. https://assets.fitchratings.com/downloadFile?reportType=doddFrank&sfReport=false&slug=sovereigns%2Ffitch-affirms-vietnam-at-bb-outlook-stable-20-06-2025. 20 Jun 2025.
39. S39 - Moody's lifts Vietnam to Ba1, one notch from investment grade. Capital Times. https://capitaltimes.asia/markets/bonds/moodys-upgrades-vietnam-ba1-one-notch-investment-grade/. 28 Nov 2026.
40. S40 - CPI, gold and USD price indices, December and 2025. General Statistics Office. https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2026/01/chi-so-gia-tieu-dung-chi-so-gia-vang-va-chi-so-gia-do-la-my-thang-muoi-hai-quy-iv-va-nam-2025/. Jan 2026.
41. S41 - Moody's raises Vietnam from B1 to Ba3. Vietcombank newsletter. https://www.vietcombank.com.vn/upload/2018/09/10/Nguoi-Dan-Dau-3-2018.pdf. Sep 2018.
42. S42 - VN-Index surpasses its historical peak. DNSE. https://www.dnse.com.vn/senses/tin-tuc/tien-do-manh-vao-thi-truong-vn-index-vuot-dinh-lich-su-35100057. 25 Jul 2025.
43. S43 - Historic milestone as the market sets a new record. Baochinhphu. https://baochinhphu.vn/dau-moc-lich-su-khi-chung-khoan-lap-ky-luc-moi-102236293.htm. 23 Mar 2018.
44. S44 - Large flows push VN-Index above 1,200. VietnamPlus. https://www.vietnamplus.vn/dong-tien-lon-ho-tro-vn-index-thiet-lap-dinh-lich-su-vuot-1200-diem-post703667.vnp. 1 Apr 2021.
45. S45 - Foreign buyers return, VN-Index near 1,000. Bao Moi. https://baomoi.com/khoi-ngoai-mua-rong-5-phien-lien-tiep-vn-index-tien-sat-1-000-diem-c37130641.epi. 24 Nov 2020.
46. S46 - VN-Index hits a new 2025 peak. SGGP. https://en.sggp.org.vn/vn-index-hits-new-2025-peak-post118011.html. 2025.
47. S47 - Market recap October 2026. Vietcap. https://www.vietcap.com.vn/en/research-center/vn-index-falls-for-second-month-amid-weak-liquidity-foreign-selling. Oct 2026.
48. S48 - Vietnam corporate bond market slows as interest rates rise. The Investor. https://theinvestor.vn/vietnam-corporate-bond-market-slows-as-interest-rates-rise-d20270.html. Oct 2026.
49. S49 - VND 72.2 trillion of corporate bonds late in 2025. VnEconomy via Bao Moi. https://baomoi.com/72-2-nghin-ty-dong-trai-phieu-doanh-nghiep-cham-tra-trong-nam-2025-chu-yeu-nhom-bat-dong-san-c54343574.epi. Jan 2026.
50. S50 - Vietnam bond market report, Q3 2026. TCBS. https://www.tcbs.com.vn/wp-content/uploads/2026/10/20261028_Vietnam_Bond_Market_Report_Q3_2026.pdf. 28 Oct 2026.
51. S51 - VN-Index valuation, 27 November 2026. vnsignal. https://vnsignal.vn/chi-so/vnindex/dinh-gia. 27 Nov 2026.
52. S52 - Vietnam reaches 10 million securities accounts. DNSE. https://www.dnse.com.vn/senses/tin-tuc/chung-khoan-viet-nam-can-moc-10-trieu-tai-khoan-35068157. May 2025.
53. S53 - Securities accounts series. Stockbiz. https://stockbiz.vn/vi-mo/du-lieu/so-tai-khoan-chung-khoan. Oct 2026.
54. S54 - Bank credit supports high GDP growth in Q1 2026. VietnamPlus. https://en.vietnamplus.vn/bank-credit-supports-high-gdp-growth-in-q1-2026-post341106.vnp. Apr 2026.
55. S55 - Market recap April 2025. Vietcap. https://www.vietcap.com.vn/en/research-center/market-recap-april-2025-vni-retreats-as-reciprocal-tariff-hits-investor-sentiment. May 2025.
56. S56 - SHS 2022 annual report, account statistics. SHS. https://www.shs.com.vn/Sites/QuoteVN/SiteRoot/News/AttachedFiles/20230511_000_SHS%202022%20BCTN_Annual%20Report.pdf. 2023.
57. S57 - Macro investment strategy, Q3 2024, credit growth chart. NHSV. https://nhsv.vn/uploadfile/source/Chi%E1%BA%BFn%20l%C6%B0%E1%BB%A3c%20%C4%91%E1%BA%A7u%20t%C6%B0/Macro%20Investment%20strategy%203Q2024.pdf. 2024.
58. S58 - Bond prospectus with SBV rate history. FireAnt. https://mobiv2.fireant.vn/News/NewsAttachedFile/1847613. 2024.
59. S59 - Investor presentation, SBV rate chart. BIDV. https://bidv.com.vn/wps/wcm/connect/8c6f43f3-6e28-4fde-88e6-c526445ecd80/BIDV%2BInvestor%2BPresentation%2Bupdate%2BApril%2B2021.pdf. Apr 2021.
60. S60 - Inflation kept within target for 11 years. Ho Chi Minh City ITPC. https://itpc.hochiminhcity.gov.vn/-/lam-phat-nam-thu-11-lien-tiep-uoc-kiem-soat-theo-muc-tieu. Jan 2025.
61. S61 - HOSE annual report 2024, index table. HOSE. https://staticfile.hsx.vn/Uploads/UploadDocuments/1896445/B%C3%81O%20C%C3%81O%20TH%C6%AF%E1%BB%9CNG%20NI%C3%8AN%20%28ANUAL%20REPORT%29%202024.pdf. 2025.
62. S62 - KIS 2021 outlook, VN-Index 2000-2020 table. KIS Vietnam. https://kisvn.vn/en/wp-content/uploads/sites/2/2020/12/2021-Oulook_Eng_Final1.pdf. Dec 2020.
63. S63 - VDS 2024 annual report, VN-Index close. VDS. https://static2.vietstock.vn/data/HOSE/2024/BCTN/VN/VDS_Baocaothuongnien_2024.pdf. 2025.
64. S64 - SSC 2020 review, 2.77 million accounts. State Securities Commission. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN162137550. 2021.
65. S65 - VNINDEX historical prices, January 2020. countryeconomy.com. https://countryeconomy.com/stock-exchange/vietnam?dr=2020-01. Jan 2020.
66. S66 - VNINDEX historical prices, March 2020. countryeconomy.com. https://countryeconomy.com/stock-exchange/vietnam?dr=2020-03. Mar 2020.
67. S67 - Market bulletin, 9 April 2018, VN-Index 1,204.33. ASEAN Securities. https://www.aseansc.com.vn/ban-tin-ngay-09-04-2018-vn-index-437-diem-1-20433/. 9 Apr 2018.
68. S68 - Oil and gas stocks surge, VN-Index sets a new peak. SGGP. https://www.sggp.org.vn/co-phieu-dau-khi-tang-manh-vn-index-thiet-lap-dinh-moi-post853232.html. 18 May 2026.
69. S69 - Vietnam economy 2021-2023: dynamics and reality. General Statistics Office. https://www.nso.gov.vn/wp-content/uploads/2025/03/Sach-dong-thai-va-thuc-trang-KTXH-2021-2023-1.pdf. 2025.
70. S70 - VN-Index closes 2021 near 1,500. VOV. https://vov.vn/kinh-te/vn-index-dong-cua-nam-2021-sat-nguong-1500-diem-post915425.vov. 31 Dec 2021.
71. S71 - Vietnamese investors opened more than 2 million accounts in 2024. Dan Tri. https://fica.dantri.com.vn/chung-khoan/nguoi-dan-viet-nam-mo-hon-2-trieu-tai-khoan-chung-khoan-nam-2024-20250107080519146.htm. 7 Jan 2025.
72. S72 - VCBF: VN-Index valuation still attractive. Mirae Asset. https://masvn.com/market-news/1382845. Nov 2025.
73. S73 - 2023 strategy report, bond outstanding. SHS. https://archive.shs.com.vn/Sites/QuoteVN/SiteRoot/reportattach/20230203_000_Bao%20cao%20chien%20luoc%20nam_2023.pdf. Feb 2023.
74. S74 - Yield curve and historical default study. FiinRatings. https://fiinratings.vn/upload/docs/FiinRatings_Report%20on%20Yield%20Curve%20and%20Historical%20Default%20by%20Domestic%20Rating%20Scale_Vietnam%20Corporate%20Bonds_Jul%202024_EN%20version.pdf. Jul 2024.
75. S75 - Novaland Q3 2026 business update. TCBS Research. https://static1.vietstock.vn/edocs/23101/20261113_NVL_Bao_cao_cap_nhat_KQKD_Quy_3_Nam_2026.pdf. 13 Nov 2026.
76. S76 - Court sentences Truong My Lan to death. Chinhphu. https://media.chinhphu.vn/toa-tuyen-tu-hinh-bi-cao-truong-my-lan-102240411172004704.htm. 11 Apr 2024.
77. S77 - Corporate bond market report, April 2023. FiinRatings. https://fiinratings.vn/upload/docs/fiinratings-monthly-report-april-2023.pdf. Apr 2023.
78. S78 - Unlocking long-term capital flows, Part 2. Saigon Ratings. https://saigonratings.com/en/unlocking-long-term-capital-flows-for-economic-growth-part-2/. Nov 2026.
79. S79 - FiinProX bond monthly report, December 2024. FiinGroup. https://web.fiintrade.vn/Upload/BOND/FiinProX_Bond_Monthly_Report_2024.12_EN.pdf. Dec 2024.
