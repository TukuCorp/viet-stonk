# Vietnam catalyst map for AI agents: 12 fundamental catalyst families, 2024-2026 evidence

Prepared for the Catalyst Bench v0.5 synthesis. Scope: HOSE, HNX and UPCoM; 1-13 week horizon; Vietnam-specific fundamental catalysts and information edges. Market-microstructure, settlement, short-selling, KRX and data-vendor topics are excluded and belong to the vn-micro and vn-stack lanes.

## Method and evidence limits

I built the taxonomy from the Catalyst Bench v0.5 structure (bottom-up idiosyncratic versus top-down thematic sort), then searched Vietnamese primary sources and dated financial reporting for 2024-2026 episodes. Each family needed a ticker-level event with a date and an observed outcome. I fetched pages with a script and extracted only the fields used; no page dumps entered this file. Vietnamese terms and source titles are transliterated without diacritics so the file stays portable across shells; the linked pages are authoritative.

What the labels mean here:

- VERIFIED: a primary filing, exchange notice, regulator text or dated reporting outlet showed the fact, and the URL is in the source list.
- PARTIAL: the event and date are verified, but the price or earnings outcome is not cleanly attributable to that catalyst, or only one leg of the claim is sourced.
- CLAIMED and NOT FOUND are used only where marked; no row relies on them.

Limits worth stating plainly. First, Vietnamese disclosure is PDF-heavy and often Vietnamese-only, so the sample is biased toward events that generated press coverage. Second, measured price reactions are scarce for bank quota changes and dilution events; I mark those rows PARTIAL rather than infer a return. Third, several 2026 events are recent enough that the full price adjustment may not be observable yet. Fourth, this is a research map, not investment advice.

Summary of the twelve families:

| ID | Catalyst family | Bench analogue | Horizon (weeks) | Evidence | Score /20 |
|---|---|---|---|---|---|
| C1 | Audit reversal and filing-deadline slippage | Bottom-Up Idiosyncratic | 2-8 | VERIFIED | 19 |
| C2 | Dilution and supply calendar (ESOP, placement, stock dividend, lock-up) | Bottom-Up Idiosyncratic | 4-13 | VERIFIED (dilution), PARTIAL (price) | 17 |
| C3 | Insider and state-shareholder supply (registrations, SCIC auctions) | Bottom-Up Idiosyncratic | 2-8 | VERIFIED | 14 |
| C4 | Foreign room and index/ETF rebalancing | Top-Down Thematic Sort | 1-6 | VERIFIED | 16 |
| C5 | SBV credit quotas and bank provisioning | Top-Down Thematic Sort | 2-8 | VERIFIED (policy), PARTIAL (price) | 14 |
| C6 | Real estate legal unblocking | Top-Down Thematic Sort | 4-13 | VERIFIED | 13 |
| C7 | Power, LNG and public-investment decisions | Top-Down Thematic Sort | 1-8 | VERIFIED (policy), PARTIAL (cause) | 13 |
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
| Why consensus misprices it | Retail reads the self-prepared headline profit and stops. Audit adjustments cluster in revenue cut-off, related-party receivables, inventory write-downs and provisions. A late audit is itself a public, dated signal: the exchange can restrict trading after 45 days, and the delay is observable before the restated numbers are. |
| How an AI agent captures it | Diff every line item between the self-prepared and audited statements; extract the opinion paragraph (ngoai tru, nhan manh, going concern); flag any profit change over 5% or a sign switch, which Circular 96's template requires companies to explain; track the 90-day filing clock and the 45-day restriction trigger; cross-check related-party balances against the parent company's own filings. |
| Dated 2024-2026 example | BGE (BCG Energy, UPCoM): FY2024 self-prepared NPAT of +394bn VND became an audited loss of 766bn VND with qualified and emphasis-of-matter opinions. HNX restricted trading from 2025-05-29 because the audited FY2024 statements arrived more than 45 days late, then restricted it again from 2026-05-27 for the FY2025 audit and H1-2025 review. LTG (Loc Troi): FY2023 audited NPAT of 16.5bn VND versus 265bn self-prepared, a 93.8% cut. TTF moved from +3.9bn to -144.2bn in the same season. |
| Evidence label | VERIFIED |

Source anchors: DNSE 2026-03-24, https://www.dnse.com.vn/senses/tin-tuc/tu-lai-394-ty-dong-thanh-lo-766-ty-dong-khi-bao-cao-kiem-toan-co-the-bien-ky-vong-thanh-cu-soc-tren-san-35206286 ; HNX notice 2025-05-23, https://owa.hnx.vn/ftp/cims/2025/5_W4/000000014998359_Bge.pdf ; Thanh Nien 2024-04-02; Circular 96 Article 10.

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

Source anchors: MSB 2025 annual report 2026-04-20, https://www.msb.com.vn/msb-website/2026/04/20260420-MSB-CBTT-Bao-cao-thuong-nien-2025.pdf ; Law 56/2024 consolidated text, https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2024/11/43561/53650-1-20241523-152456-2024-qh15.pdf ; SSC investor FAQ.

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

Source anchors: DNSE November 2026 on SMC, https://www.dnse.com.vn/senses/tin-tuc/chu-tich-smc-dang-ky-nhan-chuyen-nhuong-274-trieu-quyen-mua-co-phieu-35304081 ; BCCL VN Dynamics 2026, dated 2025-12-29, https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/BCCL_2026_Timkiemnhungcauchuyenthuc29122025102334.pdf .

### C4. Foreign room and index/ETF rebalancing

