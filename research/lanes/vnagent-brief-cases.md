# Brief cases: case studies of LLM/agentic investing systems with measured results

Folder: this folder. Output file: `vnagent-cases.md`. Throwaway files go in `_vnagent/cases/`. Today is 2026-12-04 (UTC+7).
Context: a single retail investor in Vietnam wants an agentic (multi-LLM-agent) investing system that beats the net-of-fee NAV returns of the VinaCapital and Dragon Capital domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on CAGR and Sharpe with no worse max drawdown, proven first by walk-forward backtest 2016-2026, then paper trading, then a small real account. Running cost must be near zero (free data, free/subscription LLM quota). Design inspiration: Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03): specialist agents (macro, per-asset, per-stock), agents that critique and vote ("productive dissent"), agents that learn from outcomes, risks of look-ahead bias, non-determinism and the "martingale curse". Your slice: what has actually been tried and what the measured results were.
Five lanes run in parallel: `cases` (agentic/LLM investing case studies with results), `repos` (GitHub frameworks and tools), `data` (free Vietnam data sources), `bt` (backtest protocol and VN frictions), `live` (VN broker APIs and live-account path). Stay on your slice.
Out of scope: code repos as software (lane repos), data vendors, broker APIs; every other lane's output file; writing any trading code; editing any existing file in this folder.
Decided (do not re-open): benchmark = the 5 domestic OE funds above, net NAV in VND; long-only HOSE/HNX equities and ETFs (no shorting); near-zero cost; human approval before any real order. If evidence argues against one, report it under "Where sources conflict or are thin".

## Task
1. Build a list of 15-25 agentic or LLM-driven investing systems with published performance: academic (e.g. TradingAgents, FinMem, FinAgent, FinCon, StockAgent, MarketSenseAI, Alpha-GPT/AlphaAgent-style factor miners, LLM-sentiment return predictability papers such as Lopez-Lira & Tang), point-in-time / "time-machine" LLM work that addresses look-ahead bias (papers on look-ahead bias in LLM backtests, date-restricted models), live competitions or real-money tests (e.g. AI trading arenas, LLM fund experiments), and industry (Andrew Ang's agentic-investment firm if findable, Bridgewater AIA, Man Group, others with disclosed numbers). Include any Vietnam or other frontier/emerging-market LLM trading study you can find (search Vietnamese too: "AI giao dịch chứng khoán", "LLM chứng khoán Việt Nam").
2. Per system: name; year; authors/firm; architecture (agent roles, debate/voting, memory/learning); market and period tested; in-sample vs out-of-sample vs live; reported return/Sharpe/drawdown vs which benchmark; costs modelled (yes/no); look-ahead bias control (none / knowledge-cutoff after test start / point-in-time model / live only); main failure modes reported; label; URL; date.
3. Score each on evidence quality 0-5: 5 = live real-money audited; 4 = live paper or forward-only after model cutoff; 3 = out-of-sample after model cutoff; 2 = backtest inside model training window with costs; 1 = backtest inside training window without costs; 0 = claim only. Rank by score, tie-break by test length.
4. Extra table: "Martingale curse, non-determinism, look-ahead": what each source says about these risks and the mitigation proposed.

## Evidence rules
- Allowed, by weight: peer-reviewed papers and arXiv preprints (with date), official docs (exchange, regulator, broker developer portals, GitHub repos themselves), dated news from named outlets, firm research pages.
- Excluded as evidence: forums, social media, SEO listicles, marketing claims without numbers (keep them only as CLAIMED).
- Behind every number and key claim, keep the exact sentence from the page and its URL next to the row.
- If you quote verbatim, check by script that the quote appears on the fetched page; drop it otherwise.
- Label every claim: VERIFIED (primary source seen; URL and date), PARTIAL, CLAIMED (the subject's own page/marketing only), NOT FOUND, UNVERIFIED. Never invent figures, repo names, star counts, API endpoints or fees. NOT FOUND is an acceptable answer.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in English first. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question, about 50 total. At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call: on routed models it ends the stream with "routed provider emitted undeclared client tool". If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing. For GitHub facts you may use the `gh` CLI (`gh api repos/OWNER/REPO`) read-only.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`). If you use `apply_patch`, the patch starts `*** Begin Patch`, then `*** Add File: <path>` with every line prefixed `+`, and ends `*** End Patch`. One file per call.

## Output
`vnagent-cases.md`: Method and evidence limits; Case table (all fields, labels, URL, date); Evidence-quality ranking; Risk/mitigation table; Implications for the design (5-8 bullets, each tied to a row); What the sources agree on (5 bullets); Where sources conflict or are thin; Sources (numbered, URL + date).

## Done when
At least 15 case rows with every field filled or NOT FOUND; ranking uses only the 0-5 rubric. Every VERIFIED claim has a URL and a date; nothing is invented; NOT FOUND is used where evidence is missing. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t13r "cases finished: N rows, file vnagent-cases.md"
(replace N with the real row count). If you could not finish, still send it with the true state, e.g. "cases finished: partial, file vnagent-cases.md". If you receive a fix request later, send it again when the fixes are done.
