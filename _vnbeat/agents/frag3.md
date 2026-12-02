
## 5. Six architecture patterns that separate winners from blow-ups

The empirical record points one way: LLM reasoning adds value in evidence gathering, thesis construction and post-mortem reflection, while sizing, hedging and execution must be deterministic. Every framework that reports a large edge also reports it on a short window without costs; every long-window retest shrinks or reverses the edge.

**P1. LLM writes the thesis, code sets the size.** TradingAgents and FinCon let the model choose position size and both report implausible Sharpe ratios on three-to-eight-month windows. MarketSenseAI converts agent output into a ranked monthly signal and then applies fixed portfolio rules, and it is the only framework here that reports a cost-adjusted number (125.9% becomes 123.0% at 10bps per trade). In practice: agents produce a score and a dated rationale per name; a deterministic optimiser turns scores into weights under a per-name cap, a sector cap and a volatility target.

**P2. Regime gate the VN30F1M hedge, then size it by beta and integer contracts.** FINSABER's regime analysis is the clearest warning: LLM strategies are too conservative in rallies and too aggressive in drawdowns, which is exactly the behaviour a permanent short hedge would amplify. A hedge that switches on only when trend and volatility regimes break costs little to hold off. One VN30F1M contract at 1,900 index points is 190mn VND notional, and a round trip costs about 2 x (2,700 HNX + 2,550 VSDC + 500 to 2,000 broker) = 11,500 to 14,500 VND, roughly 0.006-0.008% of notional. That is cheap enough to open and close within a week, and coarse enough that a 2bn VND book cannot hedge below about 10% of NAV.

**P3. Put a hard turnover and cost gate in front of every decision.** Equity round trips at SSI's 0.15% online rate cost about 0.3% before any sell-side tax. A weekly rebalance of a 25-name book destroys more than a point of annual return at that cost, which is why the design target should be monthly with an event override. rta-bench's finding that a single cash rule moved stock exposure by 30 points shows prompts can steer allocation, but the gate has to be a number in code, not a sentence in a prompt.

**P4. Gate evidence by publication time, not by calendar date.** The 91-paper audit and rta-bench both find that dated retrieval does not prevent a pretrained model from knowing the answer. The pipeline needs an as-of store, a news cut-off at the decision minute, and a check that every number in a thesis traces to a document available before that minute. In Vietnam this is harder than in the US because filing timestamps are inconsistent across SSC, HOSE and vendor feeds.

**P5. Keep episodic memory, but decay it and audit it.** FinCon's conceptual verbal reinforcement is the best-documented memory mechanism, and it is also the most likely to encode hindsight. Store post-mortems keyed by regime and name, retrieve only memories dated before the decision, and retire beliefs that fail two consecutive out-of-sample checks.

**P6. Human approval plus an idempotent execution state machine.** The 8-hour trading token at DNSE and TCBS is a natural approval cadence: one human OTP per session, then machine execution inside it. Every order carries a client reference (SSI clientRequestId, TCBS refId, DNSE nonce), status is reconciled from the order book and execution feed rather than assumed from the HTTP 200, and a kill switch cancels open orders and flattens the hedge. This is also the pattern that keeps the system inside the 2023 SSC posture: the human approves the session and the sizing, the machine executes a pre-approved plan.

## 6. Chart-ready CSV

```csv
framework,year,reported_sharpe,bh_sharpe,cost_included,vn_transfer_score
TradingAgents,2024,8.21,-1.29,no,3
FinCon,2024,0.825,-0.311,no,3
MarketSenseAI 2.0,2025,2.76,2.52,yes,4
AlphaAgents,2025,NA,NA,no,3
QuantHarness,2025,-0.155,NA,no,1
InvestorBench,2024,NA,NA,no,2
AI-Trader,2025,NA,NA,no,3
FinRobot,2024,NA,NA,NA,2
```

