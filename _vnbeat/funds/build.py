# -*- coding: utf-8 -*-
import csv, io, re, sys

sys.stdout.reconfigure(encoding="utf-8")

OUT = r"C:\Users\tukum\Downloads\viet-stonk\vnbeat-funds.md"
NL = chr(10)
FENCE = chr(96) * 3
FX = 26300  # VND per USD, per the FX row in VEIL's Oct-2026 factsheet


def usd(vnd_bn):
    return round(vnd_bn * 1e9 / FX / 1e6, 1)


def cum(rate_pa, years):
    """Cumulative % from an annualised % over n years."""
    return round(((1 + rate_pa / 100.0) ** years - 1) * 100, 1)


rows1 = [
    ("VESAF", "Domestic OE / VND", "VND 2,308.1 bn (~USD " + str(usd(2308.1)) + " m), 30/09/26", "-6.1%", "n/f", "+6.3% p.a.", "+5.0% p.a.", "1.75%", "n/f", "none stated", "0% sub; 2.0% <1y, 1.0% 1-2y, 0% >2y", "S1"),
    ("VEOF", "Domestic OE / VND", "VND 1,574.7 bn (~USD " + str(usd(1574.7)) + " m), 30/09/26", "-8.7%", "n/f", "+9.2% p.a.", "+5.5% p.a.", "1.75%", "n/f", "none stated", "0% sub; 2.0% <1y, 1.0% 1-2y, 0% >2y", "S2"),
    ("VMEEF", "Domestic OE / VND", "VND 1,997.5 bn (~USD " + str(usd(1997.5)) + " m), 31/10/26", "-8.2%", "n/f", "+14.4% p.a.", "n/a (launched 05/2023)", "1.75%", "n/f", "none stated", "0% sub; 2.0% <1y, 1.0% 1-2y, 0% >2y", "S3"),
    ("DCDS", "Domestic OE / VND", "VND 5,710.5 bn (~USD " + str(usd(5710.5)) + " m), 31/10/26", "-14.8%", "-10.9%", "+64.8% cum.", "+17.8% cum.", "max 2.0%", "2.1% (12-m)", "none stated", "1.5% <1y, 0.5% 1-2y, 0% >2y", "S4"),
    ("DCDE", "Domestic OE / VND", "VND 832.1 bn (~USD " + str(usd(832.1)) + " m), 31/10/26", "-17.2%", "-18.2%", "+30.3% cum.", "-4.3% cum.", "max 2.0%", "2.2% (12-m)", "none stated", "1.5% <1y, 0.5% 1-2y, 0% >2y", "S5"),
    ("VEIL", "Closed-end, LSE / USD NAV", "USD 1,330 m (GBP 990 m), 31/10/26", "-9.4%", "-6.2%", "+42.5% cum.", "-10.2% cum.", "1.50%", "n/f", "none disclosed", "market-traded; discount -12.70%", "S6"),
    ("VCBF-BCF", "Domestic OE / VND", "VND 1,578 bn (~USD " + str(usd(1578)) + " m), 31/10/26", "-9.80%", "-7.90%", "+16.45% p.a.", "+5.64% p.a.", "1.90%", "n/f", "none stated", "0% sub; 3.0% up to 1m, 2.0% to 12m, 0.5% to 24m, 0% after", "S7"),
    ("VCBF-MGF", "Domestic OE / VND", "VND 842 bn (~USD " + str(usd(842)) + " m), 31/10/26", "-8.88%", "-11.00%", "+11.15% p.a.", "n/a (launched 12/2021)", "1.50%", "n/f", "none stated", "0% sub; 3.0% up to 1m, 2.0% to 12m, 0.5% to 24m, 0% after", "S7"),
    ("SSI-SCA", "Domestic OE / VND", "VND 1,245.2 bn (~USD " + str(usd(1245.2)) + " m), 31/10/26", "-11.31%", "n/f", "n/f", "n/f", "1.75%", "n/f", "none stated", "2.5% <6m, 2.0% 6-12m, 1.5% 12-24m, 0% >24m", "S8, S9"),
    ("PYN Elite", "Non-UCITS AIF, Finland / EUR", "EUR 784.25 m, 30/10/26", "-14.68%", "-17.32%", "n/f", "n/f (10Y +6.33% p.a.)", "1.00%", "n/f", "12% over HWM", "0% (5% if >= EUR 6 m)", "S10, S11"),
    ("KIM Vietnam Growth", "UCITS SICAV, Lux / USD", "USD 47.4 m, 30/09/26", "-7.4% (I USD)", "-0.6% (I USD)", "+28.9% cum. (I USD)", "n/f", "2.0% (A) / 1.0% (I)", "n/f", "none stated", "A: up to 5% sales charge; I: nil", "S12"),
    ("Lumen Vietnam Fund", "UCITS, Liechtenstein / USD", "USD 426.4 m total (R USD 94.7 m), 31/10/26", "-2.53%", "-2.02%", "+11.74% p.a.", "+1.00% p.a.", "max 2.0%", "2.50% (OGC/TER 30/06/26)", "none", "issue premium max 3%; redemption 0%", "S13"),
]