| Field | Detail |
|---|---|
| Catalyst ID and name | C4 - Foreign ownership limit room, VN30, VNDiamond, VNFinLead, FTSE and MSCI review flows |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 1-6 weeks around each review: VN30 in April and October, VNDiamond in January, April, July and October, FTSE tranches around the September 2026 upgrade. |
| Primary Vietnamese sources | HOSE index announcements and constituent files; FTSE Russell and MSCI review notices; VSD foreign-ownership data; ETF and fund disclosures; broker ETF notes (SSI, VDSC, DSC). |
| Why consensus misprices it | The "room can" scarcity story persists after foreign flows reverse. Retail treats a full room as proof of quality, when it can instead cap how much foreign index money can actually buy the name. Rebalancing flow is pre-announced, but its size relative to daily volume and its split across two quarters is subtle. |
| How an AI agent captures it | Compute passive flow in days of ADV for each add and delete; map room usage by ticker and by cap; model the two-quarter weight glide for capped names; trade the announcement-to-effective window rather than the effective date; watch foreign selling that reopens room and changes inclusion odds. |
| Dated 2024-2026 example | VN30 Q1/2025 added LPB and removed POW. VNDiamond Q2/2025 added CTD and removed VRE, with VIB on the watch list for removal. By 2026-07-16, FPT's foreign room was 21% open and foreigners had sold 16,600bn VND of FPT year-to-date, while MWG and REE stayed near the cap. Vietnam's FTSE secondary-emerging upgrade took effect on 2026-09-21. |
| Evidence label | VERIFIED |

Source anchors: VnBusiness 2026-07-20, https://vnbusiness.vn/dong-tien-ngoai-doi-khau-vi-room-ngoai-nhom-bluechip-buoc-vao-cuoc-tai-dinh-hinh.html ; DSC Q1/2025 review, https://www.dsc.com.vn/en/bao-cao-phan-tich/bao-cao-etf-ket-qua-chi-so-vn-30-index-q1-2025 ; VDSC 2025-04-03; baochinhphu 2026-09-18.

### C5. SBV credit quotas and bank provisioning

| Field | Detail |
|---|---|
| Catalyst ID and name | C5 - SBV credit-growth quotas (room tin dung), quota top-ups, and NPL or provisioning shifts |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 2-8 weeks. Quotas are assigned in January and topped up in August and November-December; the earnings effect shows up in the next quarterly print. |
| Primary Vietnamese sources | SBV announcements and credit-growth statistics; bank CBTT and quarterly FS; the SBV's annual and semi-annual press conferences; broker banking reports (SHS, SSI, VCSC). |
| Why consensus misprices it | Retail assumes the quota is uniform and mechanical. Allocation is discretionary rather than a uniform percentage, and the timing of top-ups is a policy choice. The market also reads a quota top-up as pure growth, ignoring that it can mask asset-quality stress and defer provisions. |
| How an AI agent captures it | Track quota letters and credit growth bank by bank; compute unused room times NIM; model provisioning and NPL formation; compare each bank's growth with the system target; flag banks whose growth is far above system and whose NPLs are rising. |
| Dated 2024-2026 example | December 2024 top-ups: VIB from 18.4% to 21.6%, ACB from 18.4% to 20.69%, Techcombank from 18.5% to 20%, MSB from 16.3% to 18.27%, and Nam A Bank to 18.4%. NAB reached 15.8% credit growth by end-Q3 2024, 1.75 times the system average. In 2025 the SBV removed quotas for foreign bank branches and set a 16% system target; credit grew 9.9% in H1 to 17.2 quadrillion VND. |
| Evidence label | VERIFIED on the policy and credit outcomes; PARTIAL on ticker-level price reaction |

Source anchors: Vietnambiz 2024-12-13, https://vietnambiz.vn/them-mot-ngan-hang-duoc-noi-room-len-184-2024121311363921.htm ; baochinhphu 2025-07-08, https://baochinhphu.vn/go-tran-tin-dung-lo-trinh-cai-cach-dang-dan-ro-net-10225070819334774.htm ; DNSE 2024-12-27.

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

Source anchors: DNSE 2024-08-16, https://www.dnse.com.vn/senses/tin-tuc/co-phieu-nganh-bat-ong-san-ong-loat-tang-boc-au-ieu-gi-ang-dien-ra-33855882 ; VFS DXG report 2026-04-29, https://static1.vietstock.vn/edocs/20068/VFS_Bao_cao_ngan_doanh_nghiep_DXG_29042026_7r9x.pdf ; Law 43/2024 consolidation.

### C7. Power, LNG and public-investment decisions

| Field | Detail |
|---|---|
| Catalyst ID and name | C7 - PDP8 revisions, EVN tariff adjustments, DPPA rules, LNG and transmission approvals, and major transport or industrial-park decisions |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 1-8 weeks around a decision; 1-3 quarters from approval to COD and earnings. |
| Primary Vietnamese sources | MOIT and Government decisions on PDP8; EVN retail-tariff announcements; DPPA Decree 80/2024; provincial industrial-park and transport approvals; project CBTT on COD and PPA. |
| Why consensus misprices it | Policy news is broad and the market buys the theme rather than the asset with contracted capacity. The tariff pass-through timing is misunderstood, and a plant's COD date is buried in a construction update rather than a headline. |
| How an AI agent captures it | Build a capacity-to-earnings bridge per ticker: MW, PPA price, COD date, fuel cost. Track EVN tariff adjustments against input costs. Sort the universe by contracted versus merchant capacity and by project approval status. |
| Dated 2024-2026 example | PDP8 revision approved by Decision 768/QD-TTg on 2025-04-15; retail electricity price raised 4.8% to 2,103.11 VND/kWh from 2024-10-11. POW jumped 6.61% to 12,900 VND on 2025-03-18 on about 20 million shares, lifting market cap above 30,200bn VND, but the article attributes the move to plant COD and earnings rather than to PDP8, so the policy link is PARTIAL. |
| Evidence label | VERIFIED on the policy dates and the POW print; PARTIAL on PDP8 as the cause of the POW move |

