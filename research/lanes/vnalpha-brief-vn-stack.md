# Brief vn-stack: Vietnam financial data infrastructure, point-in-time pipelines, and AI agent architecture

Folder: this folder. Output file: `vnalpha-vn-stack.md`. Throwaway files go in `_vnalpha/`. Today is 2026-11-27 (UTC+7).

Context: We are building a research synthesis and visual HTML report on how AI agents can find fundamental alpha in the Vietnam stock market (HOSE, HNX, UPCoM), grounded in Fundamental Research Labs' Catalyst Bench v0.5 (Nov 2026). Catalyst Bench showed two critical engineering foundations: (1) strict **point-in-time (PIT)** data & search (signed cutoff proxy via Exa Snapshot, EDGAR acceptance timestamps, blocking cumulative/restated views because El Lahib et al. showed date-filtered web search leaks future info on 71% of queries); and (2) **agent architecture & model tiering** — Frontier models (Sonnet/Opus) running deep multi-agent analyst+PM loops achieved IR 1.39-1.53 (69-105 searches/stock), while a single-agent thematic sorter achieved IR 1.42 with 15x fewer searches (1,248 vs 19,559), whereas weak/cheap models (GLM/Luna) failed to beat random portfolios. Another agent (`vn-catalysts`) covers Vietnam-specific fundamental catalysts and stock examples; a second agent (`vn-micro`) covers Vietnam market microstructure, trading rules, short-selling constraints, liquidity, and KRX/FTSE status. Stay strictly on **Vietnam financial data sources/APIs, official filing formats, Vietnamese OCR/VAS parsing pitfalls, point-in-time backtesting engineering, and concrete agent system architecture**.

Out of scope: Do not research market microstructure rules (KRX/FTSE/T+2/fees) or stock-specific catalyst case studies (`vn-catalysts`, `vn-micro`). Do not edit or write any other lane's output files.

## Task
1. Survey and verify **12 to 15 Vietnam financial data sources, official portals, brokerage APIs, and open-source libraries** usable by an AI equity research/trading agent:
   - Official portals: SSC IDS (`ids.ssc.gov.vn` / `congbothongtin.ssc.gov.vn`), HOSE (`hsx.vn`), HNX (`hnx.vn`), VSDC (`vsd.vn`)
   - Commercial data platforms/APIs: FiinGroup (FiinPro-X / FiinTrade), WiGroup (WiChart / WiData), Vietstock (VietstockFinance), CafeF, Simplize, FireAnt, Wichart/Fialda
   - Brokerage market-data & execution APIs: SSI FastConnect (Data & Trading), DNSE (Lightspeed/EntradeX Open API), TCBS (TCInvest API), VNDirect (DChart/API)
   - Open-source Python ecosystem: `vnstock` (v3 / VCI / TCBS / MSN connectors), Vietnamese financial news/filing scrapers or MCP tools
2. For each of the 12-15 sources, collect these exact fields:
   - Source Name & Category (Official Portal / Commercial Data / Broker API / Open-Source)
   - Data Coverage (OHLCV, BCTC/Financials, Footnotes/PDFs, Corporate Actions, Insider Filings, Broker Reports, News, Order Execution)
   - Data Format & Machine-Readability (JSON API, Excel/CSV, Structured HTML, Scanned PDF)
   - Point-in-Time (PIT) Timestamp Support (Does it preserve original filing date & unaudited vs. audited history, or overwrite with restated numbers?)
   - Access / Pricing Tier (Free, Public/Scrapable, Retail Broker Account, Paid Subscription/Enterprise)
   - Evidence Label (`VERIFIED`, `PARTIAL`, `CLAIMED`, `NOT FOUND`, `UNVERIFIED`), URL, Date
