# Vietnam Financial Data Infrastructure, Point-in-Time Pipelines, and AI Agent Architecture

Research lane: vn-stack. Written 2026-11-27 (UTC+7). Scope: Vietnam data sources, filing formats, VAS (Vietnamese Accounting Standards) parsing, point-in-time (PIT) backtesting engineering, and agent architecture. Market microstructure and stock-specific catalyst cases are covered by the vn-micro and vn-catalysts lanes.

## 1. Method and evidence limits

I surveyed 15 sources across four categories: official portals (SSC IDS, HOSE, HNX, VSDC), commercial platforms (FiinGroup, WiGroup, Vietstock, CafeF, Simplize, FireAnt), broker APIs (SSI, DNSE, TCBS, VNDirect), and the open-source ecosystem (vnstock). Every source was checked on 2026-11-27 in Vietnamese or English. I fetched documentation and portal pages directly, probed live JSON endpoints where they exist, and cross-checked filing and accounting rules against official circulars. I did not retain raw page dumps; only extracted fields are reported.

Evidence labels used below:

- **VERIFIED**: I saw the feature or endpoint in a primary document, or exercised it live.
- **PARTIAL**: some fields are primary-source verified, others are inferred or unavailable.
- **CLAIMED**: the vendor's own page asserts it; no independent confirmation.
- **NOT FOUND**: I searched and could not find a public specification.
- **UNVERIFIED**: conflicting or anecdotal evidence only.

Material limits:

- ids.ssc.gov.vn and congbothongtin.ssc.gov.vn did not resolve from the test network on 2026-11-27 (DNS failure), so the IDS row relies on the SSC regulation that defines the system, plus secondary references. This is an access failure, not evidence that the portal is down.
- hsx.vn returned a JavaScript shell with no readable content to a plain HTTP client. HOSE coverage is therefore described from its public role and disclosure rules, not from a scraped API.
- No vendor contract, trial, or data audit was purchased. Enterprise prices are quote-only. PIT behaviour is assessed from documentation, not from comparing vendor vintages.
- Prices are list prices seen on 2026-11-27. USD conversions use VND 26,300/USD as an assumption; the conclusion does not hinge on the exact rate.

## 2. Vietnam data and API landscape

Coverage codes: **P** = prices/OHLCV; **F** = BCTC/financial statements and ratios; **D** = filings, footnotes, PDFs; **C** = corporate actions; **I** = insider/ownership; **R** = broker research; **N** = news; **X** = order execution.

Format codes: **J** = JSON API; **W** = web HTML; **P** = PDF; **E** = Excel/CSV; **S** = Python/library; **M** = MCP server.

