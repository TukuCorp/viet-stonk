import sys

p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()


def rep(a, b):
    global t
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, 1)


rep("Credit grew 19.01% in 2025 against a 16% target, pushing credit/GDP above 140%; the SBV cut the 2026 target to 15% (B2025, C9).",
    "Credit grew 19.01% in 2025 against a 16% target, pushing credit/GDP above 140%; the SBV cut the 2026 target to 15%, and credit was up 3.18% in Q1 2026 before reaching 7.7% by June (B2025, C9, [S54](https://en.vietnamplus.vn/bank-credit-supports-high-gdp-growth-in-q1-2026-post341106.vnp), C6).")
rep("VBMA's compilation is VND 428.5 trn;",
    "VBMA's compilation is VND 428.5 trn ([S78](https://saigonratings.com/en/unlocking-long-term-capital-flows-for-economic-growth-part-2/));")
rep("1,536.45 was the 10 January intraday high.",
    "1,536.45 was the 10 January intraday high ([S24](https://www.vietnamplus.vn/cong-bo-10-su-kien-chung-khoan-noi-bat-trong-nam-2022/838315.vnp)).")
rep("VNI closes: S62 for 2007-2020, S70 for 2021, S69 for 2022, S63 for 2023-2024, S29 for 2025.",
    "VNI closes: S62 for 2007-2020, S70 for 2021, S69 for 2022, S63 for 2023-2024, S29 for 2025. Accounts: 9.30m at end-2024 (S71), 10.07m in May 2025 (S52), 11.19m in October 2025 (S31).")

extra = """
78. S78 - Unlocking long-term capital flows, Part 2. Saigon Ratings. https://saigonratings.com/en/unlocking-long-term-capital-flows-for-economic-growth-part-2/. Nov 2026.
"""
t = t.rstrip() + extra
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
