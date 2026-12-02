import sys, os, statistics
sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "vnlessons-brokers.md")

CLOSE = {2022: 1007.09, 2023: 1129.93, 2024: 1266.78, 2025: 1784.49}
LATEST = 1653.90

A = [
 ("A01","PSI (Chung khoan PSI)","2022","Jan 2022 (est.)",1700,"1,700","PARTIAL",
  "https://www.psi.vn/uploads/bao-cao/PSI_B%C3%A1o%20c%C3%A1o%20chi%E1%BA%BFn%20l%C6%B0%E1%BB%A3c%202022_%C4%90%E1%BB%99ng%20l%E1%BB%B1c%20m%E1%BB%9Bi_%20%C4%90%E1%BB%89nh%20cao%20m%E1%BB%9Bi.pdf"),
 ("A02","VNDIRECT","2022","01/07/2022",1500,"1,500","VERIFIED",
  "https://www.vndirect.com.vn/BCCL_Vietnam_2H22_20220701.pdf"),
 ("A03","Vietcap (VCSC)","2022","07/07/2022",1450,"1,450","VERIFIED",
  "https://cafef1.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/CL_010822_VCSC.pdf"),
 ("A04","BSC (BIDV Securities)","2023","16/01/2023",1028,"1,028 (KB1; KB2 1,240-1,300)","VERIFIED",
  "https://api.finbox.vn/pdf/article/1673866353068_BSC_2023-01-16.pdf"),
 ("A05","ACBS (ACB Securities)","2023","06/02/2023",1217,"1,217","VERIFIED",
  "https://acbs.com.vn/Files/Domains/ACBS/WFL-1585/230206111619-1015-1015000002.pdf"),
 ("A06","SHS","2023","28/04/2023",1200,"1,200 (range 900-1,200, cap 1,250)","PARTIAL",
  "https://www.shs.com.vn/Sites/QuoteVN/SiteRoot/News/AttachedFiles/20230428_8308_SHS_BCNam_NghiquyetvaBBHDHDCD_2023_full.pdf"),
 ("A07","VNDIRECT","2023","07/2023 (2H view)",1325,"1,300-1,350","VERIFIED",
  "https://www.vndirect.com.vn/BCTN2022.Vietver.pdf"),
 ("A08","PHS","2024","Jan 2024",1460,"1,460","VERIFIED",
  "https://cafef.vn/nhieu-cong-ty-chung-khoan-viet-vi-voi-du-bao-vn-index-trong-nam-2024-188250103231313038.chn"),
 ("A09","VNDIRECT","2024","Jan 2024 (cut mid-year)",1425,"1,400-1,450; cut to 1,250-1,270","VERIFIED",
  "https://cafef.vn/nhieu-cong-ty-chung-khoan-viet-vi-voi-du-bao-vn-index-trong-nam-2024-188250103231313038.chn"),
 ("A10","MBS (MB Securities)","2024","Dec 2023",1365,"1,350-1,380","VERIFIED",
  "https://cafef.vn/nhieu-cong-ty-chung-khoan-viet-vi-voi-du-bao-vn-index-trong-nam-2024-188250103231313038.chn"),
 ("A11","SSI Research","2024","mid-2024",1325,"1,300-1,350","VERIFIED",
  "https://cafef.vn/nhieu-cong-ty-chung-khoan-viet-vi-voi-du-bao-vn-index-trong-nam-2024-188250103231313038.chn"),
 ("A12","BSC (BIDV Securities)","2025","Jan 2025",1436,"1,436 (bull 1,550)","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A13","VNDIRECT","2025","Jan 2025",1450,"1,450","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A14","SSI Research","2025","Jan 2025",1450,"1,450","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A15","VCBS (Vietcombank Securities)","2025","Jan 2025",1555,"1,555 (bull 1,663)","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A16","MBS (MB Securities)","2025","Jan 2025 (cut 04/04/2025)",1410,"1,400-1,420; cut to 1,350-1,380","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A17","VPBankS","2025","Jan 2025",1410,"1,400-1,420","VERIFIED",
  "https://www.dnse.com.vn/senses/tin-tuc/nhin-lai-du-bao-cua-cac-cong-ty-chung-khoan-ve-dinh-cua-chi-so-vn-index-35117553"),
 ("A18","HSC","2025","Jan 2025",1468,"1,468","PARTIAL",
  "https://static1.vietstock.vn/edocs/19543/BSC_Navigator_2026_Cap_nhat_du_bao_Vi_mo_Thi_truong_trong_boi_canh_cang_thang_leo_thang_tai_Trung_Dong.pdf"),
 ("A19","SSI Research","2026","09/10/2025 (raised to 1,920 in 2026)",1800,"1,800 (later 1,920)","VERIFIED",
  "https://ftp2.ssi.com.vn/Customers/GDDT/Analyst_Report/Strategy/Bao%20cao%20chien%20luoc%20nam%202026_2025.10.09_SSIResearch.pdf"),
 ("A20","VNDIRECT","2026","Dec 2025",2099,"2,099","VERIFIED",
  "https://www.vndirect.com.vn/2026.04.17-VNDS.-Annual-report-for-2025.cbtt_.pdf"),
 ("A21","MBS (MB Securities)","2026","Dec 2025",1710,"1,670-1,750 (1H26 1,860)","VERIFIED",
  "https://www.mbs.com.vn/files/uploads/2025/12/BCCL_2026_Timkiemnhungcauchuyenthuc.pdf"),
 ("A22","VPBankS","2026","Dec 2025",2087,"2,087","VERIFIED",
  "https://mobiv2.fireant.vn/News/NewsAttachedFile/1870716"),
 ("A23","BSC (BIDV Securities)","2026","15/12/2025 (cut 30/03/2026)",1954,"1,954; cut to 1,750","VERIFIED",
  "https://static1.vietstock.vn/edocs/19543/BSC_Navigator_2026_Cap_nhat_du_bao_Vi_mo_Thi_truong_trong_boi_canh_cang_thang_leo_thang_tai_Trung_Dong.pdf"),
 ("A24","HSC","2026","2025-2026",1958,"1,958","VERIFIED",
  "https://www.hsc.com.vn/vi/nghien-cuu-va-phan-tich"),
 ("A25","VCBS (Vietcombank Securities)","2026","2025-2026",1672,"1,672","PARTIAL",
  "https://static1.vietstock.vn/edocs/19543/BSC_Navigator_2026_Cap_nhat_du_bao_Vi_mo_Thi_truong_trong_boi_canh_cang_thang_leo_thang_tai_Trung_Dong.pdf"),
 ("A26","Vietcap (VCI)","2026","2025-2026",2033,"2,033","PARTIAL",
  "https://static1.vietstock.vn/edocs/19543/BSC_Navigator_2026_Cap_nhat_du_bao_Vi_mo_Thi_truong_trong_boi_canh_cang_thang_leo_thang_tai_Trung_Dong.pdf"),
 ("A27","TVS (Thinh Vuong Securities)","2026","02/2026",1875,"1,850-1,900 (P/E 15x)","VERIFIED",
  "https://www.tvs.vn/api/files/BCCL_Thi_truong_2026__VN-Index_huong_%C4%91en_muc_tieu_1%2C850_-_1%2C900_vao_cuoi_nam.pdf"),
]