| # | Source (category) | Coverage | Format and machine-readability | Point-in-time support | Access and price | Label | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | SSC IDS (Official portal) | F, D, C, I, N; no prices | W + P. Issuers can upload XBRL, but public download as structured XBRL is NOT FOUND. | Disclosure date per filing; originals are dated documents. No public API, no documented vintage query. | Free public; no API. | PARTIAL | ids.ssc.gov.vn; SSC decisions 245 and 877/QD-UBCK (2024) [S3] (2026-11-27) |
| 2 | HOSE (Official exchange) | P, F, D, C, I, N | W + P; structured downloads NOT FOUND; public API NOT FOUND. | Session-dated prices; filing dates on disclosures. No as-of API. | Free public. | PARTIAL | hsx.vn [S4] (2026-11-27) |
| 3 | HNX / UPCoM (Official exchange) | P, F, D, C, I, N | W + P; JSON pagination reported by developers, undocumented. | Trading date on price data; filing dates on disclosures. | Free public. | PARTIAL | ny.hnx.vn data page [S5] (2026-11-27) |
| 4 | VSDC (Official depository) | C, I, D; no P or F | W + P lookups; bulk extracts by arrangement. Public API NOT FOUND. | Ex-date and record date per corporate action. | Free lookup; bulk data terms NOT FOUND. | VERIFIED | vsdc.vn [S6] (2026-11-27) |
| 5 | FiinGroup FiinPro-X / FiinTrade (Commercial) | P, F, D, C, I, R, N, macro | W terminal, E export, API Data Feed, MCP. | Latest standardised data; no as-of or restatement history documented, so PIT is capped at 2. | VND 9.0mn per ID per month; API/enterprise quote. | PARTIAL | fiinpro.com.vn/Pricing; FiinPro-X MCP docs [S7][S8][S9] (2026-11-27) |
| 6 | WiGroup WiChart / WiFeed / WiData (Commercial) | P, F, D, C, I, R, N, macro, bonds, funds | W terminal, J REST API and M MCP; public API document is detailed. | Event publication date and audited/reviewed status exist; the pipeline advertises retroactive backfill (hồi tố) but no vintage endpoint is documented, so PIT is capped at 2. | WiData from VND 10mn per year; WiFeed quote. | PARTIAL | wifeed.vn API doc; WiData MCP page [S10][S11][S12] (2026-11-27) |
| 7 | Vietstock / VietstockFinance (Commercial) | P, F, D, C, I, R, N, macro | W; E via VietstockXLS; DataFeed API for integration. | Latest snapshot; PIT and restatement policy NOT FOUND. | Paid subscription; DataFeed quote. | PARTIAL | finance.vietstock.vn; user guide PDF [S13][S14] (2026-11-27) |
| 8 | CafeF (News and quotes) | N, P; some F pages | W + undocumented J endpoints; realtime quote endpoint works live. | Article timestamps are update times, not original publication; no as-of or restatement semantics. | Free, scrapable. | PARTIAL | cafef.vn realtime endpoint [S15] (2026-11-27) |
| 9 | Simplize (Commercial retail) | F, R, N, valuation and charts | W only; chart embed; public API NOT FOUND. | Latest only; PIT NOT FOUND. | Basic free, two years of data; Professional advertised at VND 5,988k/year. | PARTIAL | simplize.vn [S16] (2026-11-27) |
| 10 | FireAnt (Commercial retail) | P, F, N; MetaKit feed; execution via partners | W/app; E-style MetaKit feed for AmiBroker; no public REST API found. | Latest only; PIT NOT FOUND. | Paid membership tiers. | PARTIAL | fireant.vn [S17] (2026-11-27) |
| 11 | SSI FastConnect (Broker API) | P (1m to 1d), X, account; no F | J REST + CSV + WebSocket. | Bars are session-dated; corporate-action adjustment policy NOT FOUND. | SSI account plus API key; separate data fee NOT FOUND. | VERIFIED | developers.ssi.com.vn [S18][S19] (2026-11-27) |
| 12 | DNSE OpenAPI / Lightspeed (Broker API) | P, depth, indices, X, portfolio | J REST + WebSocket. | Realtime and historical; no vintage or adjustment documentation, so PIT is not proven. | DNSE account, API key/secret, 2FA for orders. | VERIFIED | developers.dnse.com.vn [S20] (2026-11-27) |
| 13 | TCBS OpenAPI (Broker API) | P, X, portfolio; HOSE, HNX, UPCoM | J REST + WebSocket. | Realtime; no fundamentals and no vintage. | TCBS/TCInvest account; API key plus OTP; suggested under 10 requests/second. | VERIFIED | developers.tcbs.com.vn [S21] (2026-11-27) |
| 14 | VNDirect Finfo / DChart (Broker public JSON) | P raw and adjusted, F statements (live); ratios endpoint NOT VERIFIED | J public but undocumented; live probes returned HPG prices and statement line items. | Statement rows carry createdDate and modifiedDate, but one current row per item and no vintage query; adjusted history is retroactive, so PIT is capped at 2. | Free public endpoints. | VERIFIED | api-finfo and dchart endpoints [S22][S23] (2026-11-27) |
| 15 | vnstock (Open source / connector) | P, F, C, I, N via VCI, TCBS, SSI, DNSE, FHSC, FMP, MAS | S Python/Pandas; v6 uses bring-your-own keys. | Pulls the vendor's current snapshot; no vintage or restatement control, so PIT is capped at 1. | Free for personal/study/research; paid licence tiers for commercial use. | PARTIAL | PyPI; vnstock v6 data-source docs [S24][S25] (2026-11-27) |

