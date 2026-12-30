# Domestic HOSE-listed Vietnam Equity ETFs - fees, returns, tracking, liquidity, holdings

**Scope:** 12 ETFs listed on HOSE that track a Vietnam equity index. **As-of:** 31 October 2026 for AMC net-asset data; 27-28 November 2026 for live HOSE/VCI trading data. **Prepared:** 30 November 2026 (UTC+7). Off-shore ETFs (VNM, XFVT, Fubon 00885, ACE VN30), active open-end funds and broker APIs belong to the companion briefs.

## 1. Method and evidence limits

Every number below comes from a machine-extracted AMC document, an official HOSE filing, or a dated market-data page.

| Label | Meaning in this file |
| --- | --- |
| VERIFIED | Read directly in an AMC monthly report, factsheet or official document, with URL and date |
| PARTIAL | Read in a document that is dated, or complete for only some fields |
| CLAIMED | Issuer marketing or aggregator page with no dated primary document behind the cell |
| NOT FOUND | Searched, and not published in any accessible text source (written n/f in tables) |

Extraction: PDFs were downloaded and their tables rebuilt from text coordinates (PyMuPDF); where an AMC filed an image-only scan, pages were rendered at 300 dpi and OCR'd with the Windows OCR engine, and OCR digits were cross-checked against a second source before use. Price, session volume and bid-ask come from etf.com.vn, which republishes HOSE/VCI session data. **ADTV here is the median of the last 10 sessions to 27/11/2026**, computed as session volume x price by this analysis - it is not an issuer metric, and it is a short window that includes creation-related block prints.

Two limits shape the table. First, only Dragon Capital prints a total expense ratio; every other issuer publishes a management fee, so TER is kept separate and marked NOT FOUND rather than silently replaced by the fee. Second, MAFM and KIM (and IPAAM) file their October 2026 monthly report as an image-only scan that carries no NAV-return table, so their YTD and 1Y cells are NOT FOUND instead of estimated from price moves.

FX: VND 25,800 per USD where the issuer did not print its own USD figure. Index return comparisons in section 5 use the VinaCapital factsheet's own VN-Index row (31/10/2026) so both sides of the comparison come from the same document.

## 2. Domestic Vietnam ETF master table