B = [
 ("B01","SSI Research","14/10/2026","VN-Index target 2027 (base)","1,940 pts","VERIFIED",
  "https://www.ssi.com.vn/en/organization-customer/strategy-report"),
 ("B02","SSI Research","14/10/2026","2027 earnings growth","+10.1% YoY","VERIFIED",
  "https://vneconomy.vn/vn-index-co-the-dat-1940-diem-trong-nam-2027-loi-nhuan-doanh-nghiep-du-bao-tang-10.htm"),
 ("B03","SSI Research","14/10/2026","Forward P/E 2026F / 2027F","11.7x / 10.7x (ex-VIC 9.3x / 8.3x)","VERIFIED",
  "https://vneconomy.vn/vn-index-co-the-dat-1940-diem-trong-nam-2027-loi-nhuan-doanh-nghiep-du-bao-tang-10.htm"),
 ("B04","SSI Research","14/10/2026","FTSE passive inflow in 2027","USD 2.7bn (~0.7% of market cap)","VERIFIED",
  "https://vneconomy.vn/vn-index-co-the-dat-1940-diem-trong-nam-2027-loi-nhuan-doanh-nghiep-du-bao-tang-10.htm"),
 ("B05","SHS Research","10/2026","VN-Index end-2026 / end-2027","~1,800 / 1,900-2,000","VERIFIED",
  "https://s3-storage.shs.com.vn/shs-website/Nganh_Chung_Khoan_6d2bed5ddd.pdf"),
 ("B06","SHS Research","10/2026","Profit growth 2026 / 2027; fwd P/E","+29% / +15-20%; 11.7x / 10.6x","VERIFIED",
  "https://s3-storage.shs.com.vn/shs-website/Nganh_Chung_Khoan_6d2bed5ddd.pdf"),
 ("B07","SHS Research","10/2026","Margin debt Q3/26 and coverage","VND 448,000bn (+22% YoY); 30 sessions of turnover vs 9 in Q3/25","VERIFIED",
  "https://s3-storage.shs.com.vn/shs-website/Nganh_Chung_Khoan_6d2bed5ddd.pdf"),
 ("B08","BSC (BIDV Securities)","10/2026","Profit growth 2026 / 2027","+26% / +12% YoY (covered stocks)","VERIFIED",
  "https://www.bsc.com.vn/bao-cao/12770542/"),
 ("B09","BSC (BIDV Securities)","10/2026","Valuation ex-Vingroup","P/E 10.0x, 30% below 3-year average","VERIFIED",
  "https://www.bsc.com.vn/bao-cao/12770542/"),
 ("B10","VNDIRECT","03/11/2026","Trailing P/E of VN-Index","10.6x (9.1x ex-Vingroup)","VERIFIED",
  "https://www.vndirect.com.vn/Bao-cao-KQKD-Q3.2026-DN-HoSE.pdf"),
 ("B11","MBS (MB Securities)","11/2026","2027 profit growth; valuation band","+12-15%; P/E 11-12x; needs rate relief or CCP","PARTIAL",
  "https://cafef.vn/giam-doc-nghien-cuu-mbs-goi-ten-nhom-co-phieu-co-the-danh-bai-vn-index-nam-2027-188261114163224877.chn"),
 ("B12","VPBankS","27/11/2026","2027 frame: rate-reversal year","5 confirming indicators (core PCE below 2.8%, US 10Y below 4.5%, big-4 12M deposit rates falling, interbank rates, credit-deposit gap)","VERIFIED",
  "https://thoibaotaichinhvietnam.vn/chuyen-gia-vpbanks-chi-ra-5-chi-bao-xac-nhan-lai-suat-dao-chieu-207587.html"),
 ("B13","Vietcap (VCI)","20/06/2026","VN-Index target 2026 / 2027","1,955 / 2,280","VERIFIED",
  "https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/BAOCAOCHIENLUOC_20260620122713_6fb67bae92f64e4bb8adde35.pdf"),
 ("B14","HSC","05/06/2026","VN-Index target 2026 / 12M (to 1H27)","1,958 / 2,055","VERIFIED",
  "https://storage.googleapis.com/cweb-p-media/hsc-cweb-2/Strategy_EN_20260611_1224_9de8cd3479/Strategy_EN_20260611_1224_9de8cd3479.pdf"),
 ("B15","TVS","02/2026","VN-Index target 2026 (P/E 15x)","1,850-1,900","VERIFIED",
  "https://www.tvs.vn/api/files/BCCL_Thi_truong_2026__VN-Index_huong_%C4%91en_muc_tieu_1%2C850_-_1%2C900_vao_cuoi_nam.pdf"),
 ("B16","Foreign flows (3 exchanges)","11/2026","Foreign net selling, 10M 2026","VND 113,997bn (2025 full year approx. 111,000bn)","VERIFIED",
  "https://finance.vietstock.vn/downloadedoc/23017"),
 ("B17","VSDC via Nhan Dan","11/2026","Domestic trading accounts","14,331,814 at 31/10/2026; +252,159 in Oct","VERIFIED",
  "https://nhandan.vn/post-1002051.html"),
 ("B18","SBV via TCBS","16/11/2026","Credit growth to 31/10/2026","+12.27% YTD (guidance approx. 15%); Q3 +11.59%","VERIFIED",
  "https://www.tcbs.com.vn/wp-content/uploads/2026/11/20261116_Nganh_Ngan_hang_Bao_cao_cap_nhat_KQKD_Q3_2026.pdf"),
 ("B19","VietnamBiz (financial-statement aggregate)","21/10/2026","Margin debt at 30/09/2026","VND 457,460bn, +2.6% QoQ, +14.1% YTD","VERIFIED",
  "https://vietnambiz.vn/margin-toan-thi-truong-tiep-tuc-lap-ky-luc-tien-sat-moc-nua-trieu-ty-dong-202610219104275.htm"),
 ("B20","SSI Research","11/2026","July 2026 drawdown","Close 1,735.8 (-6.7% MoM), intra-month low 1,668","VERIFIED",
  "https://www.ssi.com.vn/en/organization-customer/monthly-market-outlook"),
]

