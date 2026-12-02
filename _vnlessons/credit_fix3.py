import sys

NL = chr(10)
p = "vnlessons-credit.md"
t = open(p, encoding="utf-8").read()


def rep(a, b):
    global t
    if a not in t:
        print("MISSING:", a[:90])
        sys.exit(1)
    t = t.replace(a, b, 1)


rep("| 90-day tariff pause; negotiations; SBV liquidity support |",
    "| 90-day tariff pause; negotiations; SBV held the refinancing rate at 4.5% |")
rep("and Moody's to Ba1 in November 2026 (C10, C11, S35, S36).",
    "and Moody's from Ba3 in August 2018 to Ba2 in September 2022 and Ba1 in November 2026 (C10, C11, E1-E6, S35, S36, S37, S41).")

note = "Refi column: S59 for 2007-2012, S58 for 2019-2023 step dates, S20 for the current level and later changes. GDP 2007-2010 is GSO's annual series; 2011-2025 is the S1 exhibit. VNI closes: S62 for 2007-2020, S70 for 2021, S69 for 2022, S63 for 2023-2024, S29 for 2025."
rep("B2025 is verified against: S1 (13 Apr 2026), S3 (14 Jan 2026), S20 (accessed 28 Nov 2026), S29 (31 Dec 2025), S31 (Oct 2025), S40 (Jan 2026), S72 (Nov 2025).",
    "B2025 is verified against: S1 (13 Apr 2026), S3 (14 Jan 2026), S20 (accessed 28 Nov 2026), S29 (31 Dec 2025), S31 (Oct 2025), S40 (Jan 2026), S72 (Nov 2025). " + note)

rep("- A complete 2023-2025 and 2027 corporate bond maturity ladder was not found in one consistent, dated table.",
    "- Pre-2018 sovereign rating actions were not reconstructed from agency releases; Table E starts in 2018. A complete 2023-2025 and 2027 corporate bond maturity ladder was not found in one consistent, dated table.")

table_e = open("_vnlessons/table_e.md", encoding="utf-8").read().strip()
rep("## 3. LESSONS", table_e + NL + NL + "## 3. LESSONS")
open(p, "w", encoding="utf-8").write(t)
print("ok", len(t))