| Ticker | Full name | AMC | Benchmark | Inception | AUM (VND bn / USD m, as-of) | Mgmt fee | TER | YTD 2026 | 1Y | 3Y | 5Y | Returns as-of | TE / TD | ADTV median 10d (bn VND) | Bid-ask | Top-3 holdings (weight) | Concentration note | Label | Src |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E1VFVN30 | DCVFMVN30 ETF | DCVFM (Dragon Capital) | VN30 Total Return | 18/09/2014 | 5,769.4 / 223.6 (31/10/26) | 0.65% | 0.81% | -7.3% | -0.2% | n/f | n/f | 31/10/2026 | TD 0.25% | 23.1 | 0.03% | VIC 11.4%, HPG 9.3%, FPT 7.4% | Top-3 28.1%; banks 37.0%; diversified conglomerates 16.8% (VIC 11.4 plus MSN 5.3) | VERIFIED | S1 |
| FUESSV30 | SSIAM VN30 ETF | SSIAM | VN30 | 22/06/2020 | 249.35 / 9.73 (31/10/26) | 0.55% | n/f | -7.82% | n/f | n/f | n/f | 31/10/2026 | n/f | 0.20 | 2.83% | FPT 12.4%, TCB 9.2%, ACB 8.6% (index basket) | Financials 39.2%; real estate 17.6% | VERIFIED | S3 |
| FUEMAV30 | MAFM VN30 ETF | Mirae Asset (MAFM) | VN30 | 2020 (fund licence 29/10/2020) | 514 / 19.9 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.04 | 0.74% | FPT 12.4%, TCB 9.2%, ACB 8.6% | Same VN30 basket | PARTIAL | S5, S14 |
| FUEKIV30 | KIM Growth VN30 ETF | KIM Vietnam | VN30 | listed 24/12/2021 | 2,333 / 90.4 (30/10/26) | 0.55% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.03 | 2.55% | FPT 12.4%, TCB 9.2%, ACB 8.6% | Same VN30 basket | PARTIAL | S5, S16 |
| FUEVFVND | DCVFMVN Diamond ETF | DCVFM | VN Diamond | 2020 | 10,229.9 / 396.5 (31/10/26) | 0.80% | 1.05% | -18.0% | -19.5% | n/f | n/f | 31/10/2026 | TD 0.76% | 15.7 (mean 89.2) | 0.37% | MWG 15.6%, FPT 14.0%, GMD 10.9% | Top-3 40.5%; banks 43.8%; retail 18.9%; 5 of 18 stocks at 90%+ of FOL, 38.5% of NAV | VERIFIED | S2 |
| FUEMAVND | MAFM VNDIAMOND ETF | MAFM | Vietnam Diamond | n/f | 182 / 7.1 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.02 | 0.48% | FPT 15.1%, PNJ 12.8%, MWG 12.4% (index basket) | FOL-heavy Diamond basket | PARTIAL | S5, S15 |
| FUESSVFL | SSIAM VNFIN LEAD ETF | SSIAM | VNFIN Lead | 24/02/2020 | 591.14 / 22.79 (31/10/26) | 0.65% | n/f | -8.65% | n/f | n/f | n/f | 31/10/2026 | n/f | 0.33 | 1.48% | TCB 14.8%, ACB 14.2%, MBB 13.6% (index basket) | Commercial banks 78.4%; securities 14.9%; 24 holdings | VERIFIED | S3 |
| FUEKIVFS | KIM Growth VNFINSELECT ETF | KIM Vietnam | VNFIN Select | n/f | 167 / 6.5 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.00 | n/a | TCB, ACB, MBB (FinLead basket) | Single-sector bank basket | PARTIAL | S5, S17 |
| FUEDCMID | DCVFMVN Mid Cap ETF | DCVFM | VN Midcap | 23/08/2022 | 268.7 / 10.4 (issuer page, Nov-26) | 0.80% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.07 | n/f | MSB 6.0%, GMD 5.1%, VIX 5.1% (30/09/26) | Top-10 38.8%; 70 holdings; cash 2.3% | PARTIAL | S7 |
| FUEVN100 | VinaCapital VN100 ETF | VinaCapital | VN100 | 16/06/2020 | 682.8 / 26.5 (31/10/26) | 0.67% | n/f | -7.3% | -1.1% | +77.7% cum. | +25.2% cum. | 31/10/2026 | TE 0.52% | 1.01 | 0.04% | VIC 11.8%, VHM 5.9%, VPB 4.9% | Banks 42.9%; real estate 22.1%; 70 holdings | VERIFIED | S4 |
| FUEIP100 | IPAAM VN100 ETF | IPA Partner (IPAAM) | VN100 | 14/09/2021 | 61 / 2.4 (28/11/26) | n/f | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.00 | 5.15% | n/f | 69 holdings (Apr-26 factsheet); trading halted 11-19/11/2026 | PARTIAL | S6, S8 |
| FUESSV50 | SSIAM VNX50 ETF | SSIAM | VNX50 | 10/12/2014 (HOSE list 24/10/2017) | 192.50 / 7.41 (30/09/26) | 0.65% | n/f | -7.35% | n/f | n/f | n/f | 30/09/2026 | n/f | 0.06 | 0.23% | n/f (50 holdings) | Financials 51.8%; real estate 22.4% | PARTIAL | S3 |

Reading the columns: 3Y and 5Y are only shown where an issuer publishes them, so the two VinaCapital-style columns are **cumulative**, while the Dragon and SSIAM monthly reports stop at 12 months - their 3Y/5Y cells are n/f rather than back-solved. ADTV is this analysis' median over the last 10 sessions (27/11/2026), not the issuer's figure. Top-3 weights for the four plain VN30 trackers and the two Diamond trackers are the **index basket** weights published by etf.com.vn on 30/10/2026, because those managers do not reprint holdings each month; they are labelled as basket weights rather than fund holdings.

### 2a. Evidence behind each row

