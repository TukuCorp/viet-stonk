---
title: "Next steps for the VN agent system: architecture and build to G0"
date: "2026-12-05"
type: "brainstorm"
depth: "standard"
source_request: "next steps for tool/system architect, creation given recent research"
slug: "vn-quant-system"
---

# Brainstorm: Next steps for the VN agent system (architecture and build to G0)

## Statement of Intent
- **Outcome:** A tested Python package (`src/vnq/`) in viet-stonk that archives VN data weekly, builds a point-in-time price panel that includes delisted names, simulates C1 (VN30/VNDiamond ETF + cash trend filter) and C2 (liquid-universe momentum + low-vol) under VN frictions, and ends in a single G0 go/no-go on the 2025–26 OOS window.
- **User:** The owner, trading their own account (no clients, no fees).
- **Why now:** The research is done (`research/2026-12-04_vn-agentic-beat-funds.md`: "buildable, cheap, worth testing; not yet provable"), and benchmark sources such as the Fmarket NAV endpoint can vanish, so the archive has to start now.
- **Success:** A G0 verdict under the strict all-must-hold rule at the SSI cost case, with the trial count taken from an automatic `trials.tsv` and DSR/PBO reported. A no-go the owner trusts also counts.
- **Out of scope:** The LLM signal/agent layer (P5), paper trading (P6), the broker adapter and live orders (P7), C3 value/quality backtests, and a hard OOS code lock.

## Problem & Why Now
The research says the edge has to come from things a backtest can check honestly: systematic VN factors, drawdown control in code, and low cost. It also says LLM trade calls have no reliable evidence of alpha. That puts the deterministic quant core on the critical path. Until P0–P4 produce a G0 verdict, every later piece (agents, paper, live) is premature. The archive is the only time-sensitive part: NAV history and RSS that isn't captured now can't be recovered later.

## Current vs Desired State
- **Current state:** A research workspace. It holds about 205 one-off Python probes, patches and report builders across `_vnagent/` (gitignored), `_vnalpha/`, `_vnbeat/` and `_vnlessons/`. Data is stored as flat CSV/JSON with no DB. There is no scheduler, no tests, no `pyproject`, no README and no project `CLAUDE.md`. Working fetch code already exists for Fmarket NAV (`_vnagent/data/fm_nav*.py`), VNDirect finfo prices (`_vnalpha/liquidity_pull.py`), and Vietstock, CafeF, SSI and Dragon probes (`_vnagent/data/`).
- **Desired state:** A package with `data/raw/` (immutable dated fetches), normalized Parquet with `fetched_at`/`known_at`, and DuckDB queries. It runs a weekly archiver under Windows Task Scheduler, uses a monthly ADTV-ranked universe including CafeF delisted tickers, and has a VN friction simulator with golden tests. It keeps an automatic trial log, uses a five-fund benchmark blend by window, and produces a G0 report.
- **Key repo surfaces:** New `pyproject.toml`, `src/vnq/` (archive, data, universe, sim, bench, eval), `tests/`, `data/` (gitignored), `trials.tsv`, project `CLAUDE.md`, `activeContext.md`. Fetch logic is reused from `_vnagent/data/fm_nav*.py`, `_vnalpha/liquidity_pull.py` and `_vnagent/data/dragon*.py`. The spec is `research/2026-12-04_vn-agentic-beat-funds.md` §§4–6, 9.

## Resolved Decisions
- **DEC-001:** The system is for own-account trading. Rigor and legal posture come before demo polish. It isn't primarily a thesis asset or an agent testbed.
- **DEC-002:** This push ends at P4, a full G0 verdict (P0 archiver → P1 data spine → P2 simulator → P3 in-sample C1/C2 with human review → P4 one-shot OOS go/no-go).
- **DEC-003:** The code lives in this repo as `pyproject.toml` + `src/vnq/` + `tests/`. Research files stay as context, and scratch dirs stay out of the package.
- **DEC-004:** Storage is DuckDB over Parquet. Raw fetches are immutable dated files, and normalized tables carry `fetched_at`/`known_at` for point-in-time queries.
- **DEC-005:** The price spine is Vietstock DataFeed (adjusted, TotalAdjustRate) plus CafeF delisted pages. VNDirect finfo is a spot-check source. This follows the verified data lane.
- **DEC-006:** The backtest engine is an in-house VN friction simulator plus skfolio (BSD-3) for purged/embargoed walk-forward and weights. Qlib stays a reference only.
- **DEC-007:** OOS 2025–26 is protected by discipline only, through a rule in the project `CLAUDE.md`, with no code guard or sealed store. This was the owner's explicit choice over the recommended pre-registration guard.
- **DEC-008:** Every simulator run appends automatically to a git-tracked `trials.tsv` (config hash, params, date range, git SHA, metrics), with no opt-out. DSR/PBO read the count from it. Because each row carries its date range, it is also the after-the-fact record of any OOS peek, which partly backstops DEC-007.
- **DEC-009:** Survivorship is handled by stitching every CafeF delisted HOSE/HNX ticker into the panel and rebuilding a top-N-by-ADTV universe monthly from data known at the time.
- **DEC-010:** The P0 archiver runs weekly under local Windows Task Scheduler, from a VN IP, with "run ASAP after missed start" set. It uses no LLM.
- **DEC-011:** LLM agents serve only as the build workforce in P0–P4. No LLM is in the signal path, and the agent layer waits for P5.
- **DEC-012:** The G0 rule stays as the brief states it, and all parts must hold. On OOS, net CAGR must beat both the fund blend and the VN30 ETF, Sharpe must beat the blend, max drawdown must be no worse than the blend's, the strategy must beat at least 95% of 1,000 random same-turnover portfolios, and DSR/PBO must be reported. The edge can't come only from 2025–26. The blend is reported with and without DCDE, and the pass must hold on both.
- **DEC-013:** G0 must pass at the SSI cost case: 0.15% commission per side plus 0.1% sale tax (0.40% round trip) plus slippage, and 5% tax on cash dividends. The TCBS (0.16%) and retail (0.60%) cases are reported too. The broker choice waits for P7.
- **DEC-014:** Codex/agy write the code, and Claude plans, writes specs and reviews. This is a deliberate exception to the global rule that code edits stay on the main model, driven by quota (Claude 25% left on 2026-12-05, projected to run out before the 2026-12-07 reset).
- **DEC-015:** Claude owns no production code, including the friction simulator and G0 evaluator. Its correctness lever is specs, golden tests written first (red), and fresh-context review of every phase.
- **DEC-016:** Tests follow the global rules, so no question was asked. Golden tests use real fetched snapshots (one checked-in case per edge bug). Unit tests cover the pure friction math (bands, T+2 afternoon fill, locked-limit no-fill, lots, taxes). A test counts lines to enforce the 1,000-line file cap from the first commit.
- **DEC-017:** The VN30 ETF benchmark is the E1VFVN30 price series from the spine, adjusted for distributions. The VN-Index is rebuilt from CafeF index pages, with the ETF as a proxy if that fails. This was decided from the brief's data gaps.
- **DEC-018:** Slippage is a half-spread by ADTV bucket with a 10% ADTV participation cap per order. This was decided as an assumption and is logged as one in the sim config. It is the most conventional form for a free-data backtest.

