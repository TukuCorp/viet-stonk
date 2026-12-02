import sys

p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()


def rep(a, b):
    global t
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, 1)


rep("Credit grew 7.41% YTD against 5.02% deposit growth in 1H2026,",
    "Credit grew 7.7% YTD by late June against 5.02% customer-funding growth in 1H2026,")
rep("Figure: growth below 19%; NIM 2.9% in FY2025.",
    "Figure: no numeric target; the report projects deceleration from about 19%, with NIM 2.9% in FY2025.")
rep("2024,443.5,5.5,145.0,1276.0,S74", "2024,443.5,5.5,145.0,1276.0,S74;S79")
rep("the 2024 late-payment figure is for the first five months, not the full year;",
    "the 2024 late-payment figure is for the first five months, not the full year; the 2024 outstanding figure is FiinProX's year-end number (S79);")

extra = """
79. S79 - FiinProX bond monthly report, December 2024. FiinGroup. https://web.fiintrade.vn/Upload/BOND/FiinProX_Bond_Monthly_Report_2024.12_EN.pdf. Dec 2024.
"""
t = t.rstrip() + extra
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