| Ticker | Exact snippet from the source | Document and date | Src |
| --- | --- | --- | --- |
| E1VFVN30 | Phí QLQ / Tỷ lệ tổng chi phí 0,65% / 0,81% ... Mức sai lệch so với chỉ số 0,25% ... Tổng NAV 5.769,4 tỷ VNĐ (223,6 triệu USD) | DCVFM monthly fund report, Oct-2026 (dated 20/11/2026) | S1 |
| FUEVFVND | Phí QLQ / Tỷ lệ tổng chi phí 0,80% / 1,05% ... Mức sai lệch so với chỉ số 0,76% ... 5 trong số 18 cổ phiếu (chiếm 38,5% danh mục quỹ) đã đạt hoặc vượt 90% FOL | DCVFM monthly fund report, Oct-2026 | S2 |
| FUESSV30 | FUND SIZE VND 249.35 billion (~USD 9.73 million) ... MANAGEMENT FEE 0.55% ... AUTHORIZED PARTICIPANTS SSI, MAS, BSC, VIETCAP, BVSC, KIS | SSIAM ETF monthly report, Oct-2026 | S3 |
| FUESSVFL | FUND SIZE VND 591.14 billion (~USD 22.79 million) ... MANAGEMENT FEE 0.65% ... Commercial Bank 78.39% | SSIAM ETF monthly report, Oct-2026 | S3 |
| FUESSV50 | FUND SIZE VND 192.50 billion (~USD 7.41 million) ... MANAGEMENT FEE 0.65% ... Financials 51.76% | SSIAM ETF monthly report (VNX50 page dated 30/09/2026) | S3 |
| FUEVN100 | Tracking error (%) 0.52 ... Management fee 0.67% per annum ... Net assets (VND billion) 682.8 ... One creation unit = 100,000 fund certificates | VinaCapital VN100 factsheet, Oct-2026 | S4 |
| FUEMAV30 | Tổng tài sản tại 31/10/2026 ... Quỹ ETF MAFM VN30 ... FUEMAV30 | MAFM Oct-2026 report (scan, OCR: total assets VND 521,459,818,810) | S14 |
| FUEMAVND | FUEMAVND: Báo cáo hoạt động đầu tư tháng 10/2026 (filed 06/11/2026) | MAFM Oct-2026 report (image-only, no return table) | S15 |
| FUEKIV30 | KIM Growth VN30 FUEKIV30 ... VN30 Index | KIM ETF page and Oct-2026 report (image-only) | S16 |
| FUEKIVFS | KIM Growth VNFINSELECT FUEKIVFS ... VN30 Index basket | KIM ETF page and Oct-2026 report | S17 |
| FUEDCMID | Quy mô quỹ 268,7 tỷ đồng ... Phí quản lý 0,80%/năm ... MSB (6,0%), GMD (5,1%), VIX (5,1%) tại 30/09/2026 | DragonX FUEDCMID product page | S7 |
| FUEIP100 | General information: Quỹ ETF IPA PARTNER VN100, VN100 Index, 14/09/2021 ... trading temporarily halted 11.11.2026-19.11.2026 | IPAAM fund page and HOSE filing | S6, S8 |

## 3. HOSE ETF cost, tax and FOL rules

| Rule | What applies to a domestic HOSE-listed ETF | Label | Src |
| --- | --- | --- | --- |
| Retail brokerage commission | 0.03% of order value on DragonX (issuer-run broker, promotional). Standard broker schedules are 0.15-0.35% per side; those fee pages are script-rendered and could not be captured, so the range is not verified here | VERIFIED (0.03%) / PARTIAL (range) | S7 |
| Transfer tax on sale | 0.1% of the transfer price, withheld on each sale for resident individuals - the same 0.1% that applies to stock sales (Circular 111/2013/TT-BTC) | VERIFIED | S10 |
| Creation / redemption | Creation and redemption are in-kind against a basket; minimum lot 100,000 fund certificates carried by the AP | VERIFIED | S12, S4 |
| Authorised participants | Securities firms named by the AMC; e.g. BSC, BVSC, KIS, Vietcap, MAS, HSC for FUEVN100; SSI, MAS, BSC, Vietcap, BVSC, KIS for FUESSV30 | VERIFIED | S4, S3 |
| Board lot, tick and price band | 100 certificates per board lot, maximum 500,000 per order, 10 VND tick for all price levels, +/-7% daily band | VERIFIED | S9 |
| Settlement | T+2, traded on-exchange like a stock | PARTIAL | S7 |
| Foreign ownership of the ETF | No cap on foreign ownership of ETF certificates; a foreign investor can hold up to 100% of a domestic ETF | VERIFIED | S11 |
| FOL-full blue chips | The fund can hold stocks at their FOL and the certificate still trades, which is how FUEVFVND carries FPT, MWG, PNJ, TCB, ACB exposure at 90%+ FOL (38.5% of NAV) | VERIFIED | S2, S11 |
| Tax on fund distributions | Not stated in the four official rule documents captured. Exchange-for-basket creation/redemption is a transfer of certificates, not a cash sale, so the 0.1% is not triggered on redemption; the distribution treatment itself is unresolved here | NOT FOUND | - |

