# Brief vn-micro: Vietnam market microstructure, trading constraints, and Catalyst Bench adaptation

Folder: this folder. Output file: `vnalpha-vn-micro.md`. Throwaway files go in `_vnalpha/`. Today is 2026-11-27 (UTC+7).

Context: We are building a research synthesis and visual HTML report on how AI agents can find fundamental alpha in the Vietnam stock market (HOSE, HNX, UPCoM), grounded in Fundamental Research Labs' Catalyst Bench v0.5 (Nov 2026). Catalyst Bench v0.5 traded 320 large-cap US stocks (8 sectors x 40 stocks, USD 1M per sector desk), weekly on Mondays at close, allowing up to 5% short per stock, with trading costs of 5 bps half-spread + 1 bp fee + sqrt market impact + 30 bps/yr short borrow, evaluated by annualized Information Ratio (IR) vs. equal-weighted sector baskets and adjusted for 20 Barra/JKP factors. Another agent (`vn-catalysts`) covers Vietnam-specific fundamental catalysts and stock examples; a third agent (`vn-stack`) covers Vietnam data APIs, filing portals, OCR/VAS parsing, and point-in-time agent architecture. Stay strictly on **Vietnam market microstructure, regulatory/execution constraints as of 2026, liquidity/breadth, factor structure, and how Catalyst Bench must be adapted for Vietnam**.

Out of scope: Do not research individual stock catalyst case studies (`vn-catalysts`) or API/data-vendor/OCR pipelines (`vn-stack`). Do not edit or write any other lane's output files.

## Task
1. Verify the exact **2026 Vietnam equity market microstructure & regulatory rules** across HOSE, HNX, and UPCoM:
   - **Short selling & derivatives status (as of late 2026)**: Can investors short single stocks on HOSE/HNX? What is the exact status of securities borrowing/lending (SBL), intraday trading (T+0), VN30 index futures (`VN30F1M`), and covered warrants (CW) as hedging/short-expression proxies?
   - **Settlement & KRX / Non-Prefunding (NPF) / CCP / FTSE EM Upgrade status (2024-2026)**: Exact verified timeline and current status as of Nov 2026 of Circular 68/2024/TT-BTC (NPF for foreign institutions), KRX trading system go-live, Central Counterparty (CCP), and FTSE Russell Secondary Emerging Market upgrade (announced/effective dates and conditions).
   - **Trading friction & price limits**: Daily price bands (HOSE, HNX, UPCoM), lot sizes, tick sizes, brokerage commission ranges, securities transaction tax (0.1% on sell value), dividend/transfer taxes, and ceiling/floor lockup ("tran/san") liquidity risk.
   - **Market participants & behavioral structure**: Verified retail vs. institutional vs. foreign share of daily trading value, margin lending rules (max initial margin / leverage ratio under SSC rules) and total market margin debt scale (2025-2026).
2. Analyze **Universe, Liquidity & Statistical Breadth** (Catalyst Bench's "320 stocks = statistical power" requirement):
   - Verify total listed companies across HOSE, HNX, UPCoM and how many stocks meet realistic liquidity thresholds (e.g., ADTV >= 10B VND, >= 20B VND / ~USD 0.8M, >= 50B VND / ~USD 2M).
   - Verify sector composition and concentration of VN-Index / HOSE (e.g., Banks, Real Estate, Financials/Brokerages, Materials/Steel, Consumer/Retail, Utilities/Energy, Industrials/Tech) — why 8 equal sectors of 40 liquid stocks is impossible in Vietnam, and what realistic Vietnam sector-desk structure works instead.
3. Analyze **Vietnam Factor Structure vs. Barra/JKP 20-Factor Attribution**:
   - Which standard factors (size, liquidity, momentum, short-term reversal, value, profitability, volatility/beta) behave differently in Vietnam based on empirical/academic or brokerage studies (2020-2026)?
   - How should an agent portfolio in Vietnam be benchmarked (VN-Index vs. VN100 vs. equal-weighted liquid basket vs. sector-neutral long-only active weights)?
4. Build a **Catalyst Bench US vs. Vietnam Adaptation Matrix** (at least 10 dimensions: Universe size, Sector desks, Shorting/Negative views, Rebalance cadence, Execution/Fill risk, One-way trading cost, Benchmark/Scoring, Factor attribution, Liquidity/Capacity, Market-structure alpha traps) and score each adaptation constraint by **Severity for Agent Alpha (1-5)** and **Workaround Feasibility (1-5)**.

## Evidence rules
- Allowed, by weight: Official regulatory documents and exchange rules (SSC / UBCKNN, Ministry of Finance Circulars e.g. 68/2024, HOSE, HNX, VSDC), FTSE Russell / MSCI official press releases, published brokerage/institutional reports (SSI, Vietcap, HSC, VNDirect, Dragon Capital, VinaCapital, FiinGroup, World Bank/IMF), peer-reviewed or working papers on Vietnam equity factors, and dated reporting from major outlets (Reuters, Bloomberg, VnEconomy, CafeF, Vietstock, The Investor).
- Excluded as evidence: Forums (F319, F247), social media, undated blog posts without primary citations.
- If the output carries verbatim quotes, check each one appears on the fetched page by script (normalise whitespace and diacritics) before writing it; a quote not found on the page is dropped and the claim's label lowered.
- Label every claim: VERIFIED (independent or primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page only), NOT FOUND, UNVERIFIED. Never invent numbers, dates, or regulatory status. If late-2026 status is unavailable, state the latest verified date and mark PARTIAL/NOT FOUND.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in Vietnamese and English. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool", and `/goal resume` replays it. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, or `*** Update File: <path>` with context hunks, and ends `*** End Patch`. One file per call; no `@@ -0,0 +1 @@` unified-diff headers.

## Output
`vnalpha-vn-micro.md`:
- Method and evidence limits
- Verified 2026 Vietnam Market Rules & Infrastructure Table (with labels, URLs, dates)
- Universe, Liquidity & Sector Concentration Table
- Catalyst Bench US vs. Vietnam Adaptation Matrix (10+ rows with Severity 1-5, Workaround Feasibility 1-5, concrete agent design adaptation)
- Vietnam Factor Structure & Benchmarking Design (how to strip factor tilts and measure true IR in Vietnam)
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered, with URL and date)

## Done when
- Every rule, regulatory milestone (KRX, Circular 68, CCP, FTSE), and cost parameter is verified with URL and date or explicitly marked NOT FOUND / PARTIAL.
- The Adaptation Matrix has >= 10 rows with concrete workarounds and scores.
- Re-read `vnalpha-vn-micro.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t3d "vn-micro finished: N rows, file vnalpha-vn-micro.md"
(replace N with the real Adaptation Matrix row count). If you could not finish, still send it with the true state, for example "vn-micro finished: partial, file vnalpha-vn-micro.md". If you receive a fix request later, send it again when the fixes are done.