rows2 = [
    ("VESAF", "27", "52.2%", "11.9%", "Banks 28.5 / Industrials 17.7 / Cons. Disc. 9.9", "BVH 6.0, VCB 5.9, MBB 5.9, HPG 5.9, MWG 5.8", "S1"),
    ("VEOF", "29", "53.7%", "10.3%", "Banks 33.4 / Materials 14.3 / Industrials 12.8", "MBB 8.0, CTG 6.7, HPG 5.8, MWG 5.6, VCB 5.4", "S2"),
    ("VMEEF", "28", "56.6%", "10.3%", "Banks 35.4 in top-10 / Materials 8.7 / Real estate 3.7", "HPG 8.7, VCB 7.7, MBB 7.2, CTG 6.8, ACB 4.8", "S3"),
    ("DCDS", "58", "57.6%", "n/f (chart only)", "Banks 26.8 in top-10 / Conglomerate 12.1 / Retail 6.3", "VIC 12.1, TCB 7.2, BID 7.2, MWG 6.3, HPG 4.7", "S4"),
    ("DCDE", "49", "42.5%", "8.4%", "Banks 28.8 in top-10 / Retail 6.1 / Real estate 4.3", "MWG 6.1, TCB 6.0, BID 4.8, VPB 4.8, VHM 4.3", "S5"),
    ("VEIL", "n/f", "57.4%", "~3.9% (residual)", "Banks 39.5 / Real estate 21.3 / Cons. Disc. 9.3", "Vingroup 12.5, MWG 6.4, VCB 6.4, BID 5.6, VPB 5.4", "S6"),
    ("VCBF-BCF", "n/f", "top-5 33.99%", "2.31%", "Financials 43.31 / Cons. Staples 10.96 / Industrials 9.12", "MBB 9.75, MWG 6.36, MSN 6.24, CTG 5.82, HPG 5.82", "S7"),
    ("VCBF-MGF", "n/f", "top-5 31.47%", "0.63%", "Financials 32.14 / Industrials 20.05 / IT 10.67", "MBB 8.75, ACB 6.07, DGW 5.90, MWG 5.44, BWE 5.31", "S7"),
    ("SSI-SCA", "n/f", "top-5 31.48%", "~2.6% (residual)", "Financials 35.9 / Real estate 31.8 / Cons. Disc. 7.8", "HDB 7.70, TCB 7.43, MWG 7.07, MBB 4.77, VCB 4.51", "S8"),
    ("PYN Elite", "n/f (concentrated)", "top-1 17.5%", "3.2%", "Banks overweight (STB largest); real estate and IT sleeves", "STB 17.5 (largest); rest in graphic only", "S10, S11"),
    ("KIM Vietnam Growth", "n/f", "48.6% (top-10)", "n/f", "Financials 42.5 / Real estate 23.0 / Cons. Staples 9.4", "VIC 8.6, VHM 7.5, VCB 7.3, TCB 4.8, MBB 4.1", "S12"),
    ("Lumen Vietnam Fund", "n/f", "44.69% (top-10)", "7.44%", "Financial services ~16.5 / Consumer non-cyclical ~9.9 / Commodities ~5.4", "MSN 6.17, HPG 5.40, MWG 5.14, BVH 4.61, FPT 4.34", "S13"),
]

