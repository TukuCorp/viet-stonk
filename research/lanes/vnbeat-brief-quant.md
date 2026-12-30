# Brief vnbeat_quant: Empirical Quantitative Factors, Flow Signals & Behavioral Anomalies in Vietnam Equities (2015-2026)

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnbeat-quant.md`. Throwaway files go in `_vnbeat/`. Today is 2026-11-29 (UTC+7).
Context: We are designing an agile, small-capital agentic investing system to beat both the VN-Index and Vietnam's top active funds (VinaCapital, Dragon Capital, etc.). Existing project files (`vnalpha-vn-catalysts.md` and `vnalpha-vn-micro.md`) already covered 12 quarterly fundamental event catalysts (audit reversals, dilution, monthly prints, etc.) and market microstructure rules (7% HOSE daily limit, T+2.5, 30-60 bps one-way cost, no single-stock shorting, VN30F1M sole hedge). Another agent (`vnbeat_funds`) covers active fund track records and constraints; a third agent (`vnbeat_agents`) covers agentic trading architectures and Vietnam broker execution APIs. Stay strictly on empirical quantitative factors, flow signals, and behavioral anomalies in Vietnam equities.
Out of scope: Fundamental event catalysts already in `vnalpha-vn-catalysts.md`, active fund fee/performance tables, macro GDP forecasts, or broker execution API specs. Do not edit any other lane's files.

## Task
1. Survey peer-reviewed academic studies, SSRN/working papers, and Vietnam broker/institutional quant research (2015-2026) on **systematic equity factors in Vietnam (HOSE/HNX)**:
   - Momentum (1M, 3M, 6M, 12M) vs Short-term Reversal (1W, 1M) — does momentum work in Vietnam or does retail overreaction create reversal?
   - Value (P/B, P/E, EV/EBITDA, Earnings Yield)
   - Quality & Profitability (ROE, Gross Profitability, Cash-Flow / Accruals anomaly under VAS)
   - Size & Illiquidity premium (small-cap vs large-cap, Amihud illiquidity)
   - Low-Volatility / Betting-Against-Beta (BAB)
   - Multi-factor / Fama-French 3-factor or 5-factor tests on HOSE/HNX
2. Survey empirical evidence on **Vietnam-specific Flow & Behavioral Signals**:
   - Foreign investor flow (khối ngoại) — momentum vs contrarian effect
   - Domestic prop-desk flow (tự doanh CTCK) — signal value and disclosure timing
   - Margin debt & forced liquidation (call margin / giải chấp) cascades — empirical lead/lag indicators
   - Insider / management trading disclosures (giao dịch nội bộ / cổ đông lớn)
   - VN30F1M futures basis, open interest, and foreign-ETF (FUEVFVND / E1VFVN30) premium/discount
   - Daily price-limit (7% HOSE ceiling/floor) magnet effect, continuation vs reversal after limit-up/limit-down hits
   - Stock dividend / bonus share / ex-date anomalies on HOSE
3. Evaluate **Execution Friction Survival** for each factor/signal given Vietnam's real constraints:
   - Long-only (no single-stock shorting, only long-leg vs benchmark or long + VN30F1M beta hedge)
   - 30-60 bps one-way trading cost (0.1% sell tax + 0.15-0.30% brokerage + spread/impact)
   - T+2.5 settlement and 7% daily limit lockups
4. Score and rank all factors/signals (target 12-15 signals) on a 1-5 scale across: Empirical Evidence Strength in VN, Long-Only Viability, Post-Cost Survival (turnover vs alpha), Orthogonality to Fundamental Catalysts (max 20).

## Evidence rules
- Allowed, by weight: peer-reviewed finance journals (Pacific-Basin Finance Journal, Emerging Markets Review, International Review of Financial Analysis, Research in International Business and Finance, Journal of Asian Economics, etc.), SSRN/RePEc working papers, Vietnam securities-house quant reports (SSI, Vietcap, HSC, MBS, FiinGroup, Dragon Capital, VinaCapital).
- Excluded as evidence: unverified retail trading blogs, YouTube/TikTok "indicators", Reddit/F319 posts.
- Behind every empirical result, keep: author/source, year, sample period (e.g. 2009-2023 HOSE), exact reported return/alpha/Sharpe/t-stat, whether long-short or long-only, whether transaction costs were included, URL, and label.
- Label every claim: VERIFIED (paper/report abstract or full text seen; URL and date), PARTIAL (cited in secondary paper or abstract lacks full numbers), CLAIMED, NOT FOUND, UNVERIFIED. Never invent statistics or p-values. NOT FOUND is acceptable.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in English and Vietnamese. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question (max ~35 total). At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`).

## Output
`vnbeat-quant.md`:
- Method and evidence limits
- Table 1: Empirical Quantitative Factor Evidence in Vietnam (factor, study/source, sample period, reported spread/alpha/t-stat, long-only vs L/S, cost-adjusted?, label, URL)
- Table 2: Vietnam Flow & Behavioral Microstructure Signals (signal, mechanism, empirical evidence, turnover/cost profile, label, URL)
- Table 3: Ranked Signal Library for a Long-Only + VN30F1M Agentic System (rubric /20, recommended rebalance cadence)
- Chart-ready CSV block (signal, category, evidence_score, long_only_score, post_cost_score, orthogonality_score, total_20, cadence)
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered)

## Done when
At least 12 distinct factors/signals are evaluated; every empirical statistic has author, year, sample period, URL, and label; transaction-cost and long-only viability are explicitly assessed for each; ranking strictly follows the /20 rubric. Re-read `vnbeat-quant.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t5p "vnbeat_quant finished: N rows, file vnbeat-quant.md"
(replace N with the real row count across your tables). If partial, still send it with the true state.