Notes on the table:

- FiinPro-X's MCP endpoint is https://fiinx-mcp.fiingroup.vn/mcp/. Its published retail price is VND 9.0mn per ID per month, excluding VAT [S7][S8].
- WiData's MCP endpoint is https://mcp.widata.vn/mcp, included from the Lite plan; WiFeed API keys are issued at wifeed.vn [S10][S11].
- SSI's Data API covers daily and intraday OHLC, securities, indices and CSV downloads; its Trading API covers orders, account, positions and conditional orders [S18][S19].
- The CafeF quote endpoint returned live HPG and VCB quotes during the check, including floor, ceiling, bid/ask and last-trade time. It is undocumented and can change without notice [S15].
- VNDirect is the clearest live example of adjustment ambiguity: the same HPG session returned close 21.70 and adClose 21.70 in the Finfo endpoint, while the DChart history for the same window returned a different, adjusted series around 23.3 to 24.6 [S22][S23].
- VNDirect statement rows also returned fiscalDate, createdDate and modifiedDate. That is a usable PIT handle, but a single current row per item does not prove that old versions are retained.
- vnstock's PyPI page shows 4.0.8, while the documentation describes a v6.0.1 "Unified UI" that routes to separate vendor accounts. Treat version and source availability as unstable [S24][S25].
- WiChart is WiGroup's charting front-end. Fialda is a separate vendor with a REST plus WebSocket B2B data API covering HOSE and HNX history and realtime; its public page claims accuracy from official sources but documents no PIT fields, so it would score like a broker market-data feed [S35].

## 3. Agent Readiness Scores

Scores are 1-5 per criterion, maximum 20. **PIT Integrity** is capped at 2 where the source overwrites unaudited figures with restated ones or has no filing timestamp. The score measures how easily the source plugs into an agent pipeline, not how much alpha it contains.

| Rank | Source | Coverage breadth | Machine readability / API | PIT integrity | Access / cost efficiency | Total /20 | Best role |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | SSI FastConnect | 3 | 5 | 4 | 4 | 16 | Prices and execution |
| 2 | WiGroup WiFeed / WiData | 5 | 5 | 2 | 3 | 15 | Fundamentals plus MCP research |
| 3 | DNSE OpenAPI | 3 | 5 | 3 | 4 | 15 | Realtime prices and execution |
| 4 | TCBS OpenAPI | 3 | 5 | 3 | 4 | 15 | Realtime prices and execution |
| 5 | VNDirect Finfo / DChart | 4 | 4 | 2 | 5 | 15 | Free prices and statement backfill |
| 6 | SSC IDS | 3 | 2 | 4 | 5 | 14 | Primary filings and disclosure dates |
| 7 | HNX / UPCoM | 3 | 2 | 3 | 5 | 13 | Primary filings, UPCoM coverage |
| 8 | VSDC | 2 | 2 | 4 | 5 | 13 | Corporate-action truth |
| 9 | FiinGroup FiinPro-X | 5 | 4 | 2 | 2 | 13 | Broad fundamentals and MCP |
| 10 | Vietstock | 5 | 3 | 2 | 3 | 13 | Fundamentals and Excel workflows |
| 11 | vnstock | 4 | 4 | 1 | 4 | 13 | Cheap prototyping |
| 12 | HOSE | 3 | 1 | 3 | 5 | 12 | Primary filings, HOSE prices |
| 13 | FireAnt | 3 | 3 | 2 | 3 | 11 | Retail research and MetaKit |
| 14 | CafeF | 2 | 2 | 1 | 5 | 10 | News and quote checks |
| 15 | Simplize | 3 | 1 | 1 | 4 | 9 | Manual research and valuation |

The ranking separates plumbing from evidence. SSI, DNSE and TCBS win on API quality but carry no BCTC or footnotes; they are the execution and price layer. WiGroup and FiinPro are the only sources that combine broad fundamentals with an AI-facing interface, and both lose points on unproven PIT versioning. The official portals score lower on machine readability but remain the only place where the original, dated filing exists.