Source anchors: MOIT 2025-04-16, https://moit.gov.vn/tin-tuc/phat-trien-nang-luong/chinh-thuc-phe-duyet-quy-hoach-dien-viii-dieu-chinh.html ; DNSE 2025-03-18, https://www.dnse.com.vn/senses/tin-tuc/dong-tien-chay-vao-dot-bien-co-phieu-doanh-nghiep-dien-lon-nhat-san-chung-khoan-viet-nam-co-bien-35007128 ; VnExpress 2024-10-11.

### C8. Monthly operating prints and association data

| Field | Detail |
|---|---|
| Catalyst ID and name | C8 - Company monthly revenue or store KPIs (MWG, PNJ, FPT), VAMA auto sales, VSA steel, GSO and customs trade data |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic |
| Horizon and lead time | 1-4 weeks after the monthly release; the print often lands before the quarterly consensus update. |
| Primary Vietnamese sources | Company monthly CBTT and IR pages; VAMA monthly sales releases; VSA steel data; GSO industrial and retail indices; customs.gov.vn export data by HS code. |
| Why consensus misprices it | Monthly numbers are noisy, so the sell side underweights them and waits for the quarter. Retail extrapolates one month in either direction. Store-level and category detail, plus the run-rate against the annual plan, is rarely computed. |
| How an AI agent captures it | Build a monthly nowcast: revenue per store, same-store growth, category mix. Seasonally adjust and compare with the plan run-rate. Cross-check customs HS-code data against company export claims. Update the earnings model before the quarterly note. |
| Dated 2024-2026 example | MWG July 2025 revenue was about 8,700bn VND, up 21% year-on-year and the fifth consecutive month of growth; seven-month revenue was 86,507bn, up 13% and 58% of the 150,000bn plan. The stock reached 78,000 VND on 2025-09-01, up more than 20% since July, with market cap above 115,000bn. FY2025 revenue was 155,928bn (+16%, 104% of plan) and NPAT 7,034bn (+89%, 146% of plan). VAMA December 2025 sales were 47,067 units, up 20% month-on-month and 49% year-on-year. |
| Evidence label | VERIFIED |

Source anchors: VnFinance 2025-09-01, https://vnfinance.vn/co-phieu-mwg-tiep-tuc-but-pha-dua-von-hoa-the-gioi-di-dong-vuot-moc-115000-ty-dong-69626.html ; MWG 2025 annual report, https://static2.vietstock.vn/data/HOSE/2025/BCTN/VN/MWG_Baocaothuongnien_2025.pdf ; Tuoi Tre December 2025 on VAMA.

### C9. Input-cost and commodity spreads

| Field | Detail |
|---|---|
| Catalyst ID and name | C9 - Live hog, steel and HRC, urea, rubber, pangasius and coffee spreads that transmit into quarterly earnings |
| Catalyst Bench analogue | Top-Down Thematic Sort |
| Horizon and lead time | 2-13 weeks: spot spread moves first, contract pricing follows, and the earnings print confirms. |
| Primary Vietnamese sources | Commodity indices (Platts, Mysteel, ThePigSite, FAO); MARD and VSA data; customs export prices; company CBTT on selling prices and volumes. |
| Why consensus misprices it | Retail follows quarterly earnings, not weekly spreads. Input costs lag output prices, and contract versus spot mix differs by company. A rising input cost can hit the marginal producer while the integrated producer gains share. |
| How an AI agent captures it | Map each ticker to its revenue and cost drivers; compute the spread weekly; scenario-test earnings; track herd size and ASF for pigs, inventory and utilization for steel, and urea capacity for fertilizers. |
| Dated 2024-2026 example | DBC: 4Q2024 revenue 3,277bn VND (+25% year-on-year) and NPAT 239bn (+3,575%), as live hog prices averaged 66,500 VND/kg at end-2024, 30% above 4Q2023. HPG: 4Q2025 crude steel sales 3.2 million tonnes (+50% year-on-year), HRC +148%, while the steel segment net margin fell 2.4 points to 7.2% on higher ore and coking-coal costs. |
| Evidence label | VERIFIED |

Source anchors: KBSV DBC 4Q2024, https://www.kbsec.com.vn/pic/Service/KBSV_Baocaocapnhat_DBC_4Q2024.pdf ; SSI HPG 2026-02-09, https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/HPG_2026_02_09_SSIResearch09022026102731.pdf .

### C10. Tariff, trade-remedy and FDI shocks

