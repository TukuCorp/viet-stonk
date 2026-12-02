# vnbeat_etf_off — Offshore Vietnam passive ETFs and Vietnam index construction

Prepared 2026-11-30 (UTC+7). Companion to `vnbeat-funds.md` and `vnbeat_quant.md`. Scope: foreign-listed passive Vietnam ETFs and the construction rules of Vietnam's main equity indices. Domestic HOSE-listed ETFs (E1VFVN30, FUEVFVND, FUESSVFL, FUEDCMID) belong to `vnbeat_etf_dom` and are referenced here only as replication routes.

## 1. Method and evidence limits

- Field collection ran from issuer documents and index rulebooks only: VanEck factsheet and SEC summary prospectus, DWS/Xtrackers factsheets, Fubon monthly report, Premia factsheet and product page, Global X fund page, Korea Investment (ACE) disclosures, HOSE ground rules (HOSE-Index v4.0, VNINDEX v1.0, VNDiamond v3.0, VNFinLead v1.2), HOSE constituent disclosures for VNDIAMOND and VNFIN LEAD, FTSE Vietnam Index Series Ground Rules v4.0, MarketVector MVVNML Index Guide v1.04.
- About 30 searches. Pages were opened, read and reduced to fields; no page dumps are stored here. Where a rulebook was in Vietnamese, the operative sentence is quoted verbatim and translated beside it.
- Labels: VERIFIED = official or primary document read directly, URL and date given. PARTIAL = the figure comes from an official document but is derived, pre-cap, or read from a second-hand copy. CLAIMED = issuer marketing page only. NOT FOUND = looked for, not located. No number below is estimated except where marked "computed".
- Dates are not synchronised. ETF assets range 10 Sep to 27 Nov 2026; index statistics are 30 Sep 2026; fund returns are 30 Sep or 31 Oct 2026. The AUM column is not a same-day league table, and differences of a few percent between funds are as likely to be dates as flows.
- FX used only to restate issuer local-currency figures: USD/TWD 33.015 and USD/HKD 7.78 (Bank of Taiwan, 29 Nov 2026); USD/KRW 1,337.9 (Korean Ministry of Economy and Finance, 27 Nov 2026). Conversions are arithmetic, not issuer-disclosed USD amounts.
- Returns marked "computed" are my subtraction of a reported fund return from a reported index return, not an issuer-published tracking difference.

## 2. Offshore Vietnam passive ETFs

| # | Ticker / listing | Issuer | Benchmark | Replication | AUM (USD m, as-of) | TER (per yr) | USD returns: YTD / 1Y / 3Y / 5Y (as-of) | TD or prem-disc | Label | Src |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | VNM, NYSE Arca | VanEck | MarketVector Vietnam Local (MVVNMLTR) | Physical, full | 469.5 (31 Oct 2026) | 0.66% net (0.50 mgmt + 0.16 other; cap 0.76% to 1 May 2027) | -10.82 / -4.04 / +15.13 ann / -2.53 ann, NAV (31 Oct 2026) | TD about -0.55 YTD and -0.84 1Y vs index (computed); premium/discount NOT FOUND | VERIFIED | 1, 2, 3 |
| 2 | XFVT / XVT, Xetra-LSE-SIX-SGX (also 3087 HK) | DWS Xtrackers | STOXX Vietnam Total Market Liquid (since 14 Oct 2025; was FTSE Vietnam) | Synthetic swap | 357.4 (30 Sep 2026) | 0.85% all-in | NOT FOUND (factsheet carries no return table; NAV 40.18 vs 42.04 on 29 May 2026 = -4.4%, computed) | Swap-based, no TD disclosed; NAV vs index NOT FOUND | VERIFIED | 6, 7, 8 |
| 3 | 00885.TW, TWSE | Fubon | FTSE Vietnam 30 | Physical, full | 322 (NTD 10,635m at 33.015, 30 Sep 2026) | 1.22% (0.99 manager + 0.23 custody, before other costs) | -1.26 / +10.30 / +43.81 cum / n-a (TWD NAV, 30 Sep 2026; inception 30 Mar 2021) | TD NOT FOUND; no premium/discount series located | VERIFIED | 9 |
| 4 | 245710.KS, KRX | Korea Investment Management (ACE) | VN30 Price Return | Synthetic swap (TRS) | 201 (KRW 269.1bn at 1,337.9, 10 Sep 2026) | 0.70% | NOT FOUND | Synthetic; deviation rate published by KRX, figure NOT FOUND | PARTIAL | 11, 12, 13 |
| 5 | 2804.HK / 9804.HK, HKEX | Premia Partners | S&P Vietnam Core NTR (since 2 May 2024; was MSCI Vietnam) | Physical, full | 5 (30 Sep 2026) | 0.70% management (ongoing charge NOT FOUND) | -3.0 / +10.4 / n-a / n-a (30 Sep 2026); 2024 -8.2%, 2025 +73.2% | 1Y tracking difference -0.80% | VERIFIED | 14, 15 |
| 6 | VNAM, NYSE Arca | Global X | MSCI Vietnam Select 25-50 | Physical, full | 32.6 (27 Nov 2026) | 0.51% | YTD NOT FOUND / +7.61 / +19.75 ann / n-a, NAV (31 Oct 2026); since inception (Dec 2021) -0.64 ann | TD -0.83 1Y (computed vs index +8.44); premium +0.04%, 30-day median bid-ask 0.75% | VERIFIED | 16 |