## 4. Vietnam data, VAS and point-in-time pitfalls

| # | Pitfall | Why it fools an LLM | Evidence | Engineering mitigation |
|---:|---|---|---|---|
| 1 | Scanned Vietnamese PDFs and footnote tables | OCR drops diacritics, merges numeric columns and confuses "." and "," thousand separators; a single digit changes profit. AGM resolutions and land documents are often scans, not text PDFs. | Vietnamese document OCR is a distinct benchmark task with handwriting and table subsets [S31]; BCTC and governance reports are distributed as PDFs by Vietstock and the exchanges [S13][S14]. | Run two OCR engines, keep page-image hashes, score table-cell confidence, and reconcile every extracted statement (assets = liabilities + equity; net income ties to cash-flow and retained earnings). Route low-confidence pages to human review. Never let OCR text enter the PIT store without a parser version. |
| 2 | Real-estate pre-sales under VAS | US-trained models read "người mua trả tiền trước" as revenue or as a backlog that converts smoothly. Under VAS, pre-sale deposits are a liability; revenue is recognised only when the unit is complete and handed over. | Circular 99/2025/TT-BTC states that a developer may not recognise real-estate revenue or revenue on customer prepayments by construction progress, and may recognise revenue only when the property is complete and handed over [S34]. | Map deposits to the liability side, not revenue. Require a handover disclosure before crediting a project. Separate "sold but not handed over" from "recognised revenue" and show both in the thesis. |
| 3 | Bank NPL and restructured loans | Reported NPL ratios can fall because restructured loans are reclassified to a lower-risk group after a short payment window, not because credit quality improved. | Circular 11/2021/TT-NHNN permits reclassification to group 1 after 1-3 months of performance, with documentation [S29]. | Extract the five loan-group table and the restructured-loan note, then compute an adjusted NPL that adds restructured and rescheduled exposure. Compare interest income accrued on restructured loans with cash interest received. |
| 4 | FX revaluation and intra-group receivables | Unrealised FX gains and related-party sales inflate reported profit without cash. A US-trained model treats finance income as recurring operating income. | Circular 200/2014/TT-BTC account 413 handles exchange-rate differences; the standard distinguishes realised from unrealised revaluation [S26]. Circular 96/2020/TT-BTC requires related-party disclosure [S27]. | Build a "core earnings" bridge: reported net income minus unrealised FX, minus related-party revenue and receivables. Require cash conversion and related-party disclosure before a thesis is allowed to score. |
| 5 | Restated BCTC look-ahead leakage | Vendors often serve one current version of a quarter. If the audited annual figure replaces the unaudited quarterly figure, a backtest sees numbers that did not exist on the decision date. | VAS 29 requires retrospective adjustment of comparatives for material errors and policy changes [S30]; vendor docs describe cleaned and retroactively backfilled data but no vintage API [S10][S11]. | Store every filing version with knowledge_time and supersedes. Never overwrite. Query "latest version known at T", not "latest version". Keep the original PDF hash and the audited flag. |
| 6 | Web search leakage and PR contamination | Date-filtered search still returns pages edited after the cutoff. CafeF and Vietstock articles are rewritten for SEO, and paid PR articles sit beside primary filings. | El Lahib et al. audited Google before: search and found post-cutoff leakage in 71% of questions, with 41% directly revealing the answer [S2]. Catalyst Bench blocks cumulative financial views and requires filing acceptance times [S1]. | Use a signed cutoff proxy, whitelist primary filings and exchange notices, and block cumulative or restated views. Record first-seen time for every article. Tag and down-weight PR and SEO rewrites. Audit every cited source after each run. |
| 7 | Survivorship, ticker changes and retroactive price adjustment | A universe built from today's tickers silently drops delisted firms and firms moved to UPCoM. Adjusted price series rewrite history after splits and dividends, so "raw" returns are not reproducible. | Decree 155/2020/ND-CP Article 120 moves delisted public companies to UPCoM [S28]. VNDirect exposes both close and adClose, and its DChart series differs from the Finfo close for the same window [S22][S23]. | Build a security master with valid_from and valid_to, old tickers and exchange transitions. Store raw close plus adjustment factors with effective dates. Use raw prices plus as-of factors for backtests; use adjusted series only for display. |
| 8 | Token, search and latency cost scaling | A full multi-agent run over hundreds of names costs thousands of dollars and many hours; naive agents re-read the same filings every week. | Catalyst Bench reports 320 stocks x 13 weeks = 4,160 decisions costing thousands of dollars per model; the Sonnet multi-agent run used 19,559 searches, versus 1,248 for the single-agent sorter [S1]. | Run the cheap thematic sorter first, gate deep research to 15-25 names, cache parsed documents, send only deltas to analysts, and batch non-urgent extraction. Use the Batch API discount where latency is not critical. |

