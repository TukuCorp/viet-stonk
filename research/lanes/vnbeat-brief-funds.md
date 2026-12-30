# Brief vnbeat_funds: Vietnam Active Fund Benchmarks, Fee Drag & Structural Blind Spots (2019-2026)

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnbeat-funds.md`. Throwaway files go in `_vnbeat/`. Today is 2026-11-29 (UTC+7).
Context: We are designing an agile, small-capital agentic investing system to beat both the VN-Index and Vietnam's top active funds (VinaCapital, Dragon Capital, and peers). Existing project files (`vnlessons-houses.md`) already covered high-level crisis episodes and 10Y/5Y USD numbers for 3 offshore funds (VOF, VEF, VNH). Another agent (`vnbeat_quant`) covers empirical quant factors and flow signals; a third agent (`vnbeat_agents`) covers agentic trading architectures and Vietnam broker execution APIs. Stay strictly on active fund performance, fees, holdings structure, and institutional constraints.
Out of scope: Macro/GDP forecasts, broker VN-Index target scoreboards, crisis narratives already in `vnlessons-houses.md`, quant factor backtests, or broker trading APIs. Do not edit any other lane's files.

## Task
1. Build a verified benchmark table of 10-12 major Vietnam active equity funds (mix of domestic open-end and offshore funds):
   - VinaCapital: **VESAF** (small/mid-cap), **VEOF** (large-cap), **VMEEF** (modern economy)
   - Dragon Capital: **DCDS** (formerly VF1), **DCBC** (formerly VF4), **VEIL** (closed-end, focus on fees/AUM/constraints/recent returns)
   - Top peers: **VCBF-BCF**, **VCBF-MGF** (Mid-cap Growth), **SSI-SCA**, **PYN Elite**, **KIM Growth Vietnam**, **Lumen Vietnam Fund** (or **VNH** for comparison)
2. For each fund, collect from official factsheets, Fmarket/FiinGroup/Morningstar/fund-house PDFs (as of latest available 2025 or 2026 date):
   - Fund type (Domestic Open-End / Offshore UCITS / Closed-End) & currency (VND or USD)
   - AUM (latest, in VND bn or USD mn, with date)
   - Performance vs VN-Index: YTD (2026 if available, else 2025), 1Y, 3Y, 5Y (state clearly whether cumulative or annualized CAGR, and currency!)
   - Fee structure: Management fee (%/yr), Total Expense Ratio / TER (if reported), Performance fee (if any), Redemption/subscription fee
   - Portfolio structure: Number of holdings, Top-5 or Top-10 concentration (%), Cash %, top 3 sectors, and top 5 holdings
3. Document **Structural Constraints & Blind Spots** of Vietnam active funds (with primary regulatory or factsheet citations):
   - Regulatory diversification caps (Circular 98/2020/TT-BTC: e.g., max 20% in one issuer/group, max 10% in one company's circulating shares, unlisted limits, derivatives/hedging limits — verify exact articles/percentages!)
   - AUM / liquidity capacity walls (minimum ADTV a USD 200M-1.8B fund needs to build a 3% position without moving the market)
   - Foreign Ownership Limit (FOL) & foreign-room premium traps for offshore funds vs domestic investors
   - Open-end redemption cash drag & forced selling during retail panics
   - Benchmark hugging / Vingroup-weight / IC committee latency
4. Score each **Structural Edge** (6-8 edges an agile small-capital agentic system has over large funds) on a 1-5 scale across: Magnitude of Edge (bps/yr potential), Persistence, Ease of Exploitation by Agents (max 15). Rank them.

## Evidence rules
- Allowed, by weight: official fund monthly factsheets/annual reports (VinaCapital, Dragon Capital, VCBF, SSIAM, PYN Elite, KIM, Lumen), official regulations (Circular 98/2020/TT-BTC, SSC), Fmarket / FiinGroup / Vietstock / CafeF fund league tables with dates.
- Excluded as evidence: forums, Facebook groups, anonymous blogs, unverified SEO listicles.
- If the output carries verbatim quotes, verify each appears on the fetched page by script (normalise whitespace and diacritics) before writing it.
- Behind every number and key claim, keep the exact figure, currency/basis (VND vs USD, cumulative vs CAGR), URL, and as-of date.
- Label every claim: VERIFIED (primary factsheet/regulation seen; URL and date), PARTIAL, CLAIMED (secondary summary or marketing page only), NOT FOUND, UNVERIFIED. Never invent numbers. NOT FOUND is acceptable.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in Vietnamese and English. Write findings in English (keep Vietnamese regulatory/fund names intact).
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question (max ~35 total). At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`).

## Output
`vnbeat-funds.md`:
- Method and evidence limits
- Table 1: Vietnam Active Fund Performance & Fee Benchmark (all 10-12 funds, exact currency & cumulative/CAGR basis, AUM, fees, returns vs VN-Index, label, URL, date)
- Table 2: Portfolio Structure & Concentration (holdings count, top-10 %, cash %, top sectors/names, label, URL)
- Table 3: Verified Institutional & Regulatory Constraints (Circular 98/2020/TT-BTC exact rules, FOL, liquidity walls, cash drag, IC latency, label, URL)
- Table 4: Ranked Structural Edges for a Small-Capital Agentic System (rubric /15)
- Chart-ready CSV block (fund, type, currency, return_3y_pct, return_5y_pct, vnindex_5y_pct, mgmt_fee_pct, aum_usd_m)
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered)

## Done when
Every fund row has all fields filled or labelled NOT FOUND; every return specifies VND vs USD and cumulative vs annualized; every VERIFIED claim has a URL and date; Circular 98/2020/TT-BTC limits are verified from legal text or official summary; ranking follows the /15 rubric. Re-read `vnbeat-funds.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t5p "vnbeat_funds finished: N rows, file vnbeat-funds.md"
(replace N with the real row count across your tables). If partial, still send it with the true state.