Notes for the chart: TradingAgents' 8.21 is the AAPL figure from a 13-week window with no costs, and its B&H counterpart is the same stock. FinCon's 0.825 is the COIN case. MarketSenseAI is the only cost-adjusted pair. QuantHarness' negative Sharpe is its own reported AAPL result with no benchmark Sharpe published.

## 7. What the sources agree on

- Multi-agent LLM systems beat single-agent ones on the same task in the papers that test both (TradingAgents, AlphaAgents, FinCon), but the gain comes from task decomposition and debate, not from better forecasting.
- Costs and window length are what kill the edge: the only cost-adjusted result in the set (MarketSenseAI, 10bps) loses 2.9 points of cumulative return, and the two-decade retest (FINSABER) reverses the earlier advantages.
- Sizing and risk control belong in deterministic code. Every paper that lets the LLM size positions reports extreme Sharpe ratios, and every long-horizon audit finds them non-robust.
- Vietnam's execution rails are further along than the data rails: SSI, DNSE and TCBS all publish equity plus VN30 futures order APIs, and two publish sandboxes or UAT environments.
- The binding constraint on unattended trading in Vietnam is OTP: every broker requires a second factor at token level, with 8-hour token lifetimes at DNSE and TCBS.

## 8. Where sources conflict or are thin

