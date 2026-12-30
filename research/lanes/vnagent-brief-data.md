# Brief data: free Vietnam market data sources for backtest and live signals

Folder: this folder. Output file: `vnagent-data.md`. Throwaway files go in `_vnagent/data/`. Today is 2026-12-04 (UTC+7).
Context: a single retail investor in Vietnam wants an agentic (multi-LLM-agent) investing system that beats the net-of-fee NAV returns of the VinaCapital and Dragon Capital domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on CAGR and Sharpe with no worse max drawdown, proven first by walk-forward backtest 2016-2026, then paper trading, then a small real account. Running cost must be near zero (free data, free/subscription LLM quota). Design inspiration: Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03): specialist agents (macro, per-asset, per-stock), agents that critique and vote ("productive dissent"), agents that learn from outcomes, risks of look-ahead bias, non-determinism and the "martingale curse". Your slice: where the data comes from at zero or near-zero cost, how far back, and how clean (survivorship, point-in-time).
Five lanes run in parallel: `cases` (agentic/LLM investing case studies with results), `repos` (GitHub frameworks and tools), `data` (free Vietnam data sources), `bt` (backtest protocol and VN frictions), `live` (VN broker APIs and live-account path). Stay on your slice.
Out of scope: Python library code quality (lane repos), broker order APIs (lane live), backtest methodology (lane bt); every other lane's output file; writing any trading code; editing any existing file in this folder.
Decided (do not re-open): benchmark = the 5 domestic OE funds above, net NAV in VND; long-only HOSE/HNX equities and ETFs (no shorting); near-zero cost; human approval before any real order. If evidence argues against one, report it under "Where sources conflict or are thin".

## Task
1. Build a table of 20-30 data sources covering: daily OHLCV and adjusted prices for all HOSE/HNX/UPCoM tickers incl. delisted (vnstock sources: VCI, TCBS, MSN, KBS etc.; cafef, vietstock, investing.com, stooq, HOSE/HNX official); index history (VN-Index, VN30, VNAllShare, VNDiamond, VNFinLead); corporate actions and dividends; quarterly financial statements with point-in-time release dates; foreign ownership and foreign flow; ETF NAV/holdings (E1VFVN30, FUEVFVND, FUESSVFL...); **daily or monthly NAV history of VEOF, VESAF, VMEEF, DCDS (ex-VF1), DCDE (ex-DCBC)** going back as far as possible (fund websites, fmarket.vn, VinaCapital/DragonCapital pages, SSC/VSD disclosures); historical index constituents (for survivorship-free universes); macro (SBV rates, CPI, credit growth, FX); Vietnamese financial news archives with timestamps (cafef, vnexpress, vietstock, ndh) for LLM sentiment; free fundamental feeds (FiinTrade free tier, Simplize, 24hmoney).
2. Per source: name; data type; coverage start year; frequency; delisted tickers included (yes/no/NOT FOUND); point-in-time (release dates kept?) ; access method (API/JSON endpoint/CSV/scrape/library); cost and rate limits; terms-of-use restriction on automated use; reliability notes; label; URL; date.
3. For the 5 benchmark funds specifically: earliest NAV date you can actually obtain, frequency, and the exact URL/endpoint. Try to fetch one sample value per fund by script (record the date and value only, not raw JSON). NOT FOUND is acceptable.
4. Score each source 0-10: free 3, history >= 2016 3, delisted/point-in-time 2, machine access 2. Then a "gap list": what a credible 2016-2026 survivorship-free backtest needs that no free source covers.

## Evidence rules
- Allowed, by weight: peer-reviewed papers and arXiv preprints (with date), official docs (exchange, regulator, broker developer portals, GitHub repos themselves), dated news from named outlets, firm research pages.
- Excluded as evidence: forums, social media, SEO listicles, marketing claims without numbers (keep them only as CLAIMED).
- Behind every number and key claim, keep the exact sentence from the page and its URL next to the row.
- If you quote verbatim, check by script that the quote appears on the fetched page; drop it otherwise.
- Label every claim: VERIFIED (primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page/marketing only), NOT FOUND, UNVERIFIED. Never invent figures, repo names, star counts, API endpoints or fees. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in Vietnamese and English first. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question, about 50 total. At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool". If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing. For GitHub facts you may use the `gh` CLI (`gh api repos/OWNER/REPO`) read-only.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, and ends `*** End Patch`. One file per call.

## Output
`vnagent-data.md`: Method and evidence limits; Source table (all fields, labels, URL, date); Benchmark-fund NAV availability table with sample values; Scores; Gap list; Implications for the design (5-8 bullets, each tied to a row); What the sources agree on (5 bullets); Where sources conflict or are thin; Sources (numbered, URL + date).

## Done when
At least 20 source rows; all 5 benchmark funds have a NAV-availability row (value or NOT FOUND); ranking uses only the rubric. Every VERIFIED claim has a URL and a date; nothing is invented; NOT FOUND is used where evidence is missing. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t13r "data finished: N rows, file vnagent-data.md"
(replace N with the real row count). If you could not finish, still send it with the true state, e.g. "data finished: partial, file vnagent-data.md". If you receive a fix request later, send it again when the fixes are done.
