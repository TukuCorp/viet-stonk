# Brief credit: Credit, banking and crisis history: FiinRatings/FiinGroup and the data behind Vietnam's boom-bust cycles

Folder: this folder. Output file: `vnlessons-credit.md`. Throwaway files go in `_vnlessons/`. Today is 2026-11-28 (UTC+7).
Context: We are building a visual HTML page of LESSONS (market history), INSIGHTS (current drivers) and FORESIGHTS (2026-2028 outlook) for the Vietnam stock market (HOSE/HNX/UPCoM), each turned into a rule for an AI-agent fundamental-alpha strategy. Earlier work already covered Catalyst Bench mechanics, microstructure rules (shorting, KRX, FTSE upgrade status, liquidity) and data APIs; do not redo those. Other lanes: `houses` (VinaCapital, Dragon Capital, Dynam), `brokers` (securities-company research desks), `credit` (FiinRatings/FiinGroup, bonds, banking, crisis data). Stay on your slice.
Out of scope: fund-manager letters (houses lane) and brokerage index targets (brokers lane); editing any other file.

## Task
1. FiinRatings (licensed credit rating agency) and FiinGroup/FiinPro: reports on the corporate bond market (issuance, maturities 2023-2027, defaults/late payments, Decree 65/2022 and Decree 08/2023 effects), bank sector outlook (NPLs, credit growth, NIM, restructured loans), real-estate developer leverage, and their 2026-2027 outlooks. Also Moody's/S&P/Fitch sovereign rating history for Vietnam (dates and grades).
2. Crisis-history table (one row per episode): episode, peak date and VN-Index level, trough date and level, drawdown %, months to trough, months to regain prior peak, trigger, policy response (SBV rate moves, decrees), label, URL. Episodes: 2007-09, 2011-12, 2018, 2020 Covid, 2022, 2025 tariff shock, and any 2026 drawdown.
3. Macro series for charts (annual 2007-2026, as far back as found): SBV refinancing rate, CPI inflation, credit growth %, VN-Index year-end close, market trailing P/E at year-end, corporate bond issuance (VND trillion), number of securities accounts (VSDC).
4. Bank/bond stress indicators 2022-2026: NPL ratio (on-balance and broad), bond late-payment value, SCB/Van Thinh Phat facts (amounts, dates), Novaland restructuring.
5. Table A "Crisis episodes", Table B "Macro series" (also as CSV), Table C "Credit outlook 2026-2028" (who, date, metric, figure, URL).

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

## Done when
Table A covers all listed episodes (labelled NOT FOUND fields allowed); Table B has >= 5 series with >= 10 years each where available; Table C >= 8 rows dated 2025-2026 including >= 3 from FiinRatings/FiinGroup; every VERIFIED row has URL and date; LESSONS/INSIGHTS/FORESIGHTS each carry an agent rule. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t47 "credit finished: N rows, file vnlessons-credit.md"
(N = total rows in Tables A-C; t47 is the literal caller address). If you could not finish, still send it with the true state, e.g. "credit finished: partial, file vnlessons-credit.md". If you receive a fix request later, send it again when the fixes are done.
