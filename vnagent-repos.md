# Open-source repos to build the Vietnam investing system on

Checked 2026-12-04 (UTC+7). Scope: reusable GitHub software for a low-cost, multi-agent, long-only HOSE/HNX system. Benchmark context is the net NAV of VEOF, VESAF, VMEEF, DCDS and DCDE; no fund-performance claims are made in this lane.

## Method and evidence limits

- Repository facts come from the GitHub REST API (`GET /repos/{owner}/{repo}`) and the latest default-branch commit, read on 2026-12-04. Open-issue counts exclude pull requests and were read through GitHub GraphQL, except two checked through the Search API.
- Stars are point-in-time counts and move quickly. Licence is GitHub's detector plus, where it returned `NOASSERTION`, a read of the repository `LICENSE` text. This is a licence screen, not legal advice.
- Capability statements (providers, VN support, backtest scope, known problems) are first-party README claims unless marked otherwise. No repository was installed or run. No trading code was written.
- Search budget used: 11 web queries (under 12 per sub-question and 50 total) plus direct GitHub API reads. No paywalled sources were used.
- Group D keeps AutoGen as an archived reference (R27) because FinRobot shipped a V0 AutoGen stack; its maintained replacement is smolagents (R30). Agent Framework, LangGraph and the Claude Agent SDK were also checked; LangGraph/CrewAI are not current dependencies of the retained trading repos.
- The vnstock pricing page is JavaScript-rendered in this environment: the Community purpose is verified in its licence text, but plan/device limits are `PARTIAL` and the price table is `NOT FOUND`; the indexed snippet describes a free individual Community tier, but its rendered table did not reach the fetch.
- Every verbatim quote in the Sources section was whitespace-normalised and checked against the fetched page by `_vnagent/repos/validate_quotes.py`: 39 of 39 matched on 2026-12-04.
- Labels: `VERIFIED` (primary source seen), `PARTIAL` (primary source plus a gap or mismatch), `CLAIMED` (subject's own README/page only), `NOT FOUND`. `UNVERIFIED` was not needed.
- Out of scope and not assessed: fund performance claims, data-source coverage judgments beyond the wrapper, broker legality/fees, and any other lane's output.

## Repository table

The `Facts` label applies to stars, licence detection, commit date and issue count only. Purpose is the repository's own description.

| ID | Repo | Group | Purpose | Licence (SPDX or exact text) | Stars | Last commit | Open issues | Lang | Archived | Checked | Facts |
|---|---|---|---|---|---:|---|---:|---|---|---|---|
| R1 | [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) | A. Agent/LLM | Agentic equity, macro, quant and risk research terminal. | Apache-2.0 | 124,777 | 2026-11-25 | 56 | TypeScript | no | 2026-12-04 | VERIFIED |
| R2 | [virattt/ai-hedge-fund](https://github.com/virattt/ai-hedge-fund) | A. Agent/LLM | LLM investor personas with paper trading and historical replay. | MIT | 64,977 | 2026-11-09 | 66 | Python | no | 2026-12-04 | VERIFIED |
| R3 | [AI4Finance-Foundation/FinRobot](https://github.com/AI4Finance-Foundation/FinRobot) | A. Agent/LLM | Equity-research agents with deterministic valuation compute. | Apache-2.0 | 8,514 | 2026-12-02 | 64 | Python | no | 2026-12-04 | VERIFIED |
| R4 | [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | A. Agent/LLM | Open financial LLMs, fine-tuning and sentiment models. | MIT | 21,764 | 2026-11-18 | 29 | Jupyter Notebook | no | 2026-12-04 | VERIFIED |
| R5 | [pipiku915/FinMem-LLM-StockTrading](https://github.com/pipiku915/FinMem-LLM-StockTrading) | A. Agent/LLM | Layered-memory LLM trading agent research code. | MIT | 975 | 2024-08-18 | 8 | Python | no | 2026-12-04 | VERIFIED |
| R6 | [The-FinAI/FinCon](https://github.com/The-FinAI/FinCon) | A. Agent/LLM | Manager-analyst multi-agent framework with verbal reinforcement. | MIT | 75 | 2026-10-08 | 2 | - | no | 2026-12-04 | VERIFIED |
| R7 | [OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB) | A. Agent/LLM | Open data platform and provider connectors for research tools. | Apache-2.0 (LICENSE; GitHub NOASSERTION) | 76,042 | 2026-11-29 | 54 | Python | no | 2026-12-04 | VERIFIED |
| R8 | [microsoft/RD-Agent](https://github.com/microsoft/RD-Agent) | A. Agent/LLM | LLM agents that automate factor and model R&D. | MIT | 15,608 | 2026-09-23 | 100 | Python | no | 2026-12-04 | VERIFIED |
| R9 | [microsoft/qlib](https://github.com/microsoft/qlib) | B. Backtest/portfolio | Quant research platform: data, models, portfolio construction and backtest. | MIT | 50,837 | 2026-10-08 | 312 | Python | no | 2026-12-04 | VERIFIED |
| R10 | [polakowo/vectorbt](https://github.com/polakowo/vectorbt) | B. Backtest/portfolio | Vectorised backtesting and parameter sweeps. | Apache-2.0 + Commons Clause (NOASSERTION) | 10,034 | 2026-11-28 | 110 | Python | no | 2026-12-04 | VERIFIED |
| R11 | [mementum/backtrader](https://github.com/mementum/backtrader) | B. Backtest/portfolio | Event-driven backtesting and live trading engine. | GPL-3.0 | 23,857 | 2023-04-19 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R12 | [stefan-jansen/zipline-reloaded](https://github.com/stefan-jansen/zipline-reloaded) | B. Backtest/portfolio | Maintained fork of the Quantopian Zipline backtester. | Apache-2.0 | 2,028 | 2026-12-01 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R13 | [pmorissette/bt](https://github.com/pmorissette/bt) | B. Backtest/portfolio | Flexible portfolio-level backtesting in Python. | MIT | 3,046 | 2026-12-03 | 13 | Python | no | 2026-12-04 | VERIFIED |
| R14 | [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) | B. Backtest/portfolio | Event-driven backtest and live trading engine with a Rust core. | LGPL-3.0 | 32,051 | 2026-12-04 | 103 | Rust | no | 2026-12-04 | VERIFIED |
| R15 | [robertmartin8/PyPortfolioOpt](https://github.com/robertmartin8/PyPortfolioOpt) | B. Backtest/portfolio | Mean-variance, HRP and cost-aware portfolio optimisation. | MIT | 6,203 | 2026-07-07 | 88 | Jupyter Notebook | no | 2026-12-04 | VERIFIED |
| R16 | [dcajasn/Riskfolio-Lib](https://github.com/dcajasn/Riskfolio-Lib) | B. Backtest/portfolio | Risk-based portfolio optimisation with CVaR and drawdown constraints. | BSD-3-Clause | 4,641 | 2026-11-04 | 13 | C++ | no | 2026-12-04 | VERIFIED |
| R17 | [skfolio/skfolio](https://github.com/skfolio/skfolio) | B. Backtest/portfolio | Scikit-learn-compatible portfolio optimisation and backtesting. | BSD-3-Clause | 2,697 | 2026-12-02 | 21 | Python | no | 2026-12-04 | VERIFIED |
| R18 | [stefan-jansen/pyfolio-reloaded](https://github.com/stefan-jansen/pyfolio-reloaded) | B. Backtest/portfolio | Portfolio tear sheets and risk analytics. | Apache-2.0 | 630 | 2026-11-28 | 0 | Jupyter Notebook | no | 2026-12-04 | VERIFIED |
| R19 | [ranaroussi/quantstats](https://github.com/ranaroussi/quantstats) | B. Backtest/portfolio | Portfolio analytics and HTML performance reports. | Apache-2.0 | 7,942 | 2026-11-02 | 11 | Python | no | 2026-12-04 | VERIFIED |
| R20 | [AI4Finance-Foundation/FinRL](https://github.com/AI4Finance-Foundation/FinRL) | B. Backtest/portfolio | Deep-RL trading environments and backtests. | MIT | 17,244 | 2026-11-27 | 282 | Jupyter Notebook | no | 2026-12-04 | VERIFIED |
| R21 | [thinh-vu/vnstock](https://github.com/thinh-vu/vnstock) | C. Vietnam | Legacy VN market-data toolkit; now a historical notice. | Vnstock proprietary; Community personal/study/research only | 1,424 | 2026-11-07 | 0 | - | no | 2026-12-04 | VERIFIED |
| R22 | [phamdinhkhanh/vnquant](https://github.com/phamdinhkhanh/vnquant) | C. Vietnam | VN OHLC and index scrapers over CafeF and VND. | None found (NOASSERTION) | 483 | 2025-07-11 | 7 | Python | no | 2026-12-04 | VERIFIED |
| R23 | [SSI-Securities-Inc/ssi-fastconnect-v3-tutorials](https://github.com/SSI-Securities-Inc/ssi-fastconnect-v3-tutorials) | C. Vietnam | Official SSI FastConnect v3 samples for market data, accounts and orders. | MIT | 5 | 2026-10-20 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R24 | [dnse-tech/openapi-sdk](https://github.com/dnse-tech/openapi-sdk) | C. Vietnam | Official DNSE OpenAPI SDKs and OpenAPI specification. | None found (NOASSERTION) | 27 | 2026-12-01 | 2 | Python | no | 2026-12-04 | VERIFIED |
| R25 | [archiephan78/ssi-stock-mcp-server](https://github.com/archiephan78/ssi-stock-mcp-server) | C. Vietnam | MCP server exposing SSI intraday VN stock data to assistants. | Apache-2.0 | 17 | 2025-08-06 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R26 | [mrgoonie/vnstock-agent](https://github.com/mrgoonie/vnstock-agent) | C. Vietnam | MCP server and CLI over the vnstock data API. | None found (NOASSERTION) | 103 | 2026-04-01 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R27 | [microsoft/autogen](https://github.com/microsoft/autogen) | D. Orchestration | Multi-agent orchestration with group chat and model clients (archived). | MIT (code) / CC-BY-4.0 (docs) | 61,965 | 2026-11-12 | 572 | Python | yes | 2026-12-04 | VERIFIED |
| R28 | [hungson175/vnfin](https://github.com/hungson175/vnfin) | C. Vietnam | No-key VN market and fundamentals data with typed units. | Apache-2.0 | 2 | 2026-09-17 | 0 | Python | no | 2026-12-04 | VERIFIED |
| R29 | [ducnhd/lotusmarket](https://github.com/ducnhd/lotusmarket) | C. Vietnam | VN-native data, sentiment, technical analysis and simple backtests. | MIT | 5 | 2026-12-03 | 1 | Go | no | 2026-12-04 | VERIFIED |
| R30 | [huggingface/smolagents](https://github.com/huggingface/smolagents) | D. Orchestration | Barebones code agents with local-model support. | Apache-2.0 | 30,663 | 2026-12-04 | 637 | Python | no | 2026-12-04 | VERIFIED |

## Capability, reuse and known problems

`Basis` is the evidence level for the provider, VN, reuse and problem statements. Fit is derived from the rubric, not from the source.

| ID | LLM providers and local/free option | VN market support | What we could reuse | Known problems | Basis | Fit /10 |
|---|---|---|---|---|---|---:|
| R1 | OpenAI, Anthropic, Google, DeepSeek, OpenRouter; vLLM/Ollama; ChatGPT login | None stated | Specialist-agent taxonomy, source-cited research output and plan mode. | Research-only; Tauric key needed for filings/news; no documented backtest or orders; 56 open issues. | CLAIMED | 6 |
| R2 | Anthropic, OpenAI, DeepSeek, Google, xAI, Kimi, TypeSafe; no local model stated | None; US tickers via Financial Datasets | Paper-trading ledger, approval step, persona/risk debate and backtest UI. | Paid Financial Datasets key; educational; no VN feed; no walk-forward protocol. | CLAIMED | 6 |
| R3 | OpenAI/Azure (V0-V1); PydanticAI (V2); DeepSeek harness in development; no local model documented | None; US filings and fundamentals | Separation of deterministic compute from LLM narration; research workflow. | Three generations split across V0/V1/V2; paid FMP/Finnhub keys; no portfolio backtest. | CLAIMED | 4 |
| R4 | OpenAI; local HuggingFace Transformers | None | FinLLM fine-tuning recipes and sentiment components. | Research LLM toolkit, not an agent or backtester; local models need a GPU. | CLAIMED | 6 |
| R5 | OpenAI GPT-4; HuggingFace/TGI endpoint | None; US stock experiments | Layered memory and character design for an investing agent. | Last commit Aug 2024; OpenAI embeddings still required; narrow experiment harness. | CLAIMED | 4 |
| R6 | Not stated; full system not released | None | Manager-analyst hierarchy and risk-control concept only. | Code release delayed; data agent depends on commercial APIs; no runnable full system. | CLAIMED | 4 |
| R7 | Not applicable (data platform) | None found | Provider connectors and normalised data objects. | Data platform, not a strategy or backtest engine; 54 open issues; licence detector mismatch. | PARTIAL | 4 |
| R8 | LiteLLM: OpenAI, Azure, DeepSeek and other providers; local via LiteLLM not documented | None | Automated factor/model research loop and experiment tracking. | Experimental and LLM-loop heavy; 100 open issues; not a turnkey portfolio system. | CLAIMED | 6 |
| R9 | Not applicable (quant platform) | None native; VN bars need a custom data adapter | Point-in-time data layer, expression engine, RollingGen walk-forward and portfolio backtest. | Official dataset disabled; 312 open issues; data conversion work for HOSE/HNX. | PARTIAL | 6 |
| R10 | Not applicable | Data-agnostic; no VN adapter | Vectorised parameter sweeps and walk-forward optimisation. | Commons Clause bars selling the software; Pro features paid; 110 open issues. | VERIFIED | 4 |
| R11 | Not applicable | Data-agnostic; no VN adapter | Event-driven strategy patterns if GPL is acceptable. | GPL-3.0; last commit Apr 2023; 64 PRs open; stale. | VERIFIED | 0 |
| R12 | Not applicable | Custom data bundles only | Pipeline and backtest concepts; not as a new dependency. | README redirects new feature work and new projects to ML4T Backtest. | CLAIMED | 4 |
| R13 | Not applicable | Data-agnostic | Simple rebalancing and portfolio strategy backtests. | Backtest only; no live execution or walk-forward framework. | VERIFIED | 4 |
| R14 | Not applicable | No VN adapter in the provider table | Backtest/live parity and execution adapter design. | LGPL-3.0; Rust/Python complexity; v1/v2 API split; 103 open issues. | CLAIMED | 2 |
| R15 | Not applicable | Not applicable | Efficient-frontier, HRP and transaction-cost optimisers. | Optimiser only; 88 open issues; last commit Jul 2026. | VERIFIED | 4 |
| R16 | Not applicable | Not applicable | CVaR, drawdown and risk-budget constraints. | Optimiser only; optional commercial solvers for large problems. | VERIFIED | 4 |
| R17 | Not applicable | Not applicable | Walk-forward CV, transaction costs, weight drift and drawdown-aware optimisation. | No market data or execution; 21 open issues. | VERIFIED | 6 |
| R18 | Not applicable | Not applicable | Tear-sheet metrics for benchmark comparison. | Analytics only; no backtest engine. | VERIFIED | 4 |
| R19 | Not applicable | Not applicable | HTML tearsheets and return/drawdown statistics. | Analytics and reporting only; no execution or portfolio construction. | VERIFIED | 4 |
| R20 | Not applicable (DRL; README calls it LLM-ready) | None | RL environments and benchmark baselines; not needed for the LLM MVP. | Educational DRL stack; 282 open issues; no walk-forward protocol. | CLAIMED | 4 |
| R21 | Not applicable | Native (legacy code) | Legacy API shape only; do not depend on this repository. | No current source; custom licence; generation 6 ships prebuilt packages under its own licence; source data rights separate. | PARTIAL | 4 |
| R22 | Not applicable | Native scrapers | Reference adapters for CafeF/VND data. | No licence file; stale since Jul 2025; scraping interfaces are fragile. | PARTIAL | 2 |
| R23 | Not applicable | Native official broker API | Market-data and order client examples in Python, Go, Node and .NET. | Samples only; credentials and data entitlement unknown; no strategy layer. | CLAIMED | 6 |
| R24 | Not applicable | Native official broker API | Alternative broker SDK for quotes and execution. | No root README or licence file; SDK/spec only; 2 open issues. | PARTIAL | 4 |
| R25 | MCP client-dependent (Claude Desktop shown) | Native via SSI FastConnect | Intraday data tools for an agent. | Third-party; intraday only; last commit Aug 2025. | CLAIMED | 4 |
| R26 | MCP client-dependent | Native via vnstock | MCP wrapper pattern and VN tool descriptions. | No licence; requires a Vnstock API key; no backtest. | PARTIAL | 2 |
| R27 | OpenAI, Azure OpenAI, Ollama and other clients via extensions | None | Historical group-chat and critique pattern; do not start new work here. | Archived on GitHub; 572 open issues; docs and code use different licences; not finance-specific. | PARTIAL | 4 |
| R28 | Not applicable | Native; Fmarket fund/NAV source disabled | No-key daily prices, fundamentals, indices and source provenance. | Only 2 stars; fund/NAV source disabled pending permission; provider data rights separate. | CLAIMED | 6 |
| R29 | Optional Claude API key; no local model stated | Native | VN30/HNX30 data, T+2 handling, sentiment and a small backtest harness. | Only 5 stars; RSI/MA backtests only, no walk-forward; optional Claude key. | CLAIMED | 6 |
| R30 | Any inference provider; LiteLLM; local Transformers and llama.cpp | None | Small code-agent loop for specialist roles and critique with local models. | General framework, not finance-specific; 637 open issues; no VN or portfolio layer. | CLAIMED | 6 |

## Reuse-fit ranking

Rubric: permissive licence (MIT/Apache/BSD) 2; commit under 6 months 2; native VN support 2; free or cheap LLM 2; backtest plus walk-forward 2. Non-LLM tools score 0 on the LLM axis. Ties are alphabetical; there is no second criterion.

| Rank | ID | Repo | Licence | Maint. | VN | LLM | BT+WF | Total |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1 | R4 | [AI4Finance-Foundation/FinGPT](https://github.com/AI4Finance-Foundation/FinGPT) | 2 | 2 | 0 | 2 | 0 | **6** |
| 2 | R29 | [ducnhd/lotusmarket](https://github.com/ducnhd/lotusmarket) | 2 | 2 | 2 | 0 | 0 | **6** |
| 3 | R30 | [huggingface/smolagents](https://github.com/huggingface/smolagents) | 2 | 2 | 0 | 2 | 0 | **6** |
| 4 | R28 | [hungson175/vnfin](https://github.com/hungson175/vnfin) | 2 | 2 | 2 | 0 | 0 | **6** |
| 5 | R9 | [microsoft/qlib](https://github.com/microsoft/qlib) | 2 | 2 | 0 | 0 | 2 | **6** |
| 6 | R8 | [microsoft/RD-Agent](https://github.com/microsoft/RD-Agent) | 2 | 2 | 0 | 2 | 0 | **6** |
| 7 | R17 | [skfolio/skfolio](https://github.com/skfolio/skfolio) | 2 | 2 | 0 | 0 | 2 | **6** |
| 8 | R23 | [SSI-Securities-Inc/ssi-fastconnect-v3-tutorials](https://github.com/SSI-Securities-Inc/ssi-fastconnect-v3-tutorials) | 2 | 2 | 2 | 0 | 0 | **6** |
| 9 | R1 | [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) | 2 | 2 | 0 | 2 | 0 | **6** |
| 10 | R2 | [virattt/ai-hedge-fund](https://github.com/virattt/ai-hedge-fund) | 2 | 2 | 0 | 2 | 0 | **6** |
| 11 | R20 | [AI4Finance-Foundation/FinRL](https://github.com/AI4Finance-Foundation/FinRL) | 2 | 2 | 0 | 0 | 0 | **4** |
| 12 | R3 | [AI4Finance-Foundation/FinRobot](https://github.com/AI4Finance-Foundation/FinRobot) | 2 | 2 | 0 | 0 | 0 | **4** |
| 13 | R25 | [archiephan78/ssi-stock-mcp-server](https://github.com/archiephan78/ssi-stock-mcp-server) | 2 | 0 | 2 | 0 | 0 | **4** |
| 14 | R16 | [dcajasn/Riskfolio-Lib](https://github.com/dcajasn/Riskfolio-Lib) | 2 | 2 | 0 | 0 | 0 | **4** |
| 15 | R24 | [dnse-tech/openapi-sdk](https://github.com/dnse-tech/openapi-sdk) | 0 | 2 | 2 | 0 | 0 | **4** |
| 16 | R27 | [microsoft/autogen](https://github.com/microsoft/autogen) | 2 | 0 | 0 | 2 | 0 | **4** |
| 17 | R7 | [OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB) | 2 | 2 | 0 | 0 | 0 | **4** |
| 18 | R5 | [pipiku915/FinMem-LLM-StockTrading](https://github.com/pipiku915/FinMem-LLM-StockTrading) | 2 | 0 | 0 | 2 | 0 | **4** |
| 19 | R13 | [pmorissette/bt](https://github.com/pmorissette/bt) | 2 | 2 | 0 | 0 | 0 | **4** |
| 20 | R10 | [polakowo/vectorbt](https://github.com/polakowo/vectorbt) | 0 | 2 | 0 | 0 | 2 | **4** |
| 21 | R19 | [ranaroussi/quantstats](https://github.com/ranaroussi/quantstats) | 2 | 2 | 0 | 0 | 0 | **4** |
| 22 | R15 | [robertmartin8/PyPortfolioOpt](https://github.com/robertmartin8/PyPortfolioOpt) | 2 | 2 | 0 | 0 | 0 | **4** |
| 23 | R18 | [stefan-jansen/pyfolio-reloaded](https://github.com/stefan-jansen/pyfolio-reloaded) | 2 | 2 | 0 | 0 | 0 | **4** |
| 24 | R12 | [stefan-jansen/zipline-reloaded](https://github.com/stefan-jansen/zipline-reloaded) | 2 | 2 | 0 | 0 | 0 | **4** |
| 25 | R6 | [The-FinAI/FinCon](https://github.com/The-FinAI/FinCon) | 2 | 2 | 0 | 0 | 0 | **4** |
| 26 | R21 | [thinh-vu/vnstock](https://github.com/thinh-vu/vnstock) | 0 | 2 | 2 | 0 | 0 | **4** |
| 27 | R26 | [mrgoonie/vnstock-agent](https://github.com/mrgoonie/vnstock-agent) | 0 | 0 | 2 | 0 | 0 | **2** |
| 28 | R14 | [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) | 0 | 2 | 0 | 0 | 0 | **2** |
| 29 | R22 | [phamdinhkhanh/vnquant](https://github.com/phamdinhkhanh/vnquant) | 0 | 0 | 2 | 0 | 0 | **2** |
| 30 | R11 | [mementum/backtrader](https://github.com/mementum/backtrader) | 0 | 0 | 0 | 0 | 0 | **0** |

No candidate scores above 6/10: none combines a permissive licence, a recent commit, native VN support, a cheap/local LLM path and a built-in walk-forward backtest. Ten rows tie at 6; their order here is alphabetical. The stack therefore has to be composed.

Maintenance is scored literally from the latest commit date. Two of those commits are documentation changes, not working code: R21 is a repository notice that the source is historical, and R6 is a README while the code release is pending. Read their rows with that caveat.

## Replacement framework check

AutoGen is archived, so the maintained pick is smolagents. Archived, pushed and commit dates below were read with `gh api repos/OWNER/REPO` on 2026-12-04; stars and licence are the same API fields.

| Candidate | ID | Archived | Pushed | Last commit | Licence | Stars | Local or subscription path | Verdict |
|---|---|---|---|---|---|---:|---|---|
| [microsoft/agent-framework](https://github.com/microsoft/agent-framework) | F1 | no | 2026-12-04 | 2026-12-03 | MIT | 156 | Provider samples; local model support not documented | Runner-up; provider flexibility is real, local path is not proven |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | F2 | no | 2026-12-04 | 2026-12-04 | MIT | 45,818 | Local path is not in the README; LangChain integrations may supply one | Not selected; extra integration layer for a local model |
| [huggingface/smolagents](https://github.com/huggingface/smolagents) | R30 | no | 2026-12-04 | 2026-12-04 | Apache-2.0 | 30,663 | Local Transformers and llama.cpp documented | Selected; smallest local-first path |
| [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) | F3 | no | 2026-12-03 | 2026-12-03 | MIT | 8,707 | Bundled Claude Code CLI; subscription and local paths not verified | Not selected; useful if Claude subscription quota is the chosen budget |

## Recommended minimal stack

| Need | Pick | Row | One-sentence reason |
|---|---|---|---|
| Data and broker adapter | SSI FastConnect v3 tutorials | R23 | Official MIT samples cover VN indices, stock bars, intraday streams and order endpoints, so the same client shape can serve backtest and paper trading; account entitlement is the open cost item. |
| Backtest engine | Qlib | R9 | It is the only retained general engine with point-in-time data plumbing, `RollingGen` walk-forward segments and a portfolio backtest in one maintained MIT package. |
| Portfolio optimiser | skfolio | R17 | It provides `WalkForward` and purged cross-validation with transaction costs and weight drift, directly usable for drawdown-constrained, long-only weights. |
| Agent framework | smolagents | R30 | Apache-2.0 code agents with documented local Transformers and llama.cpp paths give specialist agents and critique rounds without a model API bill. |

The data pick is deliberately the official broker sample rather than a scraper. `vnfin` (R28) is the best no-key research fallback for prices and fundamentals, but its Fmarket fund/NAV source is disabled. The five benchmark funds therefore still need a separate NAV feed; that is a data-lane dependency, not a repo in this list.

## Implications for the design

- No single repository covers the required path. The best scores are 6/10, split between data adapters (R23, R28, R29), a backtest platform (R9), an optimiser (R17) and an orchestrator (R30).
- Use Qlib's date-segment generator for walk-forward, not an ad-hoc train/test split (R9; W5). It is the clearest implementation of the anti-look-ahead requirement in Ang's talk.
- Use skfolio's `WalkForward` and purged CV for weights and drawdown control (R17; W4). It explicitly carries ending weights into the next fold, which makes turnover and cost assumptions auditable.
- Use smolagents for specialist agents, critique and voting rather than for portfolio math (R30). Its README documents local Transformers and llama.cpp; AutoGen is archived (R27), so keep its old patterns only as reference.
- Treat TradingAgents as a research interface, not an execution system (R1). Its current README says it does not place trades, and it has no documented backtest; the 2024 paper title should not be read as the current product.
- Budget the data bill before the model bill. ai-hedge-fund needs a paid Financial Datasets key (R2), FinRobot needs FMP/Finnhub keys (R3), and TradingAgents needs a Tauric key for filings and news even when another model is used (R1).
- Do not make the legacy vnstock repository a dependency (R21). It says it is no longer the development home; generation 6 is a prebuilt package under a custom licence, and source credentials are separate from the software licence (W1).
- Plan for two blockers: avoid the licence traps (vectorbt's Commons Clause, R10; backtrader's GPL, R11; the missing licences in R22, R24 and R26) and close the benchmark NAV gap, because vnfin's Fmarket fund/NAV source is disabled (R28) and none of these rows supplies the five funds' net NAV history without a separate data agreement.

## What the sources agree on

- The retained LLM trading projects present themselves as research or educational systems, not live execution platforms (R1, R2, R3). TradingAgents states it does not place trades; ai-hedge-fund calls itself educational and says it makes no trades.
- VN market support is native only in VN-specific adapters. The global backtest and agent projects need a custom data bridge for HOSE/HNX (R9, R23, R28).
- Backtesting and agent orchestration are separate layers. Qlib and skfolio solve evaluation and weights; smolagents solves multi-agent conversation (R9, R17, R30).
- Walk-forward and leakage controls are present in specialist engines, not in the agent demos. Qlib exposes date-segment tasks and skfolio exposes `WalkForward` and purged CV (R9, R17; W4, W5).
- Permissive licences are common but not universal, and software cost is not system cost. The expensive inputs are market data and LLM calls (R2, R3, R10, R21, R28).

## Where sources conflict or are thin

- **TradingAgents is no longer the paper's trading framework.** The 2024 citation calls it a multi-agent LLM financial trading framework, but the current README describes a research terminal and says it does not place trades (R1). The row scores on licence, maintenance and model choice, not on trading capability.
- **ai-hedge-fund says both 'does not actually make any trades' and 'paper trading'.** These are consistent only if trades means live brokerage orders; the README offers paper sessions and historical replay, with an approval step (R2). No live execution was verified.
- **OpenBB's licence detector conflicts with its licence file.** GitHub reports `NOASSERTION`; the repository LICENSE says all files are Apache-2.0 (R7). The table uses the LICENSE text and marks the row `PARTIAL`.
- **AutoGen is archived and has two licences.** GitHub reports CC-BY-4.0 because the root LICENSE covers documentation; the README grants MIT for code in LICENSE-CODE (R27). Its maintenance score is 0 and the row is `PARTIAL`; it is not the framework pick.
- **vnstock's history conflicts with its current product.** The public repository is a historical notice with a custom licence, not the current package's source; the current package is generation 6 under a custom licence (R21, W1). Its pricing page did not render a plan table, so device and usage limits are `PARTIAL`; only the Community purpose is verified.
- **FinCon is a paper, not a usable codebase.** The README says the data agent depends on commercial APIs and the full system is not released (R6). Its 75 stars and MIT badge should not be read as reusable software.
- **Three VN rows cannot be cleared for reuse.** vnquant, DNSE's SDK and vnstock-agent have no licence file at the repository root (R22, R24, R26). Absence of a licence is not permission; treat them as reference-only.
- **The benchmark NAV feed is missing.** vnfin explicitly disables its Fmarket mutual-fund source pending permission (R28). A search for a maintained VN fund-NAV scraper found that disabled path and small personal projects, not a reliable feed. This is a `NOT FOUND` for a production-grade repo.
- **VN news is thinner still.** Search surfaced small personal RSS/news collectors, but no maintained VN-specific news library was verified; `NOT FOUND` for a reusable production repo.
- **Broker API cost and entitlement are outside this lane.** The SSI samples and DNSE SDK are official and native, but no fee schedule or data-entitlement statement was verified here (R23, R24). The live lane must close that.
- **Stars are attention, not fit.** TradingAgents has 124,777 stars, OpenBB 76,042 and archived AutoGen 61,965, while the VN-native repos have 2 to 1,424 (R1, R7, R27, R21, R28, R29). The ranking deliberately ignores stars.

## Sources

All `R` records were read on 2026-12-04 through `https://api.github.com/repos/{owner}/{repo}` and the default-branch commit endpoint. The human-readable record is linked below. Issue counts are GitHub issue objects, excluding PRs.

- **R1** — https://github.com/TauricResearch/TradingAgents — checked 2026-12-04.
- **R2** — https://github.com/virattt/ai-hedge-fund — checked 2026-12-04.
- **R3** — https://github.com/AI4Finance-Foundation/FinRobot — checked 2026-12-04.
- **R4** — https://github.com/AI4Finance-Foundation/FinGPT — checked 2026-12-04.
- **R5** — https://github.com/pipiku915/FinMem-LLM-StockTrading — checked 2026-12-04.
- **R6** — https://github.com/The-FinAI/FinCon — checked 2026-12-04.
- **R7** — https://github.com/OpenBB-finance/OpenBB — checked 2026-12-04.
- **R8** — https://github.com/microsoft/RD-Agent — checked 2026-12-04.
- **R9** — https://github.com/microsoft/qlib — checked 2026-12-04.
- **R10** — https://github.com/polakowo/vectorbt — checked 2026-12-04.
- **R11** — https://github.com/mementum/backtrader — checked 2026-12-04.
- **R12** — https://github.com/stefan-jansen/zipline-reloaded — checked 2026-12-04.
- **R13** — https://github.com/pmorissette/bt — checked 2026-12-04.
- **R14** — https://github.com/nautechsystems/nautilus_trader — checked 2026-12-04.
- **R15** — https://github.com/robertmartin8/PyPortfolioOpt — checked 2026-12-04.
- **R16** — https://github.com/dcajasn/Riskfolio-Lib — checked 2026-12-04.
- **R17** — https://github.com/skfolio/skfolio — checked 2026-12-04.
- **R18** — https://github.com/stefan-jansen/pyfolio-reloaded — checked 2026-12-04.
- **R19** — https://github.com/ranaroussi/quantstats — checked 2026-12-04.
- **R20** — https://github.com/AI4Finance-Foundation/FinRL — checked 2026-12-04.
- **R21** — https://github.com/thinh-vu/vnstock — checked 2026-12-04.
- **R22** — https://github.com/phamdinhkhanh/vnquant — checked 2026-12-04.
- **R23** — https://github.com/SSI-Securities-Inc/ssi-fastconnect-v3-tutorials — checked 2026-12-04.
- **R24** — https://github.com/dnse-tech/openapi-sdk — checked 2026-12-04.
- **R25** — https://github.com/archiephan78/ssi-stock-mcp-server — checked 2026-12-04.
- **R26** — https://github.com/mrgoonie/vnstock-agent — checked 2026-12-04.
- **R27** — https://github.com/microsoft/autogen — checked 2026-12-04.
- **R28** — https://github.com/hungson175/vnfin — checked 2026-12-04.
- **R29** — https://github.com/ducnhd/lotusmarket — checked 2026-12-04.
- **R30** — https://github.com/huggingface/smolagents — checked 2026-12-04.
- **W1** — https://vnstocks.com/policies/license — checked 2026-12-04.
- **W2** — https://vnstocks.com/pricing — checked 2026-12-04; JavaScript-rendered, plan table `PARTIAL`.
- **W3** — https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/models.html — checked 2026-12-04.
- **W4** — https://skfolio.org/user_guide/model_selection.html — checked 2026-12-04.
- **W5** — https://github.com/microsoft/qlib/blob/main/docs/advanced/task_management.rst — checked 2026-12-04.
- **F1** — https://github.com/microsoft/agent-framework — checked 2026-12-04.
- **F2** — https://github.com/langchain-ai/langgraph — checked 2026-12-04.
- **F3** — https://github.com/anthropics/claude-agent-sdk-python — checked 2026-12-04.

### Quote check

Each quote below is reproduced from the fetched text after whitespace normalisation. `VERIFIED` means an official page or licence text; `CLAIMED` means the subject's own README or marketing page. The validator matched 39 of 39.

| ID | Row | Source | Exact sentence or phrase | Label | Checked |
|---|---|---|---|---|---|
| E1 | R1 | [R1](https://github.com/TauricResearch/TradingAgents) | OpenAI, Anthropic, Google, DeepSeek, OpenRouter | CLAIMED | 2026-12-04 |
| E2 | R1 | [R1](https://github.com/TauricResearch/TradingAgents) | Self-hosted models (vLLM, Ollama) | CLAIMED | 2026-12-04 |
| E3 | R1 | [R1](https://github.com/TauricResearch/TradingAgents) | TradingAgents researches and answers; it does not place trades. | CLAIMED | 2026-12-04 |
| E4 | R2 | [R2](https://github.com/virattt/ai-hedge-fund) | Supported providers: Anthropic, OpenAI, DeepSeek, Google, xAI, Kimi, TypeSafe (Jev). | CLAIMED | 2026-12-04 |
| E5 | R2 | [R2](https://github.com/virattt/ai-hedge-fund) | replay a fund over history and watch its equity curve draw against its benchmark. | CLAIMED | 2026-12-04 |
| E6 | R2 | [R2](https://github.com/virattt/ai-hedge-fund) | for prices, fundamentals, and earnings. | CLAIMED | 2026-12-04 |
| E7 | R3 | [R3](https://github.com/AI4Finance-Foundation/FinRobot) | The original FinRobot multi-agent architecture for financial applications | CLAIMED | 2026-12-04 |
| E8 | R3 | [R3](https://github.com/AI4Finance-Foundation/FinRobot) | V2 is the production system | CLAIMED | 2026-12-04 |
| E9 | R3 | [R3](https://github.com/AI4Finance-Foundation/FinRobot) | 7 providers with failover | CLAIMED | 2026-12-04 |
| E10 | R4 | [R4](https://github.com/AI4Finance-Foundation/FinGPT) | Using local models (requires GPU) | CLAIMED | 2026-12-04 |
| E11 | R4 | [R4](https://github.com/AI4Finance-Foundation/FinGPT) | FINGPT_LLM_PROVIDER | CLAIMED | 2026-12-04 |
| E12 | R5 | [R5](https://github.com/pipiku915/FinMem-LLM-StockTrading) | The model can be run with LLMs on HuggingFace that can be deployed via | CLAIMED | 2026-12-04 |
| E13 | R6 | [R6](https://github.com/The-FinAI/FinCon) | Our data agent currently relies on several commercial APIs, which makes it challenging to release the full system and associated data directly. | CLAIMED | 2026-12-04 |
| E14 | R7 | [R7](https://github.com/OpenBB-finance/OpenBB) | All files in this repository are licensed under the Apache License, Version 2.0. | VERIFIED | 2026-12-04 |
| E15 | R7 | [R7](https://github.com/OpenBB-finance/OpenBB) | Open Data Platform by OpenBB (ODP) is the open-source toolset | CLAIMED | 2026-12-04 |
| E16 | R8 | [R8](https://github.com/microsoft/RD-Agent) | as a backend for integration with multiple LLM providers. | CLAIMED | 2026-12-04 |
| E17 | R8 | [R8](https://github.com/microsoft/RD-Agent) | You can use DeepSeek's official API for cost-effective and high-performance inference. | CLAIMED | 2026-12-04 |
| E18 | R9 | [R9](https://github.com/microsoft/qlib) | The official dataset is disabled temporarily. | CLAIMED | 2026-12-04 |
| E19 | R9 | [W5](https://github.com/microsoft/qlib/blob/main/docs/advanced/task_management.rst) | to generate a list of ``task`` of the dataset in different date segments. | VERIFIED | 2026-12-04 |
| E20 | R10 | [R10](https://github.com/polakowo/vectorbt) | License: Apache 2.0 with Commons Clause | VERIFIED | 2026-12-04 |
| E21 | R10 | [R10](https://github.com/polakowo/vectorbt) | Run walk-forward optimization and generate labels for machine learning workflows. | CLAIMED | 2026-12-04 |
| E22 | R12 | [R12](https://github.com/stefan-jansen/zipline-reloaded) | For new projects, we recommend evaluating Backtest through the | CLAIMED | 2026-12-04 |
| E23 | R14 | [R14](https://github.com/nautechsystems/nautilus_trader) | The open-source project focuses on single-node backtesting and live trading for individual and small-team quantitative traders. | CLAIMED | 2026-12-04 |
| E24 | R17 | [R17](https://github.com/skfolio/skfolio) | It is distributed under the open-source 3-Clause BSD license. | VERIFIED | 2026-12-04 |
| E25 | R17 | [W4](https://skfolio.org/user_guide/model_selection.html) | splitter divides time series data using a walk | VERIFIED | 2026-12-04 |
| E26 | R21 | [R21](https://github.com/thinh-vu/vnstock) | no longer the development home of the current product. | CLAIMED | 2026-12-04 |
| E27 | R21 | [W1](https://vnstocks.com/policies/license) | chỉ dành cho mục đích cá nhân, học tập và nghiên cứu. | VERIFIED | 2026-12-04 |
| E28 | R21 | [R21](https://github.com/thinh-vu/vnstock) | Source credentials stay on your machine and are separate from your Vnstock software licence. | CLAIMED | 2026-12-04 |
| E29 | R23 | [R23](https://github.com/SSI-Securities-Inc/ssi-fastconnect-v3-tutorials) | mã nguồn mẫu tích hợp hệ thống giao dịch chứng khoán của SSI | CLAIMED | 2026-12-04 |
| E30 | R25 | [R25](https://github.com/archiephan78/ssi-stock-mcp-server) | List of stock codes by exchange | CLAIMED | 2026-12-04 |
| E31 | R26 | [R26](https://github.com/mrgoonie/vnstock-agent) | MCP server and CLI for Vietnamese stock market data. | CLAIMED | 2026-12-04 |
| E32 | R27 | [R27](https://github.com/microsoft/autogen) | under the [MIT License](https://opensource.org/licenses/MIT) | VERIFIED | 2026-12-04 |
| E33 | R27 | [W3](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/models.html) | Ollama is a local model server that can run models locally on your machine. | VERIFIED | 2026-12-04 |
| E34 | R28 | [R28](https://github.com/hungson175/vnfin) | the Fmarket mutual-fund source is disabled pending permission. | CLAIMED | 2026-12-04 |
| E35 | R28 | [R28](https://github.com/hungson175/vnfin) | No key by default. | CLAIMED | 2026-12-04 |
| E36 | R29 | [R29](https://github.com/ducnhd/lotusmarket) | All public APIs | CLAIMED | 2026-12-04 |
| E37 | R29 | [R29](https://github.com/ducnhd/lotusmarket) | Strategy backtesting | CLAIMED | 2026-12-04 |
| E38 | R30 | [R30](https://github.com/huggingface/smolagents) | Local models served by Llama App (llama.cpp) | CLAIMED | 2026-12-04 |
| E39 | R30 | [R30](https://github.com/huggingface/smolagents) | Our library is LLM-agnostic: you could switch the example above to any inference provider. | CLAIMED | 2026-12-04 |

