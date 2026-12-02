import pathlib
root = pathlib.Path(r"C:/Users/tukum/Downloads/viet-stonk")
common = (root / "_vnlessons/common.md").read_text(encoding="utf-8")

def hdr(lane, title):
    return f"""# Brief {lane}: {title}

Folder: this folder. Output file: `vnlessons-{lane}.md`. Throwaway files go in `_vnlessons/`. Today is 2026-11-28 (UTC+7).
Context: We are building a visual HTML page of LESSONS (market history), INSIGHTS (current drivers) and FORESIGHTS (2026-2028 outlook) for the Vietnam stock market (HOSE/HNX/UPCoM), each turned into a rule for an AI-agent fundamental-alpha strategy. Earlier work already covered Catalyst Bench mechanics, microstructure rules (shorting, KRX, FTSE upgrade status, liquidity) and data APIs; do not redo those. Other lanes: `houses` (VinaCapital, Dragon Capital, Dynam), `brokers` (securities-company research desks), `credit` (FiinRatings/FiinGroup, bonds, banking, crisis data). Stay on your slice.
"""

def tail(lane, done, nname):
    return f"""
## Done when
{done} Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t47 "{lane} finished: N rows, file vnlessons-{lane}.md"
(N = {nname}; t47 is the literal caller address). If you could not finish, still send it with the true state, e.g. "{lane} finished: partial, file vnlessons-{lane}.md". If you receive a fix request later, send it again when the fixes are done.
"""