| Field | Detail |
|---|---|
| Catalyst ID and name | C10 - US reciprocal tariffs, anti-dumping and countervailing duties, origin and transshipment rules, and FDI supply-chain shifts |
| Catalyst Bench analogue | Top-Down Thematic Sort with a read-through overlay |
| Horizon and lead time | 1-13 weeks from announcement to negotiation to effective date; the first move is within days. |
| Primary Vietnamese sources | USTR, White House and Federal Register notices; DOC anti-dumping and countervailing determinations; MOIT and the Vietnam Trade Remedies Authority; customs export data; company CBTT on US revenue share. |
| Why consensus misprices it | The headline tariff sells the whole export basket. Retail ignores company-specific US revenue share, HS-code coverage, transshipment treatment and exemptions. It also over-extrapolates a temporary pause in both directions. |
| How an AI agent captures it | Build a ticker-by-ticker exposure table: US revenue share, main HS code, tariff rate, alternative markets, and pricing power. Scenario-test EPS under pause, deal and escalation. Sort domestic-demand names against exporters instead of trading the index. |
| Dated 2024-2026 example | On 2025-04-02 the US announced a 46% reciprocal tariff on Vietnam; the VN-Index fell 17% from about 1,320 to about 1,100 by 2025-04-09. TCM derived about 37% of export revenue from the US, and Hoa Tho Textile closed at 35,700 VND on 2025-04-09. The temporary pause announced on 2025-04-09 began the recovery; the framework was later reported at 20% for Vietnamese goods and 40% for transshipment. The VN-Index ended 2025 at 1,784.49, up 40.8%. |
| Evidence label | VERIFIED |

Source anchors: VNDirect 2025-04-08, https://www.vndirect.com.vn/Cap-nhat-vi-mo_Thue-doi-ung-Trump-2.0_20250408.pdf ; VNDirect 2025-06-20; Hoa Tho 2025 document; SHS flashnote; HNX 2025 annual report, https://owa.hnx.vn/ftp/cims/2026/4_W3/000000016151381_VI_BaoCaoThuongNien_2025.pdf .

### C11. Peer read-through, ecosystem contagion and bond walls

| Field | Detail |
|---|---|
| Catalyst ID and name | C11 - Bank-developer cross-exposures, parent-subsidiary earnings, corporate bond maturity walls and peer read-throughs |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic (the Booz Allen read-through analogue) |
| Horizon and lead time | 2-13 weeks: the bond calendar is known in advance; contagion shows up at the next peer print or rating action. |
| Primary Vietnamese sources | Issuer CBTT on HOSE and HNX; VBMA bond market reports; VIS Rating and FiinRatings; bank financial statements showing bond holdings; related-party notes. |
| Why consensus misprices it | The market applies sector-wide guilt or relief. Retail cannot map which bank holds which developer's bonds, or which parent consolidates a weak subsidiary. Bond data is fragmented across issuers and the exchange. |
| How an AI agent captures it | Build an issuer-to-bond-to-bank-and-developer graph; maintain a maturity calendar with coupon dates; track covenant breaches and payment announcements; compare a peer's fundamentals with the read-through the market has applied. |
| Dated 2024-2026 example | 2025 corporate bond late payments reached 72.2 trillion VND, 5.2% of outstanding debt, with real estate at 67.8%. HPX missed interest due 2025-08-25 on HPXH2125007 (60.68bn and 46bn VND) and paid on 5-6 September. VIS Rating put 17% of the 224 trillion VND maturing in 2025 at risk of principal delay, 94% of it residential real estate and hospitality. |
| Evidence label | VERIFIED |

Source anchors: VnEconomy 2026-01-26, https://vneconomy.vn/722-nghin-ty-dong-trai-phieu-doanh-nghiep-cham-tra-trong-nam-2025-chu-yeu-nhom-bat-dong-san.htm ; VnEconomy 2025-09-18, https://vneconomy.vn/gia-nha-cao-ngat-nhieu-doanh-nghiep-bat-dong-san-van-chat-vat-xoay-tien-tra-no-trai-phieu.htm ; VIS Rating December 2024.

### C12. AGM guidance arithmetic and corporate-action traps

| Field | Detail |
|---|---|
| Catalyst ID and name | C12 - AGM profit plans, conservative versus aggressive guidance, cash versus stock dividends, M&A and backdoor listings |
| Catalyst Bench analogue | Bottom-Up Idiosyncratic |
| Horizon and lead time | 2-10 weeks: AGM season runs March-May; the first reality check is the Q1 print, the second is the half-year. |
| Primary Vietnamese sources | AGM documents and resolutions; annual reports; quarterly financial statements; dividend and corporate-action notices on HOSE and HNX. |
| Why consensus misprices it | Retail anchors on the plan number ("lai 2,000 ty") and ignores that plans are aspirational, often include one-offs, and are set before the year starts. Dividend headlines hide the source of payment and the dilution. |
| How an AI agent captures it | Reverse-engineer the plan into a quarterly run-rate; compare Q1 and H1 with the required pace; strip one-offs; check whether the dividend is cash or stock and whether it is paid from current earnings; track plan completion and any revision. |
| Dated 2024-2026 example | FY2025: FPT revenue was 70,113bn VND against a 75,400bn plan (93%) and PBT 13,039bn against 13,395bn (97%); VOS reached 81% of its PBT plan; HAX reached 22% of a 260bn PBT plan. |
| Evidence label | VERIFIED |

Source anchors: Tuoi Tre 2026-01-29, https://tuoitre.vn/kinh-doanh-co-lai-nhieu-ong-lon-van-hut-ke-hoach-nam-2026012917465019.htm ; company FY2025 results.

## Scores and ranking

Rubric, 1-5 per criterion: Agent Edge over human or retail; Signal Strength and price impact over 1-13 weeks; Breadth and recurrence across liquid tickers; Public Data Availability before full price-in. Maximum 20. Cap rule: a family without at least one VERIFIED dated 2024-2026 Vietnam example is capped at 3 on Signal Strength. All twelve clear the cap, so no score is capped. Tie-break order: Agent Edge, then Breadth, then Signal, then Data.

