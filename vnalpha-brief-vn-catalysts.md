# Brief vn-catalysts: Vietnam-specific fundamental catalysts and information edges for AI agents

Folder: this folder. Output file: `vnalpha-vn-catalysts.md`. Throwaway files go in `_vnalpha/`. Today is 2026-11-27 (UTC+7).

Context: We are building a research synthesis and visual HTML report on how AI agents can find fundamental alpha in the Vietnam stock market (HOSE, HNX, UPCoM), grounded in Fundamental Research Labs' Catalyst Bench v0.5 (Nov 2026). In Catalyst Bench, frontier LLM agents (Sonnet 5.5, Opus 5.5) achieved annualized Information Ratios of 1.39-1.53 over a quarter (beating 98-99% of random portfolios, with 57-70% stock-specific alpha after 20 Barra/JKP factors) via two winning modes: (a) Multi-agent bottom-up research (69-105 searches/stock) catching idiosyncratic catalysts like lock-up expiries (Karman), guidance-math shortfalls (Lennox), and peer read-through mispricings (Booz Allen); and (b) Single-agent top-down thematic sorting (IR 1.42 with 15x fewer searches) identifying one sector macro driver and sorting stocks by exposure. Another agent (`vn-micro`) covers Vietnam market microstructure, trading rules, short-selling constraints, liquidity, and KRX/FTSE status; a third agent (`vn-stack`) covers Vietnam data APIs, filing portals, OCR/VAS parsing, and point-in-time agent architecture. Stay strictly on **Vietnam-specific fundamental catalysts, information asymmetries, and real 2024-2026 market examples**.

Out of scope: Do not research or write about trading fees, settlement cycles (T+2/T+2.5), KRX technical details, short-selling mechanics, or API/scraping vendor comparisons (those belong to `vn-micro` and `vn-stack`). Do not edit or write any other lane's output files.

## Task
1. Build a comprehensive taxonomy of **10 to 12 distinct, recurring quarterly-horizon (1-13 week) fundamental catalyst families** in the Vietnam equity market where autonomous AI agents can systematically beat retail-dominated consensus. Cover both **Bottom-Up Idiosyncratic** catalysts and **Top-Down Thematic / Policy-Sort** catalysts, including at least:
   - Audited vs. unaudited financial statement discrepancies (BCTC tu lap vs. kiem toan / soat xet) and Circular 96/2020/TT-BTC disclosure deadlines
   - Supply/dilution/ownership events (ESOP issuances, private placement lock-up expiries, major shareholder/insider trading registrations, SCIC/state divestments)
   - Foreign Ownership Limit (FOL) room dynamics and index/ETF rebalance flows (VN30, VNDiamond, VNFinLead, FTSE/MSCI)
   - SBV monetary/credit policy & bank credit growth quotas (room tin dung) and Circular-driven NPL/provisioning shifts
   - Real estate legal-approval unblocking (Land Law 2024, project construction/sales permits, pre-sales / nguoi mua tra tien truoc jumps)
   - Power/energy/infrastructure policy & public investment disbursement (PDP8, EVN tariff/PPA updates, major transport/industrial-park approvals)
   - Monthly operational & trade/customs read-throughs (monthly company KPIs like MWG/PNJ/FPT, General Department of Customs export data, VSA steel, VAMA autos, commodity spreads)
   - Trade/tariff & FDI supply-chain shifts (US tariff policy, anti-dumping/origin rulings affecting textiles, seafood, wood, steel, industrial parks)
   - Peer read-throughs & group/ecosystem contagion (bank-developer cross-exposures, corporate bond maturity walls, parent-subsidiary earnings)
   - AGM (DHDCD) guidance math & corporate action setups (conservative vs. aggressive annual plans, cash/stock dividend traps, M&A/backdoor listings)
2. For each catalyst family, collect these exact fields:
   - Catalyst ID & Name
   - Catalyst Bench Analogue (`Bottom-Up Idiosyncratic` or `Top-Down Thematic Sort`)
   - Typical Horizon / Lead Time (weeks)
   - Primary Vietnamese Public Source(s) (exact portal/report/disclosure type)
   - Why Retail / Market Consensus Misprices It (specific behavioral or coverage gap)
   - How an AI Agent Captures the Edge (exact research/modeling workflow, e.g., footnote diffing, guidance arithmetic, cross-ticker read-through)
   - At least one **real, dated 2024-2026 Vietnam stock example** (ticker, event date, catalyst detail, observed price/earnings outcome) with source URL and date
   - Evidence Label (`VERIFIED`, `PARTIAL`, `CLAIMED`, `NOT FOUND`, `UNVERIFIED`)
