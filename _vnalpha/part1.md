# Vietnam catalyst map for AI agents: 12 fundamental catalyst families, 2024-2026 evidence

Prepared for the Catalyst Bench v0.5 synthesis. Scope: HOSE, HNX and UPCoM; 1-13 week horizon; Vietnam-specific fundamental catalysts and information edges. Market-microstructure, settlement, short-selling, KRX and data-vendor topics are excluded and belong to the vn-micro and vn-stack lanes.

## Method and evidence limits

I built the taxonomy from the Catalyst Bench v0.5 structure (bottom-up idiosyncratic versus top-down thematic sort), then searched Vietnamese primary sources and dated financial reporting for 2024-2026 episodes. Each family needed a ticker-level event with a date and an observed outcome. I fetched pages with a script and extracted only the fields used; no page dumps entered this file.

What the labels mean here:

- VERIFIED: a primary filing, exchange notice, regulator text or dated reporting outlet showed the fact, and the URL is in the source list.
- PARTIAL: the event and date are verified, but the price or earnings outcome is not cleanly attributable to that catalyst, or only one leg of the claim is sourced.
- CLAIMED and NOT FOUND are used only where marked; no row relies on them.

Limits worth stating plainly. First, Vietnamese disclosure is PDF-heavy and often Vietnamese-only, so the sample is biased toward events that generated press coverage. Second, measured price reactions are scarce for bank quota changes and dilution events; I mark those rows PARTIAL rather than infer a return. Third, several 2026 events are recent enough that the full price adjustment may not be observable yet. Fourth, this is a research map, not investment advice.

Summary of the twelve families:

| ID | Catalyst family | Bench analogue | Horizon (weeks) | Evidence | Score /20 |
|---|---|---|---|---|---|
| C1 | Audit reversal and filing-deadline slippage | Bottom-Up Idiosyncratic | 2-8 | VERIFIED | 19 |
| C2 | Dilution and supply calendar (ESOP, placement, stock dividend, lock-up) | Bottom-Up Idiosyncratic | 4-13 | VERIFIED | 17 |
| C3 | Insider and state-shareholder supply (registrations, SCIC auctions) | Bottom-Up Idiosyncratic | 2-8 | VERIFIED | 14 |
| C4 | Foreign room and index/ETF rebalancing | Top-Down Thematic Sort | 1-6 | VERIFIED | 16 |
| C5 | SBV credit quotas and bank provisioning | Top-Down Thematic Sort | 2-8 | VERIFIED | 14 |
| C6 | Real estate legal unblocking | Top-Down Thematic Sort | 4-13 | VERIFIED | 13 |
| C7 | Power, LNG and public-investment decisions | Top-Down Thematic Sort | 1-8 | VERIFIED | 13 |
| C8 | Monthly operating prints and association data | Bottom-Up Idiosyncratic | 1-4 | VERIFIED | 17 |
| C9 | Input-cost and commodity spreads | Top-Down Thematic Sort | 2-13 | VERIFIED | 16 |
| C10 | Tariff, trade-remedy and FDI shocks | Top-Down Thematic Sort | 1-13 | VERIFIED | 14 |
| C11 | Peer read-through, ecosystem contagion, bond walls | Bottom-Up Idiosyncratic | 2-13 | VERIFIED | 16 |
| C12 | AGM guidance arithmetic and corporate-action traps | Bottom-Up Idiosyncratic | 2-10 | VERIFIED | 18 |

## Catalyst taxonomy

### C1. Audit reversal and disclosure-delay

| Field | Detail |
|---|---|
| Catalyst ID and name | C1 - Audited versus self-prepared financial statements, auditor qualifications, and filing-deadline slippage |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic |
| Horizon and lead time | 2-8 weeks. Annual audit season runs from mid-March to the 90-day deadline at end-March; semi-annual review runs July-August. Trading restriction follows a 45-day overrun. |
| Primary Vietnamese sources | HOSE, HNX and UPCoM CBTT feeds (hsx.vn, hnx.vn); the audited FS PDF and its auditor opinion; SSC Circular 96/2020/TT-BTC Article 10 and the periodic-disclosure template; exchange notices restricting trading for late filings. |
| Why consensus misprices it | Retail reads the self-prepared headline profit and stops. Audit adjustments cluster in revenue cut-off, related-party receivables, inventory write-downs and provisions. A late audit is itself a signal, because the exchange restricts trading after 45 days, and the delay usually precedes bad news rather than good. |
| How an AI agent captures it | Diff every line item between the self-prepared and audited statements; extract the opinion paragraph (ngoai tru, nhan manh, going concern); flag any profit change over 5% or a sign switch, which Circular 96's template requires companies to explain; track the 90-day filing clock and the 45-day restriction trigger; cross-check related-party balances against the parent company's own filings. |
| Dated 2024-2026 example | BGE (BCG Energy, UPCoM): FY2024 self-prepared NPAT of +394bn VND became an audited loss of 766bn VND with qualified and emphasis-of-matter opinions. HNX restricted trading from 2025-05-29 because the audited FY2024 statements arrived more than 45 days late, then restricted it again from 2026-05-27 for the FY2025 audit and H1-2025 review. LTG (Loc Troi): FY2023 audited NPAT of 16.5bn VND versus 265bn self-prepared, a 93.8% cut. TTF moved from +3.9bn to -144.2bn in the same season. |
| Evidence label | VERIFIED |