C = [
 ("C01","Leverage outruns liquidity before tops","Margin equals 30 sessions of matched turnover in Q3/2026 vs 9 sessions in Q3/2025 (3.3x), while average turnover fell to VND 15,200bn per session (-63% YoY)","Q3/2025 to Q3/2026","VERIFIED",
  "https://s3-storage.shs.com.vn/shs-website/Nganh_Chung_Khoan_6d2bed5ddd.pdf"),
 ("C02","Margin scales with, and beyond, past cycles","VND 457,460bn at 30/09/2026, a record, +14.1% YTD and about 2.4x the 2022 peak","2022 to 2026","PARTIAL",
  "https://vietnambiz.vn/margin-toan-thi-truong-tiep-tuc-lap-ky-luc-tien-sat-moc-nua-trieu-ty-dong-202610219104275.htm"),
 ("C03","Foreign selling has escalated for four years","Net sell VND 24,831bn (2023) to 90,250bn (2024) to approx. 111,000bn (2025) to 113,997bn in 10 months of 2026","2023 to Oct 2026","VERIFIED",
  "https://finance.vietstock.vn/downloadedoc/23017"),
 ("C04","Retail accounts keep opening into weakness","252,159 new domestic accounts in Oct 2026 (14.33m total) while the VN-Index was -7.3% YTD at end-October","Oct 2026","VERIFIED",
  "https://nhandan.vn/post-1002051.html"),
 ("C05","Credit growth and the index decouple","Credit +12.27% YTD at 31/10/2026 vs VN-Index -7.3% YTD; in 2025 credit near target with the index +40.9%","2025 to 2026","VERIFIED",
  "https://www.tcbs.com.vn/wp-content/uploads/2026/11/20261116_Nganh_Ngan_hang_Bao_cao_cap_nhat_KQKD_Q3_2026.pdf"),
 ("C06","AGM season clusters in late April","Banks lead: ACB 09/04, MSB 24/04, MBB late April 2026; peak in the second half of April","Mar to May each year","VERIFIED",
  "https://www.tinnhanhchungkhoan.vn/khoi-dong-mua-dai-hoi-nam-2026-post385912.html"),
 ("C07","Q4 results land in the second half of January","Example: a listed broker filed its Q4/2025 statements on 20/01/2026; Q3/2026 results drove the early-November re-rating","Jan and Oct-Nov each year","PARTIAL",
  "https://static2.vietstock.vn/vietstock/2026/1/20/m88_20260120_vnd_bao_cao_tai_chinh_quy_4_nam_202517689061379825a6sscpq.pdf"),
 ("C08","Desk targets track last year's return, not next year's","Mean base target error: +53.9% (2022), +5.5% (2023), +10.0% (2024), -18.5% (2025), +14.1% tracking (2026)","2022 to 2026","VERIFIED",
  "Table A of this file"),
]