## 4. Scores and ranking (/15)

Rubric exactly as briefed: Fee/TER 0-3, Liquidity 0-3, Diversification 0-3, Performance 0-3, Structural edge 0-3. Two judgement calls are stated so they can be challenged: (a) where TER is not published the management fee is scored and flagged, which flatters the funds that never print TER; (b) no domestic manager except VinaCapital prints 3Y and 5Y NAV returns, so the performance score uses the 3Y/5Y test where it exists and otherwise tests whether the fund tracked its own benchmark within +/-2pp on the reported horizons.

| Rank | Ticker | Fee /3 | Liquidity /3 | Diversification /3 | Performance /3 | Structural /3 | Total /15 | Pass 1-line verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FUEVN100 | 3 (0.67% mgmt) | 1 (1.0bn) | 2 (VIC 11.8%) | 3 (beat VN-Index 3Y and 5Y) | 2 (broad beta, no FOL cap) | 11 | Best-evidenced core beta: cheap, transparent, all four horizons printed |
| 2 | E1VFVN30 | 2 (TER 0.81%) | 3 (23.1bn) | 2 (VIC 11.4%) | 2 (tracks its index) | 2 (clean VN30) | 11 | The liquidity anchor of the market; VN30 concentration is the price |
| 3 | FUEVFVND | 2 (TER 1.05%) | 2 (15.7bn median) | 1 (MWG 15.6%) | 2 (tracks index, 1Y -19.5%) | 3 (FOL access) | 10 | Only vehicle that solves FOL-full stocks; costly 2026 |
| 4 | FUESSV30 | 3 (0.55% mgmt) | 0 (0.2bn) | 2 (VN30) | 2 (tracks index) | 2 (clean VN30) | 9 | Cheapest VN30 tracker, but almost nothing trades |
| 5 | FUESSV50 | 3 (0.65% mgmt) | 0 (0.06bn) | 2 (50 stocks) | 2 (tracks index) | 2 (broad beta) | 9 | Oldest fund, tiny float, no secondary market |
| 6 | FUEDCMID | 3 (0.80% mgmt) | 0 (0.07bn) | 3 (max 6.8%) | 0 (no NAV returns published) | 3 (mid-cap alpha) | 9 | The only sub-large-cap option; effectively unquotable |
| 7 | FUEKIV30 | 3 (0.55% mgmt) | 0 (0.03bn) | 2 (VN30) | 0 (no NAV returns published) | 2 (clean VN30) | 7 | Largest VN30 alternative by assets, weakest disclosure |
| 8 | FUEMAV30 | 3 (0.60% mgmt) | 0 (0.04bn) | 2 (VN30) | 0 (no NAV returns published) | 2 (clean VN30) | 7 | Same basket as the others, no reason to hold it |
| 9 | FUEMAVND | 3 (0.60% mgmt) | 0 (0.02bn) | 1 (FPT 15.1%) | 0 (no NAV returns published) | 3 (FOL access) | 7 | Diamond alternative with no trading interest |
| 10 | FUESSVFL | 3 (0.65% mgmt) | 0 (0.33bn) | 1 (banks 78%) | 2 (tracks index) | 1 (single sector) | 7 | A bank-sector bet dressed as an index fund |
| 11 | FUEKIVFS | 3 (0.60% mgmt) | 0 (0.00bn) | 1 (single sector) | 0 (no NAV returns published) | 1 (single sector) | 5 | Redundant with FUESSVFL and thinner |
| 12 | FUEIP100 | 0 (fee n/f) | 0 (0.00bn) | 1 (unverified) | 0 (no NAV returns published) | 1 (sub-scale, halted) | 2 | Do not use; trading was halted in November 2026 |