rows3 = [
    ("Single issuer, NAV cap", "No more than 20% of NAV in the securities plus deposits of one issuer (government debt excluded).", "Circular 98/2020/TT-BTC, Art. 35(4)(c)", "VERIFIED", "S14"),
    ("Single issuer, share cap", "No more than 10% of one issuer's circulating securities.", "Art. 35(4)(b)", "VERIFIED", "S14"),
    ("Ownership group", "No more than 30% of NAV in companies of one ownership group (parent/subsidiary, cross-holdings above 35%, shared parent).", "Art. 35(4)(d)", "VERIFIED", "S14"),
    ("Unlisted and pre-listing", "No more than 10% of NAV in IPO shares, unlisted registered shares and similar, subject to written approval and documentation.", "Art. 35(4)(d-d) and 35(3)", "VERIFIED", "S14"),
    ("Large-position cap", "All positions of 5% of NAV or more may not total more than 40% of NAV (bond funds excluded).", "Art. 35(4)(e)", "VERIFIED", "S14"),
    ("Cash and money market", "No more than 49% of NAV in deposits and money-market instruments (settlement account excluded).", "Art. 35(4)(a)", "VERIFIED", "S14"),
    ("Derivatives and leverage", "Derivative commitments plus borrowings plus payables may not exceed NAV at any time; derivatives only for hedging.", "Art. 35(4)(g), 35(2)(e)", "VERIFIED", "S14"),
    ("Minimum diversification", "At least six issuers must be represented.", "Art. 35(4)(l)", "VERIFIED", "S14"),
    ("Redemption gate", "Partial fills allowed once net redemptions exceed 10% of NAV in one dealing day; settlement extendable to 30 days; dealing suspendable up to 90 days.", "Art. 33", "VERIFIED", "S14"),
    ("Foreign ownership, general", "FOL is unrestricted unless the sector is restricted; multi-sector companies take the lowest applicable cap.", "Decree 155/2020/ND-CP, Art. 139(1)(d),(d-d)", "VERIFIED", "S15"),
    ("Foreign ownership, banks", "Aggregate foreign ownership in a Vietnamese commercial bank capped at 30%; 49% for banks under mandatory transfer.", "Decree 01/2014/ND-CP as amended by 69/2025/ND-CP", "VERIFIED", "S16"),
    ("Liquidity wall", "Market ADTV was USD 606 m in Oct-2026 (USD 714 m in Aug-2026). A 3% position in a USD 1.8 bn fund is USD 54 m: at 10% of a stock's volume that is 90 sessions in a name trading USD 6 m a day (1% of market ADTV) and 180 sessions at USD 3 m a day. The same 3% at a USD 200 m fund is USD 6 m, or 10-20 sessions.", "VinaCapital factsheets for ADTV; capacity math by us", "COMPUTED", "S1, S3"),
    ("Benchmark concentration", "VIC alone is 20.7% of VN-Index market capitalisation and Vingroup names produced 37% of August 2026's index gain; a benchmark-aware fund that underweights them lags mechanically in such months.", "KIM factsheet Sep-2026; VESAF factsheet Aug-2026, both page 1", "VERIFIED", "S12, S1"),
    ("Decision latency", "No fund or regulator publishes investment-committee cadence, approval lags or the number of names an analyst covers. Monthly commentaries show changes at monthly cadence only.", "n/a", "NOT FOUND", "-"),
]

