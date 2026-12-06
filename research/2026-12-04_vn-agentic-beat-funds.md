# Agentic Vietnam equity system vs VinaCapital and Dragon Capital funds: research and design

Prepared 2026-12-04 (UTC+7). Inputs: five research lanes (case studies, GitHub repos, VN data, backtest protocol, live trading path) with every claim labelled VERIFIED / PARTIAL / CLAIMED / NOT FOUND, plus Andrew Ang's talk "When Agents Manage your Portfolio" (Markus Academy ep. 170, 2026-12-03)[^ang]. Labels below are the lanes' labels; none was upgraded. Numbers marked COMPUTED are arithmetic, not quotes.

## 1. Verdict

**Buildable, cheap, and worth testing; not yet provable.** The bar is lower than it looks, the LLM part is the weakest link, and the honest proof takes years, not months.

| Question | Answer | Strength |
|---|---|---|
| Is the bar beatable? | Over 5 years to Sep/Oct 2026 the VN-Index returned +20.6% cumulative; VEOF +30.7% and VESAF +27.6% beat it, DCDS +17.8% and DCDE -4.3% did not[^f1][^f2][^f4][^f5]. The funds charge 1.75-2.0% a year in management fees and DCDS/DCDE report 2.1-2.2% TER[^f1][^f4][^f5]. A low-cost systematic portfolio starts ~2%/yr ahead before any skill. | VERIFIED (index 5Y for VESAF/VEOF rows is COMPUTED from two printed anchors) |
| Do LLM agents add alpha? | No reliable evidence. FINSABER re-ran FinMem, FinAgent and FinCon over two decades and 100+ symbols: earlier wins "deteriorate significantly"; buy-and-hold Sharpe 0.703 beat FinCon's 0.389[^finsaber]. The only audited live AI fund, AIEQ, returned 9.40%/yr vs 14.62% for the S&P 500 since 2017[^aieq]. rta-bench: 91 runs, no significant alpha, median 78% of return was market and style exposure[^rta]. | VERIFIED |
| Is there VN evidence? | Not for agent P&L. The one Vietnamese multi-agent study reports forecast error (3.34% 3-day MAPE), not returns[^vnma]. VN factor evidence is better: short-term momentum (4-week formation, 1-week hold, 1.17% avg weekly return gross on HOSE 2017-2022)[^e1][^e2], size and earnings-to-price effects[^e6], low idiosyncratic-volatility premium[^e10]. | VERIFIED for momentum and E/P; PARTIAL for low-IVOL; agent P&L NOT FOUND |
| Can a backtest prove it? | Only large edges. With 10 years of monthly data and 4-10% tracking error, the outperformance needed for t = 1.96 is 2.5-6.2% a year; a Sharpe of 0.9 vs 0.7 gives t = 1.37 (section 6). | COMPUTED |
| Can it trade live, legally, for ~zero? | Yes, with a human approving each order. TCBS iFlash OpenAPI is free at 0.03%; SSI FastConnect is free at 0.15% with per-order PIN/OTP[^tcbs][^ssi]. Circular 121 requires client confirmation before order entry[^c121], and SSC said in 2023 that robot order placement was not yet permitted[^ssc2023]. | VERIFIED (legal reading is ours; see section 7) |

**Design consequence.** Make the edge come from things a backtest can check honestly (systematic VN factors, cash-based drawdown control, low cost) and use agents as Ang suggests: as the research and operations workforce that scales, argues and learns[^ang]. LLM trade calls are tested only where they cannot have seen the answer: in forward paper trading and in date-masked ablations.

## 2. What has been tried (evidence base)

Evidence score from the cases lane: 5 audited live money, 4 live paper / forward-only, 3 out-of-sample after model cutoff, 2 in-window backtest with costs, 1 without costs, 0 claim only.

