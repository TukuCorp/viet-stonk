import sys
sys.stdout.reconfigure(encoding="utf-8")
MD = []
A = MD.append
A("### 2a. Evidence behind each row")
A("")
A("| Ticker | Exact snippet from the source | Document / date | URL |")
A("| --- | --- | --- | --- |")
ev = [
"| E1VFVN30 | Phí QLQ / Tỷ lệ tổng chi phí 0,65% / 0,81% ... Mức sai lệch so với chỉ số 0,25% ... Tổng NAV 5.769,4 tỷ VNĐ (223,6 triệu USD) | DCVFM monthly fund report, Oct-2026 (dated 20/11/2026) | S1 |",
"| FUEVFVND | Phí QLQ / Tỷ lệ tổng chi phí 0,80% / 1,05% ... Mức sai lệch so với chỉ số 0,76% ... 5 trong số 18 cổ phiếu (chiếm 38,5% danh mục quỹ) đã đạt hoặc vượt 90% FOL | DCVFM monthly fund report, Oct-2026 | S2 |",
"| FUESSV30 | FUND SIZE VND 249.35 billion (~USD 9.73 million) ... MANAGEMENT FEE 0.55% ... AUTHORIZED PARTICIPANTS SSI, MAS, BSC, VIETCAP, BVSC, KIS | SSIAM ETF monthly report, Oct-2026 | S3 |",
"| FUESSVFL | FUND SIZE VND 591.14 billion (~USD 22.79 million) ... MANAGEMENT FEE 0.65% ... Commercial Bank 78.39% | SSIAM ETF monthly report, Oct-2026 | S3 |",
"| FUESSV50 | FUND SIZE VND 192.50 billion (~USD 7.41 million) ... MANAGEMENT FEE 0.65% ... Financials 51.76% | SSIAM ETF monthly report (VNX50 page dated 30/09/2026) | S3 |",
"| FUEVN100 | Tracking error (%) 0.52 ... Management fee 0.67% per annum ... Net assets (VND billion) 682.8 ... One creation unit = 100,000 fund certificates | VinaCapital VN100 factsheet, Oct-2026 | S4 |",
"| FUEMAV30 | Tổng tài sản tại 31/10/2026 ... Quỹ ETF MAFM VN30 ... FUEMAV30 | MAFM Oct-2026 report (scan, OCR: total assets VND 521,459,818,810) | S14 |",
"| FUEMAVND | FUEMAVND: Báo cáo hoạt động đầu tư tháng 10/2026 (filed 06/11/2026) | MAFM Oct-2026 report (image-only, no return table) | S15 |",
"| FUEKIV30 | KIM Growth VN30 FUEKIV30 ... VN30 Index | KIM ETF page and Oct-2026 report (image-only) | S16 |",
"| FUEKIVFS | KIM Growth VNFINSELECT FUEKIVFS ... VN30 Index basket | KIM ETF page and Oct-2026 report | S17 |",
"| FUEDCMID | Quy mô quỹ 268,7 tỷ đồng ... Phí quản lý 0,80%/năm ... MSB (6,0%), GMD (5,1%), VIX (5,1%) tại 30/09/2026 | DragonX FUEDCMID product page | S7 |",
"| FUEIP100 | General information: Quỹ ETF IPA PARTNER VN100, VN100 Index, 14/09/2021 ... trading temporarily halted 11.11.2026-19.11.2026 | IPAAM fund page and HOSE filing | S6, S8 |",
]
MD.extend(ev)
A("")
A("## 3. HOSE ETF cost, tax and FOL rules")
A("")
A("| Rule | What applies to a domestic HOSE-listed ETF | Label | Src |")
A("| --- | --- | --- | --- |")
rules = [
"| Retail brokerage commission | 0.03% of order value on DragonX (issuer-run broker, promotional). Standard broker schedules are 0.15-0.35% per side; those fee pages are script-rendered and could not be captured, so the range is not verified here | VERIFIED (0.03%) / PARTIAL (range) | S7 |",
"| Transfer tax on sale | 0.1% of the transfer price, withheld on each sale for resident individuals - the same 0.1% that applies to stock sales (Circular 111/2013/TT-BTC) | VERIFIED | S10 |",
"| Creation / redemption | Creation and redemption are in-kind against a basket; minimum lot 100,000 fund certificates carried by the AP | VERIFIED | S12, S4 |",
"| Authorised participants | Securities firms named by the AMC; e.g. BSC, BVSC, KIS, Vietcap, MAS, HSC for FUEVN100; SSI, MAS, BSC, Vietcap, BVSC, KIS for FUESSV30 | VERIFIED | S4, S3 |",
"| Board lot, tick and price band | 100 certificates per board lot, maximum 500,000 per order, 10 VND tick for all price levels, +/-7% daily band | VERIFIED | S9 |",
"| Settlement | T+2, traded on-exchange like a stock | PARTIAL | S7 |",
"| Foreign ownership of the ETF | No cap on foreign ownership of ETF certificates; a foreign investor can hold up to 100% of a domestic ETF | VERIFIED | S11 |",
"| FOL-full blue chips | The fund can hold stocks at their FOL and the certificate still trades, which is how FUEVFVND carries FPT, MWG, PNJ, TCB, ACB exposure at 90%+ FOL (38.5% of NAV) | VERIFIED | S2, S11 |",
"| Tax on fund distributions | Not stated in the four official rule documents captured. Exchange-for-basket creation/redemption is a transfer of certificates, not a cash sale, so the 0.1% is not triggered on redemption; the distribution treatment itself is unresolved here | NOT FOUND | - |",
]
MD.extend(rules)
A("")
A("## 4. Scores and ranking (/15)")
A("")
A("Rubric exactly as briefed: Fee/TER 0-3, Liquidity 0-3, Diversification 0-3, Performance 0-3, Structural edge 0-3. Two judgement calls are stated so they can be challenged: (a) where TER is not published the management fee is scored and flagged, which flatters the funds that never print TER; (b) no domestic manager except VinaCapital prints 3Y and 5Y NAV returns, so the performance score uses the 3Y/5Y test where it exists and otherwise tests whether the fund tracked its own benchmark within +/-2pp on the reported horizons.")
A("")
A("| Rank | Ticker | Fee /3 | Liquidity /3 | Diversification /3 | Performance /3 | Structural /3 | Total /15 | Pass 1-line verdict |")
A("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
sc = [
"| 1 | FUEVN100 | 3 (0.67%) | 1 (1.0bn) | 2 (VIC 11.8%) | 3 (beat VN-Index 3Y and 5Y) | 2 (broad beta, no FOL cap) | 11 | Best-evidenced core beta: cheap, transparent, all four horizons printed |",
"| 2 | E1VFVN30 | 2 (TER 0.81%) | 3 (23.1bn) | 2 (VIC 11.4%) | 2 (tracks its index) | 2 (clean VN30) | 11 | The liquidity anchor of the market; VN30 concentration is the price |",
"| 3 | FUEVFVND | 2 (TER 1.05%) | 2 (15.7bn median) | 1 (MWG 15.6%) | 2 (tracks index, 1Y -19.5%) | 3 (FOL access) | 10 | Only vehicle that solves FOL-full stocks; costly 2026 |",
"| 4 | FUESSV30 | 3 (0.55%) | 0 (0.2bn) | 2 (VN30) | 2 (tracks index) | 2 (clean VN30) | 9 | Cheapest VN30 tracker, but almost nothing trades |",
"| 5 | FUESSV50 | 3 (0.65%) | 0 (0.06bn) | 2 (50 stocks) | 2 (tracks index) | 2 (broad beta) | 9 | Oldest fund, tiny float, no secondary market |",
"| 6 | FUEDCMID | 3 (0.80% mgmt) | 0 (0.07bn) | 3 (max 6.8%) | 0 (no NAV returns published) | 3 (mid-cap alpha) | 9 | The only sub-large-cap option; effectively unquotable |",
"| 7 | FUEKIV30 | 3 (0.55%) | 0 (0.03bn) | 2 (VN30) | 0 (no NAV returns published) | 2 (clean VN30) | 7 | Largest VN30 alternative by assets, weakest disclosure |",
"| 8 | FUEMAV30 | 3 (0.60%) | 0 (0.04bn) | 2 (VN30) | 0 (no NAV returns published) | 2 (clean VN30) | 7 | Same basket as the others, no reason to hold it |",
"| 9 | FUEMAVND | 3 (0.60%) | 0 (0.02bn) | 1 (FPT 15.1%) | 0 (no NAV returns published) | 3 (FOL access) | 7 | Diamond alternative with no trading interest |",
"| 10 | FUESSVFL | 3 (0.65%) | 0 (0.33bn) | 1 (banks 78%) | 2 (tracks index) | 1 (single sector) | 7 | A bank-sector bet dressed as an index fund |",
"| 11 | FUEKIVFS | 3 (0.60%) | 0 (0.00bn) | 1 (single sector) | 0 (no NAV returns published) | 1 (single sector) | 5 | Redundant with FUESSVFL and thinner |",
"| 12 | FUEIP100 | 0 (fee n/f) | 0 (0.00bn) | 1 (unverified) | 0 (no NAV returns published) | 1 (sub-scale, halted) | 2 | Do not use; trading was halted in November 2026 |",
]
MD.extend(sc)
A("")
with open("vnbeat-etf-dom.md", "a", encoding="utf-8", newline=chr(10)) as f:
    f.write(chr(10).join(MD) + chr(10))
print("w3", len(MD))
