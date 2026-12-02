import sys
sys.stdout.reconfigure(encoding="utf-8")
MD = []
A = MD.append
A("## 5. Active funds vs domestic passive ETFs vs the agentic hurdle")
A("")
A("**Fee gap.** The cheapest domestic ETF carries a 0.67% management fee (FUEVN100, TER not printed) and 0.81% is the only fully published TER (E1VFVN30). Active equity funds run 1.75-2.0% management and 1.9-2.5% TER where they print it (DCDS 2.1%, DCDE 2.2%, VCBF 1.9%, Lumen 2.5%). The gap against a typical active VND fund is therefore **1.1-1.5 percentage points a year**, and 1.43pp against DCDS on a TER-to-TER basis. That gap compounds: over five years it is roughly 7-8% of terminal wealth before any return difference.")
A("")
A("**Return gap, 2026 to 31 October.** VN-Index -2.4%. The passive core: E1VFVN30 -7.3%, FUEVN100 -7.3%, FUEVFVND -18.0%. The active VND equity funds we surveyed earlier: VESAF -6.1% and VEOF -8.7% (both 30/09), VMEEF -8.2%, VCBF-MGF -8.88%, VCBF-BCF -9.80%, SSI-SCA -11.31%, DCDS -14.8%, DCDE -17.2%. The median active fund sat near -8.8%, so the two plain VN30/VN100 trackers were about **1.5 points better than the median active fund** in a year when 30 large caps underperformed the index. Pick the wrong active fund and you gave up 6-10 points for paying twice the fee.")
A("")
A("**Cash-drag gap.** ETF cash is close to zero by design: FUEVN100 0.1%, E1VFVN30 0.4%, FUEDCMID 2.3%. An ETF therefore tracks its index and nothing else, where an active fund's cash buffer both cushions falls and dilutes rallies. For a small-capital systematic book the practical consequence is that the passive ETF sets the **hurdle at roughly 1.0-1.2% a year all-in** - 0.67-0.81% TER, plus 0.15-0.35% commission per side, plus the 0.1% sale tax - and an agentic strategy has to clear that before it earns anything.")
A("")
A("A second, quieter hurdle: only E1VFVN30 and FUEVFVND have enough secondary liquidity to be entered and exited at a tight spread. Everything else in the table costs 0.5-5% in spread and days of patience, which for a small book is a larger drag than the fee difference it was chosen for.")
A("")
A("## 6. What the sources agree on")
A("")
A("- **Fees compress roughly 2-3x** moving from an active VND equity fund to a domestic index ETF: 0.55-0.80% management versus 1.50-2.00%.")
A("- **Only two ETFs are liquid.** FUEVFVND and E1VFVN30 hold about 71% of the 22.76 trillion VND in HOSE ETF assets and take essentially all the turnover.")
A("- **Tracking is tight on paper.** Published tracking difference runs 0.25% (E1VFVN30), 0.52% (FUEVN100) and 0.76% (FUEVFVND), all inside a year fee-erosion range.")
A("- **Foreign investors face no cap at the certificate level.** Both SSIAM and the fund documents state that fund certificates can be held without a foreign ownership limit.")
A("- **The Diamond family is the FOL answer.** Diamond index construction explicitly screens on foreign ownership room, and Dragon reports 5 of 18 names at 90%+ of FOL covering 38.5% of NAV.")
A("")
A("## 7. Where sources conflict or are thin")
A("")
A("- **The word TER is used loosely.** etf.com.vn prints TER 0.65%/năm for E1VFVN30, which is the management fee; Dragon's own report says management fee 0.65% and total expense ratio 0.81%. The same page prints 0.75% for FUEVFVND where Dragon prints 0.80%. Do not quote that site's TER as a total expense ratio.")
A("- **AUM depends on the date.** FUEVFVND: 10,229.9bn at 31/10 versus 9.51 trillion live on 28/11. FUEKIV30: 2,333bn at 30/10 versus 2.08 trillion live. FUEDCMID: 268.7bn on the issuer page versus 259bn live. All defensible, none interchangeable.")
A("- **Price returns and NAV returns diverge badly.** etf.com.vn price-based YTD for FUESSV30 is -1.78% while the SSIAM factsheet NAV YTD is -7.82%: a 6-point gap from premium/discount and thin prints. Only NAV returns are used in this table.")
A("- **Five issuers file unreadable reports.** MAFM and KIM file their October monthly reports as image-only scans with no return table at all; IPAAM's October report is likewise a scan. Their 3Y/5Y returns are not published anywhere accessible, so six of twelve ETFs carry a performance score of zero for lack of evidence rather than lack of performance.")
A("- **FUESSV50 is a month stale.** Its page in the October SSIAM report is still dated 30/09/2026.")
A("- **FUEIP100 was suspended.** IPAAM announced a trading halt on the exchange from 11/11/2026 to 19/11/2026; a five-year-old fund at 61bn with a 5.15% quoted spread is not investable at size.")
A("")
A("## 8. Sources")
A("")
A("| ID | Document | Date | URL |")
A("| --- | --- | --- | --- |")
src = [
"| S1 | DCVFM monthly fund report, DCVFMVN30 ETF (E1VFVN30) | Oct-2026, published 20/11/2026 | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf |",
"| S2 | DCVFM monthly fund report, DCVFMVN Diamond ETF (FUEVFVND) | Oct-2026, published 20/11/2026 | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VNDiamondETF_202610_VIE.pdf |",
"| S3 | SSIAM ETF Funds Performance Report (VN30, VNFIN LEAD, VNX50) | Oct-2026 | https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf |",
"| S4 | VinaCapital VN100 ETF monthly factsheet | 31/10/2026 | https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VN100-ETF_Monthly-Factsheet_Oct-2026-EN.pdf |",
"| S5 | etf.com.vn, 26-ETF October comparison (AUM, flows, basket weights) | 30/10/2026 | https://etf.com.vn/bai-viet/so-sanh-26-etf-thang-10-2026-hieu-suat-dong-von-ngoai-aum |",
"| S6 | etf.com.vn per-fund pages (price, spread, 10-session volume, top holdings) | accessed 30/11/2026 | https://etf.com.vn/san-pham/E1VFVN30 |",
"| S7 | DragonX product page, DCVFMVN Mid Cap ETF (FUEDCMID) | accessed 30/11/2026 | https://dautu.dragoncapital.com.vn/product/etf/fuedcmid |",
"| S8 | IPAAM VN100 category page and October 2026 report | 06/11/2026 | https://www.ipaam.com.vn/vi/category/ipaam-vn100/ |",
"| S9 | HOSE, rules for trading securities on HOSE (lot, tick, band) | Feb-2026 | https://staticfile.hsx.vn/Uploads/UploadDocuments/2453338/HTGD_Quy%20dinh%20can%20biet%20khi%20GDCK%20tren%20HOSE_T2.2026.pdf |",
"| S10 | Circular 111/2013/TT-BTC, personal income tax (0.1% securities transfer) | 15/08/2013 | https://congbao.chinhphu.vn/tai-ve-van-ban-so-111-2013-tt-btc-7822-4293?format=pdf |",
"| S11 | SSI, overview of fund certificates (foreign ownership of ETF) | accessed 30/11/2026 | https://www.ssi.com.vn/khach-hang-ca-nhan/tong-quan-ve-chung-chi-quy |",
"| S12 | Creation/redemption lot of 100,000 certificates (secondary summary) | Nov-2026 | https://www.hodl.vn/mua-etf-hose |",
"| S13 | VSDC notice on FUEKIV30 first trading day | 24/12/2021 | https://vsdc.vn/vi/ad/146961 |",
"| S14 | MAFM VN30 monthly report, October 2026 (HOSE filing copy, image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuemav30-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |",
"| S15 | MAFM VNDIAMOND monthly report, October 2026 (image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuemavnd-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |",
"| S16 | KIM Growth VN30 ETF factsheet (most recent indexed) | May-2026 | https://koreainvestment.com.vn/storage/etf-fund-docs/factsheet/202605/1781062550_6a28db96123579.76164423.pdf |",
"| S17 | KIM Growth VNFINSELECT monthly report, October 2026 (image-only) | 06/11/2026 | https://cafefnew.mediacdn.vn/download/091126/fuekivfs-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf |",
"| S18 | IPAAM, trading halt notice for FUEIP100 | 11/11/2026 | https://www.ipaam.com.vn/vi/category/ipaam-vn100/ |",
]
MD.extend(src)
A("")
A("Internal cross-reference, not evidence: the active-fund comparison in section 5 reuses the figures in vnbeat-funds.md (same 31/10/2026 cut-off).")
A("")
with open("vnbeat-etf-dom.md", "a", encoding="utf-8", newline=chr(10)) as f:
    f.write(chr(10).join(MD) + chr(10))
print("w4", len(MD))