rows4 = [
    ("1", "Fee and performance-fee drag avoided", "150-250 (plus 12% of gains at PYN)", "5", "5", "5", "15"),
    ("2", "Small/mid-cap alpha outside fund capacity", "300-500", "5", "5", "4", "14"),
    ("3", "Zero market impact below about USD 1 m per position", "100-250", "5", "4", "5", "14"),
    ("4", "No structural cash drag (funds hold 0.6-11.9%)", "50-120", "4", "4", "4", "12"),
    ("5", "No redemption gate or forced selling into panics", "50-150", "4", "3", "4", "11"),
    ("6", "Escape index-weight distortion (VIC is 20.7% of VN-Index)", "80-200", "4", "4", "3", "11"),
    ("7", "Buy the closed-end discount instead of NAV (VEIL at -12.7%)", "50-120", "2", "5", "4", "11"),
    ("8", "Event and flow timing (FTSE phase-in, block trades, month-end marks)", "50-150", "3", "2", "3", "8"),
]

lab2 = ["VERIFIED", "VERIFIED", "PARTIAL", "PARTIAL", "VERIFIED", "PARTIAL", "VERIFIED", "VERIFIED", "PARTIAL", "PARTIAL", "PARTIAL", "VERIFIED"]

rows1b = [
    ("VESAF", "30/09/26", "-6.1%", "-0.9%", "-5.2", "27.6%", "20.6%", "+7.0", "COMPUTED, S1, S17"),
    ("VEOF", "30/09/26", "-8.7%", "-0.9%", "-7.8", "30.7%", "20.6%", "+10.1", "COMPUTED, S2, S17"),
    ("VMEEF", "31/10/26", "-8.2%", "-2.4%", "-5.8", "n/a", "20.6%", "n/a", "VERIFIED, S3"),
    ("DCDS", "31/10/26", "-14.8%", "-2.4%", "-12.4", "17.8%", "20.6%", "-2.8", "VERIFIED, S4"),
    ("DCDE", "31/10/26", "-17.2%", "-2.4%", "-14.8", "-4.3%", "20.6%", "-24.9", "VERIFIED, S5"),
    ("VEIL", "31/10/26", "-9.4%", "+1.2%", "-10.6", "-10.2%", "16.0%", "-26.2", "VERIFIED, S6"),
    ("VCBF-BCF", "31/10/26", "-9.80%", "-2.4%", "-7.4", "31.6%", "20.6%", "+11.0", "VERIFIED, S7"),
    ("VCBF-MGF", "31/10/26", "-8.88%", "-2.4%", "-6.5", "n/a", "20.6%", "n/a", "VERIFIED, S7"),
    ("SSI-SCA", "31/10/26", "-11.31%", "-2.4%", "-8.9", "n/f", "20.6%", "n/f", "VERIFIED, S8"),
    ("PYN Elite", "30/10/26", "-14.68%", "n/f", "n/f", "n/f", "n/f", "n/f", "NOT FOUND, S10"),
    ("KIM Vietnam Growth", "30/09/26", "-7.4%", "n/f", "-7.8 (printed excess)", "28.9%", "n/f", "n/f", "VERIFIED, S12"),
    ("Lumen Vietnam Fund", "31/10/26", "-2.53%", "n/f", "n/f", "5.1%", "16.0%", "-10.9", "PARTIAL, S13"),
]