| Rank | ID | Catalyst family | Edge | Signal | Breadth | Data | Total | Tie-break note |
|---|---|---|---|---|---|---|---|---|
| 1 | C1 | Audit reversal and filing delay | 5 | 5 | 4 | 5 | 19 | Clear leader: PDF diffing is a native agent task and the outcome is binary |
| 2 | C12 | AGM guidance arithmetic | 4 | 4 | 5 | 5 | 18 | Broadest calendar; every listed company has a plan |
| 3 | C2 | Dilution and supply calendar | 4 | 3 | 5 | 5 | 17 | Beats C8 on breadth (5 vs 4) |
| 4 | C8 | Monthly operating prints | 4 | 4 | 4 | 5 | 17 | Higher signal than C2 but narrower universe |
| 5 | C11 | Peer read-through and bond walls | 5 | 4 | 4 | 3 | 16 | Highest edge among the 16s |
| 6 | C4 | Foreign room and index flows | 4 | 3 | 4 | 5 | 16 | Mechanical but modest per-event drift |
| 7 | C9 | Commodity spreads | 3 | 5 | 4 | 4 | 16 | Strongest signal among the 16s; weakest edge |
| 8 | C3 | Insider and state supply | 4 | 3 | 3 | 4 | 14 | Edge carries it above C5 and C10 |
| 9 | C5 | SBV credit quotas | 3 | 3 | 4 | 4 | 14 | Broader than C10 |
| 10 | C10 | Tariff and trade remedies | 3 | 5 | 2 | 4 | 14 | Episodic, so low breadth despite the largest single shock |
| 11 | C6 | Real estate legal unblocking | 3 | 4 | 3 | 3 | 13 | Permit data is the binding constraint |
| 12 | C7 | Power and public investment | 3 | 3 | 3 | 4 | 13 | Policy is public; project-level causation is hard to pin |

Reading the ranking for portfolio construction: C1, C12 and C2 are calendar-driven and repeat every year, so they give statistical power. C8 and C9 supply a steady monthly or weekly signal. C10 produces the largest individual moves but only a few times a year, which makes it a sizing and hedging tool rather than a standalone strategy. C6 and C7 are the thinnest on observability, which is why they rank last despite obvious economic importance.

## Three deep dives

### 1. BGE: the audit that turned a 394bn profit into a 766bn loss

Setup. BGE (BCG Energy, UPCoM) published a self-prepared FY2024 result showing 394bn VND of after-tax profit. The headline looked like a turnaround in a renewable-energy developer inside the Bamboo Capital group.

What a weak agent misses. It reads the profit line, notes that the parent BCG group is under pressure, and either avoids the name or treats the low price as a recovery trade. It does not open the auditor's opinion, does not compare related-party balances with the parent's filings, and does not put the 90-day filing deadline on a calendar.

What a deep agent finds. Three things line up before the audited number lands. First, the audit is late: the 90-day deadline is end-March, and HNX later restricts trading from 2025-05-29 because the audited FY2024 statements arrived more than 45 days after the due date. Second, the parent group was already in the news over problems involving senior leaders, and the auditor's treatment of related-party balances is exactly where that risk surfaces. Third, the auditor's opinion is the test: a qualified or emphasis-of-matter opinion can turn reported profit into a loss.

Catalyst and outcome. The audited FY2024 statements showed a 766bn VND loss, a 1,160bn VND swing, with qualified and emphasis-of-matter opinions. The stock fell sharply. A year later the pattern repeated: HNX restricted BGE trading again from 2026-05-27 for filing the FY2025 audit and H1-2025 review late. DNSE used the case in March 2026 as the textbook example of an audit surprise.

Transferable rule. In Vietnam the filing calendar is a signal. A missed audit deadline is observable, public and dated before the numbers are. An agent that ranks companies by days-late, then reads the opinion paragraph and the related-party note, gets paid before the restatement is understood.

### 2. MWG: the monthly print that front-ran the quarterly consensus

Setup. MWG ran more than 20% from early July to 78,000 VND by 1 September 2025, which implies a pre-July level near 65,000 VND. The consensus view at the time was cautious: electronics retail margins were thin, Bach Hoa Xanh was still an investment drag, and consumer demand was weak.

What a weak agent misses. It waits for the quarterly result and anchors on the trailing margin. It treats monthly revenue as noise and does not convert the print into a plan run-rate.

What a deep agent finds. MWG discloses monthly revenue with chain-level detail. July 2025 revenue was about 8,700bn VND, up 21% year-on-year, the fifth consecutive month of growth. Seven-month revenue reached 86,507bn, up 13% and already 58% of the 150,000bn annual plan. Bach Hoa Xanh revenue was up 15%. Q2 NPAT was 1,658bn, up 41%. The run-rate implied the annual plan was too low, not too high.

Catalyst and outcome. The monthly prints landed through August and early September. By 2025-09-01 the stock was 78,000 VND, up more than 20% since July, with market cap above 115,000bn VND. FY2025 closed at 155,928bn revenue (+16%, 104% of plan) and 7,034bn NPAT (+89%, 146% of plan). The quarterly consensus was still catching up when the monthly data had already resolved the year.

Transferable rule. When a company publishes a monthly KPI, the agent's edge is arithmetic and cadence, not a better narrative. Build the run-rate, compare it with the plan, and update before the sell-side note.