lanes = {
"houses": ("Lessons and outlooks from Vietnam's long-running foreign fund managers", """Out of scope: brokerage research desks (SSI, Vietcap, HSC, VNDirect, VCBS, BSC, MBS, ACBS, KBSV...), rating agencies, bond-market credit data; editing any other file.

## Task
1. VinaCapital (est. 2003; VOF, VinaCapital open-ended funds, monthly/quarterly reports and economist notes by Michael Kokalari), Dragon Capital (est. 1994; VEIL, DCDS/DCDE/DCBF funds, monthly reports), Dynam Capital (Dynam Vietnam fund / ex-Vietnam Holding; monthly letters). For each house collect:
   a. How they navigated each episode: 2006-07 bubble and 2008 crash, 2011-12 banking/inflation crisis, 2018 correction, 2020 Covid crash and 2021 retail boom, 2022 bond/real-estate crisis (Tan Hoang Minh, Van Thinh Phat/SCB), 2023-24 recovery, 2025 US tariff shock and rally, 2026. Per episode: what they said at the time (dated letter/report/interview), what they did (positioning, flows, NAV-discount actions, buybacks, wind-downs), outcome.
   b. Fund-level facts: NAV performance vs VN-Index over long windows; closed-end-fund discounts and how they were handled (buybacks, continuation votes); redemption/outflow episodes.
   c. Latest house views (2025-11 to 2026-11): GDP, earnings growth, VN-Index or P/E views, FTSE upgrade flows, sectors favoured/avoided, key risks. Exact figure + publish date.
2. Table A "Episodes": id, year, episode, house, what they said (short), what they did, outcome, label, URL, date.
3. Table B "House views 2026-2028": id, house, date, metric, forecast figure, reasoning (short), label, URL.
4. Table C "Fund track record": fund, window, fund return, VN-Index return, discount range, label, URL.
""", "Table A has >= 15 rows covering >= 5 episodes and all three houses (NOT FOUND rows allowed where a house's record is missing); Table B >= 10 rows dated 2025-2026; every VERIFIED row has URL and date; LESSONS/INSIGHTS/FORESIGHTS each carry an agent rule; 2 CSV blocks present.", "total rows in Tables A-C"),
"brokers": ("What Vietnam's securities-company research desks taught and now forecast", """Out of scope: VinaCapital, Dragon Capital, Dynam (houses lane); FiinRatings and bond-credit data (credit lane); editing any other file.

## Task
1. Research desks of major securities companies, especially bank-affiliated ones: VCBS (Vietcombank), BSC (BIDV), Vietinbank Securities (CTS), MBS (MB Bank), ACBS (ACB), VPBankS, TCBS (Techcombank), SHS; plus SSI, Vietcap (VCI), HSC, VNDirect, KBSV, Mirae Asset VN, Yuanta VN, Rong Viet (VDSC), Agriseco. Use their published annual/semi-annual strategy outlooks and quarterly market reports.
2. Forecast scoreboard (the key chart): for the 2022, 2023, 2024, 2025 and 2026 year-ahead outlooks, each desk's published VN-Index year-end base-case target and publish date, then the actual VN-Index close for that year (HOSE or a named outlet). Target >= 4 desks x >= 3 years.
3. Latest 2027 (or 2026H2) outlooks published Sep-Nov 2026: VN-Index target, market EPS growth, forward P/E, top sectors, FTSE upgrade inflow estimates, margin debt, key risks. If 2027 outlooks are not out, take the newest available and say so.
4. Recurring desk insights with numbers: margin debt vs market tops (margin loans / market cap), new retail accounts (VSDC) vs tops, foreign net-selling streaks 2023-2026, earnings-season patterns (Q4 results in Jan, AGM season Apr-May), bank credit growth vs index.
5. Table A "Target scoreboard": id, desk, outlook year, publish date, base target, actual close, error %, label, URL.
6. Table B "Latest outlook": id, desk, date, metric, figure, label, URL.
7. Table C "Recurring patterns": id, pattern, metric and values, period, label, URL.
""", "Table A has >= 12 rows across >= 4 desks with actual closes filled; Table B >= 10 rows dated 2026; every VERIFIED row has URL and date; LESSONS/INSIGHTS/FORESIGHTS each carry an agent rule; 2 CSV blocks (one is the scoreboard).", "total rows in Tables A-C"),
"credit": ("Credit, banking and crisis history: FiinRatings/FiinGroup and the data behind Vietnam's boom-bust cycles", """Out of scope: fund-manager letters (houses lane) and brokerage index targets (brokers lane); editing any other file.

## Task
1. FiinRatings (licensed credit rating agency) and FiinGroup/FiinPro: reports on the corporate bond market (issuance, maturities 2023-2027, defaults/late payments, Decree 65/2022 and Decree 08/2023 effects), bank sector outlook (NPLs, credit growth, NIM, restructured loans), real-estate developer leverage, and their 2026-2027 outlooks. Also Moody's/S&P/Fitch sovereign rating history for Vietnam (dates and grades).
2. Crisis-history table (one row per episode): episode, peak date and VN-Index level, trough date and level, drawdown %, months to trough, months to regain prior peak, trigger, policy response (SBV rate moves, decrees), label, URL. Episodes: 2007-09, 2011-12, 2018, 2020 Covid, 2022, 2025 tariff shock, and any 2026 drawdown.
3. Macro series for charts (annual 2007-2026, as far back as found): SBV refinancing rate, CPI inflation, credit growth %, VN-Index year-end close, market trailing P/E at year-end, corporate bond issuance (VND trillion), number of securities accounts (VSDC).
4. Bank/bond stress indicators 2022-2026: NPL ratio (on-balance and broad), bond late-payment value, SCB/Van Thinh Phat facts (amounts, dates), Novaland restructuring.
5. Table A "Crisis episodes", Table B "Macro series" (also as CSV), Table C "Credit outlook 2026-2028" (who, date, metric, figure, URL).
""", "Table A covers all listed episodes (labelled NOT FOUND fields allowed); Table B has >= 5 series with >= 10 years each where available; Table C >= 8 rows dated 2025-2026 including >= 3 from FiinRatings/FiinGroup; every VERIFIED row has URL and date; LESSONS/INSIGHTS/FORESIGHTS each carry an agent rule.", "total rows in Tables A-C"),
}
for lane, (title, body, done, nname) in lanes.items():
    (root / f"vnlessons-brief-{lane}.md").write_text(hdr(lane, title) + "Out" + body[3:] + "\n" + common + tail(lane, done, nname), encoding="utf-8")
    print(lane, "ok")