- **Regulation versus product reality.** In September 2023 the SSC told brokers to stop automated order placement and block it. In 2026 SSI, DNSE and TCBS market self-serve order APIs to individuals, and TCBS advertises dat lenh and realtime price and portfolio management for automated trading. The amended Securities Law adds a sandbox but no implementing decree was found. The practical reading is that the API exists, the issue is the investor's mandate, and this needs a lawyer's opinion before any unattended live order.
- **DNSE fee ladder.** The 2026-05-01 notice describes a progressive per-contract fee but publishes the table as an image; the rate itself is NOT FOUND as text. Older DNSE FAQ figures (11,050 VND per contract in a worked example) may not survive the change.
- **Position limits.** The 5,000 / 10,000 / 20,000 contract limits come from a broker restatement, not from a VSDC or HNX document I could open. Treat as PARTIAL.
- **SSI and TCBS sandbox status.** SSI says UAT is released when ready, which is not a date. TCBS documents no sandbox at all. Only DNSE has a documented, self-serve sandbox.
- **Reported Sharpes.** 8.21 (TradingAgents) and 6.39 (FinCon's best asset) are not credible as forward expectations; both come from sub-annual windows without costs. The 2026 audits show that repeated runs of the same model differ by about 5 points of return, so a single run's Sharpe says little.
- **Vietnam-specific agentic evidence.** NOT FOUND. No published study runs a multi-agent system on Vietnamese equities or on VN30 futures. The transfer scores in Table 1 are my judgement, not measurements.
- **VPBankS.** The NEO portal blocked scripted access, so its derivative support is CLAIMED only.

## 9. Sources

1. TradingAgents, Xiao et al., arXiv:2412.20138 (v7, 2025-06-03), https://arxiv.org/html/2412.20138v7
2. FinCon, Li et al., NeurIPS 2024; arXiv:2407.06567, https://arxiv.org/html/2407.06567v3
3. MarketSenseAI 2.0, arXiv:2502.00415, https://arxiv.org/html/2502.00415v1
4. Signal or Noise in Multi-Agent LLM-based Stock Recommendations, arXiv:2604.17327 (2026), https://www.alphaxiv.org/abs/2604.17327
5. AlphaAgents, Zhao et al. (BlackRock), arXiv:2508.11152, https://arxiv.org/html/2508.11152v1
6. QuantHarness (QuantAgent), arXiv:2509.09995 (v4, 2026-07-27), https://arxiv.org/html/2509.09995v4
7. InvestorBench, ACL 2025 Long Papers, https://aclanthology.org/2025.acl-long.126/
8. AI-Trader, arXiv:2512.10971 (2025-12-01), https://arxiv.org/abs/2512.10971
9. FINSABER, Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?, arXiv:2505.07078 (v6, 2026-06-26), https://arxiv.org/abs/2505.07078
10. rta-bench-1, LLM Trading Agents Earn Beta, Not Alpha, arXiv:2611.19530 (2026-11-14), https://arxiv.org/abs/2611.19530
11. Evaluating LLM Trading Agents: A Critical Review of Backtesting Validity and Reporting Practices, arXiv:2611.24133 (2026-11-18), https://arxiv.org/abs/2611.24133
12. Toward Reliable Evaluation of LLM-Based Financial Multi-Agent Systems, arXiv:2603.27539 (2026), https://arxiv.org/abs/2603.27539
13. FinRobot, arXiv:2405.14767, https://arxiv.org/html/2405.14767v1
14. HNX VN30 index futures product specification, https://cms.hnx.vn/vi-vn/huong-dan/chi-tiet-thu-tuc-36-65.html
15. DNSE OpenAPI place order, https://developers.dnse.com.vn/docs/dnse/place-order/
16. DNSE OpenAPI authentication and trading token, https://developers.dnse.com.vn/docs/guide/intro/authentication/
17. DNSE OpenAPI rate limits, https://developers.dnse.com.vn/docs/guide/ratelimits/
18. DNSE OpenAPI sandbox, https://developers.dnse.com.vn/docs/guide/sandbox/
19. DNSE OpenAPI close position, https://developers.dnse.com.vn/docs/dnse/close-position/
20. DNSE notice on the derivative fee schedule from 2026-05-01, https://www.dnse.com.vn/tin-tuc/thong-bao-dieu-chinh-bieu-phi-phai-sinh-tu-ngay-01-05-2026
21. SSI FastConnect API reference, order placement, https://developers.ssi.com.vn/docs/api-reference/trade-order-place
22. SSI FastConnect environments, trading hours and rate limits, https://developers.ssi.com.vn/docs/getting-started/terms-and-environments
23. SSI FastConnect service overview and FAQ, https://developers.ssi.com.vn/docs/faq/service-overview
24. SSI derivative futures fee schedule, https://www.ssi.com.vn/khach-hang-ca-nhan/bieu-gia-dich-vu-ap-dung-cho-tkgd-chung-khoan-phai-sinh
25. SSI derivatives trading rules, https://www.ssi.com.vn/khach-hang-ca-nhan/quy-dinh-giao-dich/quy-dinh-giao-dich-chung-khoan-phai-sinh
26. TCBS OpenAPI derivative place order, https://developers.tcbs.com.vn/docs/v1.0.0/derivative/place-order
27. TCBS OpenAPI workflow and token lifetime, https://developers.tcbs.com.vn/docs/v1.0.0/workflow
28. TCBS OpenAPI stock place order, https://developers.tcbs.com.vn/docs/v1.0.0/stock/place-order
29. TCBS derivative fee schedule, https://help.tcbs.com.vn/bieu-phi-giao-dich-chung-khoan-phai-sinh/
30. VPBankS NEO API portal (HTTP 403 on 2026-11-29), https://neoinvest.vpbanks.com.vn/neo-openapi
31. VPS conditional orders FAQ, https://www.vps.com.vn/ca-nhan/ho-tro/cau-hoi-thuong-gap/vps-co-nhung-loai-lenh-dieu-kien-nao-trong-giao-dich-dau-tu-chung-khoan-phai-sinh
32. State Securities Commission directive on automated order placement, chinhphu.vn, 2023-09-10, https://xaydungchinhsach.chinhphu.vn/yeu-cau-nha-dau-tu-cham-dut-su-dung-hinh-thuc-dat-lenh-tu-dong-119230910115600348.htm
33. National Assembly passes the amended Securities Law, chinhphu.vn, 2026-11-13, https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm
34. Shinhan Securities Vietnam, derivatives trading rules and position limits, https://shinhansec.com.vn/ho-tro/margin-san-pham/quy-dinh-giao-dich-chung-khoan-phai-sinh