csv_rows = [
    ("VESAF", "Domestic Open-End", "VND", str(cum(6.3, 3)), str(cum(5.0, 5)), "20.6", "1.75", str(usd(2308.1))),
    ("VEOF", "Domestic Open-End", "VND", str(cum(9.2, 3)), str(cum(5.5, 5)), "20.6", "1.75", str(usd(1574.7))),
    ("VMEEF", "Domestic Open-End", "VND", str(cum(14.4, 3)), "", "20.6", "1.75", str(usd(1997.5))),
    ("DCDS", "Domestic Open-End", "VND", "64.8", "17.8", "20.6", "2.00", str(usd(5710.5))),
    ("DCDE", "Domestic Open-End", "VND", "30.3", "-4.3", "20.6", "2.00", str(usd(832.1))),
    ("VEIL", "Closed-End (LSE)", "USD", "42.5", "-10.2", "16.0", "1.50", "1330.0"),
    ("VCBF-BCF", "Domestic Open-End", "VND", str(cum(16.45, 3)), str(cum(5.64, 5)), "20.6", "1.90", str(usd(1578))),
    ("VCBF-MGF", "Domestic Open-End", "VND", str(cum(11.15, 3)), "", "20.6", "1.50", str(usd(842))),
    ("SSI-SCA", "Domestic Open-End", "VND", "", "", "20.6", "1.75", str(usd(1245.2))),
    ("PYN Elite", "Non-UCITS AIF", "EUR", "", "", "", "1.00", ""),
    ("KIM Vietnam Growth", "UCITS SICAV", "USD", "28.9", "", "16.0", "2.00", "47.4"),
    ("Lumen Vietnam Fund", "UCITS", "USD", str(cum(11.74, 3)), str(cum(1.00, 5)), "16.0", "2.00", "426.4"),
]


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(r) + " |")
    return NL.join(out)


P = []
add = P.append

add("# VN active fund benchmarks, fee drag and structural blind spots (2019-2026)")
add("")
add("Prepared 2026-11-29 (UTC+7). Scope: Vietnam active equity funds, their fees, holdings structure and institutional constraints. Macro forecasts, broker index targets, the crisis narratives already in vnlessons-houses.md, factor backtests and broker APIs are out of scope.")
add("")
add("## Method and evidence limits")
add("")
add("Twelve searches and about twenty direct PDF fetches. Every fund row comes from that fund's own latest monthly factsheet (September or October 2026) or its official website page; the legal limits come from the Cong Bao text of Circular 98/2020/TT-BTC, Decree 155/2020/ND-CP and Decree 01/2014 as amended. Labels: VERIFIED = primary document read with date and URL recorded; PARTIAL = some fields read off a chart or left as an arithmetic residual; CLAIMED = secondary page only; NOT FOUND is written n/f.")
add("")
add("Three limits shape the numbers. VinaCapital, SSIAM and PYN do not print a 12-month return on their factsheet, so that column is n/f rather than derived from a monthly table whose columns shift between PDFs. Domestic funds report in VND and annualise 3Y and 5Y; VEIL, KIM and Lumen report cumulative USD returns. USD conversions use VND 26,300, the FX row in VEIL's October factsheet, and are arithmetic rather than fund disclosures; EUR is left unconverted.")
add("")
add("## Table 1. Performance and fee benchmark (latest factsheets, Sep-Oct 2026)")
add("")
add("Returns are net of fees in the fund's own currency. cum. = cumulative over the period; p.a. = annualised. The redemption column gives the holding-period schedule; subscription charges, where they exist (KIM class A, Lumen issue premium), sit in the fee notes.")
add("")
add(table(["Fund", "Type / ccy", "AUM (date)", "YTD", "1Y", "3Y", "5Y", "Mgmt fee", "TER", "Perf. fee", "Redemption", "Label, src"],
        [r[:-1] + ("VERIFIED, " + r[-1],) for r in rows1]))
