# Brief vnbeat_agents: Agentic Trading Architectures (2025-2026 Empirical Results) & Vietnam Live Execution/Hedging Rails

Folder: this folder (`C:/Users/tukum/Downloads/viet-stonk`). Output file: `vnbeat-agents.md`. Throwaway files go in `_vnbeat/`. Today is 2026-11-29 (UTC+7).
Context: We are designing an agile, small-capital agentic investing system to beat both the VN-Index and Vietnam's top active funds (VinaCapital, Dragon Capital, etc.). Existing project files (`vnalpha-vn-stack.md`) already surveyed 15 Vietnam data feeds and sketched a Catalyst-Bench-style research pipeline, but did NOT examine (A) empirical out-of-sample results of 2025-2026 multi-agent trading architectures beyond Catalyst Bench, or (B) the exact live programmatic order-execution, VN30F1M futures hedging, auth/2FA, and compliance mechanics of Vietnam broker APIs. Another agent (`vnbeat_funds`) covers active fund track records; a third agent (`vnbeat_quant`) covers empirical quant factors. Stay strictly on agentic trading architectures and Vietnam execution/hedging rails.
Out of scope: Fundamental data vendors (FiinPro, WiGroup, CafeF, vnstock) already scored in `vnalpha-vn-stack.md`, active fund performance tables, or academic factor studies. Do not edit any other lane's files.

## Task
1. **Part A — Empirical Agentic Investing/Trading Architectures (2024-2026)**:
   Survey 6-8 prominent published/open-source multi-agent trading or investing frameworks and benchmarks (e.g., **TradingAgents**, **FinCon**, **MarketSenseAI**, **FinRobot**, **AlphaAgents**, **QuantAgent**, **InvestorBench**, **AI-Trader / LiveBench** or similar 2025-2026 papers). For each, collect:
   - Architecture pattern (roles: analysts, bull/bear debate, PM, risk manager, memory/reflection, deterministic optimizer vs LLM execution)
   - Empirical test setup (market, period, benchmark, transaction costs included?)
   - Reported out-of-sample performance (return, Sharpe, max drawdown vs buy-and-hold)
   - Known failure modes / critiques (look-ahead bias, over-trading, prompt sensitivity, hallucinated sizing, correlation collapse)
   - Transferability to a weekly/monthly Vietnam long-only + VN30F1M-hedged portfolio (1-5)
2. **Part B — Vietnam Broker Programmatic Execution & VN30F1M Hedging Rails (2025-2026)**:
   Deep-dive the actual execution APIs of Vietnam retail/pro brokers:
   - **DNSE OpenAPI / Lightspeed** (`developers.dnse.com.vn`)
   - **SSI FastConnect Trading** (`developers.ssi.com.vn` / `fc-tradeapi`)
   - **TCBS OpenAPI** (`developers.tcbs.com.vn`)
   - **VPS / MBS / Vietcap / EntradeX** (check if public trading APIs exist or NOT FOUND)
   For each broker, collect exact verified facts:
   - Equity order execution API (HOSE/HNX/UPCoM) — YES/NO, order types (LO, ATO, ATC, MP, conditional)
   - **Derivatives (VN30F1M) order execution API** — YES/NO (critical for our beta hedge!)
   - Sandbox / Paper trading environment — YES/NO
   - Auth & unattended automation friction (API key vs SmartOTP / 2FA per session or per order — can a bot run unattended?)
   - Account / NAV requirements, API fees, trading fee schedule (equity + VN30F1M contract fee), rate limits
   - Any official SSC / HOSE / HNX rules or restrictions on retail algorithmic / API trading in Vietnam
3. **Part C — Architecture Design Patterns That Win**:
   Synthesize the 5-6 concrete engineering patterns separating systems that beat benchmarks from systems that blow up (e.g., LLM-for-evidence-and-thesis + deterministic Kelly/risk-parity sizing, regime-gated VN30F1M hedge, episodic post-mortem memory, strict turnover/cost gates, human-in-the-loop approval for live orders).

## Evidence rules
- Allowed, by weight: arXiv / peer-reviewed AI-finance papers, official GitHub repos with reproducible benchmarks, official broker developer docs (`developers.dnse.com.vn`, `developers.ssi.com.vn`, `developers.tcbs.com.vn`), SSC/HOSE/HNX circulars.
- Excluded as evidence: marketing blog posts without benchmark methodology, unverified Twitter/Reddit claims.
- Behind every capability or benchmark number, keep the exact figure, URL, and date.
- Label every claim: VERIFIED (primary paper/developer doc seen; URL and date), PARTIAL, CLAIMED (repo README or marketing claim without independent audit), NOT FOUND, UNVERIFIED. Never invent API endpoints, rate limits, or Sharpe ratios. NOT FOUND is acceptable.

## Hard rules
1. Do not print or paste raw page dumps, raw HTML or raw JSON into the terminal or any file. Extract fields with a script and write short rows.
2. No personal contact details of private individuals.
3. Search and read sources in English and Vietnamese. Write findings in English.
4. UTF-8 for all files; in Python pass encoding="utf-8" and reconfigure stdout. Avoid the dollar sign in shell text.
5. No dozens of browser tabs; fetch with scripts and keep only the fields you need.
6. Search budget: about 12 searches per sub-question (max ~35 total). At the budget, stop and write what you have, with missing parts labelled NOT FOUND and listed under "Where sources conflict or are thin". Search only from inside an exec script: `await tools.mcp__codex_apps__search_service_web_run({system2_search_query: [{q: "..."}]})`. There is no `tools.web_search`. Never emit that tool, or any name starting with `default.`, as a direct tool call. If exec lacks it (`ALL_TOOLS` shows the names), use a Python fetch of DuckDuckGo HTML or Bing.
7. Write files with a Python script (`open(path, "w", encoding="utf-8")`).

## Output
`vnbeat-agents.md`:
- Method and evidence limits
- Table 1: Empirical Agentic Trading Frameworks (2024-2026) (name, architecture, test window, Sharpe/return vs B&H, cost-adjusted?, failure modes, VN transferability /5, label, URL)
- Table 2: Vietnam Broker Execution & VN30F1M API Matrix (broker, equity API, VN30F1M API, sandbox/paper, auth/2FA automation friction, min NAV/fees, rate limits, label, URL)
- Table 3: Vietnam Regulatory Rules on Automated/API Trading (rule, citation, impact on agentic system, label, URL)
- Section: 6 Winning Architecture Patterns for Beating Active Funds in Vietnam
- Chart-ready CSV block (framework, year, reported_sharpe, bh_sharpe, cost_included, vn_transfer_score)
- What the sources agree on (5 bullets)
- Where sources conflict or are thin
- Sources (numbered)

## Done when
At least 6 agentic frameworks have verified paper/repo metrics; DNSE, SSI, and TCBS developer docs are checked directly for equity API, VN30F1M API, sandbox, and 2FA/OTP friction; every VERIFIED row has a URL and date. Re-read `vnbeat-agents.md` against these checks before the last action.

## Last action (mandatory)
When the file is finished, as your very last action run:
hc send t5p "vnbeat_agents finished: N rows, file vnbeat-agents.md"
(replace N with the real row count across your tables). If partial, still send it with the true state.