### 3. April 2025: the tariff read-through that sorted winners from exporters

Setup. On 2025-04-02 the US announced a 46% reciprocal tariff on Vietnamese goods, the highest in ASEAN. The VN-Index fell 17% from about 1,320 to about 1,100 by 2025-04-09. The selloff was broad.

What a weak agent misses. It sells the Vietnam exposure as a bloc, or buys the dip in the most beaten-down exporter because "it always bounces". It does not separate companies by US revenue share, HS code, or transshipment treatment.

What a deep agent finds. The exposure table is public. TCM derived about 37% of export revenue from the US; Hoa Tho Textile closed at 35,700 VND on 2025-04-09. Domestic-demand names such as MWG had little direct US revenue. The diplomatic calendar mattered more than the headline: a temporary pause began on 2025-04-09, and the framework was later reported at 20% for Vietnamese-origin goods and 40% for transshipment. The correct trade was a relative sort, not a market call.

Catalyst and outcome. The pause marked the low. The VN-Index recovered and ended 2025 at 1,784.49, up 40.8%, a record close. The export-exposed names carried company-specific damage that the index recovery did not resolve. The episode is the cleanest Vietnamese example of the Booz Allen read-through pattern: a sector-wide selloff applied to companies with very different fundamental exposure.

Transferable rule. In a tariff shock, the first question is not "is Vietnam cheap" but "what share of this company's revenue is actually exposed, and when is the next policy date". Build the exposure table before the announcement; the announcement only tells you when to act.

## Catalyst calendar

| Window | What lands | Families activated |
|---|---|---|
| January | VN30 and VNDiamond Q1 review; December monthly KPIs; Q4 previews | C4, C8 |
| February-March | AGM documents; FY audit season begins; self-prepared FY results | C1, C12 |
| Late March | 90-day audited FS deadline; first trading restrictions for late filers | C1 |
| April | VN30 April review; Q1 results; AGM peak; tariff and trade-remedy decisions | C4, C8, C10, C12 |
| May | AGM peak; post-audit restatements fully priced | C1, C12 |
| July-August | H1 reviews; semi-annual deadline; monthly KPIs; PDP8 and budget signals | C1, C7, C8 |
| September-October | VN30 October review; Q3 results; FTSE tranche dates | C4, C8 |
| November-December | Credit-quota top-ups; bond maturity wall; state divestment auctions | C3, C5, C11 |

## Five high-risk false catalysts and value traps

| Trap | Pattern | Vietnam example | Why a naive agent loses | Guardrail |
|---|---|---|---|---|
| Unaudited profit spike | A self-prepared result shows a large profit that reverses at audit | LTG 265bn to 16.5bn; TTF +3.9bn to -144.2bn; BGE +394bn to -766bn | It treats the first print as information and the audit as a formality | Only trade audited or reviewed numbers; treat a late audit as a negative signal |
| Insider registration without execution | A chairman or major shareholder registers a large purchase, then buys nothing | SMC chairman registered 27.4 million rights for 17-20 November 2026 and bought none | It reads the registration headline and ignores the completion report | Track registration-to-execution ratios; require a completion filing before acting |
| Stock dividend or bonus as a reward | A 20% stock dividend is announced and the price is adjusted | MSB paid 20% in 2025 and proposed another 20% for 2026, taking charter capital from 31,200bn to a planned 37,440bn | It confuses a bonus issue with value creation | Compute post-event EPS and BVPS; check whether the dividend is cash or stock |
| Aggressive AGM plan | The plan is set high, the first quarter misses, and the stock still trades on the plan | HAX reached 22% of a 260bn VND PBT plan; VOS reached 81% | It anchors on the plan number and ignores the quarterly run-rate | Convert the plan into a required quarterly pace and test it at Q1 |
| "Room can" scarcity | A stock is described as scarce because foreign ownership is at the cap | FPT's room opened to 21% by July 2026 after 16,600bn VND of foreign selling; MWG and REE stayed near the cap | It buys the scarcity narrative just as the flow reverses | Track room usage and foreign flow monthly; scarcity is only bullish while flow is positive |

Two further patterns are common but harder to evidence from allowed sources, so I keep them out of the table. Rumor-driven penny-stock pumps usually leave no primary disclosure trail, and manipulative "news" around a suspended or delisted name is difficult to date from permitted outlets. An agent should treat any catalyst without a filing, an exchange notice or a dated reporting source as untradeable.

## What the sources agree on

- Vietnamese information arrives through filings first. Exchange CBTT, audited PDFs and regulator decisions lead the English-language and even the Vietnamese press by days.
- The calendar is fixed and public. Audit season, AGM season, index reviews, credit-quota allocations and bond maturities are all scheduled, which makes them automatable.
- Policy announcements move the sector, then differentiation follows. Land Law, PDP8, credit quotas and tariffs all produced a first-day sector move and a slower, company-specific sort.
- Foreign flows and index events are mechanical but stock-specific. Room constraints turn a passive inflow into a narrow set of eligible names, and foreign selling can reopen room and change inclusion odds.
- The 2024-2026 market produced repeated macro shocks, and the index recovered strongly after each one. VN-Index rose 40.8% in 2025 even after a 17% tariff drawdown, which is why stock selection mattered more than the market call.

## Where sources conflict or are thin