| System | Result | Costs | Look-ahead control | Score | Label |
|---|---|---|---|---|---|
| AIEQ (live ETF, 2017-) | 9.40%/yr vs S&P 14.62% since inception; 5Y 5.75% vs 14.42%[^aieq] | in NAV | live only | 5 | VERIFIED |
| Bridgewater AIA Macro | 11.9% in 2025 vs Pure Alpha 33%[^bw] | in fund | live only | 4 | PARTIAL |
| FINSABER benchmark | LLM agents: no significant alpha, p > 0.34; bull-market timid, bear-market aggressive[^finsaber] | yes | rolling windows | 3 | VERIFIED |
| rta-bench-1 | 91 runs, no alpha; seed-only change moves results 5.2 points; no better than random same-sector picks[^rta] | NOT FOUND | release-time news, leak checks | 3 | VERIFIED |
| DatedGPT | point-in-time models; non-dated models add a 26.4 bp per SD look-ahead premium[^dated] | n/a | hard annual cutoffs | 3 | VERIFIED |
| FinDendro | GPT-5 answers 61% of facts it claims not to know[^dendro] | n/a | shows stated cutoffs fail | 3 | VERIFIED |
| AlphaAgent (LLM factor miner) | CSI 500 +11.0% annual excess, IR 1.49, MDD -9.4%[^alpha] | yes | none beyond originality checks | 2 | VERIFIED |
| TradingAgents[^tap], FinMem[^finmem], FinCon[^fincon], FinAgent[^finagent] | headline wins on 3-10 US tickers, 5-15 months, no costs | no | none | 1 | VERIFIED |
| Man Group AlphaGPT | agents propose and code signals; human committee approves; no P&L disclosed[^man] | - | - | 0 | CLAIMED |
| Altbridge (Ang) | L0-L5 autonomy framework; no track record disclosed[^altb] | - | - | 0 | CLAIMED |
| VN multi-agent forecaster | 6 specialist agents, ensemble voting; MAPE only[^vnma] | n/a | n/a | 1 | VERIFIED |