add("")
add("DCDS was formerly VF1 and DCBC was renamed DCDE, so the brief's DCBC row is the DCDE row here.")
add("")
add("## Table 1b. Fund versus index")
add("")
add("Gap is fund minus index in percentage points. Both sides are in the fund's own currency: VND rows use the VN-Index, and VEIL and Lumen use the USD index series printed on their own factsheet. The 30/09 VN-Index YTD of -0.9% is derived from two printed anchors (1,741.6 at 30/10 with YTD -2.4%), so those rows are COMPUTED rather than printed.")
add("")
add(table(["Fund", "As of", "Fund YTD", "Index YTD", "Gap (pp)", "Fund 5Y", "Index 5Y", "5Y gap (pp)", "Label, src"], rows1b))
add("")
add("Read against their own mandates rather than the VN-Index, the two VCBF funds split: BCF lagged its VN100 benchmark by 1.65 points year to date, while MGF beat the VNMidcap by 9.35 points. Both still lag the VN-Index, which is the point: in this market the benchmark is not the opportunity set, and a book that is free to choose its own universe is not measured against it.")
add("")
add("The fee spread is narrow for domestic open-end funds, 1.50-2.00% management, and widest at the two ends of the offshore market: Lumen's 2.50% OGC/TER against KIM's 1.0% institutional class. Only PYN charges a performance fee, 12% over a high-water mark. PYN's NAV of EUR 490.23 sits 24% below its HWM of EUR 643.79, so no performance fee is accruing; the 1.0% management fee is the whole cost until the HWM is recovered.")
add("")
add("## Table 2. Portfolio structure and concentration")
add("")
add(table(["Fund", "Holdings", "Top-10 / top-5", "Cash", "Top 3 sectors (% NAV)", "Top 5 names", "Label, src"],
        [r[:-1] + (lab2[i] + ", " + r[-1],) for i, r in enumerate(rows2)]))
add("")
add("Cash is the quiet differentiator. Two funds run close to fully invested (VCBF-MGF 0.63%, VCBF-BCF 2.31%) while three sit above 10% (VESAF 11.9%, VEOF 10.3%, VMEEF 10.3%). In a market that is down 2.4% year to date, a 10-12% cash book is a 10-12% drag on any rally, and its size is set by redemption risk rather than conviction.")
add("")
add("Where a sector figure says in top-10 it is the exact sum of the named holdings, not the whole book; those rows carry PARTIAL because the full sector chart was an image. n/f means the factsheet prints no count or no cash line.")
add("")
add("Concentration is high everywhere. Domestic equity funds run 27-58 names with top-10 weights of 42-58%; VEIL's top ten are 57.4% of NAV, with a single Vingroup position at 12.5%. In most of these portfolios a 1%-of-NAV position is already a meaningful bet, which is the size band where small-cap alpha lives.")
add("")
add("## Table 3. Verified institutional and regulatory constraints")
add("")
add(table(["Constraint", "Rule as written", "Citation", "Label", "Src"], rows3))
add("")
add("Two rules bind hardest on a large fund. The 20%-of-NAV single-issuer cap sounds generous until it meets the 10%-of-circulating-shares cap: in a mid-cap with a USD 300 m free float the share cap is USD 30 m, so a USD 1 bn fund can hold at most 3% of NAV there. The 40%-of-NAV cap on positions of 5% or more then stops it stacking those bets. The result is the structure in Table 2: the large funds own the same 25-35 liquid names, and active share is constrained by arithmetic before any view is expressed.")
add("")
add("Foreign ownership is a second wall for the offshore vehicles, and one the domestic funds in Table 1 never face. Companies in restricted sectors cap foreign holders at 50% or lower, and banks at 30%; once room closes, foreign holders can only sell to domestic buyers. A fund that cannot add to a name when room closes must substitute a lower-conviction domestic alternative or pay the room premium in the secondary market, so the same shares can trade at two prices. The premium itself is a broker-dealer observation with no published series, so it stays CLAIMED.")
add("")
add("Redemption mechanics turn market stress into portfolio stress. Article 33 lets a manager fill only part of the queue once net redemptions pass 10% of NAV in one day, extend settlement to 30 days and suspend dealing for up to 90 days. A fund in that position sells its most liquid holdings first, which is the behaviour a small, unlevered, non-redeemable book can trade against.")
add("")
add("## Table 4. Ranked structural edges for a small-capital agentic system (/15)")
add("")
add("Magnitude, Persistence and Ease are each scored 1-5; Ease means how directly an automated process can turn the edge into trades with the data available.")
add("")
add(table(["Rank", "Edge", "Magnitude (bps/yr)", "Magnitude", "Persistence", "Ease", "Total /15"], rows4))
add("")
add("Fee avoidance ranks first because it is certain: not paying 1.5-2.5% a year, plus 12% of gains at PYN, compounds without a correct forecast. Mid and small-cap alpha ranks just below because the capacity wall is real but the edge decays as assets grow. Flow timing ranks last because it depends on scheduled events that are already priced by faster participants.")
add("")
add("## Chart-ready CSV")
add("")
add("3Y and 5Y are cumulative percentages in the fund's own currency; annualised figures were converted with (1+r)^n-1. vnindex_5y_pct is the VN-Index over the same five years: +20.6% in VND (1,444.27 on 29/10/2021 to 1,741.6 on 30/10/2026) and +16.0% in USD as printed by VEIL. Blank means not found or not applicable.")
add("")
add(FENCE + "csv")
add("fund,type,currency,return_3y_pct,return_5y_pct,vnindex_5y_pct,mgmt_fee_pct,aum_usd_m")
for r in csv_rows:
    add(",".join(r))