## 5. Hybrid Vietnam Alpha Agent Architecture

The design adapts Catalyst Bench's two findings: frontier models with deep research can produce fundamental alpha, and a single thematic sorter can match much of that with far fewer searches. Vietnam adds a third requirement the US benchmark did not have: a deterministic VAS and filing layer, because the primary documents are PDFs and the accounting vocabulary is not English.

### 5.1 Components

| Layer | What it does | Build choice |
|---|---|---|
| Source adapters | Pull filings, prices, corporate actions and ownership; prefer official sources, then one commercial vendor | SSC IDS, HOSE, HNX, VSDC adapters; WiFeed or FiinPro for normalised fundamentals; SSI, DNSE or TCBS for prices and execution |
| PIT snapshot store | Immutable record of what was knowable when | Object storage for raw PDFs plus DuckDB or Postgres for extracted tables; every row carries event_time, knowledge_time, source_url, doc_hash, extractor_version and supersedes |
| Document pipeline | Convert Vietnamese PDFs into validated statements and notes | PDF classifier, dual OCR, table extraction, VAS chart-of-accounts mapper, reconciliation checks, confidence score |
| Retrieval | Answer agent queries from documents available at the cutoff | Hybrid BM25 plus embeddings over page chunks, filtered by knowledge_time at or before the cutoff; citations point to document and page |
| Thematic sorter | Weekly macro and policy scan; rank the universe into long, neutral, short buckets | One frontier-model agent, one or two broad searches per sector, structured output |
| Deep analyst | Build the catalyst case for the top names | One analyst agent per name, 60-100 searches per quarter, explicit bull, base and bear plus what would change its mind |
| Portfolio manager and red team | Size positions, challenge the thesis, enforce limits | Frontier PM plus an adversarial reviewer on the top 10 names only |
| Risk and execution | Convert target weights into orders with liquidity and position limits | Broker adapter; paper mode first; no market-microstructure assumptions in this lane |
| Evaluator | Score the run and audit citations | Weekly IR against an equal-weight sector basket, factor attribution, citation audit, cost per decision |

### 5.2 Dataflow

~~~mermaid
flowchart LR
  A[SSC IDS / HOSE / HNX PDFs] --> B[Ingest, OCR, table parse]
  C[VSDC corporate actions] --> D[Security master]
  E[WiFeed or FiinPro fundamentals] --> B
  F[SSI / DNSE / TCBS prices] --> D
  B --> G[(PIT store: raw, parsed, knowledge_time)]
  D --> G
  G --> H[Deterministic VAS mapper and reconciliation]
  H --> I[Single-agent thematic sorter]
  I --> J[Deep analysts: top 15-25 names]
  J --> K[Sector PM and red team]
  K --> L[Risk and execution adapter]
  L --> M[Weekly IR and citation audit]
  M --> I
~~~

The sorter runs first and cheaply. It reads macro releases, policy changes and sector news, then ranks the 60-100 names into buckets. Only the top 15-25 go to deep research. This mirrors the benchmark's single-agent ablation, which reached an information ratio (IR) of 1.42 with 1,248 searches across eight sectors, against 19,559 for the full multi-agent run [S1].

### 5.3 Model tiering

