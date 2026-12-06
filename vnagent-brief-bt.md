# Brief bt: backtest and validation protocol for a VN long-only agentic strategy

Folder: this folder. Output file: `vnagent-bt.md`. Throwaway files go in `_vnagent/bt/`. Today is 2026-12-04 (UTC+7).
Context: a single retail investor in Vietnam wants an agentic (multi-LLM-agent) investing system that beats the net-of-fee NAV returns of the VinaCapital and Dragon Capital domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on CAGR and Sharpe with no worse max drawdown, proven first by walk-forward backtest 2016-2026, then paper trading, then a small real account. Running cost must be near zero (free data, free/subscription LLM quota). Design inspiration: Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03): specialist agents (macro, per-asset, per-stock), agents that critique and vote ("productive dissent"), agents that learn from outcomes, risks of look-ahead bias, non-determinism and the "martingale curse". Your slice: how to test honestly so the result means something, plus the Vietnam market frictions the simulator must model.
Five lanes run in parallel: `cases` (agentic/LLM investing case studies with results), `repos` (GitHub frameworks and tools), `data` (free Vietnam data sources), `bt` (backtest protocol and VN frictions), `live` (VN broker APIs and live-account path). Stay on your slice.
Out of scope: case-study inventories (lane cases), library choice (lane repos), data vendor catalogues (lane data), broker onboarding (lane live); every other lane's output file; writing any trading code; editing any existing file in this folder.
Decided (do not re-open): benchmark = the 5 domestic OE funds above, net NAV in VND; long-only HOSE/HNX equities and ETFs (no shorting); near-zero cost; human approval before any real order. If evidence argues against one, report it under "Where sources conflict or are thin".

## Task
1. Vietnam frictions table (target 15-20 rows): settlement cycle (T+2 and the T+0/T+1.5 selling rules as of 2026), daily price bands (HOSE +/-7%, HNX +/-10%, UPCoM +/-15%) and limit-lock risk, lot size, tick sizes, trading sessions/ATO/ATC, broker commission typical range for retail, 0.1% personal income tax on sale value, dividend tax 5%, foreign ownership limits (FOL) and their effect, margin rules, liquidity (ADTV) thresholds used by funds, KRX system changes, FTSE/MSCI upgrade status 2025-2026, fund NAV fee drag (mgmt fee 1.5-2%), and any rule changed between 2016 and 2026 (with effective date). Per row: rule; value; effective date; how a backtest should model it; label; URL; date. Use SSC, HOSE, HNX, VSDC, Ministry of Finance circulars, and broker pages.
2. Validation protocol table (target 12-18 rows) from the literature: walk-forward / anchored vs rolling windows, purged and embargoed CV (Lopez de Prado), combinatorial purged CV, deflated Sharpe ratio and probability of backtest overfitting (Bailey, Borwein, Lopez de Prado, Zhu), minimum track record length, White's reality check / Hansen SPA, multiple-testing haircuts (Harvey, Liu, Zhu), LLM look-ahead bias tests (knowledge-cutoff splits, entity masking, date-anonymisation), handling LLM non-determinism (seeds, temperature 0, repeated runs, majority vote), survivorship bias in VN universes. Per row: method; what it guards against; how to apply it with ~10 years of daily VN data and a handful of fund NAVs; minimum data needed; label; URL; date.
3. Statistical power: with 2016-2026 monthly returns (~120 months) and the funds' typical tracking error, estimate (show the arithmetic, cite the formula) the outperformance per year needed to be significant at 5%, and the minimum forward paper-trading months before going live. Mark this section COMPUTED.
4. Known VN factor evidence: 5-10 papers on momentum, value, size, low-volatility, quality, foreign-flow effects in Vietnam with sample period and result (search Vietnamese too: "hiệu ứng momentum thị trường chứng khoán Việt Nam").

## Evidence rules
- Allowed, by weight: peer-reviewed papers and arXiv preprints (with date), official docs (exchange, regulator, broker developer portals, GitHub repos themselves), dated news from named outlets, firm research pages.
- Excluded as evidence: forums, social media, SEO listicles, marketing claims without numbers (keep them only as CLAIMED).
- Behind every number and key claim, keep the exact sentence from the page and its URL next to the row.
- If you quote verbatim, check by script that the quote appears on the fetched page; drop it otherwise.
- Label every claim: VERIFIED (primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page/marketing only), NOT FOUND, UNVERIFIED. Never invent figures, repo names, star counts, API endpoints or fees. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in English and Vietnamese first. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question, about 50 total. At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool". If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing. For GitHub facts you may use the `gh` CLI (`gh api repos/OWNER/REPO`) read-only.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, and ends `*** End Patch`. One file per call.

## Output
`vnagent-bt.md`: Method and evidence limits; Frictions table; Validation protocol table; Statistical power (COMPUTED); VN factor evidence table; Implications for the design (5-8 bullets, each tied to a row); What the sources agree on (5 bullets); Where sources conflict or are thin; Sources (numbered, URL + date).

## Done when
Frictions >= 15 rows and protocol >= 12 rows with every field filled or NOT FOUND; the power section shows formula and numbers. Every VERIFIED claim has a URL and a date; nothing is invented; NOT FOUND is used where evidence is missing. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t13r "bt finished: N rows, file vnagent-bt.md"
(replace N with the real row count). If you could not finish, still send it with the true state, e.g. "bt finished: partial, file vnagent-bt.md". If you receive a fix request later, send it again when the fixes are done.
