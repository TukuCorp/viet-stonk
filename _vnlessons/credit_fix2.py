import sys

NL = chr(10)
p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()


def rep(a, b, n=1):
    global t
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, n)


rep(
    "[S23](https://jelb.hvnh.edu.vn/index.php/jelb/article/view/5226) 2012; [S17](https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2019/07/bao-cao-tinh-hinh-kinh-te-xa-hoi-nam-2015/) 2015 |",
    "[S23](https://jelb.hvnh.edu.vn/index.php/jelb/article/view/5226) 2012; [S17](https://www.nso.gov.vn/du-lieu-va-so-lieu-thong-ke/2019/07/bao-cao-tinh-hinh-kinh-te-xa-hoi-nam-2015/) 2015; [S57](https://nhsv.vn/uploadfile/source/Chi%E1%BA%BFn%20l%C6%B0%E1%BB%A3c%20%C4%91%E1%BA%A7u%20t%C6%B0/Macro%20Investment%20strategy%203Q2024.pdf) 2024; [S20](https://aristock.vn/vi-mo/vn-refi-rate) accessed 28 Nov 2026 |",
)
rep("A1 (-79.9%), A2 (-32.7%) and A5 (-42.8%)", "A1 (-79.9%), A2 (-32.7%) and A5 (-40.3%)")
rep("The 2022 bond/SCB shock took 42.8% and 42.5 months to regain (A5).",
    "The 2022 bond/SCB shock took 40.3% and 42.6 months to regain (A5).")

t = t.replace("PARTIAL | S17, S20, S57, S61 |", "PARTIAL | S17, S20, S57, S62 |")
for y in ("B2013", "B2014", "B2015"):
    t = t.replace("| " + y + " | " + y[1:] + " | PARTIAL | S60, S57, S1 |",
                  "| " + y + " | " + y[1:] + " | PARTIAL | S60, S57, S1, S62 |")

rep("| B2024 | 2024 | 4.5 | 3.63 | 15.09 | 7.09 | 1,266.78 | 13.2 | 443.5 | 9.30 | PARTIAL | S1, S29, S30, S34, S63, S71 |",
    "| B2024 | 2024 | 4.5 | 3.63 | 15.09 | 7.09 | 1,266.78 | 13.2 | 443.5 | 9.30 | PARTIAL | S1, S30, S34, S63, S71 |")
rep("| B2022 | 2022 | 6.0 | 3.15 | 14.5 | 8.02 | 1,007.09 | NOT FOUND | 337.0 | 6.90 | PARTIAL | S58, S57, S1, S33, S69 |",
    "| B2022 | 2022 | 6.0 | 3.15 | 14.5 | 8.02 | 1,007.09 | NOT FOUND | 337.0 | 6.84 | PARTIAL | S58, S57, S1, S33, S69 |")
rep("| C9 | SBV | 12 Jan 2026 | 2026 credit growth target | 15%, from a 16% target for 2025; 2025 actual 19.1% | VERIFIED | [S18](https://vietnamnews.vn/economy/1763602/credit-growth-plans-at-15-in-2026-focusing-on-macroeconomic-stability.html) |",
    "| C9 | SBV | 12 Jan 2026 | 2026 credit growth target | 15%, from a 16% target for 2025; 2025 actual 19.1% | VERIFIED | [S18](https://vietnamnews.vn/economy/1763602/credit-growth-plans-at-15-in-2026-focusing-on-macroeconomic-stability.html); [S19](https://www.reuters.com/world/asia-pacific/vietnam-central-bank-cuts-credit-growth-target-15-after-warnings-asset-bubbles-2026-01-12/) |")

rep("2021,637.0,,,,", "2021,637.0,,,,S32")
rep("2022,337.0,,,1400.0,A5", "2022,337.0,,,1400.0,S73")
rep("2026,509.1,,,1540.0,C8", "2026,509.1,,,1540.0,S8")
rep("reported by SHS;", "reported by SHS (S73);")
rep("as coupon rates rose to 10% or more (C8, S9).",
    "as coupon rates rose to 10% or more (C8, S9, [S48](https://theinvestor.vn/vietnam-corporate-bond-market-slows-as-interest-rates-rise-d20270.html)).")
rep("The Investor reports cumulative issuance 20% below 2025.",
    "The Investor reports cumulative issuance 20% below 2025 ([S48](https://theinvestor.vn/vietnam-corporate-bond-market-slows-as-interest-rates-rise-d20270.html)).")
rep("- 2025 trough: 1,094.3 close on 9 April versus an intraday low near 1,073. The table uses the close.",
    "- 2025 trough: 1,094.3 close on 9 April; intraday levels differed, and the table uses the close.")

old = "- The 2026 drawdown is ongoing. Its trough may move after 27 November 2026."
new = old + NL + "- A complete 2023-2025 and 2027 corporate bond maturity ladder was not found in one consistent, dated table. Verified maturities are the 2025 remainder (VND 106.5 trn in July 2025), the 2026 total (VND 324.1 trn) and Q4 2026 (VND 93 trn)."
rep(old, new)

table_d = open("_vnlessons/table_d.md", encoding="utf-8").read().strip()
rep("## 3. LESSONS", table_d + NL + NL + "## 3. LESSONS")

extra = """
75. S75 - Novaland Q3 2026 business update. TCBS Research. https://static1.vietstock.vn/edocs/23101/20261113_NVL_Bao_cao_cap_nhat_KQKD_Quy_3_Nam_2026.pdf. 13 Nov 2026.
76. S76 - Court sentences Truong My Lan to death. Chinhphu. https://media.chinhphu.vn/toa-tuyen-tu-hinh-bi-cao-truong-my-lan-102240411172004704.htm. 11 Apr 2024.
77. S77 - Corporate bond market report, April 2023. FiinRatings. https://fiinratings.vn/upload/docs/fiinratings-monthly-report-april-2023.pdf. Apr 2023.
"""
t = t.rstrip() + extra
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