What it says for this build:
- The one pattern with live adoption is Man Group's: **agents generate and test signals, humans approve, code trades**[^man]. That is the pattern used here.
- Every trial counts. Report the full distribution, including losing configurations; FinMem's headline is its best setting.
- Show factor share next to alpha (rta-bench's 78%)[^rta]. In VN terms: beta to VN-Index, size and value loadings beside CAGR and Sharpe.

## 3. Architecture

Ang's three ideas map onto the roster; his three named risks each get a control built into the system's procedures, as he recommends[^ang].

| Ang idea / risk | What it means here | Control |
|---|---|---|
| Scale (agent per asset/method) | One agent per strategy candidate and per data source, not per stock | Necro lanes on OpenCode Go for bulk; deterministic code for the portfolio |
| Productive dissent | Critics from different model families vote on each proposal | Claude, agy (Gemini) and a deepseek lane vote independently; disagreement is logged as a signal |
| Learning | Monthly post-mortem updates a rules file | Changes are pre-registered and counted as trials (section 6); no silent self-modification |
| Look-ahead bias | Frontier models know 2016-2025 outcomes; masking "mitigates but does not remove" it[^ang] | LLM calls excluded from the certified backtest; date-scrambled and entity-masked ablations; forward paper is the real test |
| Non-determinism | Same model, different seed, 5.2-point swing[^rta] | Temperature 0 where possible, 5-10 runs per decision, majority vote, spread reported |
| Bear-market over-aggression (FINSABER) | LLM strategies timid in bulls, aggressive in bears[^finsaber] | Cash and drawdown caps in deterministic code, outside any LLM |
| Martingale curse | Ang: many agents that share one opinion are in effect one agent; mitigate with different models, different tools, and controlled interaction where agents see information and vote at the same time[^ang] | Mixed model families; each critic gets a different tool set; votes are sealed and released together |

```mermaid
flowchart LR
  subgraph Data["Data steward (scripts + necro repair lane)"]
    P[Prices CafeF/Vietstock] --> S[(Point-in-time store)]
    N[Fund NAV Fmarket + manager files] --> S
    F[Filings + news with fetch time] --> S
  end
  S --> Q[Quant core: VN friction simulator + walk-forward]
  S --> M[Macro/regime agent]
  R[Factor researcher agent] -->|proposes signal code| Q
  Q --> K{Critic panel: Claude / agy / deepseek, sealed votes}
  M --> K
  K --> X[Risk officer: hard limits in code]
  X --> A[Approve-list]
  A -->|human approves each line| B[Broker adapter TCBS or SSI]
  B --> L[(Audit log + paper/live ledger)]
  L --> PM[Monthly post-mortem agent] -->|pre-registered rule changes, trial counter| R
```

| Component | Runs on | Deterministic or LLM |
|---|---|---|
| Data steward | Python scripts on a schedule; a necro lane only when a scraper breaks | Deterministic |
| Quant core (simulator, walk-forward, optimiser) | Python; skfolio for walk-forward and weights (BSD-3, maintained)[^skf]; own VN friction layer | Deterministic |
| Factor researcher | necro/Codex on OpenCode Go (no Claude/agy quota) | LLM proposes, code tests |
| Macro/regime agent | one weekly necro lane | LLM, logged forward-only |
| Critic panel | Claude + agy + one deepseek lane, one short prompt each per week | LLM |
| Risk officer | code: position, weight, loss caps | Deterministic |
| Execution clerk + approve-list | code; human approves | Deterministic + human |
| Post-mortem / learning | agy or Claude, monthly | LLM, output reviewed by human |

Orchestration uses the harnesses already on this machine (Claude Code, agy, Codex/necro via hc, scheduled jobs) rather than a new agent framework. The repos lane first picked AutoGen, which is archived on GitHub (checked 2026-12-04)[^autogen]; its corrected pick, smolagents (Apache-2.0, local-model paths)[^smol], is the fallback if agents ever need to run inside the Python job instead of the harnesses. TradingAgents (Apache-2.0) is a useful reference for analyst/debate roles but does not place trades and has no documented backtest[^ta]. Qlib (MIT) has walk-forward segment tools[^qlib]; it is kept as a reference, not the engine, because a long-only weekly VN simulator is small and the friction rules are the hard part.

## 4. Data plan

| Need | Source | From | Status |
|---|---|---|---|
| Benchmark NAV (5 funds) | Fmarket get-nav-history (POST, productId VEOF 20, VESAF 23, VMEEF 68, DCDS 28, DCDE 25)[^fm] | VEOF 2014-07, VESAF 2017-04, VMEEF 2023-05, DCDS 2004-05, DCDE 2008-02 | PARTIAL: undocumented endpoint; date window shifts with toDate, so pull monthly slices and archive. Spot check 2026-12-04: VEOF 1,975 rows, last 30,567.22 |
| NAV cross-check | VinaCapital daily NAV xlsx[^vcnav]; Dragon latest-NAV JSON[^dcnav] | recent only | VERIFIED |
| Daily OHLCV incl. delisted | CafeF pages (delisted pages exist, export max 1 year)[^cafef]; Vietstock DataFeed demo with TotalAdjustRate (no delisted)[^vst] | 2006 / 25 yrs claimed | VERIFIED; no single free survivorship-free panel |
| Fundamentals, point-in-time | SSC disclosure portal filings with dates[^sscp]; CafeF statements are restated and undated[^cafefbs] | - | PARTIAL: capture filings going forward; history needs a reporting-lag rule |
| News with timestamps | VnExpress RSS (pubDate)[^vnex]; CafeF/Vietstock archives | pre-2016 | VERIFIED; store fetch time |
| Macro | NSO CPI[^nso], SBV rate pages[^sbv], World Bank API[^wb] | annual/monthly | NSO and World Bank VERIFIED; SBV PARTIAL (data pages returned 403); no free monthly credit-growth series |
| Index membership history | HOSE announcements, ETF holdings | current basket only | gap before 2020 |

**Archive now** (cheap, and the sources can vanish): Fmarket NAV for the five funds, VinaCapital daily files, Dragon latest-NAV JSON, VnExpress RSS. A weekly scheduled script, no LLM.

**Gaps and what they force:**
- No free survivorship-free daily panel and no historical index membership. The first walk-forward uses a liquidity-ranked universe rebuilt each month from data available at the time (ADTV rank), stitched from CafeF delisted pages. Survivorship is stated as a caveat, and the ETF-based candidate (C1) is the clean control.
- No point-in-time fundamentals. Value and quality (C3) move to the forward-only track; start archiving dated filings now. Any lagged-statement backtest (assumption: statements usable 60 days after quarter end) is exploratory and cannot pass G0.
- No free documented VN-Index API. Rebuild the index series from CafeF or use an ETF NAV as proxy.

## 5. Strategy candidates

All long-only, ETFs or 20-30 names, cash allowed, weekly or monthly rebalance (T+2 rules out anything faster)[^f1bt]. Only price-based candidates can be backtested honestly on 2016-2026 with free data; anything that needs fundamentals or LLM judgment is archive-first and forward-only.

| # | Candidate | Evidence | Turnover / friction drag | Backtestable honestly? |
|---|---|---|---|---|
| C1 | VN30/VNDiamond ETF plus cash trend filter: control for drawdown, low turnover | Fee gap alone (funds 1.75-2.0%)[^f1][^f4]; drawdown is the binding test because the book is long-only and unlevered[^short] | very low | Yes (ETF NAV history) |
| C2 | Liquid-universe momentum + low-volatility tilt, weekly or monthly | Momentum 4w/1w, 1.17% avg weekly gross[^e1]; momentum not explained by size/value[^e2]; low-IVOL premium[^e10] | high: ~0.6%/yr (TCBS) to ~2.2%/yr (typical retail) at 30% monthly turnover, before slippage (cost table below) | Yes, with survivorship caveat |
| C3 | Quality/value composite (E/P preferred over B/M), monthly | E/P beats B/M in VN 2007-2022[^e6] | medium | No: free statements are restated and undated[^cafefbs]. Archive SSC filings with dates from Dec 2026 and test forward; a lagged-statement backtest is exploratory only, never a G0 pass |
| C4 | LLM news/regime overlay on C2 or C3 (veto or tilt) | No VN P&L evidence; global evidence weak (section 2) | low | No: forward paper and masked ablation only |

Cost cases (model both; COMPUTED round trips exclude slippage):

| Case | Commission per side | Sale tax | Round trip | At 30% monthly turnover |
|---|---|---|---|---|
| TCBS base | 0.03%[^tcbs] | 0.1%[^pit] | 0.16% | ~0.6%/yr |
| SSI (per-order OTP) | 0.15%[^ssi] | 0.1% | 0.40% | ~1.4%/yr |
| Typical retail broker | 0.25% (range 0.15-0.35%)[^comm] | 0.1% | 0.60% | ~2.2%/yr |

Add slippage on top (larger for C2's smaller names), 5% tax on cash dividends[^divtax], no short selling[^short].

## 6. Backtest protocol and promotion stages

**Simulator rules (must be in from run one):** signal at close on T, fill no earlier than the T+2 afternoon session[^f1bt][^f2bt]; clamp daily moves to HOSE ±7%, HNX ±10%, UPCoM ±15% and no fill at a locked limit[^bands]; 100-share lots; costs and taxes above; benchmark compared net to net (fund NAVs already carry fees; do not subtract them again)[^f21].

**Benchmark panel, by window** (the five funds do not all span 2016-2026)[^fm]:

| Window | Funds in the blend | Notes |
|---|---|---|
| 2016-01 to 2017-04 | VEOF, DCDS (+ DCDE, PARTIAL) | VESAF launched Apr 2017 |
| 2017-05 to 2023-04 | + VESAF | DCDE pre-2026 series is Fmarket code VFMVF4; rename chain unproven, report with and without it |
| 2023-05 onward (covers locked OOS 2025-2026) | + VMEEF | VMEEF launched May 2023 |

Each fund is also compared on its own window. Add VN30 ETF buy-and-hold and 1,000 random same-sector portfolios with the same turnover.

**Splits:** in-sample 2016-2024; out-of-sample 2025-2026, locked and run once. 2025-2026 contains structural breaks: KRX go-live 5 May 2025[^krx] and FTSE Secondary Emerging inclusion effective 21 Sep 2026[^ftse]; MSCI still Frontier[^msci].

**Overfitting controls:** walk-forward with purged and embargoed folds; count every trial (every agent proposal is a trial); report deflated Sharpe and probability of backtest overfitting; require t > 3 for a new signal[^hlz]; deflated Sharpe[^dsr] and PBO[^pbo] as defined by Bailey and Lopez de Prado; 5-10 seeds for any LLM step.

**Power (COMPUTED, bt lane, rechecked):** D* = 1.96 × s / sqrt(Y).

| Tracking error s | Edge needed over 10 years | Paper months for 80% power at s = 6% |
|---|---|---|
| 4% | 2.48%/yr | edge 3%: 377 months |
| 6% | 3.72%/yr | edge 6%: 94 months |
| 8% | 4.96%/yr | edge 10%: 34 months |
| 10% | 6.20%/yr | |

Sharpe test (COMPUTED, Memmel 2003 with the cross-term; the bt lane's version dropped it): Var(SR1 − SR2) = (1/T)[2(1 − ρ) + ½(SR1² + SR2² − 2·SR1·SR2·ρ²)]. With T = 120 months, ρ = 0.9, annual Sharpe 0.9 vs 0.7: sd = 0.042 per month, t = 1.37. Reaching t = 1.96 needs an annual Sharpe gap of about 0.29.

So paper trading checks plumbing (fills, data, timestamps, fees) and does not prove alpha. Promotion uses stages with pass and kill rules, not significance tests.

Capital floor: HOSE trades in 100-share board lots[^lots]. At VN30 prices of roughly VND 60,000-130,000, one lot costs about VND 6-13m (COMPUTED from the lot rule), so a VND 10-20m account cannot hold a diversified stock book without odd lots that break parity with the backtest. So G2 trades ETFs only.

| Stage | Pass to advance | Kill or demote |
|---|---|---|
| G0 Backtest | OOS net CAGR > fund blend and > VN30 ETF; Sharpe > blend; max drawdown ≤ blend's; beats ≥ 95% of random same-sector portfolios; DSR and PBO reported with trial count | Any fail, or the edge comes only from 2025-2026 |
| G1 Paper (≥ 6 months, self-built ledger on live quotes, since broker sandboxes are integration tools[^dnse]) | Fills within the modelled band; no unresolved data incident; monthly net NAV logged vs all five funds | Drawdown beyond the backtest's worst over the same horizon; any order the ledger could not have filled |
| G2 Small live, ETF-only (VND 10-20m, 1% daily loss cap; design choice) | 6 months live tracking paper within cost noise; human approved every order. Tests the approval and broker pipeline, not the stock book | Any unapproved order; loss cap hit twice in a month |
| G3 Scale in steps: ~VND 100-200m for a 5-10 stock sleeve, ~VND 500m-1bn for a 20-30 stock book | 12+ months of G1+G2 still ahead of the blend; sizing set by drawdown budget | Falls behind the blend over 12 months, or drawdown worse than blend |

## 7. Paper to live, and the legal check

| Item | Choice | Why |
|---|---|---|
| Broker | TCBS iFlash OpenAPI by default; SSI FastConnect if per-order OTP must be broker-enforced | TCBS 0.03% (exchange fee only; TCBS commission zero), free API, < 10 req/s guidance, no sandbox found[^tcbs]; SSI free API, UAT, PIN/OTP per order, 0.15% online for turnover < VND 100m/day[^ssi] |
| Sandbox | Not used to judge the strategy | DNSE states its sandbox cannot be used to evaluate strategies or algorithms[^dnse] |
| Human approval | Daily approve-list: agent posts proposed orders before 09:00; human edits and approves each line; only approved lines go out | Circular 121 Art. 16(3)(c): confirm with the client before order entry[^c121] |
| Records | Store approver, timestamp, payload, broker order ID, fills; reconcile daily | Circular 121 Art. 16(3)(b)[^c121] |
| Caps and kill switch | Pre-trade size, position and daily-loss checks in code; revoke API key and cancel open orders to stop | None of the four API brokers documents a personal loss cap[^tcbs][^ssi] |

**Legal reading, flagged.** SSC told securities firms in September 2023 that legal and technical conditions were not yet suitable for robot order placement[^ssc2023]; no public withdrawal was found. A draft circular would bring API governance under SSC rules (PARTIAL)[^draft], and amendments to the Securities Law passed 13 Nov 2026 add a regulatory sandbox from 1 Mar 2027[^sandbox]. Running the system for other people for a fee may count as an unlicensed securities business[^law54]. This design stays on the safe side: own account only, a human confirms every order. **Ask a Vietnamese securities lawyer before G2.**

## 8. Cost and quota budget

| Item | Cost |
|---|---|
| Data | zero (sources in section 4); paid only if a survivorship-free panel is bought later |
| Broker API | free at TCBS and SSI[^tcbs][^ssi]; trading cost 0.03-0.15% plus 0.1% sale tax |
| LLM, weekly cycle of the running system | Deterministic jobs use no LLM. Factor research, multi-seed runs and the macro agent run as necro lanes on OpenCode Go or Codex. Claude and agy each get one short critic vote per week and one monthly post-mortem. Proposed target (separate from this research task's 3% cap): ≤ 3% of each weekly quota; measure with quota-axi during the pilot and cut the critic panel to one side if it runs over |

Today's quota for reference (quota-axi, 2026-12-04): Claude 28% of the week left; OpenCode Go 18% of its weekly window left, projected to run out before its 7 Dec reset at the current pace. Heavy research weeks should wait for resets.

## 9. Roadmap, risks, open questions

Sized in agent units; human checkpoints in bold.

| Phase | Work | Sessions | Must pass |
|---|---|---|---|
| P0 Archive | Weekly NAV/RSS/manager-file archiver; Fmarket monthly-slice puller; SSC filing archiver for C3 | 1 | NAV series match factsheets at 3 dates |
| P1 Data spine | Price panel (CafeF + Vietstock), corporate actions, liquidity universe, VN-Index rebuild | 2-3 | Spot checks vs exchange pages |
| P2 Simulator | VN friction layer, benchmarks, random control, walk-forward runner | 2 | Unit tests on bands, T+2, lots, tax |
| P3 Candidates C1-C2 | Backtests IS only; trial log (C3 waits for archived filings) | 2 | **Review IS results** |
| P4 OOS + G0 | Run 2025-2026 once | 1 | **Go/no-go on G0** |
| P5 Agent layer | Researcher, macro, critic panel, post-mortem; C4 ablations; C3 forward test starts | 2-3 | Seeds and spread reported |
| P6 Paper G1 | Ledger, approve-list UI, weekly cycle on schedule | 1 + 6 months running | **Monthly review** |
| P7 Live G2 | Broker adapter, **account KYC, API key, OTP device**, **lawyer check** | 1-2 | **First live order** |

Risks: the survivorship gap inflates C2/C3; the Fmarket endpoint breaks (keep the archive); 2025-2026 breaks make OOS less representative; LLM costs creep (quota-axi check each week); the regulatory position changes in 2027.

Open questions (each maps to a NOT FOUND or PARTIAL row):
1. Can DCDE's history be chained correctly (VFMVF4 → DCBC → DCDE)? PARTIAL in the data lane.
2. Is there a free source for historical VN30/VNDiamond membership before 2020? NOT FOUND.
3. Does SSC's 2023 position still stand for retail APIs in 2026? No withdrawal found; draft rules PARTIAL.
4. TCBS sandbox: NOT FOUND. SSI UAT is the only documented test environment among the cheap options.
5. Martingale curse in practice: no source measures it for trading agents; the critic panel should log agreement rates so this build can measure it.

## Sources

[^ang]: Andrew Ang, "When Agents Manage your Portfolio", Markus Academy ep. 170, 2026-12-03, https://youtu.be/e7MgOS07ZKY (ASR captions; martingale curse at 20:23 and 28:55-29:30; look-ahead and masking at 24:00-25:20).
[^f1]: VinaCapital VESAF monthly factsheet, 30/09/2026, https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VESAF_Monthly-Factsheet_Sep-2026-EN.pdf
[^f2]: VinaCapital VEOF monthly factsheet, 30/09/2026, https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VEOF_Monthly-Factsheet_Sep-2026-EN.pdf
[^f4]: Dragon Capital DCDS fund report, Oct 2026, https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcds_DCDS_202610_VN_5f38e94820.pdf
[^f5]: Dragon Capital DCDE fund report, Oct 2026, https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcde_DCDE_202610_VN_ec7556d6a3.pdf
[^finsaber]: Li, Kim, Cucuringu, Ma, "Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?" (FINSABER), arXiv:2505.07078 v6, 2026-06-26; KDD 2026.
[^aieq]: Amplify AIEQ prospectus (data to 2025-12-31); https://amplifyetfs.com/AIEQ (accessed 2026-11-30).
[^rta]: Jackson Wang, rta-bench-1, arXiv:2611.19530, 2026-11-14.
[^dated]: Yan et al., DatedGPT, arXiv:2603.11838 (v2), 2026.
[^dendro]: Qian et al., FinDendro, arXiv:2611.06808, 2026.
[^alpha]: Tang et al., AlphaAgent, arXiv:2502.16789; KDD 2025.
[^bw]: Hedgeweek (accessed 2026-12-04); Reuters 2026-07-01 (PARTIAL, not fetched).
[^man]: Man Group, "AI agents" insight, https://www.man.com/insights/ai-agents-trend, 2025-10-15 (CLAIMED).
[^altb]: https://altbridge.ai; andrewangphd.com (CLAIMED).
[^vnma]: Duong Nguyen Minh, Dat Nguyen Huu, IEEE Access, 2026-06-18, doi:10.1109/ACCESS.2026.3704951.
[^e1]: "Hiệu ứng momentum thị trường chứng khoán Việt Nam", Asian Journal of Economics and Banking, 2024, https://vjol.info.vn/DHNHTPHCM/article/view/110127
[^e2]: "Hiệu ứng Momentum trên thị trường chứng khoán Việt Nam", Journal of Economics and Development no. 280, 2020, https://ktpt.neu.edu.vn/tap-chi/so-280
[^e6]: "Factors and anomalies in the Vietnamese stock market", Pacific-Basin Finance Journal, 2023 (PDF via pbcsf.tsinghua.edu.cn).
[^e10]: "Abnormal returns and idiosyncratic volatility puzzle", Cogent Economics and Finance, 2020, https://www.tandfonline.com/doi/full/10.1080/23322039.2020.1735196 (PARTIAL).
[^tcbs]: TCBS developer portal, https://developers.tcbs.com.vn/ (accessed 2026-12-04).
[^ssi]: SSI FastConnect service overview, https://developers.ssi.com.vn/docs/faq/service-overview (accessed 2026-12-04).
[^dnse]: DNSE sandbox guide, https://developers.dnse.com.vn/docs/guide/sandbox/ (accessed 2026-12-04).
[^c121]: Circular 121/2020/TT-BTC consolidated text (VBHN 09), Art. 16(3), https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf
[^ssc2023]: VietnamFinance, "UBCKNN: điều kiện pháp lý và hạ tầng công nghệ chưa phù hợp để đặt lệnh bằng robot", 2023-09-13, https://vietnamfinance.vn/ubcknn-dieu-kien-phap-ly-va-ha-tang-cong-nghe-chua-phu-hop-de-dat-lenh-bang-robot-d100645.html
[^draft]: Draft circular on securities e-trading, 2026-05, https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2026/5/du-thao-thong-tu-chung-khoan.pdf (PARTIAL).
[^sandbox]: Xây dựng chính sách, law amending the Securities Law passed 2026-11-13, https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm
[^law54]: Securities Law 54/2019/QH14 consolidated (VBHN 24), Art. 12(4), https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620160383&dID=167130&filename=VBHN+so+24+-+Luat+CK.pdf
[^fm]: Fmarket NAV history endpoint, https://api.fmarket.vn/res/product/get-nav-history (undocumented; fetched 2026-12-04).
[^vcnav]: VinaCapital VEOF page with daily NAV reports, https://vinacapital.com/investment-solutions/onshore-funds/veof/
[^dcnav]: Dragon Capital latest NAV, https://api.dragoncapital.com.vn/nav/getAllLatestNav.php
[^cafef]: CafeF stock data, https://cafef.vn/du-lieu/DuLieu.aspx?cat_id=1009&symbol=VNM
[^cafefbs]: CafeF financial statements, https://cafef.vn/du-lieu/BaoCaoTaiChinh_V2.aspx (PARTIAL).
[^vst]: Vietstock DataFeed API docs, https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13
[^sscp]: SSC portal, https://www.ssc.gov.vn/ (PARTIAL; JavaScript-only when fetched).
[^vnex]: VnExpress business RSS, https://vnexpress.net/rss/kinh-doanh.rss
[^skf]: skfolio, https://github.com/skfolio/skfolio (BSD-3-Clause; GitHub API pushed_at 2026-12-04, checked 2026-12-04).
[^qlib]: Microsoft Qlib, https://github.com/microsoft/qlib (MIT; GitHub API pushed_at 2026-12-04, checked 2026-12-04).
[^autogen]: microsoft/autogen, https://github.com/microsoft/autogen (GitHub API archived=true, 2026-12-04).
[^smol]: huggingface/smolagents, https://github.com/huggingface/smolagents (Apache-2.0; 2026-12-04T09:21:04Z; false, checked 2026-12-04).
[^tap]: Tauric Research, TradingAgents, arXiv:2412.20138, https://tauric.ai/research/tradingagents
[^finmem]: Yu et al., FinMem, arXiv:2311.13743.
[^fincon]: Yu et al., FinCon, arXiv:2407.06567; NeurIPS 2024.
[^finagent]: Zhang et al., FinAgent, arXiv:2402.18485.
[^hlz]: Harvey, Liu, Zhu, "... and the Cross-Section of Expected Returns", NBER WP 20592, https://www.nber.org/papers/w20592
[^dsr]: Bailey, Lopez de Prado, "The Deflated Sharpe Ratio", JPM 40(5), 2014, https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551
[^pbo]: Bailey, Borwein, Lopez de Prado, Zhu, "The Probability of Backtest Overfitting", J. Computational Finance 20(4), 2016, https://doi.org/10.21314/jcf.2016.322
[^nso]: NSO, https://www.nso.gov.vn/
[^sbv]: State Bank of Vietnam, https://www.sbv.gov.vn/ (PARTIAL: data pages 403).
[^wb]: World Bank API, https://api.worldbank.org/v2/country/VNM/indicator/FP.CPI.TOTL
[^ta]: TauricResearch/TradingAgents, https://github.com/TauricResearch/TradingAgents (Apache-2.0).
[^f1bt]: VSDC settlement page, https://vsdc.vn/en/sd (T+2 since 29 Aug 2022).
[^f2bt]: DNSE, "Thông báo rút ngắn thời gian thanh toán chứng khoán (áp dụng từ 29/08/2022)", https://www.dnse.com.vn/tin-tuc/thong-bao-rut-ngan-thoi-gian-thanh-toan-chung-khoan-ap-dung-tu-29-08-2022
[^bands]: Shinhan Securities FAQ, https://shinhansec.com.vn/en/support/faq/securities-trading
[^comm]: Shinhan fee table, https://shinhansec.com.vn/en/customer-support/fee.html (effective 2026-09-10).
[^pit]: Law 109/2025/QH15 via english.luatvietnam.vn; Decree 253/2026/ND-CP Art. 10(2), https://xaydungchinhsach.chinhphu.vn/thue-thu-nhap-ca-nhan-doi-voi-thu-nhap-tu-chuyen-nhuong-chung-khoan-119260703164200344.htm
[^divtax]: SSIAM VLGF prospectus citing Circular 111/2013 Art. 10, https://ssiam.com.vn/upload/files/QuanLyQuy/Tai-lieu-quy/VLGF/Thong-tin-quy/VLGF%20052024_ENG.pdf, 2024.
[^lots]: HSC, notice of increase in HOSE board lot to 100 shares, https://www.hsc.com.vn/en/notice-of-increase-in-trading-units-of-board-lot-on-hose, 2020-12-31 (PARTIAL: crawl only).
[^short]: Deutsche Bank, Navigating ASEAN-6 Capital Markets 2025, https://corporates.db.com/files/documents/publications/2025/Deutsche-Bank-Corporate-Bank-Navigating-ASEAN-6-Capital-Markets-2025.pdf
[^f21]: VEOF factsheet Jan 2026, https://vinacapital.com/wp-content/uploads/2026/02/20260212-VINACAPITAL-VEOF_Monthly-Factsheet_Jan-2026-EN.pdf; DCDS factsheet Sep 2025, https://masvn.com/api/attachment/file/1763619169225-DCDS-202509-ENG.pdf
[^krx]: SSC, KRX system official launch, 2025-05-05, https://ssc.gov.vn/webcenter/portal/ssc/pages_r/l/chitit?dDocName=APPSSCGOVVN1620154581
[^ftse]: LSEG/FTSE Russell, September 2026 country classification review, https://www.lseg.com/en/media-centre/press-releases/ftse-russell/2026/ftse-country-classification-review-september-2026; FAQ https://www.lseg.com/content/dam/ftse-russell/en_us/documents/policy-documents/ftse-faq-document-vietnam-reclassification.pdf
[^msci]: OECD, Capital Market Review of Viet Nam 2026 (citing the MSCI 2026 accessibility review), https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html