## 5. Active funds vs domestic passive ETFs vs the agentic hurdle

**Fee gap.** The cheapest domestic ETF carries a 0.67% management fee (FUEVN100, TER not printed). The only two published TERs are E1VFVN30 at 0.81% and FUEVFVND at 1.05%. Active equity funds run 1.75-2.0% management and 1.9-2.5% TER where they print it (DCDS 2.1%, DCDE 2.2%, VCBF 1.9%, Lumen 2.5%). The gap against a typical active VND fund is therefore **1.1-1.5 percentage points a year**, and at least 1.05pp even for the most expensive domestic ETF measured on its published TER (1.05% against DCDS 2.1%). That gap compounds: over five years it is roughly 7-8% of terminal wealth before any return difference.

**Return gap, 2026 to 31 October.** VN-Index -2.4%. The passive core: E1VFVN30 -7.3%, FUEVN100 -7.3%, FUEVFVND -18.0%. The active VND equity funds we surveyed earlier: VESAF -6.1% and VEOF -8.7% (both 30/09), VMEEF -8.2%, VCBF-MGF -8.88%, VCBF-BCF -9.80%, SSI-SCA -11.31%, DCDS -14.8%, DCDE -17.2%. The median active fund sat near -9.3%, so the two plain VN30/VN100 trackers were about **2 points better than the median active fund** in a year when 30 large caps underperformed the index. Pick the wrong active fund and you gave up 6-10 points for paying twice the fee.

**Cash-drag gap.** ETF cash is close to zero by design: FUEVN100 0.1%, E1VFVN30 0.4%, FUEDCMID 2.3%. An ETF therefore tracks its index and nothing else, where an active fund's cash buffer both cushions falls and dilutes rallies. For a small-capital systematic book the practical consequence is that the passive ETF sets the **hurdle at roughly 1.0-1.2% a year all-in** - 0.67-0.81% TER, plus 0.15-0.35% commission per side, plus the 0.1% sale tax - and an agentic strategy has to clear that before it earns anything.

A second, quieter hurdle: only E1VFVN30 and FUEVFVND have enough secondary liquidity to be entered and exited at a tight spread. Everything else in the table costs 0.5-5% in spread and days of patience, which for a small book is a larger drag than the fee difference it was chosen for.

## 6. What the sources agree on

- **Fees compress roughly 2-3x** moving from an active VND equity fund to a domestic index ETF: 0.55-0.80% management versus 1.50-2.00%.
- **Only two ETFs are liquid.** FUEVFVND and E1VFVN30 hold about 71% of the 22.76 trillion VND in HOSE ETF assets and take essentially all the turnover.
- **Tracking is tight on paper.** Published tracking difference runs 0.25% (E1VFVN30), 0.52% (FUEVN100) and 0.76% (FUEVFVND), all inside a year fee-erosion range.
- **Foreign investors face no cap at the certificate level.** Both SSIAM and the fund documents state that fund certificates can be held without a foreign ownership limit.
- **The Diamond family is the FOL answer.** Diamond index construction explicitly screens on foreign ownership room, and Dragon reports 5 of 18 names at 90%+ of FOL covering 38.5% of NAV.

## 7. Where sources conflict or are thin

- **The word TER is used loosely.** etf.com.vn prints TER 0.65%/năm for E1VFVN30, which is the management fee; Dragon's own report says management fee 0.65% and total expense ratio 0.81%. The same page prints 0.75% for FUEVFVND where Dragon prints 0.80%. Do not quote that site's TER as a total expense ratio.
- **AUM depends on the date.** FUEVFVND: 10,229.9bn at 31/10 versus 9.51 trillion live on 28/11. FUEKIV30: 2,333bn at 30/10 versus 2.08 trillion live. FUEDCMID: 268.7bn on the issuer page versus 259bn live. All defensible, none interchangeable.
- **Price returns and NAV returns diverge badly.** etf.com.vn price-based YTD for FUESSV30 is -1.78% while the SSIAM factsheet NAV YTD is -7.82%: a 6-point gap from premium/discount and thin prints. Only NAV returns are used in this table.
- **Several issuers file unreadable reports.** MAFM and KIM file their October monthly reports as image-only scans with no return table at all; IPAAM's October report is likewise a scan, as is DCVFM's Mid Cap filing. Their 3Y/5Y returns are not published anywhere accessible, so six of twelve ETFs carry a performance score of zero for lack of evidence rather than lack of performance.
- **FUESSV50 is a month stale.** Its page in the October SSIAM report is still dated 30/09/2026.
- **FUEIP100 was suspended.** IPAAM announced a trading halt on the exchange from 11/11/2026 to 19/11/2026; a five-year-old fund at 61bn with a 5.15% quoted spread is not investable at size.

