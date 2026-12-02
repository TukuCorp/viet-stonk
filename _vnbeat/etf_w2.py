import sys
sys.stdout.reconfigure(encoding="utf-8")
MD = []
A = MD.append
rows = [
"| E1VFVN30 | DCVFMVN30 ETF | DCVFM (Dragon Capital) | VN30 Total Return | 18/09/2014 | 5,769.4 / 223.6 (31/10/26) | 0.65% | 0.81% | -7.3% | -0.2% | n/f | n/f | 31/10/2026 | TD 0.25% | 23.1 | 0.03% | VIC 11.4%, HPG 9.3%, FPT 7.4% | Top-3 28.1%; banks 37.0%; Vingroup group 16.8% | VERIFIED | S1 |",
"| FUESSV30 | SSIAM VN30 ETF | SSIAM | VN30 | 22/06/2020 | 249.35 / 9.73 (31/10/26) | 0.55% | n/f | -7.82% | n/f | n/f | n/f | 31/10/2026 | n/f | 0.20 | 2.83% | FPT 12.4%, TCB 9.2%, ACB 8.6% (index basket) | Financials 39.2%; real estate 17.6% | VERIFIED | S3 |",
"| FUEMAV30 | MAFM VN30 ETF | Mirae Asset (MAFM) | VN30 | 2020 (fund licence 29/10/2020) | 514 / 19.9 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.04 | 0.74% | FPT 12.4%, TCB 9.2%, ACB 8.6% | Same VN30 basket | PARTIAL | S5, S14 |",
"| FUEKIV30 | KIM Growth VN30 ETF | KIM Vietnam | VN30 | listed 24/12/2021 | 2,333 / 90.4 (30/10/26) | 0.55% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.03 | 2.55% | FPT 12.4%, TCB 9.2%, ACB 8.6% | Same VN30 basket | PARTIAL | S5, S16 |",
"| FUEVFVND | DCVFMVN Diamond ETF | DCVFM | VN Diamond | 2020 | 10,229.9 / 396.5 (31/10/26) | 0.80% | 1.05% | -18.0% | -19.5% | n/f | n/f | 31/10/2026 | TD 0.76% | 15.7 (mean 89.2) | 0.37% | MWG 15.6%, FPT 14.0%, GMD 10.9% | Top-3 40.5%; banks 43.8%; retail 18.9%; 5 of 18 stocks at 90%+ of FOL, 38.5% of NAV | VERIFIED | S2 |",
"| FUEMAVND | MAFM VNDIAMOND ETF | MAFM | Vietnam Diamond | n/f | 182 / 7.1 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.02 | 0.48% | FPT 15.1%, PNJ 12.8%, MWG 12.4% (index basket) | FOL-heavy Diamond basket | PARTIAL | S5, S15 |",
"| FUESSVFL | SSIAM VNFIN LEAD ETF | SSIAM | VNFIN Lead | 24/02/2020 | 591.14 / 22.79 (31/10/26) | 0.65% | n/f | -8.65% | n/f | n/f | n/f | 31/10/2026 | n/f | 0.33 | 1.48% | TCB 14.8%, ACB 14.2%, MBB 13.6% (index basket) | Commercial banks 78.4%; securities 14.9%; 24 holdings | VERIFIED | S3 |",
"| FUEKIVFS | KIM Growth VNFINSELECT ETF | KIM Vietnam | VNFIN Select | n/f | 167 / 6.5 (30/10/26) | 0.60% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.00 | n/a | TCB, ACB, MBB (FinLead basket) | Single-sector bank basket | PARTIAL | S5, S17 |",
"| FUEDCMID | DCVFMVN Mid Cap ETF | DCVFM | VN Midcap | 23/08/2022 | 268.7 / 10.4 (issuer page, Nov-26) | 0.80% | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.07 | n/f | MSB 6.0%, GMD 5.1%, VIX 5.1% (30/09/26) | Top-10 38.8%; 70 holdings; cash 2.3% | PARTIAL | S7 |",
"| FUEVN100 | VinaCapital VN100 ETF | VinaCapital | VN100 | 16/06/2020 | 682.8 / 26.5 (31/10/26) | 0.67% | n/f | -7.3% | -1.1% | +77.7% cum. | +25.2% cum. | 31/10/2026 | TE 0.52% | 1.01 | 0.04% | VIC 11.8%, VHM 5.9%, VPB 4.9% | Banks 42.9%; real estate 22.1%; 70 holdings | VERIFIED | S4 |",
"| FUEIP100 | IPAAM VN100 ETF | IPA Partner (IPAAM) | VN100 | 14/09/2021 | 61 / 2.4 (28/11/26) | n/f | n/f | n/f | n/f | n/f | n/f | - | n/f | 0.00 | 5.15% | n/f | 69 holdings (Apr-26 factsheet); trading halted 11-19/11/2026 | PARTIAL | S6, S8 |",
"| FUESSV50 | SSIAM VNX50 ETF | SSIAM | VNX50 | 10/12/2014 (HOSE list 24/10/2017) | 192.50 / 7.41 (30/09/26) | 0.65% | n/f | -7.35% | n/f | n/f | n/f | 30/09/2026 | n/f | 0.06 | 0.23% | n/f (50 holdings) | Financials 51.8%; real estate 22.4% | PARTIAL | S3 |",
]
MD.extend(rows)
MD.append("")
MD.append("Reading the columns: 3Y and 5Y are only shown where an issuer publishes them, so the two VinaCapital-style columns are **cumulative**, while the Dragon and SSIAM monthly reports stop at 12 months - their 3Y/5Y cells are n/f rather than back-solved. ADTV is this analysis' median over the last 10 sessions (27/11/2026), not the issuer's figure. Top-3 weights for the four plain VN30 trackers and the two Diamond trackers are the **index basket** weights published by etf.com.vn on 30/10/2026, because those managers do not reprint holdings each month; they are labelled as basket weights rather than fund holdings.")
MD.append("")
with open("vnbeat-etf-dom.md", "a", encoding="utf-8", newline=chr(10)) as f:
    f.write(chr(10).join(MD) + chr(10))
print("w2", len(MD))