Top holdings and the Vingroup count:

- **VNM**: VIC 8.28%, VHM 7.43%, MSN 6.31%; top 10 = 53.66% of assets. Vingroup family (VIC + VHM + VPL 3.09%) = **18.80%**. VERIFIED (1).
- **XFVT**: top constituents listed as Vingroup, Hoa Phat, SHB, FPT, STB, Vinhomes, SSI, VIX, Masan, Vietcap; weights not published in the factsheet. PARTIAL (6).
- **00885**: VHM 9.90%, VIC 9.75%, HPG 7.54%, VPB 6.35%, FPT 5.23%. Vingroup family = **19.65%**. VERIFIED (9).
- **245710**: no Vietnamese equities at all. The three largest positions are swap contracts: Meritz 31.5%, Korea Investment 19.1%, Samsung Securities 17.4%. Vingroup exposure is inside the VN30 total-return swap, not in the fund's name. VERIFIED (12).
- **2804**: VIC 15.54%, VHM 12.58%, HPG 8.24%, MSN 5.17%, SSI 4.53%; top 10 = 64.03%. Vingroup family = **28.12%**. VERIFIED for weights (15, issuer page data 12 Nov 2026); fund size and fee from factsheet (14).
- **VNAM**: VIC **26.61%**, HPG 5.60%, MSN 3.35%. No single-stock cap bites: the MSCI Select screen sets size and liquidity, not weight. Vingroup family above 26.61% (VHM weight not captured). VERIFIED (16).

Three details worth flagging. First, the Xtrackers product is no longer a FTSE tracker: "On 14.10.2025 the ETF changed its underlying benchmark to track the STOXX Vietnam Total Market Liquid Index and subsequently changed its name to Vietnam Swap UCITS ETF. Prior to the change the ETF tracked the FTSE VIETNAM INDEX" (6). That sentence removes the last large offshore vehicle from the FTSE Vietnam Index. Second, both synthetic funds (XFVT, 245710) are the only routes here that are structurally indifferent to foreign room, because they hold total-return swaps rather than shares. Third, VNM's factsheet prints "Exchange CBOE" while the fund trades on NYSE Arca; the exchange field is PARTIAL, the rest of the row is VERIFIED.

Delisting check, done explicitly for the two names most often assumed dead. **VNAM is live**: Global X's page carries holdings as of 27 Nov 2026, NAV of 23.15 and net assets of 32.64m (16). **Premia is live**: factsheet dated 30 Sep 2026, and the distributor quoted a 27 Nov 2026 price of HKD 89 with 49 holdings (14, 15). Both are sub-scale rather than wound up, which is a different risk: Premia at 5m is a closure candidate, and closure risk is not priced into a 0.70% fee.

## 3. Vietnam equity index methodology and structural quirks