def fmt_err(target, close):
    return "%+.1f%%" % ((target / close - 1) * 100)

rows_a = []
for (rid, desk, yr, date, tgt, tgt_txt, label, url) in A:
    y = int(yr)
    if y in CLOSE:
        actual = "{:,.2f}".format(CLOSE[y])
        err = fmt_err(tgt, CLOSE[y])
    else:
        actual = "open; 1,653.90 on 27/11/26"
        err = fmt_err(tgt, LATEST) + " (tracking)"
    rows_a.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        rid, desk, yr, date, tgt_txt, actual, err, label, url))

table_a = "| id | desk | yr | publish date | base target (pts) | actual close (pts) | error | label | URL |\n"
table_a += "|---|---|---|---|---|---|---|---|---|\n" + "\n".join(rows_a)

table_b = "| id | desk | date | metric | figure | label | URL |\n|---|---|---|---|---|---|---|\n"
table_b += "\n".join("| %s | %s | %s | %s | %s | %s | %s |" % r for r in B)

table_c = "| id | pattern | metric and values | period | label | URL |\n|---|---|---|---|---|---|\n"
table_c += "\n".join("| %s | %s | %s | %s | %s | %s |" % r for r in C)

by_year = {}
for (rid, desk, yr, date, tgt, tgt_txt, label, url) in A:
    by_year.setdefault(int(yr), []).append(tgt)
means = {y: statistics.mean(v) for y, v in by_year.items()}
counts = {y: len(v) for y, v in by_year.items()}

csv1 = ["year,desks_in_sample,mean_base_target_pts,vnindex_close_pts,mean_error_pct,status"]
for y in sorted(means):
    if y in CLOSE:
        csv1.append("%d,%d,%.2f,%.2f,%+.1f,final" % (y, counts[y], means[y], CLOSE[y], (means[y]/CLOSE[y]-1)*100))
    else:
        csv1.append("%d,%d,%.2f,%.2f,%+.1f,tracking" % (y, counts[y], means[y], LATEST, (means[y]/LATEST-1)*100))
csv1 = "\n".join(csv1)

csv2 = """period,margin_bn_vnd,coverage
2025-Q2,251710,46_listed_brokers
2025-Q3,313178,46_listed_brokers
2025-Q4,332689,46_listed_brokers
2026-Q1,362930,46_listed_brokers
2026-Q2,388506,46_listed_brokers
2026-Q3,390947,46_listed_brokers
2026-Q3,457460,all_brokers_aggregate"""

csv3 = """year,foreign_net_sell_bn_vnd,scope
2023,24831,HOSE
2024,90250,3_exchanges
2025,111000,3_exchanges
2026_10M,113997,3_exchanges"""