## Assumptions & Constraints
- **ASM-001:** Vietstock DataFeed and CafeF stay reachable from the owner's machine at the request rates P1 needs. If not, VNDirect finfo is promoted from spot-check to primary.
- **ASM-002:** CafeF's delisted pages cover enough liquid delisted names from 2016 on that a top-N ADTV universe is close to survivorship-free. Any residual bias is stated in the G0 report.
- **ASM-003:** Codex/agy output can be held to the same red/green and golden-test bar through specs and review alone.
- **CON-001:** Long-only, no shorting, weekly or monthly rebalance (T+2), 100-share lots, HOSE ±7% / HNX ±10% / UPCoM ±15% bands.
- **CON-002:** In-sample is 2016–2024, and OOS 2025–26 is run once. 2025–26 contains structural breaks: KRX go-live in May 2025 and FTSE Secondary EM inclusion in Sep 2026.
- **CON-003:** Every code file stays at 1,000 lines or fewer. A plan goes in `activeContext.md` before implementation.
- **CON-004:** Claude quota is near exhaustion until 2026-12-07, and OpenCode Go was also low on 2026-12-04. Check quota-axi before each phase.

## Approaches Considered
- **Chosen:** Deterministic quant core first (P0–P4), with an in-house VN friction simulator plus skfolio, a DuckDB/Parquet point-in-time store, a strict G0 gate, and agents as build workforce only. This is the only path where a pass means something, and the brief rules LLM signals out of an honest in-sample backtest.
- **ALT-001:** Qlib as the engine. Rejected because it is heavy, has China-market defaults, and would still need its exchange model bent to VN rules.
- **ALT-002:** A thin C1-only slice through paper and the approve-list. Rejected because the owner wants the G0 verdict first, and plumbing without a validated strategy proves little.
- **ALT-003:** Scaffolding the P5 critic panel in parallel. Rejected because it spends quota on a layer that may never be needed if G0 fails.
- **ALT-004:** Pre-registration plus a code guard for OOS. Recommended, but the owner declined in favor of discipline (DEC-007).
- **ALT-005:** Claude writes the friction simulator and G0 evaluator. Recommended, but the owner chose Claude-as-reviewer only (DEC-015).

## Out of Scope
- P5 agent layer (factor researcher, macro agent, critic panel, post-mortem) and C4 LLM overlay ablations
- P6 paper ledger and approve-list UI; P7 broker adapter, KYC, API keys, lawyer check
- C3 value/quality backtests (free statements are restated and undated; dated SSC filings are archived from P0 onward for a later forward test)
- A hard code-level OOS lock
- Running anything for third parties

## Open Questions
1. **Q-001:** With DEC-007 (discipline-only OOS) and DEC-015 (Claude writes no code) combined, an agent could run OOS dates by accident and nothing would stop it. Should OOS dates at least trigger a loud warning in the trial log and the G0 report?
   - **Recommended default:** Yes. Any `trials.tsv` row whose range reaches 2025-01-01 or later is listed at the top of the G0 report. A warning only, no block.
   - **Why this matters:** It decides whether the G0 verdict can show its OOS window was untouched.
2. **Q-002:** Where is `data/raw/` backed up? It is gitignored, and the archive is the one thing that can't be re-fetched.
   - **Recommended default:** A weekly zip to Google Drive via `gws`, run as part of the same scheduled task.
   - **Why this matters:** A disk failure would lose the NAV and RSS history that motivated P0.
3. **Q-003:** What form should the G0 deliverable take?
   - **Recommended default:** A markdown report in `reports/`, published as a private artifact with charts versus each fund and the blend.
   - **Why this matters:** It sets the P4 output contract and what the go/no-go checkpoint looks at.
4. **Q-004:** Which harness builds which phase under DEC-014?
   - **Recommended default:** Codex (necro lanes) for scrapers, the CafeF delisted bulk pull and ETL. agy for the simulator and evaluator against Claude's golden tests. `/coop` review at each phase gate.
   - **Why this matters:** Harness choice sets quota burn and how independent the review is.
