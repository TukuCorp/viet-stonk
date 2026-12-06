# Brief repos: open-source GitHub projects to build the system on

Folder: this folder. Output file: `vnagent-repos.md`. Throwaway files go in `_vnagent/repos/`. Today is 2026-12-04 (UTC+7).
Context: a single retail investor in Vietnam wants an agentic (multi-LLM-agent) investing system that beats the net-of-fee NAV returns of the VinaCapital and Dragon Capital domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on CAGR and Sharpe with no worse max drawdown, proven first by walk-forward backtest 2016-2026, then paper trading, then a small real account. Running cost must be near zero (free data, free/subscription LLM quota). Design inspiration: Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03): specialist agents (macro, per-asset, per-stock), agents that critique and vote ("productive dissent"), agents that learn from outcomes, risks of look-ahead bias, non-determinism and the "martingale curse". Your slice: reusable open-source software, its health, licence and running cost.
Five lanes run in parallel: `cases` (agentic/LLM investing case studies with results), `repos` (GitHub frameworks and tools), `data` (free Vietnam data sources), `bt` (backtest protocol and VN frictions), `live` (VN broker APIs and live-account path). Stay on your slice.
Out of scope: case-study performance claims (lane cases), data-source coverage judgments beyond what a repo wraps (lane data), broker legal/fees (lane live); every other lane's output file; writing any trading code; editing any existing file in this folder.
Decided (do not re-open): benchmark = the 5 domestic OE funds above, net NAV in VND; long-only HOSE/HNX equities and ETFs (no shorting); near-zero cost; human approval before any real order. If evidence argues against one, report it under "Where sources conflict or are thin".

## Task
1. Build a list of 20-30 repos across these groups: (a) multi-agent LLM trading frameworks (e.g. TauricResearch/TradingAgents, FinMem, ai-hedge-fund by virattt, FinRobot/AI4Finance, FinGPT, OpenBB agents, others); (b) backtesting/portfolio engines (vectorbt, backtrader, zipline-reloaded, bt, Qlib by Microsoft, nautilus_trader, Riskfolio-Lib, PyPortfolioOpt, skfolio); (c) Vietnam-specific libraries (vnstock / vnstock3 by thinh-vu, vnquant, ssi-fc-data / SSI FastConnect SDKs, dnse SDKs, any VN fund-NAV scraper, VN news crawlers); (d) agent harness/orchestration that runs cheaply on local or subscription LLMs (LangGraph, CrewAI, AutoGen, smolagents, Claude Agent SDK) only if a trading repo above uses it.
2. Per repo: owner/name; group; one-line purpose; licence (exact SPDX); stars; last commit date; open issues; language; LLM providers supported (and whether it can run on a local/free model); VN market support (none / via plugin / native); what we could reuse; known problems (from issues/README); label; URL; date checked. Get stars/licence/last commit with `gh api repos/OWNER/REPO` (read-only) or the GitHub page; never guess.
3. Score reuse fit 0-10: licence permissive (MIT/Apache/BSD) 2, maintained (commit < 6 months) 2, VN support 2, runs on free/cheap LLM 2, has backtest + walk-forward 2. Commercial-restriction licences (e.g. vnstock's own licence terms) must be stated exactly; check vnstock's licence text and any usage limits on its free tier.
4. Extra: recommend a minimal stack (one per need: data, backtest engine, portfolio optimiser, agent framework) with a one-sentence reason each, tied to rows.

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
`vnagent-repos.md`: Method and evidence limits; Repo table (all fields, labels, URL, date checked); Reuse-fit ranking; Recommended minimal stack; Implications for the design (5-8 bullets, each tied to a row); What the sources agree on (5 bullets); Where sources conflict or are thin; Sources (numbered, URL + date).

## Done when
At least 20 repo rows; stars/licence/last-commit come from GitHub itself with date checked; ranking uses only the rubric. Every VERIFIED claim has a URL and a date; nothing is invented; NOT FOUND is used where evidence is missing. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t13r "repos finished: N rows, file vnagent-repos.md"
(replace N with the real row count). If you could not finish, still send it with the true state, e.g. "repos finished: partial, file vnagent-repos.md". If you receive a fix request later, send it again when the fixes are done.