add(FENCE)
add("")
add("## What the sources agree on")
add("")
add("- Fees cluster at 1.5-2.0% management for domestic open-end funds, and where an all-in cost is disclosed it lands at 2.1-2.5% before any performance fee.")
add("- Every fund is benchmark-aware: the benchmark is named on page one (VN-Index, VN100, VNMidcap), and the five domestic funds that disclose a top-10 concentrate 42.5-57.6% of NAV in ten names drawn from the same liquid universe.")
add("- The Vingroup complex dominates the index. KIM puts VIC at 20.7% of VN-Index market capitalisation; VinaCapital attributes 37% of August's index gain to Vingroup stocks and reports the index ex-VIC down 11.4% year to date against -2.4% for the index.")
add("- 2026 has been a bad year for active equity in Vietnam: every domestic fund in the table is down 6-17% year to date, and each one trails an index that is itself down 2.4%.")
add("- Offshore vehicles differ in shape rather than size: VEIL trades at a 12.7% discount to NAV, Lumen carries a 2.50% all-in cost, and KIM's cheap 1.0% institutional class sits inside a USD 47 m fund.")
add("")
add("## Where sources conflict or are thin")
add("")
add("- YTD index return differs by publisher: VinaCapital and Dragon print -2.4%, SSIAM's October factsheet prints -1.0%, and VCBF's VN100 benchmark is -8.15%. The gap is index choice and cut-off time, so headline fund-versus-index comparisons carry up to 1.4 points of noise.")
add("- SSI-SCA publishes no 3Y or 5Y and no TER; PYN publishes neither 3Y nor 5Y and no holdings count; VEIL, KIM, VCBF and Lumen publish no holdings count. These are n/f, not zero.")
add("- TER is disclosed by three funds only (DCDS 2.1%, DCDE 2.2%, Lumen 2.50%). For the rest the management fee understates the true cost by an unknown 20-50 bps.")
add("- Investment-committee latency has no public data. Monthly commentaries show changes at monthly cadence, consistent with slow decisions but not proof of the lag.")
add("- VEIL and SSI-SCA cash figures are residuals of their sector tables, not disclosed lines.")
add("")
add("## Sources")
add("")
src = [
 "S1 - VINACAPITAL-VESAF monthly factsheet, as of 30/09/2026. https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VESAF_Monthly-Factsheet_Sep-2026-EN.pdf",
 "S2 - VINACAPITAL-VEOF monthly factsheet, as of 30/09/2026. https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VEOF_Monthly-Factsheet_Sep-2026-EN.pdf",
 "S3 - VINACAPITAL-VMEEF monthly factsheet, as of 31/10/2026. https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VMEEF_Monthly-Factsheet_Oct-2026_EN.pdf",
 "S4 - DCDS fund report, October 2026. https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcds_DCDS_202610_VN_5f38e94820.pdf",
 "S5 - DCDE fund report, October 2026 (DCBC was renamed DCDE). https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcde_DCDE_202610_VN_ec7556d6a3.pdf",
 "S6 - VEIL factsheet, October 2026. https://wp-veil-dragoncapital-2024.s3.eu-west-2.amazonaws.com/media/2026/11/VEIL_Factsheet_202610.pdf",
 "S7 - VCBF open-ended funds overview and per-fund pages, as of 31/10/2026. https://www.vcbf.com/images/2026/ffs_all_vcbf_31-10-26_merge_1.pdf",
 "S8 - SSI-SCA monthly report, October 2026. https://ssiam.com.vn/upload/files/QuanLyQuy/Monthly%20Report%20SSI-SCA_10_2026.pdf",
 "S9 - SSI-SCA fund page (1.75% p.a. management fee; NAV as of 27/11/2026). https://ssiam.com.vn/en/fund-information-SSI-SCA",
 "S10 - PYN Elite monthly review, October 2026. https://www.pyn.fi/wp-content/uploads/2026/11/PYN-Elite-Monthly-Review-Oct_2026.pdf",
 "S11 - PYN Elite presentation, November 2026 (fees, cash 3.2%). https://www.pyn.fi/wp-content/uploads/2026/11/PYN-Elite-Presentation_EN_Nov_2026_V1.pdf",
 "S12 - KIM Vietnam Growth Fund factsheet, September 2026. https://koreainvestment.com.vn/storage/sicav/KIM_Vietnam_Growth_Fund_UCITS_Factsheet_-_Sep_2026.pdf",
 "S13 - Lumen Vietnam Fund USD-R factsheet, 31/10/2026. https://vnham.com/media/2531/Lumen-Vietnam-Fund-UCITS,-R-Class-USD-English-Oct-2026.pdf",
 "S14 - Thong tu 98/2020/TT-BTC, Cong Bao 439+440 of 12/03/2021 (Articles 33 and 35). https://congbaocdn.chinhphu.vn/CongBaoCP/VanBan/2020/11/33373/35094-1-2021439-44098-2020-tt-btc.pdf",
 "S15 - Decree 155/2020/ND-CP, Article 139. https://vanban.org/van-ban/nghi-dinh-155-2020-nd-cp-luat-chung-khoan/dieu-139",
 "S16 - Decree 01/2014/ND-CP as amended by 69/2025/ND-CP (bank foreign ownership 30%, 49% for mandatory-transfer banks). https://cms.baochinhphu.vn/chinh-sach-moi-co-hieu-luc-tu-thang-5-2025-102250429164101489.htm",
 "S17 - VN-Index close 1,444.27 on 29/10/2021. https://vov.vn/kinh-te/vn-index-khep-lai-tuan-vuot-dinh-lich-su-voi-1444-diem-901436.vov",
 "S18 - Dragon Capital notice of the DCBC name change to DCDE. https://maintenance.dragoncapital.com.vn/en/r/dcde-annoucement-on-new-name/",
]
for i, s in enumerate(src, start=1):
    add(str(i) + ". " + s)
add("")

doc = NL.join(P)
open(OUT, "w", encoding="utf-8").write(doc)

tbl_rows = [l for l in doc.splitlines() if l.startswith("| ") and not re.match(r"^\|\s*(Fund|Rank|Constraint)", l) and "---" not in l]
print("written", len(doc), "chars")
print("table rows:", len(tbl_rows))
print("t1", len(rows1), "t2", len(rows2), "t3", len(rows3), "t4", len(rows4), "csv", len(csv_rows))

csv_txt = NL.join(["fund,type,currency,return_3y_pct,return_5y_pct,vnindex_5y_pct,mgmt_fee_pct,aum_usd_m"] + [",".join(r) for r in csv_rows])
rdr = list(csv.DictReader(io.StringIO(csv_txt)))
print("csv parsed", len(rdr), "cols", len(rdr[0]))
for r in rdr:
    assert None not in r.values() and len(r) == 8, r
print("csv ok")
