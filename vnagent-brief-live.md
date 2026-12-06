# Brief live: path from paper trading to a small real account via VN broker APIs

Folder: this folder. Output file: `vnagent-live.md`. Throwaway files go in `_vnagent/live/`. Today is 2026-12-04 (UTC+7).
Context: a single retail investor in Vietnam wants an agentic (multi-LLM-agent) investing system that beats the net-of-fee NAV returns of the VinaCapital and Dragon Capital domestic open-end equity funds (VEOF, VESAF, VMEEF, DCDS, DCDE) on CAGR and Sharpe with no worse max drawdown, proven first by walk-forward backtest 2016-2026, then paper trading, then a small real account. Running cost must be near zero (free data, free/subscription LLM quota). Design inspiration: Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03): specialist agents (macro, per-asset, per-stock), agents that critique and vote ("productive dissent"), agents that learn from outcomes, risks of look-ahead bias, non-determinism and the "martingale curse". Your slice: which brokers let an individual automate trading, at what cost and under what rules, and how to keep a human approval gate.
Five lanes run in parallel: `cases` (agentic/LLM investing case studies with results), `repos` (GitHub frameworks and tools), `data` (free Vietnam data sources), `bt` (backtest protocol and VN frictions), `live` (VN broker APIs and live-account path). Stay on your slice.
Out of scope: data history catalogues (lane data), backtest methods (lane bt), case studies (lane cases); every other lane's output file; writing any trading code; editing any existing file in this folder.
Decided (do not re-open): benchmark = the 5 domestic OE funds above, net NAV in VND; long-only HOSE/HNX equities and ETFs (no shorting); near-zero cost; human approval before any real order. If evidence argues against one, report it under "Where sources conflict or are thin".

## Task
1. Broker/API table (target 8-12 rows): SSI FastConnect (Trading + Data), DNSE (Entrade X / LightSpeed API), VPS, TCBS (TCInvest API), VNDirect, MBS, HSC, KIS, Mirae, plus any other VN broker with a public retail order API in 2026. Per row: broker; API name; order API for individuals (yes/no/NOT FOUND); paper-trading or sandbox (yes/no); market-data API included; auth method (API key, OTP, digital signature); eligibility (individual account? minimum balance? registration form?); commission for retail; API fee; rate limits; official SDK/repo; label; URL; date. Search Vietnamese: "API giao dịch chứng khoán cá nhân", "FastConnect API SSI đăng ký", "DNSE API".
2. Legal/regulatory table (target 6-10 rows): rules for automated/algorithmic trading by individuals in Vietnam (SSC circulars on securities trading, Circular 121/2020, amendments to 2026), whether an individual may run their own algorithm, rules on investment advice by software, personal income tax handling, foreign-investor (if relevant) account rules, record-keeping. Per row: rule; source document number; what it means for a one-person agentic system; label; URL; date.
3. Paper-trading options: free simulators (broker demo accounts, trading competitions, or a self-built ledger against live prices). Per option: cost, realism (fills, price bands), how long it can run.
4. Human-in-the-loop gate: 3-6 concrete patterns from broker docs or literature (order preview + OTP confirm, daily approve-list, position/loss limits, kill switch) with which broker supports each.
5. Recommend the cheapest credible path (one broker, one paper method) with reasons tied to rows; give the steps and any human checkpoints (KYC, API registration, OTP device).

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
`vnagent-live.md`: Method and evidence limits; Broker/API table; Legal table; Paper-trading options; Human-gate patterns; Recommended path; Implications for the design (5-8 bullets, each tied to a row); What the sources agree on (5 bullets); Where sources conflict or are thin; Sources (numbered, URL + date).

## Done when
Broker table >= 8 rows and legal table >= 6 rows with every field filled or NOT FOUND; the recommendation cites rows. Every VERIFIED claim has a URL and a date; nothing is invented; NOT FOUND is used where evidence is missing. Re-read the file against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t13r "live finished: N rows, file vnagent-live.md"
(replace N with the real row count). If you could not finish, still send it with the true state, e.g. "live finished: partial, file vnagent-live.md". If you receive a fix request later, send it again when the fixes are done.
