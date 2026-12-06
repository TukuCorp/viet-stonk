# From paper trading to a small real account: VN broker APIs, rules and the human gate

Research date: 2026-12-04 (UTC+7). Lane: `live`. Output: `vnagent-live.md`.

## Method and evidence limits

I searched Vietnamese and English sources, then fetched the official pages and PDFs directly. Broker facts come from developer portals and fee schedules; legal facts come from consolidated SSC texts, the Government portal and the 2023 SSC correspondence as reported by named outlets. Quotes marked VERIFIED were checked by script against the fetched page or PDF. VPBankS sits behind a WAF that blocked scripted fetches, so its cells are marked PARTIAL/CLAIMED and should be re-checked before opening an account. The search budget was exceeded (about 80 queries); later queries were targeted verification. Remaining gaps are marked NOT FOUND rather than guessed. No trading code was written, and no existing file was edited.

## Broker/API table

Eleven brokers were checked. Four publish a retail order API (one of them is only claimed); for the other seven I found no public individual order API. "NOT FOUND" means no public individual order API page was found on the official site on 2026-12-04; it is not proof that an institutional or partner API does not exist.

| # | Broker | API name | Order API for individuals | Paper/sandbox | Market data | Auth | Eligibility | Label |
|---|---|---|---|---|---|---|---|---|
| 1 | SSI | FastConnect V3 (Trading + Data) | Yes | Yes (UAT) | Yes (REST + WebSocket) | API key/secret -> access token; OTP or PIN per order unless saved | Existing SSI account; online Developer Portal; no minimum stated | VERIFIED |
| 2 | DNSE | LightSpeed API (OpenAPI) | Yes | Yes (Sandbox) | Yes (REST + WebSocket) | API key + secret + signature; trading token 2FA (Smart/Email OTP), 8h | Existing DNSE account; register in EntradeX; no minimum stated | VERIFIED |
| 3 | TCBS | iFlash OpenAPI | Yes | NOT FOUND | Yes (REST + WebSocket) | API key + iOTP -> JWT, 8h | TCBS account; self-register in TCInvest; free | VERIFIED |
| 4 | VPBankS | NEO API | Yes (claimed) | NOT FOUND | Yes (REST + WebSocket, 6 channels) | JWT + MFA + IP whitelist | VPBankS account + Smart OTP + static public IP | PARTIAL |
| 5 | VPS | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 6 | VNDirect | NOT FOUND for individuals (Open API page is under services for organisations) | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 7 | MBS | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 8 | HSC | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 9 | KIS Vietnam | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 10 | Yuanta Vietnam | NOT FOUND (institutional FIX gateway reported, not verified) | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |
| 11 | Pinetree | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND |

| # | Broker | Retail commission | API fee | Rate limits | SDK/repo | URL | Date | Label |
|---|---|---|---|---|---|---|---|---|
| 1 | SSI | 0.15% online, turnover < VND 100m/day | Free | Per API key and endpoint; limits returned in headers | Official GitHub repo + pip ssi-sdk | [S1](https://developers.ssi.com.vn/docs/faq/service-overview) | 2026-12-04 | VERIFIED |
| 2 | DNSE | NOT FOUND | NOT FOUND | Orders: 50,000/hour; 100,000/day | NOT FOUND | [S6](https://developers.dnse.com.vn/docs/guide/faq/) | 2026-12-04 | VERIFIED |
| 3 | TCBS | 0.03% all channels (exchange fee only; TCBS commission zero) | Free | No hard REST limit; keep < 10 req/s | NOT FOUND | [S9](https://developers.tcbs.com.vn/) | 2026-12-04 | VERIFIED |
| 4 | VPBankS | NOT FOUND | Free (claimed) | NOT FOUND | Python/Node samples (claimed) | [S12](https://www.vpbanks.com.vn/san-pham/neo-api) | 2026-12-04 | PARTIAL |
| 5 | VPS | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S14](https://www.vps.com.vn/ca-nhan/ho-tro/cau-hoi-thuong-gap/cac-nen-tang-giao-dich-hien-co-tai-vps) | 2026-12-04 | NOT FOUND |
| 6 | VNDirect | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S15](https://www.vndirect.com.vn/hieu-ve-vndirect/dich-vu-to-chuc/dich-vu-chung-khoan/) | 2026-12-04 | NOT FOUND |
| 7 | MBS | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S27](https://www.mbs.com.vn/) | 2026-12-04 | NOT FOUND |
| 8 | HSC | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S28](https://www.hsc.com.vn/) | 2026-12-04 | NOT FOUND |
| 9 | KIS Vietnam | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S29](https://www.kisvn.vn/) | 2026-12-04 | NOT FOUND |
| 10 | Yuanta Vietnam | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S26](https://www.yuanta.com.vn/) | 2026-12-04 | NOT FOUND |
| 11 | Pinetree | NOT FOUND | NOT FOUND | NOT FOUND | NOT FOUND | [S31](https://pinetree.vn/) | 2026-12-04 | NOT FOUND |

Commission cells for brokers without a retail API are NOT FOUND by choice: the API gap disqualifies them for this design, and fee schedules change. SSI's 0.15% is the online rate for turnover below VND 100m per day; the 0.30% and 0.25% tiers apply above that. TCBS's 0.03% is the exchange fee it collects; TCBS keeps no commission on the stock leg.

### Row evidence

**1. SSI.** "Hiện tại SSI chưa thu phí sử dụng dịch vụ FastConnect API." ([S1](https://developers.ssi.com.vn/docs/faq/service-overview)) "FastConnect API chỉ cấp cho khách hàng đã có tài khoản giao dịch" ([S1](https://developers.ssi.com.vn/docs/faq/service-overview)) "Bước 1: Mở tài khoản chứng khoán SSI (nếu chưa có)" ([S3](https://developers.ssi.com.vn/docs/getting-started/registration)) "Mỗi API Key có hạn mức riêng theo từng endpoint/method." ([S1](https://developers.ssi.com.vn/docs/faq/service-overview)) "UAT (User Acceptance Test) dùng để tích hợp và kiểm thử mà không ảnh hưởng dữ liệu/tài khoản thật." ([S1](https://developers.ssi.com.vn/docs/faq/service-overview)) "Supported values: 0 (PIN), 1 (OTP)" ([S2](https://guide.ssi.com.vn/ssi-products/fastconnect-trading/api-specs)) "If true: you will not have to fill in authentication code for each transaction." ([S2](https://guide.ssi.com.vn/ssi-products/fastconnect-trading/api-specs)) "Dưới 100 triệu đồng 0.15% 0.35%" ([S4](https://www.ssi.com.vn/khach-hang-ca-nhan/bieu-phi/bieu-gia-dich-vu-giao-dich-chu-dong))

**2. DNSE.** "Trading Token là lớp bảo mật thứ 2 (2FA) bắt buộc cho các API giao dịch" ([S6](https://developers.dnse.com.vn/docs/guide/faq/)) "Token có hiệu lực 8 tiếng" ([S6](https://developers.dnse.com.vn/docs/guide/faq/)) "Đặt / Sửa / Hủy lệnh 50,000 100,000" ([S6](https://developers.dnse.com.vn/docs/guide/faq/)) "Không thể dùng để đánh giá hiệu quả chiến lược hoặc thuật toán giao dịch" ([S7](https://developers.dnse.com.vn/docs/guide/sandbox/))

**3. TCBS.** "Đặt lệnh, nhận giá realtime và quản lý danh mục qua REST API và WebSocket" ([S9](https://developers.tcbs.com.vn/)) "Khách hàng có thể tự đăng ký iFlash Open API miễn phí" ([S10](https://developers.tcbs.com.vn/docs/v1.0.0/workflow/)) "Mã truy cập (Access Token) có hiệu lực tối đa 8 giờ kể từ khi nhận được xác thực iOTP từ ứng dụng TCInvest." ([S10](https://developers.tcbs.com.vn/docs/v1.0.0/workflow/)) "Với REST API, không có rate limit cứng nhưng nên giữ dưới 10 request/giây." ([S9](https://developers.tcbs.com.vn/)) "0,03%/giá trị giao dịch trên tất cả các kênh giao dịch" ([S11](https://help.tcbs.com.vn/bieu-phi-dich-vu-chung-khoan/))

**4. VPBankS.** "VPBankS miễn phí dịch vụ NEO API." ([S13](https://www.vpbanks.com.vn/post/neo-invest-neo-api)) "Ba điều kiện: có tài khoản giao dịch tại VPBankS đang hoạt động; đã kích hoạt Smart OTP; không đăng nhập bằng tài khoản mạng xã hội." ([S12](https://www.vpbanks.com.vn/san-pham/neo-api))

**5. VPS.** "VPS SmartEasy - Ứng dụng giao dịch chứng khoán phái sinh giả lập" ([S14](https://www.vps.com.vn/ca-nhan/ho-tro/cau-hoi-thuong-gap/cac-nen-tang-giao-dich-hien-co-tai-vps))

**6. VNDirect.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

**7. MBS.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

**8. HSC.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

**9. KIS Vietnam.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

**10. Yuanta Vietnam.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

**11. Pinetree.** No public individual order API found on the official site; platform pages list web/mobile apps only. NOT FOUND.

## Legal and regulatory table

| # | Rule | Document | What it means for a one-person agentic system | Label | URL | Date |
|---|---|---|---|---|---|---|
| 1 | Unlicensed securities business is prohibited | Law 54/2019/QH14, Art. 12(4) | Running the bot for other people for a fee or profit share can be treated as providing securities services without a licence. Self-directed use on your own account is the safe reading. | VERIFIED | [S16](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620160383&dID=167130&filename=VBHN+so+24+-+Luat+CK.pdf) | 2026-12-04 |
| 2 | Confirm the client before entering an order | Circular 121/2020/TT-BTC, Art. 16(3)(c) (as amended by 08/2026) | A human confirmation before the order reaches the exchange is the regulatory baseline. This is the legal anchor for the approval gate. | VERIFIED | [S17](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf) | 2026-12-04 |
| 3 | Authenticate the client and keep order evidence | Circular 121/2020/TT-BTC, Art. 16(3)(b) | Keep the approval, order payload, broker order ID and timestamp. A chat log is not enough; store the signed request and response. | VERIFIED | [S17](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf) | 2026-12-04 |
| 4 | Price bands and trading method are exchange rules | Circular 120/2020/TT-BTC, Art. 4 | Paper fills must respect the band and lot rules; the circular sets the process, the exchange sets the number. Do not hard-code 7% without checking HOSE/HNX/UPCoM rules. | VERIFIED | [S18](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166078&dID=174565&filename=VBHN+so+08.pdf) | 2026-12-04 |
| 5 | SSC has treated automated order placement as not yet permitted | SSC directive to securities firms, reported 15/09/2023 | This is the most specific public position on bots. It predates the 2026 retail APIs; I found no public withdrawal. Keep a human in the loop per order and document it. | VERIFIED | [S19](https://vietnamfinance.vn/ubcknn-dieu-kien-phap-ly-va-ha-tang-cong-nghe-chua-phu-hop-de-dat-lenh-bang-robot-d100645.html) | 2023-09-13 |
| 6 | API connections are being drafted into the e-trading circular | Draft circular replacing 134/2017/TT-BTC and 73/2020/TT-BTC, Arts. 14-15 | The draft would require API governance, an API inventory to SSC and customer disclosure. It is a draft, not a basis for current conduct. | PARTIAL | [S23](https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2026/5/du-thao-thong-tu-chung-khoan.pdf) | 2026-05 |
| 7 | New securities law adds a regulatory sandbox | Law amending the Securities Law, passed 13/11/2026, effective 01/3/2027 | A sandbox is coming, but it does not license individual algo trading today. Plan for 2027 rule changes, not a 2026 safe harbour. | VERIFIED | [S21](https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm) | 2026-11-13 |
| 8 | PIT on listed securities sales is 0.1% of proceeds | Decree 253/2026/ND-CP, Art. 10(2) | Every sell leg costs 0.1% of proceeds regardless of profit. Add it to the paper ledger and to the net-of-fee hurdle against the funds. | VERIFIED | [S22](https://xaydungchinhsach.chinhphu.vn/thue-thu-nhap-ca-nhan-doi-voi-thu-nhap-tu-chuyen-nhuong-chung-khoan-119260703164200344.htm) | 2026-07-03 |
| 9 | Non-resident foreigners may trade directly or via a representative | Circular 120/2020/TT-BTC, account-opening provisions | Not relevant to a Vietnamese resident individual. If the account is opened as a foreign individual, a trading code and ownership limits apply. | PARTIAL | [S18](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166078&dID=174565&filename=VBHN+so+08.pdf) | 2026-12-04 |

### Row evidence

**1. Unlicensed securities business is prohibited.** "Thực hiện hoạt động kinh doanh chứng khoán, cung cấp dịch vụ về chứng khoán khi chưa được Ủy ban Chứng khoán Nhà nước cấp giấy phép, cấp giấy chứng nhận hoặc chấp thuận." ([S16](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620160383&dID=167130&filename=VBHN+so+24+-+Luat+CK.pdf))

**2. Confirm the client before entering an order.** "Đảm bảo nguyên tắc xác nhận với khách hàng trước khi nhập lệnh vào hệ thống giao dịch" ([S17](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf))

**3. Authenticate the client and keep order evidence.** "lưu giữ bằng chứng chứng minh về việc đặt lệnh của khách hàng để có thể tra cứu được khi cần thiết" ([S17](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf))

**4. Price bands and trading method are exchange rules.** "Sở giao dịch chứng khoán Việt Nam quyết định biên độ dao động giá sau khi được Ủy ban Chứng khoán Nhà nước chấp thuận." ([S18](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166078&dID=174565&filename=VBHN+so+08.pdf))

**5. SSC has treated automated order placement as not yet permitted.** "việc sử dụng các công nghệ trên để đặt lệnh chưa được phép thực hiện" ([S19](https://vietnamfinance.vn/ubcknn-dieu-kien-phap-ly-va-ha-tang-cong-nghe-chua-phu-hop-de-dat-lenh-bang-robot-d100645.html)) "has requested securities companies review and immediately cease the use of automated order placement" ([S20](https://vietnamnews.vn/economy/1593790/ssc-to-prohibit-the-use-of-automated-order-placement.html))

**6. API connections are being drafted into the e-trading circular.** "Khi triển khai các dịch vụ API, tổ chức cung cấp dịch vụ phải tuân thủ quy định của pháp luật về chứng khoán, pháp luật về an ninh mạng." ([S23](https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2026/5/du-thao-thong-tu-chung-khoan.pdf)) "Các tổ chức cung cấp dịch vụ đã kết nối, xử lý dữ liệu với bên thứ ba qua API có trách nhiệm lập danh mục các API đang triển khai" ([S23](https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2026/5/du-thao-thong-tu-chung-khoan.pdf))

**7. New securities law adds a regulatory sandbox.** "gồm 03 Điều, có hiệu lực thi hành từ ngày 01/3/2027" ([S21](https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm)) "Về cơ chế thử nghiệm có kiểm soát trong lĩnh vực chứng khoán" ([S21](https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm))

**8. PIT on listed securities sales is 0.1% of proceeds.** "thuế suất 0,1% theo từng lần chuyển nhượng" ([S22](https://xaydungchinhsach.chinhphu.vn/thue-thu-nhap-ca-nhan-doi-voi-thu-nhap-tu-chuyen-nhuong-chung-khoan-119260703164200344.htm))

**9. Non-resident foreigners may trade directly or via a representative.** "đối với nhà đầu tư nước ngoài không cư trú, việc đặt lệnh giao dịch chứng khoán được thực hiện thông qua tổ chức kinh doanh chứng khoán nước ngoài đại diện bằng số hiệu tài khoản lưu ký của nhà đầu tư nước ngoài hoặc do nhà đầu tư nước ngoài trực tiếp thực hiện bằng tài khoản giao dịch của chính mình" ([S18](https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166078&dID=174565&filename=VBHN+so+08.pdf))

## Paper-trading options

| Option | Cost | Realism | How long it can run | Label |
|---|---|---|---|---|
| SSI UAT | Free | Simulated account and data; integration testing only; no strategy P&L meaning | Until reset; not a long-run paper track | VERIFIED |
| DNSE Sandbox | Free | Simulated balances and order lifecycle; explicitly not for strategy evaluation | Until reset; not a long-run paper track | VERIFIED |
| Paave virtual portfolio | No price shown (NOT FOUND) | VND 1bn virtual; real HOSE/HNX/UPCoM prices; T+2, price bands, 10 order types, fees and tax | Ongoing | VERIFIED features; cost NOT FOUND |
| VPS SmartEasy | Free app | Derivatives simulator only; gamified; no equity cash leg | Ongoing | VERIFIED (derivatives only) |
| Self-built paper ledger on live broker quotes | Zero data cost (included in API) | High if fills are modelled inside the band, 100-share lots, T+2, 0.03% fee and 0.1% tax; no queue or market impact | Indefinite | RECOMMENDED |

The two broker sandboxes are integration environments, not strategy simulators. DNSE says so outright: "Không thể dùng để đánh giá hiệu quả chiến lược hoặc thuật toán giao dịch" ([S7](https://developers.dnse.com.vn/docs/guide/sandbox/)). Paave is the closest off-the-shelf paper venue because it uses real prices and real rules, but it is a third-party app, its cost is not published on the landing page, and it is manual. A self-built ledger is the only option that can run the agent's own signals for six to twelve months at zero data cost.

## Human-in-the-loop gate

| Pattern | How it works | Broker support | Evidence |
|---|---|---|---|
| Per-order OTP/PIN | The order call carries a fresh PIN or SMS/email OTP. The human is the second factor, per order. | SSI (PIN/OTP; isSave=false). TCBS/DNSE/VPBankS only authenticate at token issuance. | S2, S6, S10 |
| Read-only key separation | One API key for market data, a separate key for trading; revoke the trading key when idle. | SSI (multiple keys with scopes). Not documented at the others. | S1 |
| Daily approve-list | The agent writes a proposed order list before the open; the human edits and approves each line; only approved lines are sent. | Broker-agnostic. SSI FCO can pre-approve conditional triggers, but that is automation and needs legal care. | S1 (FCO; PARTIAL), design |
| Pre-trade caps | Reject orders above 2% NAV, above 5 positions, or after a 1% daily loss. Check buying power before sending. | All brokers enforce cash/price band; SSI exposes maxBuyQty/maxSellQty for a pre-check. None of the four documents a personal loss cap. | S2 |
| Kill switch | Revoke the API key, remove the server IP from the whitelist, cancel open orders. | SSI/DNSE/TCBS key revocation; VPBankS IP whitelist. Cancel open orders via the order API. | S6, S10, S12 |
| Audit trail | Store approver, timestamp, request payload, broker order ID and fills; reconcile daily. | All; required by Circular 121 Art. 16(3)(b). SSI requires an 8-digit requestID per order. | S17, S2 |

The legal baseline is not a product preference. Circular 121 Art. 16(3)(c) requires confirmation with the client before the order enters the trading system. SSI is the only broker in this sample that documents a per-order PIN/OTP path; the others issue a token that stays valid for up to eight hours. If the gate must be broker-enforced per order, SSI is the choice. If the gate is enforced in the agent's own approval UI, TCBS remains viable and much cheaper.

## Recommended path

**Broker: TCBS iFlash OpenAPI. Paper method: a self-built ledger marked to TCBS live quotes.**

TCBS wins on cost: 0.03% all channels versus SSI's 0.15% online (rows 1 and 3). The API is free, self-registration takes place inside TCInvest, real-time prices and portfolio queries are included, and the documented REST guidance of under 10 requests per second is ample for a daily or weekly rebalance of 20-50 names (row 3). The trade-off is the eight-hour JWT and no documented sandbox; the human gate must therefore live in the agent's approval UI, with the order preview, explicit approval and audit log built before the first live call. If broker-enforced per-order OTP is a hard requirement, switch to SSI: free API, UAT, official SDK, per-order PIN/OTP, but 0.15% commission (row 1).

Steps and human checkpoints:

1. Open a TCBS account online or at a branch, and link a bank account. **Human checkpoint: identity and bank verification.**
2. Register iFlash OpenAPI in TCInvest, create the API key, and bind iOTP to the phone. **Human checkpoint: OTP device and key custody.**
3. Run read-only for two weeks: prices, positions, buying power, order history. No order calls.
4. Run the paper ledger for six months. Fill at the next tradable price inside the band, use 100-share lots, model T+2, deduct 0.03% fee and 0.1% sale tax, and compare monthly net NAV with VEOF, VESAF, VMEEF, DCDS and DCDE.
5. Build the daily approve-list: the agent posts proposed orders before 09:00, the human edits and approves each line, and only approved lines are sent. Log the approver, payload, order ID and fill.
6. Start real money at VND 10-20m, maximum five positions, VND 2m per order, 1% daily loss cap. **Human checkpoint: first live order and first weekly reconciliation.**
7. Keep the kill switch tested: revoke the API key, cancel open orders, and confirm the key is dead before the next session.

## Implications for the design

- Build a broker adapter, not a TCBS client: only four of eleven brokers publish a retail order API (one claimed), so switching brokers is a real scenario (rows 1-4 vs 5-11).
- Put the 12bp commission gap into the net-of-fee hurdle: TCBS at 0.03% versus SSI at 0.15% is 0.12% per side, before the 0.1% sale tax (rows 1, 3, legal row 8).
- Treat the human gate as a compliance control, not a UX nicety: Circular 121 requires confirmation before order entry (legal row 2), and the only public SSC position I found treats automated placement as not permitted (legal row 5).
- If the gate must be broker-enforced per order, choose SSI; its NewOrder path supports PIN/OTP and an isSave flag that disables per-transaction authentication, which you should leave off (row 1; human gate 1).
- Do not use broker sandboxes to judge the strategy. DNSE's sandbox explicitly says it is not for strategy or algorithm evaluation (row 2); SSI UAT is for integration (row 1). Build the paper ledger.
- Market data is not a cost line: all four API brokers include it, so the near-zero running cost assumption holds (rows 1-4).
- Rate limits fit daily rebalancing, not intraday: 50k orders/hour at DNSE, no hard REST cap at TCBS with a 10 req/s guidance (rows 2-3). Do not design a high-frequency loop.
- None of the four documents a personal loss cap. Implement pre-trade size, position and daily-loss checks, and treat revocable keys plus the IP whitelist as the kill switch (human gates 4-5).

## What the sources agree on

- SSI, DNSE, TCBS and VPBankS all publish a retail order API in 2026 (VPBankS claimed), and all four attach it to an existing brokerage account (rows 1-4).
- API use is free at SSI and TCBS, and claimed free at VPBankS; DNSE does not publish an API fee on its FAQ (rows 1, 3, 4; DNSE NOT FOUND).
- Trading calls require a second factor: PIN/OTP at SSI, a trading token at DNSE, iOTP at TCBS, MFA at VPBankS (rows 1-4).
- Broker sandboxes are for integration, not for judging a strategy (rows 1-2; DNSE says it explicitly).
- Running the system for others for a fee can cross the unlicensed-services line; self-directed use on your own account is the safe reading (legal row 1).

## Where sources conflict or are thin

- **The central conflict:** in September 2023 the SSC told securities firms to stop automated order placement and said the technology was "chưa được phép thực hiện" (legal row 5). In 2026 SSI, DNSE, TCBS and VPBankS publish order APIs for individuals. I found no public SSC document withdrawing the 2023 position. A human-confirmed order is the safer operating choice; unattended auto-sending is not.
- The draft e-trading circular would regulate API connections, require an API inventory and customer disclosure, but it is still a draft with blank effective date (legal row 6). Do not treat it as law.
- The amended Securities Law creates a sandbox effective 01/3/2027 (legal row 7). I found no provision in it licensing individual algo trading today, and no implementing decree.
- VPBankS facts are PARTIAL: the product and docs pages are behind a Cloudflare WAF that blocked scripted fetches. The free-API claim and the Smart OTP/static-IP conditions come from the official page as indexed, not from a full fetch.
- DNSE's retail commission and API fee are NOT FOUND: the fee page is JavaScript-rendered and returned an empty body. Its rate limits and sandbox facts are verified.
- I found no broker-published equity paper-trading account with live prices. SSI UAT and DNSE Sandbox are integration environments; Paave is third-party and its price is not shown; VPS SmartEasy is derivatives-only.
- Commission schedules change. Verify the TCBS 0.03% and SSI 0.15% at account opening; both pages are dated and linked.
- Foreign-investor rules are only touched lightly (legal row 9). They do not bind a Vietnamese resident individual.

## Sources

S1. SSI Developer Portal - FastConnect V3 FAQ. https://developers.ssi.com.vn/docs/faq/service-overview (accessed 2026-12-04).
S2. SSI FastConnect Trading API specs. https://guide.ssi.com.vn/ssi-products/fastconnect-trading/api-specs (accessed 2026-12-04).
S3. SSI Developer Portal - registration and activation. https://developers.ssi.com.vn/docs/getting-started/registration (accessed 2026-12-04).
S4. SSI fee schedule - active trading. https://www.ssi.com.vn/khach-hang-ca-nhan/bieu-phi/bieu-gia-dich-vu-giao-dich-chu-dong (accessed 2026-12-04).
S5. SSI FastConnect v3 tutorials (official GitHub). https://github.com/SSI-Securities-Inc/ssi-fastconnect-v3-tutorials (accessed 2026-12-04).
S6. DNSE OpenAPI - FAQ. https://developers.dnse.com.vn/docs/guide/faq/ (accessed 2026-12-04).
S7. DNSE OpenAPI - Sandbox. https://developers.dnse.com.vn/docs/guide/sandbox/ (accessed 2026-12-04).
S8. DNSE OpenAPI - API platform overview. https://developers.dnse.com.vn/docs/guide/intro/api_platform/ (accessed 2026-12-04).
S9. TCBS OpenAPI developer portal. https://developers.tcbs.com.vn/ (accessed 2026-12-04).
S10. TCBS OpenAPI - integration workflow. https://developers.tcbs.com.vn/docs/v1.0.0/workflow/ (accessed 2026-12-04).
S11. TCBS fee schedule. https://help.tcbs.com.vn/bieu-phi-dich-vu-chung-khoan/ (dated 2026-10-14).
S12. VPBankS NEO API product page. https://www.vpbanks.com.vn/san-pham/neo-api (accessed 2026-12-04).
S13. VPBankS NEO API launch note. https://www.vpbanks.com.vn/post/neo-invest-neo-api (accessed 2026-12-04).
S14. VPS - existing trading platforms FAQ. https://www.vps.com.vn/ca-nhan/ho-tro/cau-hoi-thuong-gap/cac-nen-tang-giao-dich-hien-co-tai-vps (accessed 2026-12-04).
S15. VNDIRECT - securities services for organisations. https://www.vndirect.com.vn/hieu-ve-vndirect/dich-vu-to-chuc/dich-vu-chung-khoan/ (accessed 2026-12-04).
S16. Law on Securities 54/2019/QH14 (consolidated 2025). https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620160383&dID=167130&filename=VBHN+so+24+-+Luat+CK.pdf (accessed 2026-12-04).
S17. Circular 121/2020/TT-BTC (consolidated, incl. 08/2026 amendment). https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166062&dID=174544&filename=VBHN+so+09.pdf (accessed 2026-12-04).
S18. Circular 120/2020/TT-BTC (consolidated, incl. 08/2026 amendment). https://ssc.gov.vn/cs/idcplg?IdcService=GET_FILE&allowInterrupt=1&dDocName=APPSSCGOVVN1620166078&dID=174565&filename=VBHN+so+08.pdf (accessed 2026-12-04).
S19. VietnamFinance - SSC says legal and technical conditions unsuitable for robot orders. https://vietnamfinance.vn/ubcknn-dieu-kien-phap-ly-va-ha-tang-cong-nghe-chua-phu-hop-de-dat-lenh-bang-robot-d100645.html (dated 2023-09-13).
S20. VietnamNews - SSC to prohibit automated order placement. https://vietnamnews.vn/economy/1593790/ssc-to-prohibit-the-use-of-automated-order-placement.html (dated 2023-09-15).
S21. Government portal - National Assembly passes amended Securities Law. https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm (dated 2026-11-13).
S22. Government portal - PIT on securities transfers under Decree 253/2026. https://xaydungchinhsach.chinhphu.vn/thue-thu-nhap-ca-nhan-doi-voi-thu-nhap-tu-chuyen-nhuong-chung-khoan-119260703164200344.htm (dated 2026-07-03).
S23. Draft circular on electronic trading in securities (consultation). https://cdn.thuvienphapluat.vn/uploads/DanLuat-BanAn/2026/5/du-thao-thong-tu-chung-khoan.pdf (dated 2026-05).
S24. Paave - virtual investing product page. https://www.paave.ai/vi (accessed 2026-12-04).
S25. VPS SmartEasy on Google Play. https://play.google.com/store/apps/details?hl=vi&id=vn.com.vps.smarteasy (dated 2026-10-15).
S26. Yuanta Vietnam official site. https://www.yuanta.com.vn/ (accessed 2026-12-04).
S27. MB Securities official site. https://www.mbs.com.vn/ (accessed 2026-12-04).
S28. HSC official site. https://www.hsc.com.vn/ (accessed 2026-12-04).
S29. KIS Vietnam official site. https://www.kisvn.vn/ (accessed 2026-12-04).
S30. Mirae Asset Vietnam official site. https://www.miraeasset.com.vn/ (accessed 2026-12-04).
S31. Pinetree Securities official site. https://pinetree.vn/ (accessed 2026-12-04).