| # | Index | Provider | Constituents | Weighting | Caps | Review | FOL rule | Top-1 / top-5 (as-of) | Label | Src |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | VN-Index | HOSE | all HOSE listings (about 400; screened sibling VNAllshare held 315 at 30 Sep 2026) | **Full** market cap, free float not applied | **None** - neither free float nor weight cap | none; membership changes only on listing or delisting | no FOL screen; foreign room does not affect weights | VIC about 18-19% (26 May 2026); top-5 NOT FOUND | VERIFIED (rule), PARTIAL (count, weights) | 18, 22, 27 |
| 2 | VN30 | HOSE | 30 | Free-float market cap | 10% single, 15% related group, 40% same sector | constituents 3rd Wed Jan and Jul; float/shares quarterly; effective 1st Mon Feb/May/Aug/Nov | no FOL screen | VIC 22.79% and top-10 69.71% of free-float mcap, pre-cap (30 Sep 2026); capped weight 10% | VERIFIED | 17, 23 |
| 3 | VN Diamond | HOSE | 17 (Oct 2026 basket), minimum 10 | Free-float mcap with FOL weight and liquidity weight | 15% single, 40% sector | 3rd Mon Apr and Oct; effective 1st Mon May/Nov | new entrants need FOL at least 95%; incumbents at least 65% | FPT weight limit 25%, banks 12.40%, MWG 30.54%; actual top-1 about 15.1% (CLAIMED); top-5 NOT FOUND | VERIFIED (rules, basket), PARTIAL (weights) | 19, 20, 30 |
| 4 | VNFIN Lead | HOSE | 24 (Jul 2026) | Free-float mcap times liquidity weight | 15% single; no sector cap because the universe is 100% banks and brokers | quarterly, 3rd Mon Jan/Apr/Jul/Oct | no FOL screen | top-1 NOT FOUND; every constituent financial | VERIFIED (cap, basket), NOT FOUND (weights) | 21, 22 |
| 5 | VN100 | HOSE | 100 (VN30 + VNMidcap) | Free-float market cap | 10% single | semi-annual, same calendar as VN30 | no FOL screen | VIC 17.98%, top-10 54.99%, pre-cap (30 Sep 2026) | VERIFIED | 17, 23 |
| 6 | VNMidcap | HOSE | 70 | Free-float market cap | 10% single | semi-annual | no FOL screen | top-1 5.97%, top-10 39.07% (30 Sep 2026) | VERIFIED | 17, 23 |
| 7 | FTSE Vietnam Index | FTSE Russell | about 33 at 29 May 2026; not fixed, minimum 10 | Free-float mcap, FOL-adjusted | 15% single at review | quarterly check (Mar, Jun, Sep, Dec); liquidity screened semi-annually Mar and Sep | **excludes any stock with foreign room of 2% or less**; if room runs out the index keeps 10 names regardless | largest 13.12% (29 May 2026, PARTIAL); top-5 NOT FOUND | VERIFIED (rules), PARTIAL (count, weight) | 24, 25, 26 |
| 8 | MarketVector Vietnam Local | MarketVector (MVIS) | 61 in VNM's portfolio at 31 Oct 2026; index minimum 25 | Float mcap with tiered caps | 8% (largest two), 7%, 6.5%, 6%, 5.5%, 5%, 4.5% for 8th and beyond; **no related-group cap** | quarterly | no FOL screen; uses local share prices | VIC 8.30% (index factsheet); top-5 about 33% via VNM holdings (PARTIAL) | VERIFIED (guide), PARTIAL (weights) | 4, 5, 1 |

The rule text behind the two extremes. VN-Index, VNINDEX rules v1.0, effective 29 Sep 2026: "Chỉ số VNINDEX là chỉ số tổng hợp (composite index) thể hiện biến động giá của tất cả cổ phiếu niêm yết và giao dịch trên HOSE" and "Chỉ số giá VNINDEX được tính toán dựa trên giá trị vốn hóa thị trường không điều chỉnh tỷ lệ free-float và không áp dụng giới hạn tỷ trọng vốn hóa" - that is, a composite of every listing, weighted by unadjusted market cap, with no weight limit; articles 3.2 and 3.3 then state free-float "không áp dụng" and the weight limit "không áp dụng" (18). VN30, HOSE-Index v4.0: "10% for single stocks, 15% for related stocks, 40% for stocks in the same sector" (17). FTSE Vietnam Index, Ground Rules v4.0: "A security that has a foreign ownership availability of 2% or less will be ineligible for inclusion in the FTSE Vietnam Index" (24). VN Diamond v3.0: first-time constituents need "a minimum FOL of 95%", incumbents "a minimum FOL of 65%" (19).