| Tier | Model class | Jobs | Guardrail |
|---|---|---|---|
| T0 | Deterministic code | VAS mapping, arithmetic, reconciliation, corporate-action adjustments, PIT queries | No LLM output can change a number without passing a reconciliation check |
| T1 | Small/cheap model | OCR cleanup, language normalisation, document classification, duplicate detection, metadata tagging | May propose labels, never portfolio weights |
| T2 | Frontier model (Sonnet-class) | Thematic sorter, deep analyst agents, first-draft thesis | Must cite a document available before the cutoff |
| T3 | Strongest model (Opus-class) | Portfolio manager and adversarial reviewer for the top 10 names | Runs once per week; cannot add a name the analysts did not cover |

Catalyst Bench is the reason for the split. Sonnet and Opus agents reached IR 1.53 and 1.39, while GLM and Luna scored 0.49 and 0.24 and did not clear the random-portfolio bar [S1]. Cheap models are useful for extraction and routing; they are not trusted with allocation.

### 5.4 Weekly cost model for 60-100 liquid names

Assumptions: 80 names, weekly cadence, 13 weeks per quarter, 20 deep-analyst names per week, one thematic sorter run per week, one PM run per week, and 1.5 re-runs on average. Token prices are Claude Sonnet 5.5 at $2 per million input tokens and $10 per million output tokens; Exa search is about $4-5 per 1,000 requests [S32][S33]. Vendor enterprise prices are quote-only; the WiFeed line is an explicit planning assumption, not a quote.

| Cost item | Lean | Base | Institutional |
|---|---:|---:|---:|
| LLM tokens (sorter, analysts, PM) | $10 | $30 | $90 |
| Search and retrieval API | $3 | $10 | $30 |
| OCR and compute | $0 (local) | $5 | $20 |
| Storage, monitoring, logging | $1 | $3 | $10 |
| **Compute and API subtotal** | **$14** | **$48** | **$150** |
| Data licence | $0-7 (WiData Lite) | $86 (WiData plus one FiinPro seat) | $300 (two FiinPro seats plus assumed WiFeed) |
| **All-in weekly** | **$21** | **$134** | **$450** |
| **All-in quarterly** | **$273** | **$1,742** | **$5,850** |

Two conclusions follow. First, for 60-100 names, data licences dominate token costs; the model bill is not the constraint. Second, the base case is consistent with scaling the benchmark's 320-name, multi-run spend down to 80 names; Catalyst Bench itself reports thousands of dollars per model [S1].

The cheapest viable stack is free official filings plus VNDirect prices and a WiData Lite plan, with a frontier model used only for the sorter and 10-15 deep names. The institutional stack buys FiinPro or WiFeed for cleaned fundamentals and footnotes, runs 20-25 deep names, and uses the broker APIs for execution. In both cases, the PIT store and the VAS extractor are built in-house; no vendor sells an auditable PIT store with restatement history.

### 5.5 Evaluation and guardrails

Score weekly against an equal-weight basket of the covered names, not against VN-Index, so the result is selection skill rather than market beta. Report IR before and after removing size, value, momentum and liquidity factors, following the benchmark's factor approach [S1]. Audit every citation against the PIT store; a citation to a document whose knowledge_time is after the decision date fails the run. Keep a rolling log of search counts, token spend and cost per decision.

## 6. What the sources agree on

- The three commercial vendors converge on the same product shape: three-exchange coverage, long histories, standardised BCTC, corporate actions, ownership and news, delivered through a terminal plus Excel or API. None documents an as-of or vintage query.
- Official filings remain PDF-first. IDS accepts XBRL uploads, but the public artefact an analyst sees is still a PDF or an HTML notice; the machine-readable layer is built by vendors or by the consumer.
- Broker APIs have converged on REST plus WebSocket, API key and secret, OTP or JWT, real-time quotes, order placement and portfolio queries. None of them exposes fundamentals or filing history.
- Free routes exist and are useful for prototyping: VNDirect's public JSON, CafeF quotes and exchange data pages. They are undocumented, unversioned and can change without notice.
- Open-source libraries reduce integration work but inherit the vendor's snapshot semantics. vnstock is now a connector layer with bring-your-own keys, not a free data source with its own PIT store.