3. Document **6-8 Vietnam-Specific Data & Engineering Pitfalls** for LLM agents (with concrete engineering mitigations):
   - Scanned Vietnamese PDFs (BCTC footnotes / thuyet minh, AGM resolutions, land permits) & Vietnamese diacritic/table OCR error modes
   - VAS (Vietnamese Accounting Standards) vs. IFRS traps that fool US-trained LLMs (e.g., real estate pre-sales / nguoi mua tra tien truoc, bank NPL & restructured loans, unrealized FX revaluation, intra-group receivables)
   - Restated BCTC look-ahead leakage (vendor DBs overwriting Q4 unaudited with audited figures without as-of dates)
   - Vietnamese web/search temporal leakage & rumor/PR-article contamination (CafeF/Vietstock SEO rewrites, paid PR articles vs. primary SSC filings)
   - Survivorship bias (delistings from HOSE to UPCoM, mergers, ticker changes)
   - Token cost & latency scaling (Catalyst Bench's 320 stocks x 13 weeks = thousands of USD; how to engineer a cost-optimal hybrid stack for Vietnam)
4. Score the 12-15 data sources on **Agent Readiness (scale 1-5 per criterion, max 20)**:
   - **Coverage Breadth (1-5)**
   - **Machine-Readability / API Quality (1-5)**
   - **Point-in-Time Integrity (1-5)** (capped at 2 if vendor overwrites unaudited with restated data or lacks filing timestamps)
   - **Accessibility / Cost-Efficiency (1-5)**
5. Propose a concrete **Hybrid Vietnam Alpha Agent Architecture** directly adapted from Catalyst Bench (combining Single-Agent Thematic Macro/Policy Sorter + Multi-Agent Deep Catalyst Analyst + Deterministic VAS/Footnote Extractor + Local PIT Snapshot Store + Portfolio Risk/Execution Layer), including a realistic **weekly compute/API cost model** for covering 60-100 liquid Vietnam stocks.

## Evidence rules
- Allowed, by weight: Official API documentation (SSI, DNSE, TCBS, FiinGroup, WiGroup, vnstock GitHub/docs), official portal specs (SSC, HOSE, HNX, VSDC), Vietnamese accounting circulars (Circular 200/2014/TT-BTC, Circular 96/2020/TT-BTC), engineering/finance papers or credible developer/quant writeups with dates.
- Excluded as evidence: Unverified marketing claims treated as VERIFIED (mark vendor-only claims as CLAIMED), dead links, forums without code/docs.
- If the output carries verbatim quotes, check each one appears on the fetched page by script (normalise whitespace and diacritics) before writing it; a quote not found on the page is dropped and the claim's label lowered.
- Label every claim: VERIFIED (independent or primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page only), NOT FOUND, UNVERIFIED. Never invent API endpoints, pricing numbers, or features. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in Vietnamese and English. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool", and `/goal resume` replays it. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, or `*** Update File: <path>` with context hunks, and ends `*** End Patch`. One file per call; no `@@ -0,0 +1 @@` unified-diff headers.

## Output
`vnalpha-vn-stack.md`:
- Method and evidence limits
- Vietnam Data & API Landscape Table (12-15 rows with all required fields, labels, URLs, dates)
- Agent Readiness Scores & Ranking Table
- Vietnam Data, VAS & Point-in-Time Pitfalls Table (6-8 rows with concrete mitigations)
- Hybrid Vietnam Alpha Agent Architecture (components, dataflow, model tiering, weekly cost estimate)
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered, with URL and date)

## Done when
- Every data source row (12-15 rows) has all fields filled or labelled NOT FOUND, with vendor-only specs labelled CLAIMED and independently/docs-verified specs labelled VERIFIED.
- Every PIT/VAS pitfall has a concrete engineering mitigation.
- Re-read `vnalpha-vn-stack.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t3d "vn-stack finished: N rows, file vnalpha-vn-stack.md"
(replace N with the real data-source row count). If you could not finish, still send it with the true state, for example "vn-stack finished: partial, file vnalpha-vn-stack.md". If you receive a fix request later, send it again when the fixes are done.
