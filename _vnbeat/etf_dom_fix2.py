import sys
sys.stdout.reconfigure(encoding="utf-8")
p = "vnbeat-etf-dom.md"
s = open(p, encoding="utf-8").read()
PAIRS = [
    ["Second, five issuers file their October 2026 monthly report as an image-only scan that contains no NAV-return table, so their YTD and 1Y cells are NOT FOUND instead of estimated from price moves.",
     "Second, MFAM and KIM (and IPAAM) file their October 2026 monthly report as an image-only scan that carries no NAV-return table, so their YTD and 1Y cells are NOT FOUND instead of estimated from price moves."],
    ["The cheapest domestic ETF carries a 0.67% management fee (FUEVN100, TER not printed) and 0.81% is the only fully published TER (E1VFVN30). Active equity funds run 1.75-2.0% management and 1.9-2.5% TER where they print it (DCDS 2.1%, DCDE 2.2%, VCBF 1.9%, Lumen 2.5%). The gap against a typical active VND fund is therefore **1.1-1.5 percentage points a year**, and 1.43pp against DCDS on a TER-to-TER basis.",
     "The cheapest domestic ETF carries a 0.67% management fee (FUEVN100, TER not printed). The only two published TERs are E1VFVN30 at 0.81% and FUEVFVND at 1.05%. Active equity funds run 1.75-2.0% management and 1.9-2.5% TER where they print it (DCDS 2.1%, DCDE 2.2%, VCBF 1.9%, Lumen 2.5%). The gap against a typical active VND fund is therefore **1.1-1.5 percentage points a year**, and at least 1.05pp even for the most expensive domestic ETF measured on its published TER (1.05% against DCDS 2.1%)."],
    ["- **Five issuers file unreadable reports.** MAFM and KIM file their October monthly reports as image-only scans with no return table at all; IPAAM's October report is likewise a scan.",
     "- **Several issuers file unreadable reports.** MAFM and KIM file their October monthly reports as image-only scans with no return table at all; IPAAM's October report is likewise a scan, as is DCVFM's Mid Cap filing."],
]
n = 0
for a, b in PAIRS:
    if a in s:
        s = s.replace(a, b)
        n += 1
    else:
        print("MISS:", a[:70])
open(p, "w", encoding="utf-8", newline=chr(10)).write(s)
print("applied", n, "of", len(PAIRS))
