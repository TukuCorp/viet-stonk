import sys

p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()

repls = []
repls.append((
    "| A5 | 2022 bond and property credit shock | 10 Jan 2022, 1,528.57 | 16 Nov 2022, 873.78 | -42.8% | 10.2 | 42.5 (25 Jul 2025) | Van Thinh Phat and Tan Hoang Minh bond fraud, SCB deposit run, Fed hikes, SBV tightening |",
    "| A5 | 2022 bond and property credit shock | 6 Jan 2022, 1,528.57 | 15 Nov 2022, 911.90 | -40.3% | 10.3 | 42.6 (25 Jul 2025) | Van Thinh Phat [Vạn Thịnh Phát] and Tan Hoang Minh [Tân Hoàng Minh] bond fraud, SCB deposit run, Fed hikes, SBV tightening |",
))
repls.append((
    "[S24](https://www.vietnamplus.vn/cong-bo-10-su-kien-chung-khoan-noi-bat-trong-nam-2022/838315.vnp) Dec 2022; [S42]",
    "[S69](https://www.nso.gov.vn/wp-content/uploads/2025/03/Sach-dong-thai-va-thuc-trang-KTXH-2021-2023-1.pdf) 2025; [S42]",
))
repls.append((
    "[S43](https://baochinhphu.vn/dau-moc-lich-su-khi-chung-khoan-lap-ky-luc-moi-102236293.htm) 23 Mar 2018; [S44]",
    "[S43](https://baochinhphu.vn/dau-moc-lich-su-khi-chung-khoan-lap-ky-luc-moi-102236293.htm) 23 Mar 2018; [S67](https://www.aseansc.com.vn/ban-tin-ngay-09-04-2018-vn-index-437-diem-1-20433/) 9 Apr 2018; [S44]",
))
repls.append((
    "[S22](https://vnexpress.net/7-diem-nhan-chung-khoan-2009-2702897.html) 2009; [S45]",
    "[S65](https://countryeconomy.com/stock-exchange/vietnam?dr=2020-01) Jan 2020; [S66](https://countryeconomy.com/stock-exchange/vietnam?dr=2020-03) Mar 2020; [S45]",
))
repls.append((
    "[S26](https://tuoitre.vn/chung-khoan-viet-bat-ngo-lap-dinh-giua-luc-chau-a-do-lua-20260518153857642.htm) 18 May 2026; [S27]",
    "[S26](https://tuoitre.vn/chung-khoan-viet-bat-ngo-lap-dinh-giua-luc-chau-a-do-lua-20260518153857642.htm) 18 May 2026; [S68](https://www.sggp.org.vn/co-phieu-dau-khi-tang-manh-vn-index-thiet-lap-dinh-moi-post853232.html) 18 May 2026; [S27]",
))
repls.append((
    "2022,2022-01-10,1528.57,2022-11-16,873.78,-42.8,10.2,42.5,A5",
    "2022,2022-01-06,1528.57,2022-11-15,911.90,-40.3,10.3,42.6,A5",
))
repls.append((
    "| C10 | Moody's | 27 Nov 2026 | Sovereign rating and debt path | Ba1 from Ba2, stable; government debt about 30% of GDP in 2026 to about 35% by 2030 | VERIFIED via secondary |",
    "| C10 | Moody's | 27 Nov 2026 | Sovereign rating and debt path | Ba1 from Ba2, stable; government debt about 30% of GDP in 2026 to about 35% by 2030 | PARTIAL (Moody's action reported by Capital Times) |",
))
repls.append((
    "| B2020 | 2020 | 4.0 | 3.23 | 12.1 | 2.91 | 1,103.87 | NOT FOUND | NOT FOUND | 2.77 | PARTIAL | S60, S57, S1, S61, S64 |",
    "| B2020 | 2020 | 4.0 | 3.23 | 12.1 | 2.91 | 1,103.87 | NOT FOUND | NOT FOUND | 2.77 | PARTIAL | S60, S57, S1, S62, S64 |",
))
repls.append((
    "| B2021 | 2021 | 4.0 | 1.84 | 14.0 | 2.58 | 1,498.28 | NOT FOUND | 637.0 | 4.30 | PARTIAL | S60, S57, S1, S32, S56 |",
    "| B2021 | 2021 | 4.0 | 1.84 | 14.0 | 2.58 | 1,498.28 | NOT FOUND | 637.0 | 4.30 | PARTIAL | S60, S57, S1, S32, S56, S70 |",
))
repls.append((
    "| B2022 | 2022 | 6.0 | 3.15 | 14.5 | 8.02 | 1,007.09 | NOT FOUND | 337.0 | 6.90 | PARTIAL | S58, S57, S1, S33, S62 |",
    "| B2022 | 2022 | 6.0 | 3.15 | 14.5 | 8.02 | 1,007.09 | NOT FOUND | 337.0 | 6.90 | PARTIAL | S58, S57, S1, S33, S69 |",
))
repls.append((
    "| B2007 | 2007 | 6.5 | 12.63 | NOT FOUND | 7.13 | 927.02 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20 |",
    "| B2007 | 2007 | 6.5 | 12.63 | NOT FOUND | 7.13 | 927.02 | NOT FOUND | NOT FOUND | NOT FOUND | PARTIAL | S17, S20, S62 |",
))
repls.append((
    "| B2024 | 2024 | 4.5 | 3.63 | 15.09 | 7.09 | 1,266.78 | 13.2 | 443.5 | 9.30 | PARTIAL | S1, S29, S30, S34, S63 |",
    "| B2024 | 2024 | 4.5 | 3.63 | 15.09 | 7.09 | 1,266.78 | 13.2 | 443.5 | 9.30 | PARTIAL | S1, S29, S30, S34, S63, S71 |",
))
repls.append((
    "| B2025 | 2025 | 4.5 | 3.31 | 19.01 | 8.02 | 1,784.49 | 14.7 | 644.3 | 11.19 | VERIFIED | S1, S3, S20, S29, S31, S40 |",
    "| B2025 | 2025 | 4.5 | 3.31 | 19.01 | 8.02 | 1,784.49 | 14.7 | 644.3 | 11.19 | VERIFIED | S1, S3, S20, S29, S31, S40, S72 |",
))
repls.append((
    "B2026 credit is 7.7% in the first half of 2026 against a 15% full-year target.",
    "B2026 credit is 7.7% in the first half of 2026 against a 15% full-year target. B2025 is verified against: S1 (13 Apr 2026), S3 (14 Jan 2026), S20 (accessed 28 Nov 2026), S29 (31 Dec 2025), S31 (Oct 2025), S40 (Jan 2026), S72 (Nov 2025).",
))
repls.append((
    "- 2022 peak: 1,528.57 on a closing basis versus 1,536.45 intraday on 10 January 2022. Using the intraday high raises the drawdown to -43.1%; the table uses closes.",
    "- 2022 peak and trough: 1,528.57 was the 6 January 2022 close, while 1,536.45 was the 10 January intraday high. The closing low was 911.90 on 15 November 2022; 873.78 was an intraday low on 16 November, when the index closed at 942.90. Mixing intraday and closing levels overstates the drawdown (42-43% versus 40.3% on closes).",
))

for a, b in repls:
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, 1)

extra = """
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
"""
t = t.rstrip() + extra
t = t.replace("2024,443.5,5.5,145.0,1276.0,C5", "2024,443.5,5.5,145.0,1276.0,S74")
t = t.replace("2025,644.3,2.8,72.2,1413.0,C1", "2025,644.3,2.8,72.2,1413.0,S49")
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