## 7. Where sources conflict or are thin

- **Coverage claims are self-reported.** FiinPro claims 800+ listed companies, 1,200+ unlisted public companies and 160+ financial institutions [S7]. WiGroup claims 20+ years across eight data groups and service to 200+ financial institutions [S10][S11]. Neither claim is independently audited in public.
- **Pricing is opaque.** FiinPro publishes VND 9.0mn per ID per month and WiData publishes a floor of VND 10mn per year, but WiFeed, Vietstock DataFeed and enterprise API tiers are quote-only [S7][S11]. Any cost model therefore needs a vendor quote before commitment.
- **PIT is the weakest documented field.** Only WiFeed shows event publication dates and an audited/reviewed flag; FiinPro and Vietstock describe cleaned, standardised data without a vintage API. No vendor publishes a restatement history.
- **Official APIs are undocumented.** HOSE and HNX expose data through web pages and internal JSON; SSC IDS has no public API document and did not resolve during this test. Building on them means owning a scraper and its breakage risk.
- **Adjusted prices are ambiguous.** VNDirect's Finfo endpoint returns raw and adjusted closes side by side, while DChart returns a different adjusted series for the same window [S22][S23]. A backtest that does not pin the adjustment policy will not reproduce.
- **Retail platforms are UI-first.** Simplize and FireAnt have strong research interfaces and AI assistants, but no public API or PIT export was found [S16][S17]. They are useful for manual work, not for an automated pipeline.

## 8. Sources

[S1] Fundamental Research Labs, "Catalyst Bench: Can AI agents generate fundamental alpha?", 2026-11-17. https://www.fundamentalresearchlabs.ai/research/catalyst-bench (accessed 2026-11-27).

[S2] El Lahib, Xia, Li, Wang and Pi, "Temporal Leakage in Search-Engine Date-Filtered Web Retrieval: A Case Study from Retrospective Forecasting", arXiv:2602.00758, 2026-01-31. https://arxiv.org/abs/2602.00758 (accessed 2026-11-27).

[S3] SSC IDS portal and SSC decisions 245/QD-UBCK and 877/QD-UBCK on use of the disclosure system, 2024. https://ids.ssc.gov.vn and https://ssc.gov.vn (accessed 2026-11-27; IDS DNS did not resolve).

[S4] Ho Chi Minh Stock Exchange. https://www.hsx.vn/ (accessed 2026-11-27).

[S5] HNX market data page. https://ny.hnx.vn/vi-vn/co-phieu-etfs/du-lieu-thi-truong-ny-quy-mo.html (accessed 2026-11-27).

[S6] Vietnam Securities Depository and Clearing Corporation. https://vsdc.vn/ (accessed 2026-11-27).

[S7] FiinGroup, FiinPro-X pricing. https://www.fiinpro.com.vn/Pricing (accessed 2026-11-27).

[S8] FiinGroup, FiinPro-X MCP connection guide. https://docs.fiinpro.com/fiinpro-x-mcp/huong-dan-ket-noi/2.-ket-noi-tren-claude (accessed 2026-11-27).

[S9] FiinGroup, FiinPro-X feature documentation. https://docs.fiinpro.com/fiinpro-x.md (accessed 2026-11-27).

[S10] WiGroup, WiFeed API document. https://wifeed.vn/dashboard (accessed 2026-11-27).

[S11] WiGroup, WiData MCP product page. https://wigroup.vn/san-pham/widatamcp (accessed 2026-11-27).

[S12] WiGroup, "MCP and API: choosing WiData MCP or WiFeed API", 2026. https://www.wigroup.vn/mcp-va-api-khac-nhau-the-nao-chon-widata-mcp-hay-wifeed-api-277 (accessed 2026-11-27).

[S13] VietstockFinance. https://finance.vietstock.vn/ (accessed 2026-11-27).

[S14] Vietstock, VietstockFinance user guide 2025. https://static1.vietstock.vn/vietstock/2025/VSTF_Huong_dan_su_dung_2025.pdf (accessed 2026-11-27).