Source anchors: DNSE 2026-03-24; HNX notices 2025-05-23 and 2026-05-27; Thanh Nien 2024-04-02; Circular 96 Article 10.

### C2. Dilution and supply calendar

| Field | Detail |
|---|---|
| Catalyst ID and name | C2 - ESOP, private placement, stock dividend, rights issue and lock-up expiry |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic (the Karman lock-up analogue) |
| Horizon and lead time | 4-13 weeks: AGM approval, SSC filing, completion, additional listing, then the 1-year or 3-year lock-up anniversary. |
| Primary Vietnamese sources | AGM resolutions and meeting documents; SSC offering filings; HOSE and HNX additional-listing notices; VSDC lock-up and transfer-restriction notices; company CBTT on share count and charter capital. |
| Why consensus misprices it | A stock dividend or bonus is read as a reward. The share count rises while earnings do not, so EPS and BVPS fall mechanically. Private placements carry a dated unlock: one year for professional investors and three years for strategic investors under the Securities Law as amended by Law 56/2024. Retail tracks the announcement, not the unlock calendar. |
| How an AI agent captures it | Build a share-count waterfall from AGM resolution to listing; compute post-event EPS and BVPS; date every lock-up expiry from the completion date; compare the issue price with the market price to see who is underwater; flag rights offers where insiders decline to exercise. |
| Dated 2024-2026 example | MSB paid a 20% stock dividend from 2024 retained earnings during 2025, lifting charter capital to 31,200bn VND, and proposed a further 20% from equity in 2026 to 37,440bn VND. The observable outcome is a 20% larger share base with no new earnings, then a second 20% queued. The legal lock-up rule is in Law 56/2024 and the SSC guidance. |
| Evidence label | VERIFIED on the dilution and the rule; PARTIAL on a measured price reaction |

Source anchors: MSB 2025 annual report 2026-04-20; Law 56/2024 consolidated text; SSC investor FAQ.

### C3. Insider and state-shareholder supply

| Field | Detail |
|---|---|
| Catalyst ID and name | C3 - Insider and major-shareholder registrations, non-execution, and SCIC or state divestment auctions |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic |
| Horizon and lead time | 2-8 weeks. A registration must be disclosed before the trading window, execution usually runs 10 days to 3 months, and a completion or non-completion report follows. |
| Primary Vietnamese sources | HOSE and HNX CBTT "giao dich cua nguoi noi bo"; SCIC auction notices and the Ministry of Finance divestment plan; VSD ownership data; annual governance reports. |
| Why consensus misprices it | Headlines treat "chairman registers to buy" as bullish. The follow-up report, which often shows zero shares bought, gets no coverage. State auctions are priced off book value or a stale reference price, and the buyer's identity often matters more than the headline stake. |
| How an AI agent captures it | Track every registration to its completion report and compute an execution ratio by insider and by company. Flag non-execution as a negative signal. For SCIC, compare the reserve price with the market and with the strategic buyer's listed subsidiary, then model the post-deal free float. |
| Dated 2024-2026 example | SMC: chairman Nguyen Hoang Anh registered to buy 27.4 million rights in the 17-20 November 2026 window, bought none, then registered to receive a transfer of the same 27.4 million rights, equivalent to 13.7 million shares in the offering. SCIC sold 98% of Viwaseen (VIW) to Vinaconex for 1,231bn VND and 88% of Viettronics (VEC) to Geleximco for 2,562bn VND, the clearest sign of the 2026 state-divestment wave. |
| Evidence label | VERIFIED |

Source anchors: DNSE November 2026 on SMC; BCCL VN Dynamics 2026, dated 2025-12-29.

### C4. Foreign room and index/ETF rebalancing