Two nuances that matter more than the headline caps. The HOSE-Index family contains a screened all-share index, VNAllshare, which *is* capped at 10% and held 315 names with top-1 17.19% and top-10 52.57% at 30 Sep 2026 (23). The VN-Index is therefore the only uncapped benchmark in the set, and the gap between the two is exactly the VIC effect. Separately, HOSE's factsheet prints VN30's largest company at 22.79% and VN100's at 17.98%: those are shares of free-float market cap before the cap factor, not index weights. Reading them as index weights would wrongly suggest VN30 has no cap.

## 4. Index structural ranking (rubric /15)

Scores follow the brief's rubric. Where a criterion had no primary or independent evidence in this pass, it is capped at 1 and marked.

| Rank | Index | Concentration /3 | FOL-full inclusion /3 | Breadth /3 | Turnover /3 | Cost /3 | Total /15 |
|---|---|---|---|---|---|---|---|
| 1 | VN30 | 3 | 2 | 2 | 2 | 3 | **12** |
| 2 | MarketVector Vietnam Local | 2 | 2 | 2 | 1 | 3 | **10** |
| 3 | VNMidcap | 2 | 2 | 3 | 2 | 1 | **10** |
| 4 | VN100 | 2 | 2 | 3 | 2 | 0 | **9** |
| 5 | VN Diamond | 1 | 3 | 1 | 2 | 1 | **8** |
| 6 | VN-Index | 0 | 2 | 3 | 3 | 0 | **8** |
| 7 | VNFIN Lead | 1 | 2 | 1 | 1 | 1 | **6** |
| 8 | FTSE Vietnam Index | 1 | 0 | 2 | 1 | 0 | **4** |

Why the marks fall where they do:

- **Concentration.** VN30 is the only index with a 10% single cap *and* a 15% related-group cap, so it earns 3. VN100 and VNMidcap have the 10% single cap but no group cap, so 2. MVVNML has the hardest single cap in the set (8%, tiered down) but no group cap, and the Vingroup complex still ran 18.8% in VNM, so 2. VN Diamond (15%), VNFIN Lead (15% but 100% financials) and FTSE Vietnam (15%) score 1. VN-Index is uncapped: 0.
- **FOL-full inclusion.** Diamond is the only index built to hold foreign-room-exhausted names and it carries FPT, MWG and PNJ at 25%, 30.5% and uncapped weight limits: 3. VN-Index, VN30, VN100, VNMidcap and VNFIN Lead include such names with no penalty: 2 each. FTSE Vietnam Index screens them out at 2% remaining room: 0.
- **Breadth.** VN-Index (about 400), VN100 (100) and VNMidcap (70) score 3. VN30 (30), FTSE Vietnam (about 33) and MVVNML (61) score 2. Diamond (17) and VNFIN Lead (24) score 1.
- **Turnover and front-running.** VN-Index has no rebalancing cycle, only listing and delisting events: 3. Semi-annual reviews with quarterly float updates (VN30, VN100, VNMidcap, Diamond) score 2. Quarterly reviews (VNFIN Lead, FTSE Vietnam, MVVNML) score 1.
- **Cost.** VNAM at 0.51% gives MVVNML a 3; ACE at 0.70% gives VN30 a 3. Diamond, VNFIN Lead and VNMidcap each have a domestic ETF but no TER verified inside this brief's evidence set, so they are capped at 1. VN-Index and VN100 have no tracker at all: 0. FTSE Vietnam Index has none left since the Xtrackers switch: 0.
- **Tie-breaks.** MVVNML and VNMidcap tie at 10 on concentration (2-2) and FOL (2-2); MVVNML ranks higher on cost, 3 versus 1. Diamond and VN-Index tie at 8; Diamond wins on concentration, 1 versus 0.

