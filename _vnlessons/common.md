## Evidence rules
- Allowed, by weight: the institution's own published reports, outlooks, monthly/quarterly letters, investor presentations and AGM documents (PDF or web); regulator/central bank/exchange data (SSC/UBCKNN, SBV, HOSE, HNX, VSDC, GSO, MoF); index providers (FTSE Russell, MSCI); dated reporting from named outlets (Reuters, Bloomberg, Nikkei Asia, FT, VnExpress, VnEconomy, CafeF, Vietstock, Tuoi Tre, Thanh Nien, The Investor, Vietnam Investment Review, Dau Tu).
- Excluded as evidence: forums (F319, F247), social media, YouTube, SEO aggregators that copy each other, undated blog posts.
- A forecast is a claim about what the institution expects, not a fact: record who, when (publish date), and the exact figure. Never present it as an outcome.
- Verbatim quotes: check each appears on the fetched page by script (normalise whitespace and diacritics) before writing it; drop quotes not found and lower the label.
- Label every claim: VERIFIED (primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own marketing page only), NOT FOUND, UNVERIFIED. Never invent figures, dates, names or URLs. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals. Named public executives/strategists quoted in media are fine.
3. Search and read sources in Vietnamese and English. Write findings in English, keeping key Vietnamese terms in brackets where useful.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text (write USD).
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need. Throwaway files go in `_vnlessons/`.
6. Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool", and `/goal resume` replays it. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, or `*** Update File: <path>` with context hunks, and ends `*** End Patch`. One file per call; no `@@ -0,0 +1 @@` unified-diff headers.
8. Do not read or edit other lanes' output files, `.coop/`, or `.lavish/`.

## Output structure (every lane)
1. Method and evidence limits (what was blocked).
2. The lane's tables (below), every row with label, URL, publish date.
3. LESSONS: 6-10 bullets, each "lesson -> evidence row ids -> what an AI agent investing in Vietnam should do differently (one concrete rule)".
4. INSIGHTS (current drivers, 2025-2026): 5-8 bullets, same format.
5. FORESIGHTS (2026-2028 house views): 5-8 bullets, each with who forecasts it, date, figure, and a "what would prove it wrong" signal an agent can monitor.
6. Chart-ready data: at least 2 small CSV blocks (```csv) of numbers that can be plotted (time series or comparisons), each column labelled with units and a source id per row.
7. Where sources agree / conflict.
8. Sources (numbered: title, institution, URL, publish date, accessed date).