- Tariff level and timing are reported inconsistently. Some sources describe the 46% rate as imposed, others as announced and paused; the settlement is reported as 20% for Vietnamese goods and 40% for transshipment. Any model must key on the date of the source, not just the number.
- The credit quota is described both as abolished and as still allocated. The SBV's 2025 language is a roadmap and a 16% system target, not a single clean removal date, and foreign bank branches were treated differently from domestic banks.
- Audit-delay consequences differ by exchange and by security. HNX restricted BGE's trading; other late filers receive reminders or warnings. The agent should read the specific exchange notice rather than assume a uniform penalty.
- Real estate coverage splits between bullish broker notes on the legal reset and cautious rating-agency work on supply and bond maturities. The 2024 rally faded: by mid-August 2024 the stocks were still 10-40% below the start of the year.
- Bond-default statistics use different denominators. The 72.2 trillion VND of 2025 late payments is 5.2% of outstanding debt; VIS's 17% figure refers to the share of 2025 maturities at risk. They are not the same measure and should not be compared directly.
- SCIC divestment is reported as successful, but the auctions were negotiated with strategic buyers and offer limited price discovery. The headline percentage sold says little about the fair value of the remaining float.
- For several families the event is verified but the price reaction is not. Bank quota top-ups, ESOP dilution and power-policy decisions have clean dates and clean mechanics, but no single study isolates the return. Those rows are marked PARTIAL rather than given an invented number.

## Sources