## 5. Where low-cost passive wins, and where an agentic system beats it

- Passive wins on the default large-cap exposure. VN30 is the cleanest building block in the set: 30 names, a real group cap, and a 0.70% synthetic route that ignores foreign room. If the mandate is "own Vietnam large caps, rebalance rarely", nothing here is cheaper or simpler.
- Passive does not deliver the index. VNM, the longest-running broad physical route at 0.66%, returned -2.53% annualised over five years to 31 Oct 2026 while the VN-Index compounded 5.68% a year to 30 Sep 2026. The gap is the 8% cap plus the index not holding what the market actually did.
- The cap is the alpha opening. VN-Index lets VIC run to about 18-19%; VN30 cuts it to 10%; MVVNML to 8%; VNAM holds 26.6% only because its screen does not cap. Any capped ETF structurally sells the winner the agent can keep.
- Foreign room is the other opening, and it is priced. Offshore physical funds cannot buy FOL-full names at the on-exchange price; Diamond exists because domestic investors can. An agent trading from a domestic account can own FPT, MWG and PNJ at local prices while an offshore buyer pays the Diamond premium or takes the FTSE exclusion.
- Cost sets the bar for anything active. TERs run 0.51% to 1.22% and VNAM's 30-day median bid-ask is 0.75%, more than the annual fee. A daily-rebalanced book in large caps is fighting a 1-2% annual hurdle before it earns anything; the same book in VNMidcap, down 25.04% over one year while VN30 rose 2.34% (30 Sep 2026), has room to differ.

## 6. What the sources agree on

- The VN-Index is the outlier: every other Vietnam benchmark reviewed is free-float weighted and capped, and the VN-Index is explicitly neither (18, 17, 23).
- Foreign room, not market cap, decides who can own Vietnam: FTSE excludes at 2% remaining room (24), Diamond requires 95% utilisation to enter and 65% to stay (19), and the OECD Capital Market Review of Viet Nam 2026 puts more than 80% of HOSE market capitalisation under some foreign ownership restriction (29).
- Vingroup concentration is the single largest structural fact in the market: 18-19% of VN-Index, 22.8% of the VN30 basket, 26.6% of VNAM, 28.1% of Premia, 18.8% of VNM.
- The two synthetic funds are the only structures indifferent to foreign room, and both are disclosed as swap-based in their own documents (6, 12).
- Cost has converged on 0.5-0.85% for the large, live products (VNAM 0.51, VNM 0.66, ACE 0.70, Premia 0.70, XFVT 0.85), with Fubon at 1.22% the clear outlier.

## 7. Where sources conflict or are thin

- **VN30's reported concentration.** HOSE's factsheet prints the largest company at 22.79% of free-float market cap (23) while the rulebook imposes a 10% single cap (17). Both are right about different quantities, but no HOSE document publishes the post-cap weight, so a reader comparing the two numbers will think the cap is broken.
- **VN-Index constituent count.** The rules define membership but publish no count; 315 is VNAllshare's screened figure, and the listing count is about 400 on press and broker sources. Labelled PARTIAL.
- **ACE assets.** Fund aggregators disagree: KRW 269.1bn at 10 Sep 2026 (12) against KRW 364.9bn at 15 Sep 2026 from a second aggregator. A 35% jump in five days is implausible without a creation event I could not find. The lower figure is used and labelled PARTIAL.
- **FTSE Vietnam Index statistics.** The current factsheet sits behind FTSE's portal; the 29 May 2026 copy shows two constituent counts (57 and 33) and two largest-constituent weights (13.12% and 18.45%) without a legible column header. I use 33 and 13.12% for the FTSE Vietnam Index and flag both as PARTIAL.
- **Xtrackers returns.** The factsheet points to an online history rather than printing returns; the only third-party table found mixed share-class currencies. YTD/1Y/3Y/5Y are NOT FOUND rather than guessed.
- **VN Diamond and VNFIN Lead weights.** HOSE publishes share counts, free float and weight *limits* per constituent, not the resulting index weights. Diamond's actual top-1 (about 15.1%) is CLAIMED from a dated sector note, not from HOSE.
- **Fubon returns are in TWD.** The fund's USD return depends on the TWD/USD path; the monthly report gives TWD NAV only, so the row is not directly comparable with the USD rows.
- **Premia's fee.** 0.70% is the management fee; the ongoing charge including other expenses is NOT FOUND, and at 5m of assets fixed costs can dominate the headline number.

