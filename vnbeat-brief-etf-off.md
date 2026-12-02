# Brief vnbeat_etf_off: Offshore Vietnam passive ETFs and Vietnam index methodology structural comparison

Folder: this folder. Output file: `vnbeat-etf-off.md`. Throwaway files go in `_vnbeat/`. Today is 2026-11-30 (UTC+7).
Context: We are building a small-capital agentic investing system for Vietnamese equities and previously benchmarked it against 12 Vietnam active equity funds and the VN-Index. Now we need a benchmark against **offshore Vietnam passive ETFs** and a structural audit of **Vietnam's major equity index methodologies** (VN-Index, VN30, VN Diamond, VNFIN Lead, VN100, VNMidcap, FTSE Vietnam, MarketVector Vietnam Local). Another agent (`vnbeat_etf_dom`) covers domestic HOSE-listed ETFs (E1VFVN30, FUEVFVND, FUESSVFL, FUEDCMID, etc.); stay strictly on offshore/foreign-listed passive Vietnam ETFs and the index construction rules / structural quirks across Vietnam benchmarks.
Out of scope: Domestic HOSE-listed ETF factsheets (handled by `vnbeat_etf_dom`), active funds (VESAF, VEIL, VOF, etc.), broker APIs, and editing any existing files (`vnbeat-funds.md`, `vnbeat-quant.md`, `vnbeat-agents.md`, or `.lavish/*`).

## Task
1. **Offshore Vietnam Passive ETFs Table (5-7 ETFs):** Collect primary-source data on the main foreign-listed passive Vietnam ETFs:
   - `VNM` (VanEck Vietnam ETF — NYSE Arca, MarketVector Vietnam Local Index)
   - `XFVT` / `XVT` (Xtrackers FTSE Vietnam Swap UCITS ETF — Xetra/LSE, synthetic swap)
   - `00885.TW` (Fubon FTSE Vietnam ETF — TWSE, Taiwan)
   - `245710.KS` (ACE Vietnam VN30 ETF, formerly KINDEX Vietnam VN30 — KRX, South Korea)
   - `2804.HK` / `9804.HK` (Premia MSCI Vietnam ETF — HKEX, if still active; note if delisted/merged)
   - `3087.HK` or any other active US/EU/Asia passive Vietnam ETF (e.g., Global X MSCI Vietnam `VNAM` — note if liquidated/active)
   - **Fields per ETF:** Ticker & Exchange, Issuer, Benchmark Index, Replication Structure (Physical vs Synthetic Swap), AUM (USD M, as-of date), TER / Net Expense Ratio (%/yr), NAV/Market Returns in USD (YTD 2026, 1Y, 3Y, 5Y — label cum vs ann and exact as-of date), Tracking Difference / Swap Spread / Premium-Discount to NAV (if reported), Top-3 Holdings & Weight % (explicitly check VIC/VHM/Vingroup %!), Evidence Label, URL, Date.
2. **Vietnam Equity Index Methodology & Structural Quirks Table (7 indices):** Collect official index ground rules (HOSE Index Rules v3.0/v4.0, FTSE Russell, MarketVector/MVIS) for:
   - `VN-Index` (HOSE All-Share)
   - `VN30`
   - `VN Diamond` (`VNDIAMOND`)
   - `VNFIN Lead`
   - `VN100`
   - `VNMidcap`
   - `FTSE Vietnam Index` (and/or `MarketVector Vietnam Local Index`)
   - **Fields per Index:** Index Provider, Constituent Count, Weighting Method (full market cap vs free-float market cap), Single-Stock Cap % and Related-Group Cap % (e.g., 10% single stock, 15% group cap in VN30/VN100 vs uncapped in VN-Index!), Rebalance & Review Frequency, FOL (Foreign Ownership Limit) Rule (e.g., VN Diamond requires >=95% FOL utilization; FTSE Vietnam requires >=2% remaining foreign room -> excludes FOL-full winners!), Current Top-1 & Top-5 Concentration (note VIC / Vingroup weight in 2026), Structural Flaw / Alpha Opening for an Agentic System, Evidence Label, URL, Date.
3. **Passive Index Structural Comparison (Rubric /15):** Rank the 7 indices as *benchmarks / investable passive building blocks* for a small-capital investor:
   - Concentration Risk Control (0-3: 3 = hard single-stock cap <=10% & group cap <=15%, 2 = cap 10-15%, 1 = cap >15% or sector-heavy, 0 = uncapped like VN-Index)
   - FOL-Full Blue-Chip Inclusion (0-3: 3 = explicitly captures FOL-full quality names like FPT/MWG/PNJ, 2 = includes them without penalty, 1 = partially diluted by FOL screens, 0 = excludes FOL-full names like FTSE Vietnam)
   - Breadth / Mid-Cap Coverage (0-3: 3 = 70+ names or dedicated midcap, 2 = 30-69 names, 1 = 15-29 names, 0 = <15 names)
   - Rebalance Turnover / Front-Running Drag (0-3: 3 = low turnover/minimal front-running, 2 = semi-annual moderate turnover, 1 = quarterly high-turnover index-rebalance front-running, 0 = severe)
   - Cost-to-Replicate via ETF (0-3: 3 = accessible via <=0.70% TER ETF, 2 = 0.71-0.95% TER ETF, 1 = >0.95% TER ETF, 0 = no direct ETF)
   - Cap: any criterion with no primary/independent evidence is capped at 1. Tie-break: Concentration Risk Control, then FOL-Full Inclusion.

## Evidence rules
- Allowed, by weight: Official index rulebooks (HOSE/HSX, FTSE Russell, MarketVector), official ETF issuer factsheets/prospectuses (VanEck, DWS Xtrackers, Fubon, Korea Investment Management, Premia Partners, Global X), SEC/UCITS filings, dated financial press (Reuters, Bloomberg, ETF.com, JustETF, Morningstar).
- Excluded as evidence: forums, social media, anonymous blogs, undated SEO summaries.
- Behind every number and key claim, keep the exact sentence or snippet from the page and its URL next to the row or in a verifiable note.
- Label every claim: VERIFIED (official/primary source seen; URL and date), PARTIAL, CLAIMED (issuer marketing page only), NOT FOUND, UNVERIFIED. Never invent figures. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in English (and Vietnamese for HOSE official index rules). Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with Python scripts and keep only the fields you need.
6. Search budget: about 12 searches per item group (max ~35-40 searches total). At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin", instead of looping. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`).

## Output
`vnbeat-etf-off.md`:
1. Method and evidence limits
2. Offshore Vietnam Passive ETFs Table (5-7 rows, all fields, labels, URLs, dates)
3. Vietnam Equity Index Methodology & Structural Quirks Table (7 rows, all fields, labels, URLs, dates)
4. Index Structural Ranking (/15 rubric)
5. Where Low-Cost Passive Wins vs Where an Agentic System Beats It (concise bullets grounded in the data)
6. What the sources agree on (5 bullets)
7. Where sources conflict or are thin
8. Sources (numbered, with URL and date)

## Done when
- All 5-7 offshore ETFs and 7 Vietnam indices are in their tables, every cell filled or labelled NOT FOUND.
- Every VERIFIED claim has a URL and date.
- Delisted/liquidated ETFs (if any, e.g. VNAM/Premia) are explicitly verified and flagged rather than omitted silently.
- Ranking uses only the /15 rubric above.
Re-read `vnbeat-etf-off.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t5p "vnbeat_etf_off finished: N rows, file vnbeat-etf-off.md"
(replace N with the real total row count across tables; t5p is the literal caller address). If you could not finish, still send it with the true state.
