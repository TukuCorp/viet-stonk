# Brief vnbeat_etf_dom: Domestic HOSE-listed low-cost Vietnam index ETFs (fees, returns, tracking, liquidity, holdings)

Folder: this folder. Output file: `vnbeat-etf-dom.md`. Throwaway files go in `_vnbeat/`. Today is 2026-11-30 (UTC+7).
Context: We are building a small-capital agentic investing system for Vietnamese equities and previously benchmarked it against 12 Vietnam active equity funds (1.5-2.5% TER) and the VN-Index. Now we need a rigorous benchmark against **domestic HOSE-listed low-cost passive ETFs** so we know the real net-of-fee passive hurdle. Another agent (`vnbeat_etf_off`) covers offshore Vietnam ETFs (VNM, XFVT, Fubon 00885.TW, ACE VN30) and index methodology rules; stay strictly on domestic Vietnam-listed ETFs, their factsheets, fees, returns, liquidity, and HOSE ETF trading/tax rules.
Out of scope: Offshore/foreign-listed ETFs (VNM, XFVT, Fubon, Korean ETFs), active open-end mutual funds (VESAF, VEOF, DCDS, etc.), broker trading APIs, and editing any existing files (`vnbeat-funds.md`, `vnbeat-quant.md`, `vnbeat-agents.md`, or `.lavish/*`).

## Task
1. **Candidate List (10-12 domestic HOSE-listed equity ETFs):** Collect primary-source data on all major Vietnam-listed equity ETFs:
   - VN30 trackers: `E1VFVN30` (DCVFMVN30), `FUESSV30` (SSIAM VN30), `FUEMAV30` (MAFM VN30), `FUEKIV30` (KIM Growth VN30)
   - Thematic / Factor / Broad trackers: `FUEVFVND` (DCVFMVN Diamond), `FUEMAVND` (MAFM VNDIAMOND), `FUESSVFL` (SSIAM VNFIN Lead), `FUEKIVFS` (KIM Growth VNFINSELECT), `FUEDCMID` (DCVFMVN Mid Cap), `FUEVN100` (VinaCapital VN100 ETF), `FUEIP100` (IPAAM VN100), and `FUEBFVND` or `FUEABVND` if active.
2. **Exact fields per ETF (in one clean Markdown table):**
   - Ticker, Full Name, Issuer (AMC), Benchmark Index, Inception Date
   - AUM (VND B and USD M, with as-of date)
   - Management Fee (%/yr) and Total Expense Ratio / TER (%/yr, distinguish clearly; do not confuse management fee with TER)
   - NAV Returns in VND: YTD 2026, 1Y, 3Y (cumulative or annualized — label clearly), 5Y (cumulative or annualized — label clearly), and exact as-of date
   - Tracking Error / Tracking Difference vs benchmark index (if reported in factsheet/annual report; else NOT FOUND)
   - Liquidity: Average Daily Trading Value (ADTV in VND B) or Avg Daily Volume, and typical bid-ask spread / premium-discount to NAV if reported
   - Top-3 Holdings and combined Top-3 or Top-10 weight % (specifically note VIC / Vingroup or bank sector weight %)
   - Evidence Label, Primary Source URL, Date
3. **HOSE Domestic ETF Cost & Tax Rules Table:** Verify from primary/official sources (HOSE, VSDC, Circulars, AMC prospectuses):
   - Retail brokerage commission range on HOSE ETFs (standard vs zero-fee promos)
   - Securities transfer tax on ETF sale (confirm whether 0.1% PIT applies on HOSE ETF sales just like stocks, and whether dividend/redemption taxes differ)
   - Creation/redemption unit size (e.g., 100,000 ETF units) and Authorized Participant (AP) structure
   - Foreign Ownership Limit (FOL) rule for domestic ETFs (confirm whether domestic ETFs have 100% foreign room and how `FUEVFVND` gives access to FOL-full stocks like FPT, MWG, PNJ, TCB, ACB)
4. **Scoring & Ranking Rubric (/15):** Score each ETF as a *passive benchmark / core beta alternative* for a Vietnam investor:
   - Fee / TER competitiveness (0-3: 3 = TER <=0.80%, 2 = 0.81-1.05%, 1 = 1.06-1.30%, 0 = >1.30% or NOT FOUND)
   - Liquidity / Tradability (0-3: 3 = ADTV >=20B VND, 2 = 5-20B VND, 1 = 1-5B VND, 0 = <1B VND or NOT FOUND)
   - Index Diversification / Low Single-Stock Concentration (0-3: 3 = max single stock <=10% & balanced sectors, 2 = max 10-15% or sector-tilted, 1 = >15% single stock or >60% one sector, 0 = NOT FOUND)
   - Historical NAV Performance vs VN-Index (0-3: 3 = beat VN-Index on 3Y & 5Y, 2 = roughly matched +/-2%/yr, 1 = lagged >2%/yr, 0 = insufficient history/NOT FOUND)
   - Structural Edge / FOL Access (0-3: 3 = captures FOL-full blue chips or midcap alpha unavailable in plain VN30, 2 = clean broad-market beta, 1 = narrow single-sector beta, 0 = redundant/subscale)
   - Cap: any criterion with no primary/independent evidence is capped at 1. Tie-break: lower TER, then higher AUM.

## Evidence rules
- Allowed, by weight: AMC official monthly factsheets/PDFs and prospectuses (Dragon Capital / DCVFM, SSIAM, VinaCapital, Mirae Asset / MAFM, KIM Vietnam, IPAAM), HOSE / VSDC official data, SSC / Ministry of Finance circulars, dated financial press (Cafef, Vietstock, VnEconomy, StoxPlus/FiinGroup, Bloomberg/Reuters).
- Excluded as evidence: forums, social media, anonymous blogs, undated SEO listicles.
- Behind every number and key claim, keep the exact sentence or snippet from the source and its URL next to the row or in a verifiable note, so the caller can check it in seconds.
- Label every claim: VERIFIED (official/primary factsheet or independent source seen; URL and date), PARTIAL, CLAIMED (issuer marketing page without dated factsheet), NOT FOUND, UNVERIFIED. Never invent figures, AUM, TER, or returns. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in both Vietnamese and English (AMC factsheets in Vietnam are often PDFs in VN or EN). Write findings in English with Vietnamese official names/terms where helpful.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with Python scripts and keep only the fields you need.
6. Search budget: about 12 searches per item group (max ~35-40 searches total). At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin", instead of looping. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`).

## Output
`vnbeat-etf-dom.md`:
1. Method and evidence limits
2. Domestic Vietnam ETF Master Table (10-12 rows, all fields, labels, URLs, dates)
3. HOSE ETF Cost, Tax & FOL Rules Table
4. Scores and Ranking (/15 rubric)
5. Active Funds vs Domestic Passive ETFs vs Agentic Hurdle (concise synthesis: exact bps fee gap, return gap, cash-drag gap)
6. What the sources agree on (5 bullets)
7. Where sources conflict or are thin
8. Sources (numbered, with URL and date)

## Done when
- At least 10 domestic HOSE ETFs are in the master table, every cell filled or labelled NOT FOUND.
- Every VERIFIED claim has a URL and date.
- TER is clearly distinguished from management fee.
- Ranking uses only the /15 rubric above.
Re-read `vnbeat-etf-dom.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t5p "vnbeat_etf_dom finished: N rows, file vnbeat-etf-dom.md"
(replace N with the real total row count across tables; t5p is the literal caller address). If you could not finish, still send it with the true state.