## 8. Sources

1. VanEck, VNM fact sheet, data as of 31 Oct 2026. https://www.vaneck.com/us/en/investments/vietnam-etf-vnm-fact-sheet.pdf (read 30 Nov 2026)
2. VanEck, VNM overview page, fee cap 0.76% to 1 May 2027. https://www.vaneck.com/us/en/investments/vietnam-etf-vnm/overview (read 30 Nov 2026)
3. VanEck Vietnam ETF summary prospectus, 1 May 2026. https://www.sec.gov/Archives/edgar/data/1137360/000113736026000473/vaneckvietnametfvnmsumpro-.htm
4. MarketVector, Vietnam Local Index page (8% cap, quarterly review). https://prod.marketvector.com/indexes/country/marketvector-vietnam-local (read 30 Nov 2026)
5. MarketVector, Vietnam Local Index Guide v1.04, Feb 2026. https://marketvector-files.s3.eu-central-1.amazonaws.com/prod/index-guide/MVVNML_Index_Guide.pdf
6. DWS Xtrackers, Vietnam Swap UCITS ETF 1C fact sheet, 30 Sep 2026. https://etf.dws.com/en-gb/AssetDownload/Index/4522e0b6-758b-4525-8bf0-e5ff7a56e132/Factsheet.pdf
7. DWS Xtrackers, fact sheet, 29 May 2026, carrying the 14 Oct 2025 benchmark-change note. https://etf.dws.com/download/asset/3a079437-fa56-49bf-a124-b75288698e5b
8. DWS, Hong Kong product finder, 3087 ongoing charges 0.85%, AuM HKD 2.61bn. https://etf.deutsche-am.com/en-hk/product-finder/ (read 30 Nov 2026)
9. Fubon Asset Management, Fubon FTSE Vietnam ETF monthly report, data 30 Sep 2026. https://sfiles.cnyes.cool/funds/files/prod/0P0001LX95/monthlyReport.pdf
10. Korea Exchange KIND, ACE VietnamVN30(Synth) disclosure, ISIN KR7245710009. https://kind.krx.co.kr/disclosure/etfisudetail.do?method=searchEtfIsuSummary&strIsurCd=24571 (read 30 Nov 2026)
11. FundDoctor, ACE VietnamVN30 synthetic fund profile, 30 Sep 2026. https://www.funddoctor.co.kr/afn/fund/fprofile2.jsp?fund_cd=K55101BE0852
12. FunETF, ACE VietnamVN30(Synth) page, total fee 0.70%, net assets KRW 269.1bn at 10 Sep 2026, swap counterparties. https://www.funetf.co.kr/product/etf/view/KR7245710009 (read 30 Nov 2026)
13. k-etf, ACE VietnamVN30(Synth), issuer and index description. https://www.k-etf.com/en/etf/245710 (read 30 Nov 2026)
14. Premia Partners, Premia Vietnam ETF fact sheet, 30 Sep 2026. https://etfprod.premia-partners.com/pdf/factsheet/factsheet_2804_en.pdf
15. MPF.hk, Premia Vietnam ETF page, holdings and tracking difference, data 12 Nov 2026. https://mpf.hk/en/etf/2804-hk/ (read 30 Nov 2026)
16. Global X, MSCI Vietnam ETF VNAM fund page, as of 27 Nov 2026. https://www.globalxetfs.com/funds/vnam
17. HOSE, Ground Rules for Management of the HOSE-Index Series, version 4.0, Decision 747/QD-SGDHCM of 30 Dec 2024. https://staticfile.hsx.vn/Uploads/LocalFiles/ef15ff11e799483abd11677ad0443887/20250114_20241230_QD%20747%20HOSE%20Index%20Ground%20Rules.pdf
18. HOSE, VNINDEX Index Rules v1.0, Decision 737/QD-SGDHCM of 29 Sep 2026. https://staticfile.hsx.vn/Uploads/UploadDocuments/2500742/20260929_QD737_SGDHCM_QTCS%20VNINDEX.pdf
19. HOSE, Vietnam Diamond Index Ground Rules v3.0, Decision 502/QD-SGDHCM of 30 Aug 2024. https://staticfile.hsx.vn/Uploads/LocalFiles/876e0ebdffcc4470ac179c351ae2c450/20240925_Ground%20rules%20for%20management%20of%20the%20Vietnam%20Diamond%20Index%20%28VNDiamond%203.0%29.pdf
20. HOSE, VNDIAMOND constituent list, period Oct 2026, effective 16 Nov 2026. https://staticfile.hsx.vn/Uploads/UploadDocuments/2510736/1.%2020261102%20VNDIAMOND%20ky%2010.2026.pdf
21. HOSE, VNFIN LEAD constituent list, period Jul 2026. https://staticfile.hsx.vn/Uploads/UploadDocuments/2480805/2.%20CBTT%20-%20Danh%20sach%20thanh%20phan%20VNFIN%20LEAD%20thang%207.2026.pdf
22. HOSE, VNFinLead index rules v1.2, Decision 802 of 28 Oct 2022 (15% weight threshold; quarterly Jan/Apr/Jul/Oct). https://staticfile.hsx.vn/Uploads/LocalFiles/da263aa9794148e6af2f8457666cb2f1/20221028_20221028%20QD%20802%20-%20Quy%20tac%20chi%20so%20VNFinLead%20ver%201.2.pdf
23. HOSE, HOSE-Index form factsheet, data 30 Sep 2026 (VN30, VNAllshare, VN100, VNMidcap concentration and returns). https://static2.vietstock.vn/vietstock/2026/10/16/form_factsheet_mcindices_vn_t10_2026.pdf
24. FTSE Russell, FTSE Vietnam Index Series Ground Rules v4.0, Aug 2026. https://www.lseg.com/content/dam/ftse-russell/en_us/documents/ground-rules/ftse-vietnam-index-series-ground-rules.pdf
25. LSEG, FTSE Vietnam index series definitions (All-Share, FOL-adjusted, Vietnam 30, Vietnam Index). https://www.lseg.com/en/ftse-russell/indices/vietnam (read 30 Nov 2026)
26. FTSE Russell, FTSE Vietnam Index Series factsheet, data as at 29 May 2026 (copy). https://www.scribd.com/document/1074952851/FVTT-20260529
27. Vietcap, Mid-year Strategy 2026, market data as of 26 May 2026 (VIC about 18-19% of VN-Index capitalisation). https://cafef1.mediacdn.vn/Images/Uploaded/DuLieuDownload/PhanTichBaoCao/BAOCAOCHIENLUOC_20260620122713_6fb67bae92f64e4bb8adde35.pdf
28. IMF, Dissemination Standards Bulletin Board, Vietnam securities statistics metadata (VN-Index definition). https://dsbb.imf.org/e-gdds/dqaf-base/country/VNM/category/SPI00 (read 30 Nov 2026)
29. OECD, Capital Market Review of Viet Nam 2026, assessment chapter (foreign ownership limits, over 80% of HOSE capitalisation restricted). https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html
30. etf.com.vn, Vietnam ETF concentration note, 27 Oct 2026 (VN Diamond-track ETF dispersion; FPT about 15.1% of Diamond baskets). https://www.etf.com.vn/en/bai-viet/vietnam-etf-holdings-concentration-fpt-bank-weighting-october-2026
31. Bank of Taiwan, foreign exchange rate board, 29 Nov 2026. https://rate.bot.com.tw/xrt?Lang=en-us
32. Korean Ministry of Economy and Finance, KRW/USD closing rate 1,337.9, 27 Nov 2026. https://english.mofe.go.kr/?boardCd=N0001&division=010

---

Row count: 6 ETF rows plus 8 index rows = 14 data rows.