## 8. Sources

| ID | Document | Date | URL |
| --- | --- | --- | --- |
| S1 | DCVFM monthly fund report, DCVFMVN30 ETF (E1VFVN30) | Oct-2026, published 20/11/2026 | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf |
| S2 | DCVFM monthly fund report, DCVFMVN Diamond ETF (FUEVFVND) | Oct-2026, published 20/11/2026 | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VNDiamondETF_202610_VIE.pdf |
| S3 | SSIAM ETF Funds Performance Report (VN30, VNFIN LEAD, VNX50) | Oct-2026 | https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf |
| S4 | VinaCapital VN100 ETF monthly factsheet | 31/10/2026 | https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VN100-ETF_Monthly-Factsheet_Oct-2026-EN.pdf |
| S5 | etf.com.vn, 26-ETF October comparison (AUM, flows, basket weights) | 30/10/2026 | https://etf.com.vn/bai-viet/so-sanh-26-etf-thang-10-2026-hieu-suat-dong-von-ngoai-aum |
| S6 | etf.com.vn per-fund pages (price, spread, 10-session volume, top holdings) | accessed 30/11/2026 | https://etf.com.vn/san-pham/E1VFVN30 |
| S7 | DragonX product page, DCVFMVN Mid Cap ETF (FUEDCMID) | accessed 30/11/2026 | https://dautu.dragoncapital.com.vn/product/etf/fuedcmid |
| S8 | IPAAM VN100 category page and October 2026 report | 06/11/2026 | https://www.ipaam.com.vn/vi/category/ipaam-vn100/ |
| S9 | HOSE, rules for trading securities on HOSE (lot, tick, band) | Feb-2026 | https://staticfile.hsx.vn/Uploads/UploadDocuments/2453338/HTGD_Quy%20dinh%20can%20biet%20khi%20GDCK%20tren%20HOSE_T2.2026.pdf |
| S10 | Circular 111/2013/TT-BTC, personal income tax (0.1% securities transfer) | 15/08/2013 | https://congbao.chinhphu.vn/tai-ve-van-ban-so-111-2013-tt-btc-7822-4293?format=pdf |
| S11 | SSI, overview of fund certificates (foreign ownership of ETF) | accessed 30/11/2026 | https://www.ssi.com.vn/khach-hang-ca-nhan/tong-quan-ve-chung-chi-quy |
| S12 | Creation/redemption lot of 100,000 certificates (secondary summary) | Nov-2026 | https://www.hodl.vn/mua-etf-hose |
| S13 | VSDC notice on FUEKIV30 first trading day | 24/12/2021 | https://vsdc.vn/vi/ad/146961 |
| S14 | MAFM VN30 monthly report, October 2026 (HOSE filing copy, image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuemav30-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |
| S15 | MAFM VNDIAMOND monthly report, October 2026 (image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuemavnd-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |
| S16 | KIM Growth VN30 ETF factsheet (most recent indexed) | May-2026 | https://koreainvestment.com.vn/storage/etf-fund-docs/factsheet/202605/1781062550_6a28db96123579.76164423.pdf |
| S17 | KIM Growth VNFINSELECT monthly report, October 2026 (image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuekivfs-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |
| S18 | IPAAM, trading halt notice for FUEIP100 | 11/11/2026 | https://www.ipaam.com.vn/vi/category/ipaam-vn100/ |

Internal cross-reference, not evidence: the active-fund comparison in section 5 reuses the figures in vnbeat-funds.md (same 31/10/2026 cut-off).