[S15] CafeF realtime quote endpoint, HPG and VCB probe. https://cafef.vn/du-lieu/Ajax/PageNew/RealtimePricesHeader.ashx?symbols=HPG;VCB (accessed 2026-11-27).

[S16] Simplize. https://simplize.vn/ (accessed 2026-11-27).

[S17] FireAnt. https://fireant.vn/ (accessed 2026-11-27).

[S18] SSI Developer Portal, FastConnect overview. https://developers.ssi.com.vn/docs/getting-started/overview (accessed 2026-11-27).

[S19] SSI FastConnect Data API list. https://guide.ssi.com.vn/ssi-products/tieng-viet/fastconnect-data/danh-sach-cac-api (accessed 2026-11-27).

[S20] DNSE OpenAPI platform documentation. https://developers.dnse.com.vn/docs/guide/intro/api_platform/ (accessed 2026-11-27).

[S21] TCBS OpenAPI developer portal. https://developers.tcbs.com.vn/ (accessed 2026-11-27).

[S22] VNDirect Finfo stock price endpoint, HPG probe. https://api-finfo.vndirect.com.vn/v4/stock_prices?q=code:HPG~date:gte:2026-11-01&size=2 (accessed 2026-11-27).

[S23] VNDirect DChart history endpoint, HPG probe. https://dchart-api.vndirect.com.vn/dchart/history?resolution=D&symbol=HPG&from=1761955200&to=1764547200 (accessed 2026-11-27).

[S24] vnstock on PyPI. https://pypi.org/project/vnstock/ (accessed 2026-11-27).

[S25] vnstock v6 data-source documentation. https://www.vnstocks.com/docs/vnstock/vnstock-data-v3/data-sources (accessed 2026-11-27).

[S26] Ministry of Finance, Circular 200/2014/TT-BTC, official text. https://congbao.chinhphu.vn/tai-ve-van-ban-so-200-2014-tt-btc-6697-3549?format=pdf (issued 2014-12-22; accessed 2026-11-27).

[S27] Ministry of Finance, Circular 96/2020/TT-BTC on disclosure. https://chinhphu.vn/default.aspx?docid=201902&pageid=27160 (issued 2020; accessed 2026-11-27).

[S28] SSC note on Decree 155/2020/ND-CP, delisting and UPCoM transfer, 2024-08-16. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/l/chitit?dDocName=APPSSCGOVVN1620147311 (accessed 2026-11-27).

[S29] State Bank of Vietnam, Circular 11/2021/TT-NHNN on debt classification and rescheduling. https://congbao.chinhphu.vn/tai-ve-van-ban-so-11-2021-tt-nhnn-34146-36525?format=pdf (issued 2021; accessed 2026-11-27).

[S30] State Audit Office of Vietnam, note on VAS 29 and retrospective restatement. https://sav.gov.vn/vi/bai-viet/su-khac-biet-ve-ke-toan-chi-phi-doanh-thu-truoc-va-sau-khi-ban-hanh-vas-29-thay-doi-chinh-sach-ke-toan-uoc-tinh-ke-toan-va-cac-sai-sot-2013-11-01-15-04-10 (accessed 2026-11-27).

[S31] GreenNode, VieDocOCR Benchmark, Vietnamese document OCR with handwriting and tables. https://huggingface.co/datasets/GreenNode/VieDocOCR-Benchmark (accessed 2026-11-27).

[S32] Anthropic, Claude platform pricing, Sonnet 5.5 at $2/$10 per million tokens. https://platform.claude.com/docs/en/about-claude/pricing (accessed 2026-11-27).

[S33] Exa, API pricing, search from $4 per 1,000 requests. https://exa.ai/pricing (accessed 2026-11-27).

[S34] Ministry of Finance, Circular 99/2025/TT-BTC, guidance on real-estate revenue recognition. https://congbao.chinhphu.vn/tai-ve-van-ban-so-99-2025-tt-btc-46529-59646?format=pdf (issued 2025; accessed 2026-11-27).

[S35] Fialda, Data API B2B product page. https://betacorp.fialda.com/products/data-api (accessed 2026-11-27).