1. DNSE, "Tu lai 394 ty dong thanh lo 766 ty dong: Khi bao cao kiem toan co the bien ky vong thanh cu soc tren san", 2026-03-24. https://www.dnse.com.vn/senses/tin-tuc/tu-lai-394-ty-dong-thanh-lo-766-ty-dong-khi-bao-cao-kiem-toan-co-the-bien-ky-vong-thanh-cu-soc-tren-san-35206286
2. Thanh Nien, "Loc Troi, Truong Thanh loi nhuan boc hoi hang tram ti dong sau kiem toan", 2024-04-02. https://thanhnien.vn/loc-troi-truong-thanh-loi-nhuan-boc-hoi-hang-tram-ti-dong-sau-kiem-toan-185240402091050781.htm
3. HNX, trading-restriction notice for BGE, Decision 661/QD-SGDHN dated 2025-05-23, effective 2025-05-29. https://owa.hnx.vn/ftp/cims/2025/5_W4/000000014998359_Bge.pdf
4. HNX, trading-restriction notice for BGE, Decision 660/QD-SGDHN dated 2026-05-27. https://owa.hnx.vn/ftp/cims/2026/5_W5/000000016412707_Bge_2.pdf
5. Circular 96/2020/TT-BTC, Article 10 on periodic disclosure. https://vanban.org/van-ban/thong-tu-96-2020-tt-btc-cong-bo-thong-tin-thi-truong-chung-khoan/dieu-10
6. Law 56/2024/QH15 amending the Securities Law, consolidated text dated 2024-12-29. https://congbao.cdnchinhphu.vn/CongBaoCP/VanBan/2024/11/43561/53650-1-20241523-152456-2024-qh15.pdf
7. SSC, investor FAQ on private-placement transfer restrictions, accessed 2026-11-27. https://ssc.gov.vn/webcenter/portal/ubck/pages_r/m/oto/kinthcchngkhon?docType=TinBai&mucHienThi=170&selectedPage=42
8. MSB, 2025 annual report, 2026-04-20. https://www.msb.com.vn/msb-website/2026/04/20260420-MSB-CBTT-Bao-cao-thuong-nien-2025.pdf
9. DNSE, "Chu tich SMC dang ky nhan chuyen nhuong 27,4 trieu quyen mua co phieu", November 2026. https://www.dnse.com.vn/senses/tin-tuc/chu-tich-smc-dang-ky-nhan-chuyen-nhuong-274-trieu-quyen-mua-co-phieu-35304081
10. BCCL, "VN Dynamics 2026", 2025-12-29. https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/BCCL_2026_Timkiemnhungcauchuyenthuc29122025102334.pdf
11. VnBusiness, "Dong tien ngoai doi khau vi, room ngoai nhom bluechip buoc vao cuoc tai dinh hinh", 2026-07-20. https://vnbusiness.vn/dong-tien-ngoai-doi-khau-vi-room-ngoai-nhom-bluechip-buoc-vao-cuoc-tai-dinh-hinh.html
12. VDSC, morning note with VNDiamond Q2/2025 changes, 2025-04-03. https://www.vdsc.com.vn/data/api/app/file-storage/aadfa32a-576c-42b1-0c9f-08dd7203e726/B%E1%BA%A3n%20tin%20s%C3%A1ng_20250403.pdf?downloadFrom=ManagementReport-9796
13. DSC, VN30 Q1/2025 review result, 2025-01. https://www.dsc.com.vn/en/bao-cao-phan-tich/bao-cao-etf-ket-qua-chi-so-vn-30-index-q1-2025
14. baochinhphu, "Chung khoan Viet Nam chinh thuc gia nhap ro chi so toan cau FTSE Russell", 2026-09-18. https://baochinhphu.vn/chung-khoan-viet-nam-chinh-thuc-gia-nhap-ro-chi-so-toan-cau-ftse-russell-102260918194839151.htm
15. Vietnambiz, "Them mot ngan hang duoc noi room len 18,4%", 2024-12-13. https://vietnambiz.vn/them-mot-ngan-hang-duoc-noi-room-len-184-2024121311363921.htm
16. DNSE, "Nhung dau an cua nganh ngan hang trong nam 2024", 2024-12-27. https://www.dnse.com.vn/senses/tin-tuc/nhung-dau-an-cua-nganh-ngan-hang-trong-nam-2024-34060709
17. baochinhphu, "Go tran tin dung, giu an toan he thong: Lo trinh cai cach dang dan ro net", 2025-07-08. https://baochinhphu.vn/go-tran-tin-dung-lo-trinh-cai-cach-dang-dan-ro-net-10225070819334774.htm
18. Consolidated land-law text 133/VBHN-VPQH, 2025, recording the 2024-08-01 effective date under Law 43/2024/QH15. https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/9/133-vbhn-vpqh.pdf
19. DNSE, "Co phieu nganh bat dong san dong loat tang boc dau, dieu gi dang dien ra?", 2024-08-16. https://www.dnse.com.vn/senses/tin-tuc/co-phieu-nganh-bat-ong-san-ong-loat-tang-boc-au-ieu-gi-ang-dien-ra-33855882
20. VFS, DXG Q4/2025 and FY2025 update, 2026-04-29. https://static1.vietstock.vn/edocs/20068/VFS_Bao_cao_ngan_doanh_nghiep_DXG_29042026_7r9x.pdf
21. MOIT, "Chinh thuc phe duyet Quy hoach dien VIII dieu chinh", 2025-04-16. https://moit.gov.vn/tin-tuc/phat-trien-nang-luong/chinh-thuc-phe-duyet-quy-hoach-dien-viii-dieu-chinh.html
22. VnExpress, "Vi sao tang gia dien?", 2024-10-11. https://vnexpress.net/vi-sao-tang-gia-dien-4803207.html
23. DNSE, POW trading print, 2025-03-18. https://www.dnse.com.vn/senses/tin-tuc/dong-tien-chay-vao-dot-bien-co-phieu-doanh-nghiep-dien-lon-nhat-san-chung-khoan-viet-nam-co-bien-35007128
24. VnFinance, "Co phieu MWG tiep tuc but pha, dua von hoa The Gioi Di Dong vuot moc 115.000 ty dong", 2025-09-01. https://vnfinance.vn/co-phieu-mwg-tiep-tuc-but-pha-dua-von-hoa-the-gioi-di-dong-vuot-moc-115000-ty-dong-69626.html
25. MWG, 2025 annual report, 2026-04. https://static2.vietstock.vn/data/HOSE/2025/BCTN/VN/MWG_Baocaothuongnien_2025.pdf
26. Tuoi Tre, "Thi truong o to thang 12/2025: Xe lap rap va nhap khau tren da tiep tuc tang doanh so", 2026-01. https://tuoitre.vn/khoahocphothong/thi-truong-o-to-thang-12-2025-xe-lap-rap-va-nhap-khau-tren-da-tiep-tuc-tang-doanh-so-104263742.htm
27. KBSV, DBC 4Q2024 update, 2025-01. https://www.kbsec.com.vn/pic/Service/KBSV_Baocaocapnhat_DBC_4Q2024.pdf
28. SSI Research, HPG update, 2026-02-09. https://cafefnew.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/HPG_2026_02_09_SSIResearch09022026102731.pdf
29. VNDirect, "Thue doi ung Trump 2.0", 2025-04-08. https://www.vndirect.com.vn/Cap-nhat-vi-mo_Thue-doi-ung-Trump-2.0_20250408.pdf
30. VNDirect, industrial-park sector report, 2025-06-20. https://www.vndirect.com.vn/BDS-KCN_BCNganh_20250620.pdf
31. Hoa Tho Textile, shareholder document referring to the 2025-04-09 close of 35,700 VND, 2026-04. https://mobiv2.fireant.vn/News/NewsAttachedFile/1870099
32. SHS, flashnote on the 20% tariff scenario, 2026-11. https://s3-storage.shs.com.vn/shs-website/SHS_Flashnote_Section301_Du_Thua_Cong_Suat_536020a545.pdf
33. HNX, 2025 annual report with VN-Index at 1,784.49, up 40.8%. https://owa.hnx.vn/ftp/cims/2026/4_W3/000000016151381_VI_BaoCaoThuongNien_2025.pdf
34. VnEconomy, "72,2 nghin ty dong trai phieu doanh nghiep cham tra trong nam 2025, chu yeu nhom bat dong san", 2026-01-26. https://vneconomy.vn/722-nghin-ty-dong-trai-phieu-doanh-nghiep-cham-tra-trong-nam-2025-chu-yeu-nhom-bat-dong-san.htm
35. VnEconomy, "Nhieu doanh nghiep bat dong san can tien, khong tra no duoc goc va lai trai phieu cho nha dau tu", 2025-09-18. https://vneconomy.vn/gia-nha-cao-ngat-nhieu-doanh-nghiep-bat-dong-san-van-chat-vat-xoay-tien-tra-no-trai-phieu.htm
36. VIS Rating, corporate bond market review for December 2024, 2025-01. https://visrating.com/nghien-cuu/tai-ve/tong-quan-thi-truong-trai-phieu-doanh-nghiep-thang-12-2024.266
37. Tuoi Tre, "Kinh doanh co lai, nhieu ong lon van hut ke hoach nam", 2026-01-29. https://tuoitre.vn/kinh-doanh-co-lai-nhieu-ong-lon-van-hut-ke-hoach-nam-2026012917465019.htm
38. TVS, 2026 market strategy noting the recovery after 2025-04-09, 2026-02. https://www.tvs.vn/api/files/BCCL_Thi_truong_2026__VN-Index_huong_%C4%91en_muc_tieu_1%2C850_-_1%2C900_vao_cuoi_nam.pdf