| Field | Detail |
|---|---|
| Catalyst ID and name | C4 - Foreign ownership limit room, VN30, VNDiamond, VNFinLead, FTSE and MSCI review flows |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 1-6 weeks around each review: VN30 in April and October, VNDiamond in January, April, July and October, FTSE tranches around the September 2026 upgrade. |
| Primary Vietnamese sources | HOSE index announcements and constituent files; FTSE Russell and MSCI review notices; VSD foreign-ownership data; ETF and fund disclosures; broker ETF notes (SSI, VDSC, DSC). |
| Why consensus misprices it | The "room can" scarcity story persists after foreign flows reverse. Retail treats a full room as proof of quality, when it can instead block index inclusion, because FTSE and some ETFs exclude names without room. Rebalancing flow is pre-announced, but its size relative to daily volume and its split across two quarters is subtle. |
| How an AI agent captures it | Compute passive flow in days of ADV for each add and delete; map room usage by ticker and by cap; model the two-quarter weight glide for capped names; trade the announcement-to-effective window rather than the effective date; watch foreign selling that reopens room and changes inclusion odds. |
| Dated 2024-2026 example | VN30 Q1/2025 added LPB and removed POW. VNDiamond Q2/2025 added CTD and removed VRE, with VIB on the watch list for removal. By 2026-07-16, FPT's foreign room was 21% open and foreigners had sold 16,600bn VND of FPT year-to-date, while MWG and REE stayed near the cap. Vietnam's FTSE secondary-emerging upgrade took effect on 2026-09-21. |
| Evidence label | VERIFIED |

Source anchors: DSC Q1/2025 review; VDSC 2025-04-03; VnBusiness 2026-07-20; baochinhphu 2026-09-18.

### C5. SBV credit quotas and bank provisioning

| Field | Detail |
|---|---|
| Catalyst ID and name | C5 - SBV credit-growth quotas (room tin dung), quota top-ups, and NPL or provisioning shifts |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 2-8 weeks. Quotas are assigned in January and topped up in August and November-December; the earnings effect shows up in the next quarterly print. |
| Primary Vietnamese sources | SBV announcements and credit-growth statistics; bank CBTT and quarterly FS; the SBV's annual and semi-annual press conferences; broker banking reports (SHS, SSI, VCSC). |
| Why consensus misprices it | Retail assumes the quota is uniform and mechanical. Allocation is discretionary and front-loaded to banks with strong capital and low NPLs. The market also reads a quota top-up as pure growth, ignoring that it can mask asset-quality stress and defer provisions. |
| How an AI agent captures it | Track quota letters and credit growth bank by bank; compute unused room times NIM; model provisioning and NPL formation; compare each bank's growth with the system target; flag banks whose growth is far above system and whose NPLs are rising. |
| Dated 2024-2026 example | December 2024 top-ups: VIB from 18.4% to 21.6%, ACB from 18.4% to 20.69%, Techcombank from 18.5% to 20%, MSB from 16.3% to 18.27%, and Nam A Bank to 18.4%. NAB reached 15.8% credit growth by end-Q3 2024, 1.75 times the system average. In 2025 the SBV removed quotas for foreign bank branches and set a 16% system target; credit grew 9.9% in H1 to 17.2 quadrillion VND. |
| Evidence label | VERIFIED on the policy and credit outcomes; PARTIAL on ticker-level price reaction |

Source anchors: Vietnambiz 2024-12-13; DNSE 2024-12-27; baochinhphu 2025-07-08.

### C6. Real estate legal unblocking

| Field | Detail |
|---|---|
| Catalyst ID and name | C6 - Land Law 2024, project approvals, construction and sales permits, and pre-sales or customer-deposit jumps |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 4-13 weeks from legal change to a specific project approval, then one to three quarters to sales and deposits. |
| Primary Vietnamese sources | National Assembly and Government gazette; provincial construction and planning department approval notices; developer CBTT on project eligibility and pre-sales; quarterly "nguoi mua tra tien truoc" balances; VARS and Vietnam Report. |
| Why consensus misprices it | The market prices the law headline, then fades because the law does not approve any single project. Retail cannot tell which developer actually cleared a permit. The gap between a sector-wide legal change and a company-level sales launch is where the alpha sits. |
| How an AI agent captures it | Maintain a project-level legal tracker: land allocation, construction permit, sales eligibility, and the first pre-sale date. Model customer deposits and inventory turn by project. Cross-check the CBTT sales number against the local department's approval. |
| Dated 2024-2026 example | The Land Law 2024, Housing Law 2023 and Real Estate Business Law 2023 took effect on 2024-08-01 under Law 43/2024/QH15. On 2024-08-16 PDR, DIG, DXG and NHA hit the ceiling with no sellers, yet the group was still 10-40% below the start of 2024. DXG then booked 6,176.7bn VND of 2025 sales, 4.7 times year-on-year, from two launches of The Prive. |
| Evidence label | VERIFIED |

Source anchors: Law 43/2024 consolidation; DNSE 2024-08-16; VFS DXG report 2026-04-29.