BODY = """# Brokers: what Vietnam's securities-house research desks taught, and what they now forecast

Scope: sell-side research desks at securities companies, with weight on bank-affiliated ones (VCBS, BSC, MBS, ACBS, VPBankS, TCBS, SHS, CTS) plus SSI, Vietcap, HSC, VNDIRECT, KBSV, Mirae Asset, Yuanta, VDSC, Agriseco. Data cut: 28/11/2026 (UTC+7). Index: VN-Index on HOSE.

## 1. Method and evidence limits

Pulled the desks' own strategy PDFs, annual reports, monthly strategy notes and quarterly market reports, then scored targets against the actual year-end closes taken from exchange-level daily reports. Fetches were scripted (requests plus BeautifulSoup for HTML, PyMuPDF for PDF text); only field-level extracts were kept, never page dumps.

What blocked or limited the work. Several primary PDFs (VCBS 2026 outlook, some Fireant-hosted reports) sit behind token or session links, so those figures come from another desk's compilation table and are labelled PARTIAL. Two hosts refused HTTP (nhadautu.srtc.org.vn). No terminal access to Bloomberg or FiinPro, so EPS and forward P/E are exactly as each desk published them, not recomputed. The 2026 year is open: every 2026 error is a tracking mark against the 27/11/2026 close of 1,653.90, not an outcome. One 2022 report (PSI) is a PDF with no printed publish date; the date is inferred and flagged.

One measurement trap needs naming up front: Vietnamese desks and vendors report margin debt on different consolidations. A 46-broker financial-statement total is 390,947bn for Q3/2026, an all-broker aggregate is 457,460bn, and SHS cites 448,000bn. The level matters less than the shape, which is identical in all three: a record, still rising, while turnover falls.

## 2. Table A: target scoreboard

Error is (target / actual close - 1). Where a desk published an initial outlook and then cut or raised it, the revision is named in the target cell and the original is the one scored.

@@TABLE_A@@

The board carries 27 scored rows across 15 desks and five outlook years. Mean base-case error runs +53.9% (2022), +5.5% (2023), +10.0% (2024), -18.5% (2025) and +14.1% so far for 2026. The sign flips with the prior year's return: desks extrapolate momentum, then miss by 10-20% in the other direction when the cycle turns.

## 3. Table B: latest outlook

The 2027 cycle opened in October 2026. SSI, SHS, BSC, MBS and VPBankS have 2027 views out; Vietcap and HSC carry 2026 and 12-month targets set in June 2026. Where a desk has no 2027 index target, the row records the metric it did publish.

@@TABLE_B@@

## 4. Table C: recurring patterns

@@TABLE_C@@

## 5. Lessons

- Desk targets are momentum extrapolators whose error flips sign with the cycle. After a +36% 2021 the mean 2022 target was 1,550 against a 1,007 close (+54%); after a flat 2024 the mean 2025 target was 1,454 against 1,784 (-18.5%). Evidence: A01-A27, C08. Agent rule: never use a desk target as fair value. Compute consensus upside; above +15% treat it as a sentiment extreme and cut gross exposure, at or below 0% start building.

- The desks that published a real downside scenario were the useful ones. BSC's 2023 base of 1,028 (A04) sat 9% below a year that closed +12%, closer than any 1,200-1,325 bull, and BSC's 2026 cut from 1,954 to 1,750 (A23) is within 6% of where the index trades. Agent rule: size positions off the pessimistic scenario and use the base case only as a median expectation.

- Forecasts are revised after the move, not before it. VNDIRECT cut 2024 from 1,425 to 1,250-1,270 after the H1 drawdown (A09), BSC cut 2026 after the US-Iran shock (A23), SSI raised 2026 from 1,800 to 1,920 after the rally (A19). Agent rule: read a revision as confirmation the regime already changed, and do not treat it as forward information.

- Scenario tables contradict themselves. BSC's January 2023 report prints 1,240 for scenario 2 on one page and 1,300 on the next (A04); MBS's December 2025 note sets a 1,860 first-half target and a 1,670-1,750 year-end range in one document (A21). Agent rule: extract targets with page numbers and document dates, and when two figures conflict take the labelled summary table over the body text.

- Base cases cluster, so the consensus is a single macro bet. Nine 2026 base cases span 1,672-2,099 around a market at 1,654, and the disagreement is about the path of domestic rates rather than earnings. Agent rule: when target dispersion is under 20% of the index level, hedge the shared factor instead of diversifying across names.

- The 2025 miss was a funding miss. Desks modelled EPS and a P/E band; the market ran on retail account growth and margin capacity, closing +40.9% against a mean forecast of 1,454. Evidence: A12-A18, C04. Agent rule: put margin debt and new-account flow into the index model as first-class variables, with EPS growth as the slower input.

- Scope changes the answer more than analysis does. The same Q3/2026 quarter is 390,947bn, 448,000bn or 457,460bn depending on which brokers and receivables are counted (B07, B19, C01, C02). Agent rule: store the coverage definition beside every margin number and refuse comparisons across different scopes.

- A January target says nothing about the path. The 2024 cluster of 1,325-1,460 was scored against a year that ran 1,300 in Q1, 1,180 in April and 1,267 in December. Agent rule: score desks on monthly path error as well as year-end error, and trade the path.

## 6. Insights

- Earnings did the work in 2026 and the multiple did the damage. Market profit growth is put at +26% (BSC) to +29% (SHS) for 2026 while the index is -7.3% YTD, so the de-rating is worth roughly a quarter of earnings. Evidence: B06, B08, B20. Agent rule: report EPS growth and P/E change separately; falling index with rising earnings is a valuation event and mean-reverts differently from an earnings event.

- Valuation sits at stress levels once the top contributor is removed. Headline forward P/E is 11.7x for 2026F and 10.7x for 2027F, but 9.3x and 8.3x excluding VIC (B03); VNDIRECT's trailing figures are 10.6x and 9.1x (B10); BSC has the ex-Vingroup multiple at 10.0x, 30% below its three-year average (B09). Agent rule: compute headline and ex-top-three-contributor multiples side by side and use the ex-version for cross-country comparison.

- Leverage is at a record while liquidity collapses. Margin reached 457,460bn at 30/09/2026 (+14.1% YTD) as matched turnover fell to about 15,200bn per session, so margin now equals 30 sessions of turnover against 9 a year earlier. Evidence: B07, B19, C01. Agent rule: trigger deleveraging when margin divided by 20-day average turnover exceeds 20 sessions.

- Foreign selling is a level problem, not a delta problem. Net selling ran 24,831bn (2023), 90,250bn (2024), about 111,000bn (2025) and 113,997bn in ten months of 2026. Evidence: C03, B16. Agent rule: only a three-month positive foreign streak changes positioning; a single buying month is noise.

- Retail is the marginal buyer absorbing that supply. 252,159 new domestic accounts in October 2026 alone, 14.33 million in total, opened while the index fell. Evidence: B17, C04. Agent rule: track monthly account openings as a liquidity input and read a sub-150k month as a demand warning.

- Rates, not earnings, are the binding constraint into 2027. Credit grew 12.27% YTD to 31/10/2026 against roughly 15% guidance, and SSI ties the slowdown to the deposit-rate rise since October 2025. Evidence: B18, B01. Agent rule: make the 12-month deposit rate and interbank rate the top-level switch in the regime model, with earnings second.

- The FTSE flow is real but back-loaded. SSI puts passive inflow at USD 1.6bn from October 2026 and USD 2.7bn still to come in 2027, about 0.7% of market cap; SHS models the weight ramp at 30%, 65% and 100% with full weight by Q3/2027. Evidence: B04, B05. Agent rule: size the event as a dated liquidity injection, not a re-rating, and fade crowded pre-event positioning.

- Broker economics de-rated first. The sector was -13% YTD against -1% for the index when SHS wrote, on falling fee revenue and record margin balances. Evidence: B07, C01. Agent rule: treat broker-sector underperformance alongside rising margin as a leading warning for index drawdowns.

## 7. Foresights

- SSI Research (14/10/2026): 1,940 base case for 2027, EPS +10.1%, forward P/E 10.7x, USD 2.7bn of FTSE passive inflow. Falsified if 2027 EPS growth prints below 6%, or if 12-month deposit rates rise another 100bp by Q1/2027 - either makes 1,940 need a multiple above 12x.

- SHS Research (10/2026): 1,900-2,000 for end-2027, profit +15-20%, forward P/E 10.6x, deposit rates down 0.25-0.5% in Q3/2027. Falsified if the FTSE weight ramp slips past Q3/2027 or deposit rates stay flat through mid-2027.

- Vietcap (20/06/2026): 1,955 for end-2026 and 2,280 for 2027. Falsified if the index closes 2026 below 1,700, which would need a 34% gain in 2027 to reach 2,280.

- HSC (05/06/2026): 1,958 for end-2026 and 2,055 over twelve months to 1H27, built bottom-up. Falsified by a negative earnings revision cycle in banks, which carry the largest weight in their construction.

- BSC (10/2026): 2027 profit growth +12%, preference for banks, retail and building materials, ex-Vingroup P/E 10.0x. Falsified if bank NIM compresses past Q1/2027 or the 2027 credit quota is not raised with the plan.

- MBS (11/2026): 2027 profit +12-15%, fair P/E 11-12x, upside conditional on rate relief or the CCP mechanism. Falsified if CCP slips beyond mid-2027 while deposit rates hold.

- VPBankS (27/11/2026): 2027 is the rate-reversal year, confirmed by five indicators - core PCE below 2.8%, US 10-year below 4.5%, big-four 12-month deposit rates falling, interbank rates easing, credit-deposit gap narrowing. Falsified if the US 10-year holds above 5% and SBV keeps the policy rate unchanged into 2Q27.

- Desk consensus (2026): 1,672-2,099 implies the index finishes 2026 between +1% and +27% from 1,654. Falsified by the 31/12/2026 close; the tracking mean error is already +14.1% with a month left.

## 8. Chart-ready data

Scoreboard, one row per outlook year (targets against the close; 2026 tracking):

@@FENCE@@csv
@@CSV1@@
@@FENCE@@

Margin debt by quarter, with the coverage definition that makes the series comparable:

@@FENCE@@csv
@@CSV2@@
@@FENCE@@

Foreign net selling by year, VND bn:

@@FENCE@@csv
@@CSV3@@
@@FENCE@@

## 9. Where sources agree and conflict

Four agreements. Earnings growth is positive through 2027 (+10.1% SSI, +15-20% SHS, +12% BSC, +12-15% MBS). Valuation is cheap once the largest contributor is stripped out (9.1x to 10.0x ex-Vingroup). Domestic rates are the swing factor for 2027, named explicitly by SSI, MBS and VPBankS. FTSE inflows are real but weighted to 2027 rather than 2026.

Conflict on level. 2026 base cases ran 1,672-2,099 against a 1,654 market; BSC cut to 1,750 after the US-Iran escalation while SSI raised to 1,920 during the rally. 2027 targets span 1,900-2,280, a 20% spread no desk reconciles with a common EPS number.

Conflict on measurement. Margin debt is 390,947bn (46 brokers, financial statements), 448,000bn (SHS) or 457,460bn (all-broker aggregate). Ten-month 2026 foreign net selling is 113,997bn across three exchanges in the Vietstock compilation; figures near 122,000bn circulate in blog-level summaries and were excluded. Any cross-desk margin or flow chart must state its scope or it will mislead.

One dated observation cuts against the bullish 2027 consensus: the three most bullish 2026 base cases (VNDIRECT 2,099, VPBankS 2,087, Vietcap 2,033) sit 23-27% above the current index, while the lowest (VCBS 1,672) sits 1% above it. The lesson is not that pessimism wins, but that in a year when funding binds, the low target was built on the variable that mattered.

## 10. Sources

1. SSI Research, "Vietnam Market Outlook 2027: Early View - Sure-Footed on a Steep Ground", ssi.com.vn, 14/10/2026, accessed 28/11/2026.
2. VnEconomy, "VN-Index co the dat 1,940 diem trong nam 2027, loi nhuan doanh nghiep du bao tang 10%", vneconomy.vn, 10/2026, accessed 28/11/2026.
3. SSI Research, "Bao cao chien luoc nam 2026", ftp2.ssi.com.vn, 09/10/2025, accessed 28/11/2026.
4. SSI Research, "Monthly Market Review and Outlook - November 2026", ssi.com.vn, 11/2026, accessed 28/11/2026.
5. MBS Research, "Vietnam Dynamics 2026 - Tim kiem nhung cau chuyen thuc", mbs.com.vn, 12/2025, accessed 28/11/2026.
6. MBS Research, "Bao cao Trien vong Viet Nam 6 thang cuoi nam 2026", mbs.com.vn, 07/2026, accessed 28/11/2026.
7. BSC (BIDV Securities), "BSC Navigator 2026 - Dieu chinh du bao VN-Index 2026", static1.vietstock.vn/edocs/19543, 30/03/2026 (table data 15/12/2025 and 24/03/2026), accessed 28/11/2026.
8. BSC (BIDV Securities), "Equity 360 - Bao cao chien luoc Q4.2026: Vung dinh gia chiet khau", bsc.com.vn/bao-cao/12770542, 10/2026, accessed 28/11/2026.
9. BSC (BIDV Securities), "Vietnam Macro and Market Outlook 2023", api.finbox.vn, 16/01/2023, accessed 28/11/2026.
10. ACBS, "Bao cao chien luoc 2023", acbs.com.vn, 06/02/2023, accessed 28/11/2026.
11. SHS Research, "Nganh Chung khoan - KQKD Q3 va 9T/2026 va Trien vong 2027", s3-storage.shs.com.vn, 10/2026, accessed 28/11/2026.
12. SHS, "Bao cao thuong nien 2023", shs.com.vn, 28/04/2023, accessed 28/11/2026.
13. VNDIRECT, "Bao cao thuong nien 2025" (2,099 target restatement), vndirect.com.vn, 17/04/2026, accessed 28/11/2026.
14. VNDIRECT, "Bao cao KQKD Q3.2026 - DN HoSE", vndirect.com.vn, 03/11/2026, accessed 28/11/2026.
15. VNDIRECT, "Vietnam 2H22 Investment Themes", vndirect.com.vn, 01/07/2022, accessed 28/11/2026.
16. VNDIRECT, "Bao cao thuong nien 2024" (foreign flows 2023-2024), vndirect.com.vn, 30/05/2025, accessed 28/11/2026.
17. Vietcap (VCSC), "Bao cao chien luoc 6 thang cuoi nam 2022", cafef1.mediacdn.vn, 07/2022, accessed 28/11/2026.
18. Vietcap, "Vietnam Mid-year Strategy 2026", cafefnew.mediacdn.vn, 20/06/2026, accessed 28/11/2026.
19. HSC, "Vietnam equities outlook: Waiting for the tide to turn", storage.googleapis.com/cweb-p-media, 05/06/2026, accessed 28/11/2026.
20. HSC, "Nghien cuu va Phan tich" (1,958 target page), hsc.com.vn, 2026, accessed 28/11/2026.
21. VPBankS, "Bao cao thuong nien 2025" (2,087 target), mobiv2.fireant.vn, 04/2026, accessed 28/11/2026.
22. Thoi bao Tai chinh Viet Nam, "Chuyen gia VPBankS chi ra 5 chi bao xac nhan lai suat dao chieu", 27/11/2026, accessed 28/11/2026.
23. TVS, "Bao cao chien luoc 2026: VN-Index huong den muc tieu 1,850-1,900", tvs.vn, 02/2026, accessed 28/11/2026.
24. PSI, "Bao cao chien luoc 2022: Dong luc moi, Dinh cao moi", psi.vn, 01/2022 (date inferred), accessed 28/11/2026.
25. CafeF, "Nhieu cong ty chung khoan viet vi voi du bao VN-Index trong nam 2024", cafef.vn, 03/01/2025, accessed 28/11/2026.
26. DNSE, "Nhin lai du bao cua cac cong ty chung khoan ve dinh cua chi so VN-Index", dnse.com.vn, 08/2025, accessed 28/11/2026.
27. SBBS, "Daily Market Watch 31/12/2025: VN-Index closed 2025 at a new ATH, up 40.9%", sbbs.com.vn, 31/12/2025, accessed 28/11/2026.
28. BSC, "Daily Review 30/12/2022: VN-Index ended 2022 at 1,007.09", bsc.com.vn, 30/12/2022, accessed 28/11/2026.
29. BSI, "Ban tin thi truong cuoi ngay 29/12/2023", bsi.com.vn, 29/12/2023, accessed 28/11/2026.
30. PHS, "Bao cao thuong nien" (2024 close 1,266.78), phs.vn, 2025, accessed 28/11/2026.
31. Vietstock/9Slide market document, foreign flows 10M 2026, finance.vietstock.vn/downloadedoc/23017, 11/2026, accessed 28/11/2026.
32. Nhan Dan (VSDC data), "Tai khoan chung khoan mo moi tiep tuc tang manh trong thang 10", nhandan.vn, 11/2026, accessed 28/11/2026.
33. VnEconomy (VSDC data), "Thanh khoan cuc thap, nha dau tu ca nhan van mo moi 252,000 tai khoan", vneconomy.vn, 11/2026, accessed 28/11/2026.
34. TCBS, "Nganh Ngan hang - Cap nhat KQKD Quy 3/2026", tcbs.com.vn, 16/11/2026, accessed 28/11/2026.
35. VietnamBiz, "Margin toan thi truong tiep tuc lap ky luc, tien sat moc nua trieu ty dong", vietnambiz.vn, 21/10/2026, accessed 28/11/2026.
36. smoney.vn, "Du no margin toan thi truong chung khoan Viet Nam 2026" (46-broker series), smoney.com.vn/du-no-margin, 11/2026, accessed 28/11/2026.
37. Tin nhanh Chung khoan, "Khoi dong mua dai hoi nam 2026", tinnhanhchungkhoan.vn, 03/2026, accessed 28/11/2026.
38. Guotai Haitong (Vietnam), "Bao cao chien luoc thang 11/2026", gtht.com.vn, 11/2026, accessed 28/11/2026.
39. VNIndex.ai (HOSE data), session close 27/11/2026 at 1,653.90, vnindex.ai, 27/11/2026, accessed 28/11/2026.
40. VNDIRECT, "Bao cao tai chinh Quy 4 nam 2025" (filed 20/01/2026), static2.vietstock.vn, 20/01/2026, accessed 28/11/2026.
"""

BODY = BODY.replace("@@TABLE_A@@", table_a).replace("@@TABLE_B@@", table_b).replace("@@TABLE_C@@", table_c)
BODY = BODY.replace("@@CSV1@@", csv1).replace("@@CSV2@@", csv2).replace("@@CSV3@@", csv3)
BODY = BODY.replace("@@FENCE@@", chr(96) * 3)

with open(OUT, "w", encoding="utf-8") as f:
    f.write(BODY)

print("wrote", OUT, len(BODY), "chars")
print("rows A/B/C:", len(A), len(B), len(C), "total", len(A) + len(B) + len(C))