3. Score and rank all 10-12 catalyst families using this rubric (scale 1-5 per criterion, max 20):
   - **Agent Edge over Human/Retail (1-5)**: Does systematic multi-document reading, Vietnamese-to-English synthesis, or cross-ticker math give an AI agent a decisive advantage?
   - **Signal Strength & Price Impact (1-5)**: Magnitude and reliability of post-catalyst price move over 1-13 weeks.
   - **Breadth & Recurrence (1-5)**: How many liquid tickers and how often per year this catalyst occurs (critical for Catalyst Bench statistical power).
   - **Public Data Availability (1-5)**: Can an agent observe the signal legally from public filings/news before full price-in?
   - **Cap rule**: Any catalyst family without at least one VERIFIED dated 2024-2026 Vietnam market example is capped at 3 on Signal Strength. Tie-break: higher Agent Edge, then higher Breadth.
4. Include a short extra table: **5 High-Risk "False Catalysts" / Value Traps in Vietnam** where naive or weaker LLM agents (like Luna/GLM in Catalyst Bench) are likely to lose money (e.g., rumor-driven penny pumps, manipulative insider announcements, unaudited profit spikes reversed at audit, aggressive AGM plans never met, high-dividend traps with dilution).

## Evidence rules
- Allowed, by weight: Official exchange/regulator disclosures (HOSE, HNX, SSC, SBV, GSO, Vietnam Customs), audited corporate filings (BCTC), dated reporting from established Vietnamese and international financial outlets (VnEconomy, CafeF, Vietstock, Dau Tu Chung Khoan / tinnhanhchungkhoan, Tuoi Tre, VnExpress, Reuters, Bloomberg), and published brokerage research notes (SSI, HSC, VCSC/Vietcap, VNDirect, MBS, Dragon Capital, VinaCapital).
- Excluded as evidence: Stock forums (F319, F247), Zalo/Telegram rumor groups, anonymous social media posts, SEO listicles copying each other.
- If the output carries verbatim quotes, check each one appears on the fetched page by script (normalise whitespace and diacritics) before writing it; a quote not found on the page is dropped and the claim's label lowered.
- Label every claim: VERIFIED (independent or primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page only), NOT FOUND, UNVERIFIED. Never invent tickers, dates, percentages, or price moves. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in Vietnamese and English (prefer Vietnamese primary/financial sources for local events). Write findings in English (Vietnamese financial terms like BCTC, room tin dung, DHDCD may be kept in parentheses).
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool", and `/goal resume` replays it. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, or `*** Update File: <path>` with context hunks, and ends `*** End Patch`. One file per call; no `@@ -0,0 +1 @@` unified-diff headers.

## Output
`vnalpha-vn-catalysts.md`:
- Method and evidence limits
- Catalyst Taxonomy Table (10-12 rows with all required fields, labels, URLs, dates)
- Scores and Ranking Table (rubric scores, total out of 20, tie-breaks)
- Top 3 Deep-Dive Case Studies (mirroring Catalyst Bench's Lennox/Booz Allen/Karman style: setup, what a weak agent misses, what a deep agent finds, catalyst & outcome)
- 5 High-Risk False Catalysts / Traps for Naive Agents
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered, with URL and date)

## Done when
- Every catalyst row (10-12 rows) has all required fields filled or labelled NOT FOUND.
- Every VERIFIED claim and every 2024-2026 ticker example has a real URL and date.
- The ranking strictly follows the rubric and cap rule above.
- Re-read `vnalpha-vn-catalysts.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t3d "vn-catalysts finished: N rows, file vnalpha-vn-catalysts.md"
(replace N with the real catalyst row count). If you could not finish, still send it with the true state, for example "vn-catalysts finished: partial, file vnalpha-vn-catalysts.md". If you receive a fix request later, send it again when the fixes are done.
