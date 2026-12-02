# -*- coding: utf-8 -*-
"""Build .lavish/2026-11-29-vietnam-beat-funds-blueprint.html from verified primary sources."""
import pathlib

OUT = pathlib.Path("C:/Users/tukum/Downloads/viet-stonk/.lavish/2026-11-29-vietnam-beat-funds-blueprint.html")

SOURCES = [
    (1, "VinaCapital VESAF Monthly Factsheet (30 Sep 2026)", "https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VESAF_Monthly-Factsheet_Sep-2026-EN.pdf", "2026-10-15"),
    (2, "VinaCapital VEOF Monthly Factsheet (30 Sep 2026)", "https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VEOF_Monthly-Factsheet_Sep-2026-EN.pdf", "2026-10-15"),
    (3, "VinaCapital VMEEF Monthly Factsheet (31 Oct 2026)", "https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VMEEF_Monthly-Factsheet_Oct-2026_EN.pdf", "2026-11-15"),
    (4, "Dragon Capital DCDS Report (Oct 2026)", "https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcds_DCDS_202610_VN_5f38e94820.pdf", "2026-10-31"),
    (5, "Dragon Capital DCDE Report (Oct 2026)", "https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcde_DCDE_202610_VN_ec7556d6a3.pdf", "2026-10-31"),
    (6, "Dragon Capital VEIL Factsheet (Oct 2026)", "https://wp-veil-dragoncapital-2024.s3.eu-west-2.amazonaws.com/media/2026/11/VEIL_Factsheet_202610.pdf", "2026-10-31"),
    (7, "VCBF Open-Ended Funds Factsheets (31 Oct 2026)", "https://www.vcbf.com/images/2026/ffs_all_vcbf_31-10-26_merge_1.pdf", "2026-10-31"),
    (8, "SSIAM SSI-SCA Monthly Report (Oct 2026)", "https://ssiam.com.vn/upload/files/QuanLyQuy/Monthly%20Report%20SSI-SCA_10_2026.pdf", "2026-10-31"),
    (9, "PYN Elite Monthly Review & Presentation (Oct-Nov 2026)", "https://www.pyn.fi/wp-content/uploads/2026/11/PYN-Elite-Presentation_EN_Nov_2026_V1.pdf", "2026-11-01"),
    (10, "KIM Vietnam Growth Fund Factsheet (Sep 2026)", "https://koreainvestment.com.vn/storage/sicav/KIM_Vietnam_Growth_Fund_UCITS_Factsheet_-_Sep_2026.pdf", "2026-09-30"),
    (11, "Lumen Vietnam Fund USD-R Factsheet (31 Oct 2026)", "https://vnham.com/media/2531/Lumen-Vietnam-Fund-UCITS,-R-Class-USD-English-Oct-2026.pdf", "2026-10-31"),
    (12, "Thông tư 98/2020/TT-BTC, Công báo 439+440 (Art. 33, 35)", "https://congbaocdn.chinhphu.vn/CongBaoCP/VanBan/2020/11/33373/35094-1-2021439-44098-2020-tt-btc.pdf", "2021-03-12"),
    (13, "Nghị định 155/2020/NĐ-CP (Art. 139 FOL) & 69/2025/NĐ-CP (Bank FOL)", "https://cms.baochinhphu.vn/chinh-sach-moi-co-hieu-luc-tu-thang-5-2025-102250429164101489.htm", "2025-04-29"),
    (14, "Huang, Liu & Shu (2023), Pacific-Basin Finance Journal 82:102176", "https://doi.org/10.1016/j.pacfin.2023.102176", "2023-12-01"),
    (15, "Lefebvre & Mazza (2023), Int. Review of Law and Economics (Insider advance disclosure)", "https://doi.org/10.1016/j.irle.2023.106137", "2023-09-01"),
    (16, "Nguyen, Ha, Vo & Ngo (2026), J. Economics and Finance 50(1) (Margin-cut impact)", "https://doi.org/10.1007/s12197-026-09773-x", "2026-02-01"),
    (17, "Tran, Bui & Nguyen (2025), Int. J. Anal. Appl. 23:237 (HNX 1M reversal)", "https://doi.org/10.28924/2291-8639-23-2025-237", "2025-06-01"),
    (18, "Tran & Le (2025), JEBS HVNH (VN30F1M lead-lag & basis)", "https://jebs.hvnh.edu.vn/index.php/jebs/article/view/5209", "2025-08-01"),
    (19, "Dang & Tran (2019), JAFEB 6(4):19-26 (Vietnam accrual anomaly)", "https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002521719", "2019-11-01"),
    (20, "Fundamental Research Labs, Catalyst Bench v0.5 (Nov 2026)", "https://fundamentalresearchlabs.com", "2026-11-01"),
    (21, "MarketSenseAI 2.0, arXiv:2502.00415", "https://arxiv.org/html/2502.00415v1", "2025-02-01"),
    (22, "TradingAgents, Xiao et al., arXiv:2412.20138v7", "https://arxiv.org/html/2412.20138v7", "2025-06-03"),
    (23, "FinCon, Li et al., NeurIPS 2024 / arXiv:2407.06567v3", "https://arxiv.org/html/2407.06567v3", "2024-12-01"),
    (24, "FINSABER, arXiv:2505.07078v6 (20-year LLM strategy retest)", "https://arxiv.org/abs/2505.07078", "2026-06-26"),
    (25, "rta-bench-1, arXiv:2611.19530 (LLM Trading Agents Earn Beta, Not Alpha)", "https://arxiv.org/abs/2611.19530", "2026-11-14"),
    (26, "91-Paper Backtest Validity Audit, arXiv:2611.24133", "https://arxiv.org/abs/2611.24133", "2026-11-18"),
    (27, "DNSE LightSpeed OpenAPI (Orders, Sandbox, Rate Limits, Auth)", "https://developers.dnse.com.vn/docs/dnse/place-order/", "2026-11-29"),
    (28, "SSI FastConnect API v3 (Trading, Environments, Futures Fees)", "https://developers.ssi.com.vn/docs/api-reference/trade-order-place", "2026-11-29"),
    (29, "TCBS iFlash OpenAPI (Equity, Derivative Orders & Token)", "https://developers.tcbs.com.vn/docs/v1.0.0/derivative/place-order", "2026-11-29"),
    (30, "HNX VN30 Index Futures Product Specification", "https://cms.hnx.vn/vi-vn/huong-dan/chi-tiet-thu-tuc-36-65.html", "2026-11-29"),
    (31, "SSC Directive on Automated Order Placement (Chinhphu.vn)", "https://xaydungchinhsach.chinhphu.vn/yeu-cau-nha-dau-tu-cham-dut-su-dung-hinh-thuc-dat-lenh-tu-dong-119230910115600348.htm", "2023-09-10"),
    (32, "Amended Securities Law Passed with Regulatory Sandbox (Chinhphu.vn)", "https://xaydungchinhsach.chinhphu.vn/quoc-hoi-thong-qua-luat-sua-doi-bo-sung-mot-so-dieu-cua-luat-chung-khoan-119261113094839658.htm", "2026-11-13"),
    (33, "DCVFMVN30 ETF (E1VFVN30) Monthly Report (Oct 2026)", "https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf", "2026-11-20"),
    (34, "DCVFMVN Diamond ETF (FUEVFVND) Monthly Report (Oct 2026)", "https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VNDiamondETF_202610_VIE.pdf", "2026-11-20"),
    (35, "SSIAM ETF Funds Performance Report: FUESSV30, FUESSVFL, FUESSV50 (Oct 2026)", "https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf", "2026-10-31"),
    (36, "VinaCapital VN100 ETF (FUEVN100) Monthly Factsheet (Oct 2026)", "https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VN100-ETF_Monthly-Factsheet_Oct-2026-EN.pdf", "2026-11-15"),
    (37, "DragonX DCVFMVN Mid Cap ETF (FUEDCMID) Product Page", "https://dautu.dragoncapital.com.vn/product/etf/fuedcmid", "2026-11-30"),
    (38, "etf.com.vn 26-ETF October Comparison & Live HOSE Session Data", "https://etf.com.vn/bai-viet/so-sanh-26-etf-thang-10-2026-hieu-suat-dong-von-ngoai-aum", "2026-10-30"),
    (39, "Thông tư 111/2013/TT-BTC (0.1% Securities Transfer Tax on HOSE Sales)", "https://congbao.chinhphu.vn/tai-ve-van-ban-so-111-2013-tt-btc-7822-4293?format=pdf", "2013-08-15"),
    (40, "VanEck Vietnam ETF (VNM) Fact Sheet & SEC Summary Prospectus", "https://www.sec.gov/Archives/edgar/data/1137360/000113736026000473/vaneckvietnametfvnmsumpro-.htm", "2026-10-31"),
    (41, "DWS Xtrackers Vietnam Swap UCITS ETF (XFVT) Factsheet (Sep 2026)", "https://etf.dws.com/en-gb/AssetDownload/Index/4522e0b6-758b-4525-8bf0-e5ff7a56e132/Factsheet.pdf", "2026-09-30"),
    (42, "Fubon FTSE Vietnam ETF (00885.TW) Monthly Report (Sep 2026)", "https://sfiles.cnyes.cool/funds/files/prod/0P0001LX95/monthlyReport.pdf", "2026-09-30"),
    (43, "Global X MSCI Vietnam ETF (VNAM) Fund Page (27 Nov 2026)", "https://www.globalxetfs.com/funds/vnam", "2026-11-27"),
    (44, "HOSE VNINDEX Rules v1.0 (QD 737) & HOSE-Index Ground Rules v4.0 (QD 747)", "https://staticfile.hsx.vn/Uploads/UploadDocuments/2500742/20260929_QD737_SGDHCM_QTCS%20VNINDEX.pdf", "2026-09-29"),
    (45, "HOSE VN Diamond Ground Rules v3.0 (QD 502) & Oct 2026 Basket", "https://staticfile.hsx.vn/Uploads/UploadDocuments/2510736/1.%2020261102%20VNDIAMOND%20ky%2010.2026.pdf", "2026-11-02"),
    (46, "FTSE Vietnam Index Series Ground Rules v4.0 & OECD Capital Market Review 2026", "https://www.oecd.org/en/publications/oecd-capital-market-review-of-viet-nam-2026_7a3aeb01-en/full-report/assessment-and-recommendations_836f8353.html", "2026-08-01"),
]

def fn(*nums):
    return "".join(f'<a class="fn" href="#s{n}" title="{SOURCES[n-1][1]}">[{n}]</a>' for n in nums)

sources_html = "\n".join(
    f'<li id="s{n}"><a href="{url}" target="_blank" rel="noopener">{title}</a> <span class="muted">({dt})</span></li>'
    for n, title, url, dt in SOURCES
)

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Beating Vietnam's Active Funds &amp; Low-Cost Index ETFs</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=JetBrains+Mono:wght@500;700&family=Space+Grotesk:wght@500;700&display=swap">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
<style>
:root {{
  --bg: #f5f8f7; --surface: #ffffff; --surface-2: #ecf2f0; --border: #d3dedb;
  --text: #13201d; --muted: #4f625d; --accent: #0f7a6c; --accent-soft: #dff1ed;
  --ok: #2f855a; --ok-bg: #e4f3ea; --warn: #b7791f; --warn-bg: #fbf0dc; --bad: #c2410c; --bad-bg: #fbe7de;
  --grid: rgba(19,32,29,.08); --s2: #4f7cac; --s3: #8a6fb0;
  --f-display: "Space Grotesk", "Segoe UI", system-ui, sans-serif;
  --f-body: Inter, "Segoe UI", system-ui, -apple-system, sans-serif;
  --f-data: "JetBrains Mono", ui-monospace, Consolas, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #0e1513; --surface: #151e1c; --surface-2: #1c2825; --border: #2b3b37;
  --text: #e9f1ef; --muted: #9db0aa; --accent: #3cc2ae; --accent-soft: rgba(60,194,174,.14);
  --ok: #6fcf97; --ok-bg: rgba(111,207,151,.14); --warn: #e6b75a; --warn-bg: rgba(230,183,90,.14); --bad: #f08a5d; --bad-bg: rgba(240,138,93,.15);
  --grid: rgba(233,241,239,.09); --s2: #7fa8d6; --s3: #b49ad8; color-scheme: dark;
}} }}
:root[data-theme="dark"] {{
  --bg: #0e1513; --surface: #151e1c; --surface-2: #1c2825; --border: #2b3b37;
  --text: #e9f1ef; --muted: #9db0aa; --accent: #3cc2ae; --accent-soft: rgba(60,194,174,.14);
  --ok: #6fcf97; --ok-bg: rgba(111,207,151,.14); --warn: #e6b75a; --warn-bg: rgba(230,183,90,.14); --bad: #f08a5d; --bad-bg: rgba(240,138,93,.15);
  --grid: rgba(233,241,239,.09); --s2: #7fa8d6; --s3: #b49ad8; color-scheme: dark;
}}
*, *::before, *::after {{ box-sizing: border-box; }}
:where(.grid, .flex, .tiles, .two, .cards, .lane, .split) > * {{ min-width: 0; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font-family: var(--f-body); font-size: 15px; line-height: 1.5; overflow-x: hidden; }}
.wrap {{ max-width: 1080px; margin: 0 auto; padding-block: 20px 56px; padding-inline: 16px; display: flex; flex-direction: column; gap: 36px; }}
h1, h2, h3 {{ font-family: var(--f-display); margin: 0; letter-spacing: -.015em; text-wrap: balance; }}
h1 {{ font-size: clamp(26px, 4.8vw, 42px); line-height: 1.08; font-weight: 700; }}
h2 {{ font-size: clamp(20px, 2.8vw, 26px); line-height: 1.2; font-weight: 700; }}
h3 {{ font-size: 15px; line-height: 1.3; font-weight: 700; }}
p {{ margin: 0; }}
a {{ color: var(--accent); }}
.muted {{ color: var(--muted); }}
.small {{ font-size: 13px; }}
.kicker {{ font-family: var(--f-data); font-size: 11px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; color: var(--accent); }}
.fn {{ font-size: 10px; font-weight: 700; color: var(--accent); text-decoration: none; vertical-align: super; margin-left: 1px; font-family: var(--f-data); }}
.fn:hover {{ text-decoration: underline; }}

/* top bar */
.topbar {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }}
.theme-btn {{ font-family: var(--f-data); font-size: 12px; font-weight: 700; background: var(--surface); color: var(--text); border: 1px solid var(--border); border-radius: 999px; padding: 6px 12px; cursor: pointer; min-height: 36px; }}
.theme-btn:hover {{ border-color: var(--accent); color: var(--accent); }}

/* hero */
.hero {{ display: flex; flex-direction: column; gap: 14px; }}
.lede {{ max-width: 72ch; color: var(--muted); font-size: 15px; }}
.tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }}
.tile {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; display: flex; flex-direction: column; gap: 6px; }}
.tile-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
.tile .v {{ font-family: var(--f-display); font-size: 28px; font-weight: 700; line-height: 1.05; font-variant-numeric: tabular-nums; }}
.tile .l {{ font-size: 12.5px; color: var(--muted); }}
.tile.ok .v {{ color: var(--ok); }} .tile.warn .v {{ color: var(--warn); }} .tile.bad .v {{ color: var(--bad); }}

/* chips */
.chip {{ display: inline-flex; align-items: center; font-family: var(--f-data); font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px; white-space: nowrap; letter-spacing: .04em; }}
.chip.ok {{ background: var(--ok-bg); color: var(--ok); }}
.chip.warn {{ background: var(--warn-bg); color: var(--warn); }}
.chip.bad {{ background: var(--bad-bg); color: var(--bad); }}
.chip.acc {{ background: var(--accent-soft); color: var(--accent); }}
.chip.neu {{ background: var(--surface-2); color: var(--muted); }}

/* nav */
.nav {{ display: flex; flex-wrap: wrap; gap: 8px; }}
.nav a {{ font-size: 13px; font-weight: 600; text-decoration: none; color: var(--text); border: 1px solid var(--border); background: var(--surface); padding: 6px 12px; border-radius: 999px; }}
.nav a:hover {{ border-color: var(--accent); color: var(--accent); }}

/* sections */
.act {{ display: flex; flex-direction: column; gap: 16px; scroll-margin-top: 12px; }}
.act-head {{ display: flex; flex-direction: column; gap: 4px; border-top: 2px solid var(--text); padding-top: 12px; }}
.panel {{ background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 16px; display: flex; flex-direction: column; gap: 10px; }}
.cap {{ font-size: 12.5px; color: var(--muted); }}
.two {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }}
.chart {{ position: relative; width: 100%; height: 310px; }}
.chart.tall {{ height: 380px; }}
.chart.short {{ height: 245px; }}

/* cards */
.cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 12px; }}
.card {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; display: flex; flex-direction: column; gap: 8px; }}
.card-top {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }}
.rule {{ margin-top: auto; background: var(--accent-soft); border-radius: 8px; padding: 8px 10px; font-size: 12px; font-family: var(--f-data); line-height: 1.4; overflow-wrap: anywhere; }}
.rule b {{ color: var(--accent); }}
.rule.bad {{ background: var(--bad-bg); }} .rule.bad b {{ color: var(--bad); }}
.rule.warn {{ background: var(--warn-bg); }} .rule.warn b {{ color: var(--warn); }}

/* tables */
.tw {{ width: 100%; overflow-x: auto; }}
table.t {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
table.t th {{ text-align: left; font-family: var(--f-data); font-size: 10.5px; letter-spacing: .05em; text-transform: uppercase; color: var(--muted); background: var(--surface-2); padding: 8px 10px; border-bottom: 1px solid var(--border); }}
table.t td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); vertical-align: top; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }}
table.t tr:last-child td {{ border-bottom: 0; }}
@media (max-width: 640px) {{
  table.t.stackable thead {{ display: none; }}
  table.t.stackable, table.t.stackable tbody, table.t.stackable tr, table.t.stackable td {{ display: block; width: 100%; }}
  table.t.stackable tr {{ border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px; margin-bottom: 8px; background: var(--surface-2); }}
  table.t.stackable td {{ border: 0; padding: 3px 0; }}
  table.t.stackable td[data-l]::before {{ content: attr(data-l) " · "; font-family: var(--f-data); font-size: 10.5px; color: var(--muted); text-transform: uppercase; }}
}}

/* diagram */
.svg-box {{ width: 100%; overflow-x: auto; }}
.svg-box svg {{ width: 100%; height: auto; display: block; min-width: 580px; }}

/* roadmap */
.lane {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }}
.ms {{ background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 14px; display: flex; flex-direction: column; gap: 8px; }}
.ms ul {{ margin: 0; padding-left: 18px; font-size: 13px; display: flex; flex-direction: column; gap: 4px; }}

/* sources */
.src-list {{ margin: 0; padding-left: 20px; font-size: 12.5px; display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 6px 20px; }}
.src-list li {{ overflow-wrap: anywhere; }}
</style>
</head>
<body>
<main class="wrap">

<header class="hero">
  <div class="topbar">
    <span class="kicker">Vietnam Agentic Alpha Blueprint &middot; Updated 30 Nov 2026</span>
    <button id="themeToggle" class="theme-btn" type="button" aria-label="Toggle color theme">Theme: Auto</button>
  </div>
  <h1>Beating Vietnam's Active Funds &amp; Low-Cost Index ETFs</h1>
  <p class="lede">
    Synthesis of 12 active funds, 12 domestic HOSE ETFs, 6 offshore ETFs, 8 index rulebooks, 21 empirical quant signals, 8 agent papers, and 6 Vietnam broker APIs.
    Beating 2.0% TER active funds is the easy bar; the real hurdle is a <strong>0.81% TER domestic ETF (E1VFVN30)</strong> with 0.03% spread and 0.4% cash drag. A small-capital agentic system clears both by owning liquid mid-caps passive ETFs cannot touch, avoiding Vingroup/FOL index traps, and switching a VN30F1M hedge on credit-cycle breaks.
  </p>

  <div class="tiles">
    <div class="tile ok">
      <div class="tile-head"><span class="kicker">Real Passive Hurdle</span><span class="chip ok">BENCHMARK</span></div>
      <div class="v">0.81% TER</div>
      <div class="l">E1VFVN30 (0.03% spread, 0.4% cash) cuts active TER (1.9-2.5%) in half.{fn(1,4,33)}</div>
    </div>
    <div class="tile warn">
      <div class="tile-head"><span class="kicker">2026 YTD Spread</span><span class="chip warn">ETF &gt; ACTIVE</span></div>
      <div class="v">-7.3% vs -9.3%</div>
      <div class="l">Plain VN30/VN100 ETFs beat the median active fund by 2 pp; 0/12 active funds beat VN-Index (-2.4%).{fn(1,4,33,36)}</div>
    </div>
    <div class="tile ok">
      <div class="tile-head"><span class="kicker">Core Quant + Flow</span><span class="chip ok">POST-COST</span></div>
      <div class="v">6 Signals</div>
      <div class="l">Survive 90 bps round trip &amp; long-only: Insider buys, EP value, low turnover, margin-cut exit.{fn(14,15,16)}</div>
    </div>
    <div class="tile bad">
      <div class="tile-head"><span class="kicker">ETF Liquidity Desert</span><span class="chip bad">2 OF 12 LIQUID</span></div>
      <div class="v">0.07B VND/d</div>
      <div class="l">Mid-cap ETF (FUEDCMID) barely trades; 10 of 12 HOSE ETFs carry 0.5-5.2% spreads.{fn(37,38)}</div>
    </div>
  </div>

  <nav class="nav" aria-label="Sections">
    <a href="#hurdle">1. Active Hurdle &amp; Cages</a>
    <a href="#etfs">2. Low-Cost VN ETFs &amp; Indices</a>
    <a href="#alpha">3. Quant + Catalyst Engine</a>
    <a href="#arch">4. System Architecture</a>
    <a href="#exec">5. Broker APIs &amp; Rules</a>
    <a href="#plan">6. 4-Phase Build Plan</a>
    <a href="#sources">Sources ({len(SOURCES)})</a>
  </nav>
</header>

<!-- ACT 1 -->
<section id="hurdle" class="act">
  <div class="act-head">
    <span class="kicker">Act 1 &middot; Active Funds vs. Market</span>
    <h2>Only 3 of 7 active funds beat VN-Index over 5 years &mdash; and a 0.67% VN100 ETF beat DCDS &amp; DCDE</h2>
  </div>

  <div class="two">
    <div class="panel">
      <h3>5-Year Cumulative Return: Active Funds vs. FUEVN100 ETF &amp; VN-Index</h3>
      <div class="chart"><canvas id="cFund5Y"></canvas></div>
      <p class="cap">VND vehicles vs. VN-Index +20.6% (Oct 2021-Oct 2026); USD funds (VEIL, Lumen) vs. +16.0% USD. FUEVN100 (+25.2%) beat both VN-Index and Dragon Capital's DCDS/DCDE.{fn(1,2,4,5,6,7,11,36)}</p>
    </div>
    <div class="panel">
      <h3>Small-Capital Structural Edges Over $50M-$1.3B Funds (/15)</h3>
      <div class="chart"><canvas id="cEdges"></canvas></div>
      <p class="cap">Scored 1-5 each on Magnitude (bps/yr), Persistence, and Automation Ease.{fn(1,6,12,13)}</p>
    </div>
  </div>

  <div class="panel">
    <h3>Why Large Active Funds Are Boxed In (Verified Legal &amp; Liquidity Caps)</h3>
    <div class="tw">
      <table class="t stackable">
        <thead>
          <tr><th>Constraint</th><th>Exact Limit</th><th>Fund Impact</th><th>Our Small-Cap Edge</th><th>Status</th></tr>
        </thead>
        <tbody>
          <tr>
            <td data-l="Constraint"><strong>Circular 98 Diversification</strong>{fn(12)}</td>
            <td data-l="Limit">20% max/issuer, 10% circulating shares, 40% sum of &ge;5% bets (Art. 35)</td>
            <td data-l="Fund Impact">Forces 27-58 names; top 10 = 42-58% NAV in the same liquid banks.</td>
            <td data-l="Our Edge">Concentrate 15-25 highest-conviction names without share-cap ceilings.</td>
            <td data-l="Status"><span class="chip ok">VERIFIED</span></td>
          </tr>
          <tr>
            <td data-l="Constraint"><strong>Liquidity Wall</strong>{fn(1,3,6)}</td>
            <td data-l="Limit">Market ADTV $606M (Oct 2026); VEIL AUM $1.33B</td>
            <td data-l="Fund Impact">A 3% position ($40-54M) takes 90-180 sessions in a $3-6M ADTV mid-cap.</td>
            <td data-l="Our Edge">Zero impact under $1M/position; enter/exit 20B-80B VND mid-caps in 1 session.</td>
            <td data-l="Status"><span class="chip ok">COMPUTED</span></td>
          </tr>
          <tr>
            <td data-l="Constraint"><strong>Redemption Cash Drag</strong>{fn(1,2,3,12)}</td>
            <td data-l="Limit">VESAF 11.9%, VEOF 10.3%, VMEEF 10.3% cash; Art. 33 gates at 10%</td>
            <td data-l="Fund Impact">10-12% dead weight in rallies; forced selling of liquid winners in panics.</td>
            <td data-l="Our Edge">No outside redemptions; hold cash or hedge only on macro regime breaks.</td>
            <td data-l="Status"><span class="chip ok">VERIFIED</span></td>
          </tr>
          <tr>
            <td data-l="Constraint"><strong>Bank &amp; Sector FOL</strong>{fn(13,46)}</td>
            <td data-l="Limit">30% bank cap; OECD puts &gt;80% of HOSE market cap under FOL limits</td>
            <td data-l="Fund Impact">Offshore funds (VEIL, Lumen, PYN) locked out or pay secondary premiums.</td>
            <td data-l="Our Edge">Domestic account faces zero FOL wall on banks, retail (MWG), and IT (FPT).</td>
            <td data-l="Status"><span class="chip ok">VERIFIED</span></td>
          </tr>
          <tr>
            <td data-l="Constraint"><strong>Index Distortion (VIC)</strong>{fn(1,10,44)}</td>
            <td data-l="Limit">VN-Index has zero free-float or weight cap (QD 737); VIC ~19-20.7%</td>
            <td data-l="Fund Impact">Ex-VIC index fell -11.4% YTD vs -2.4% headline; active funds hug banks/VIC.</td>
            <td data-l="Our Edge">Never forced to own uncapped index weight; benchmark vs. E1VFVN30 &amp; ex-VIC.</td>
            <td data-l="Status"><span class="chip warn">DISTORTION</span></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</section>

<!-- ACT 2 (NEW MERGED PASSIVE ETF & INDEX BENCHMARK) -->
<section id="etfs" class="act">
  <div class="act-head">
    <span class="kicker">Act 2 &middot; The Low-Cost Index Hurdle</span>
    <h2>Domestic ETFs halve active fees, but only 2 of 12 are liquid &mdash; and mid-cap passive is dead</h2>
  </div>

  <div class="two">
    <div class="panel">
      <h3>2026 YTD Return: Passive ETFs vs. Median Active Fund (Oct 2026)</h3>
      <div class="chart"><canvas id="cEtfYtd"></canvas></div>
      <p class="cap">E1VFVN30 (-7.3%, 0.81% TER) and FUEVN100 (-7.3%, 0.67% mgmt) beat the median active fund (-9.3%) at half the fee. FUEVFVND (-18.0%) suffered with 0% VIC &amp; 44% banks.{fn(33,34,35,36,40,42)}</p>
    </div>
    <div class="panel">
      <h3>The HOSE ETF Liquidity Desert: 10-Day Median ADTV (VND bn)</h3>
      <div class="chart"><canvas id="cEtfLiq"></canvas></div>
      <p class="cap">E1VFVN30 &amp; FUEVFVND hold 71% of HOSE ETF assets (22.76T VND) and almost all volume. Other ETFs carry 0.5-5.15% spreads (FUEIP100 halted Nov 11-19).{fn(33,34,36,37,38)}</p>
    </div>
  </div>

  <div class="panel">
    <h3>Domestic &amp; Offshore Vietnam Index ETFs: Fee, Liquidity, Vingroup &amp; FOL Audit</h3>
    <div class="tw">
      <table class="t stackable">
        <thead>
          <tr><th>ETF (Listing)</th><th>AUM</th><th>Fee / TER</th><th>Liquidity / Spread</th><th>Index &amp; Concentration Trap</th><th>Verdict</th></tr>
        </thead>
        <tbody>
          <tr>
            <td data-l="ETF"><strong>E1VFVN30</strong> (HOSE){fn(33,44)}</td>
            <td data-l="AUM">$223.6M (5.77T VND)</td>
            <td data-l="Fee">0.65% mgmt / <strong>0.81% TER</strong> (TD 0.25%)</td>
            <td data-l="Liquidity">23.1B VND/d &middot; <strong>0.03%</strong> spread</td>
            <td data-l="Index">VN30: 10% single, <strong>15% group cap</strong>; VIC 11.4%, banks 37%, cash 0.4%</td>
            <td data-l="Verdict"><span class="chip ok">CORE BETA BENCH</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>FUEVN100</strong> (HOSE){fn(36)}</td>
            <td data-l="AUM">$26.5M (683B VND)</td>
            <td data-l="Fee">0.67% mgmt (TER n/f, TE 0.52%)</td>
            <td data-l="Liquidity">1.01B VND/d &middot; 0.04% spread</td>
            <td data-l="Index">VN100 (70 held): 10% cap, no group cap; VIC+VHM 17.7%, +25.2% 5Y</td>
            <td data-l="Verdict"><span class="chip ok">5Y WINNER / THIN</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>FUEVFVND</strong> (HOSE){fn(34,45)}</td>
            <td data-l="AUM">$396.5M (10.23T VND)</td>
            <td data-l="Fee">0.80% mgmt / <strong>1.05% TER</strong> (TD 0.76%)</td>
            <td data-l="Liquidity">15.7B median (89B mean) &middot; 0.37%</td>
            <td data-l="Index">VN Diamond (17 stocks, &ge;95% FOL entry): MWG 15.6%, FPT 14%, banks 44%</td>
            <td data-l="Verdict"><span class="chip warn">FOL PROXY ONLY</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>FUEDCMID</strong> (HOSE){fn(37,38)}</td>
            <td data-l="AUM">$10.4M (269B VND)</td>
            <td data-l="Fee">0.80% mgmt (TER &amp; returns n/f)</td>
            <td data-l="Liquidity"><strong>0.07B VND/d</strong> (unquotable)</td>
            <td data-l="Index">VNMidcap (70 stocks, max 6.0%): clean breadth, down -25% 1Y vs VN30 +2.3%</td>
            <td data-l="Verdict"><span class="chip bad">AGENTIC OPENING</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>VNM</strong> (NYSE Arca){fn(40)}</td>
            <td data-l="AUM">$469.5M</td>
            <td data-l="Fee"><strong>0.66% net TER</strong> (TD -0.84% 1Y)</td>
            <td data-l="Liquidity">Liquid US; physical 61 stocks</td>
            <td data-l="Index">MarketVector 8% single cap, <strong>no group cap</strong>: Vingroup 18.8%; <strong>-2.53%/yr 5Y</strong></td>
            <td data-l="Verdict"><span class="chip bad">5Y LAGGARD</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>XFVT</strong> (Xetra/LSE){fn(41)}</td>
            <td data-l="AUM">$357.4M</td>
            <td data-l="Fee"><strong>0.85% all-in TER</strong></td>
            <td data-l="Liquidity">Synthetic TRS swap</td>
            <td data-l="Index">Left FTSE Vietnam (Oct 2025) for STOXX VN Liquid; ignores FOL wall</td>
            <td data-l="Verdict"><span class="chip warn">OFFSHORE SWAP</span></td>
          </tr>
          <tr>
            <td data-l="ETF"><strong>VNAM / 00885.TW</strong>{fn(42,43,46)}</td>
            <td data-l="AUM">$32.6M / $322M</td>
            <td data-l="Fee">0.51% / <strong>1.22% TER</strong></td>
            <td data-l="Liquidity">VNAM 0.75% bid-ask (&gt; annual fee!)</td>
            <td data-l="Index">VNAM holds <strong>26.6% VIC</strong>; Fubon tracks FTSE VN 30 (excludes &le;2% FOL room)</td>
            <td data-l="Verdict"><span class="chip bad">CAP / FOL TRAPS</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    <p class="cap">HOSE ETF friction: 0.1% sell tax (Circular 111/2013/TT-BTC) + 0.03-0.35% broker fee, T+2 settlement, 100% foreign room on domestic ETF certificates, 100k-unit AP creation lots.{fn(36,39)}</p>
  </div>

  <div class="two">
    <div class="card">
      <div class="card-top"><h3>Where Low-Cost Passive Wins (Don't Fight It)</h3><span class="chip acc">USE AS BETA</span></div>
      <div class="rule"><b>1. Plain Large-Cap Beta:</b> E1VFVN30 (0.81% TER, 0.25% TD, 0.03% spread, 0.4% cash) beats active funds by 1.1-1.5 pp/yr in fees alone (~7-8% over 5Y).{fn(33)}</div>
      <div class="rule"><b>2. Zero Cash Drag &amp; 100% Foreign Room:</b> Domestic ETFs stay 99.6% invested and carry no foreign cap at the certificate level.{fn(33,36)}</div>
      <div class="rule"><b>System Rule:</b> Never churn VN30 mega-caps at 90 bps round trip. Benchmark our agentic book net-of-cost against <b>E1VFVN30</b>, and park idle risk-on cash in E1VFVN30 when &lt;15 names pass our filters.</div>
    </div>
    <div class="card">
      <div class="card-top"><h3>Where Our Agentic System Beats ETFs (4 Gaps)</h3><span class="chip ok">ALPHA EDGE</span></div>
      <div class="rule"><b>1. Mid-Cap Vacuum:</b> FUEDCMID trades 0.07B VND/day (uninvestable). Our 112-stock universe (&ge;20B ADTV) accesses mid-caps directly with zero ETF spread.{fn(37,38)}</div>
      <div class="rule"><b>2. Cap &amp; FOL Blind Spots:</b> VN-Index is uncapped (20% VIC); FTSE excludes FOL-full winners (&le;2% room); Diamond is 44% banks. A domestic account owns FPT/MWG/PNJ directly without paying Diamond's basket drag.{fn(34,44,46)}</div>
      <div class="rule"><b>3. Crash Defense &amp; Flow Alpha:</b> Passive ETFs eat 100% of every -40% credit bust and never exit margin-cut losers (-5.0 pp/30d) or buy insider requests (+1.50%/30d).{fn(15,16)}</div>
    </div>
  </div>
</section>

<!-- ACT 3 -->
<section id="alpha" class="act">
  <div class="act-head">
    <span class="kicker">Act 3 &middot; The Signal Stack</span>
    <h2>Combine 6 post-cost quant/flow signals with 12 quarterly VAS catalysts</h2>
  </div>

  <div class="panel">
    <h3>21 Vietnam Quant &amp; Flow Signals Ranked for Long-Only + 90 bps Round-Trip Cost (/20)</h3>
    <div class="chart tall"><canvas id="cQuant"></canvas></div>
    <p class="cap">Teal = Core deploy (&ge;15/20), Amber = Satellite (13-14), Rust = Reject (&le;12; wiped out by 90 bps round trip or T+2.5).{fn(14,15,16,17,18,19)}</p>
  </div>

  <div class="two">
    <div class="card">
      <div class="card-top"><h3>Long Engine (What to Buy)</h3><span class="chip ok">CORE LONG</span></div>
      <p class="small muted">Low turnover, long-leg alpha that survives 45 bps one-way friction.</p>
      <div class="rule"><b>1. Insider Pre-Trade Buys (18/20):</b> VN requires advance notice; +1.50% over 30 sessions (p&lt;0.01). Trade the request, not completion.{fn(15)}</div>
      <div class="rule"><b>2. Earnings Yield EP (17/20):</b> +5.78%/yr (t=2.08); beats book-to-market (t=-0.23) on HOSE+HNX. Rebalance annually.{fn(14)}</div>
      <div class="rule"><b>3. Low 12M Turnover (16/20):</b> High-turnover retail darlings lag by -1.44%/mo (t=-3.45). Hold quiet compounders.{fn(14)}</div>
      <div class="rule"><b>4. Catalyst Bench Deep Slice:</b> Frontier LLM analysts on 15-25 names/wk for monthly prints (MWG), legal unblocking, SBV quotas, and tariff mispricings (~$134/wk).{fn(20)}</div>
    </div>

    <div class="card">
      <div class="card-top"><h3>Avoidance Engine (No-Short Substitute)</h3><span class="chip bad">HARD EXCLUDE</span></div>
      <p class="small muted">Vietnam has 0% single-stock shorting. Skipping losers captures half the L/S spread.</p>
      <div class="rule bad"><b>1. Margin-Cut Exit (17/20):</b> Broker removal from margin list triggers -5.0 pp over 30 sessions with zero mean reversion. Exit same day.{fn(16)}</div>
      <div class="rule bad"><b>2. Executive Pre-Trade Sells (18/20):</b> Insider sale requests average -2.39% (-4.5% to -6.2% for execs in mid/large caps) over 30 days.{fn(15)}</div>
      <div class="rule bad"><b>3. High-Accrual &amp; VAS Traps:</b> Strip unrealized FX (Acct 413), related-party sales, and real-estate pre-sales (Circular 99/2025) before scoring.{fn(19)}</div>
      <div class="rule bad"><b>4. Reject Short-Horizon Chasing:</b> 4W/1W momentum (77% cost haircut), limit-up chasing (queue lock), and proprietary desk flow (warrant-hedge noise).{fn(14,17)}</div>
    </div>
  </div>
</section>

<!-- ACT 4 -->
<section id="arch" class="act">
  <div class="act-head">
    <span class="kicker">Act 4 &middot; Agentic System Blueprint</span>
    <h2>LLM writes the thesis; deterministic code sets size, E1VFVN30 idle beta, and VN30F1M hedge</h2>
  </div>

  <div class="panel">
    <h3>5-Layer Hybrid Architecture (Catalyst Bench + MarketSenseAI 2.0 + Core-Satellite ETF Parking)</h3>
    <div class="svg-box">
      <svg viewBox="0 0 980 350" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="5-layer Vietnam agentic investing system architecture">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)"/>
          </marker>
        </defs>
        <!-- Layer 1 -->
        <rect x="10" y="16" width="175" height="318" rx="10" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="22" y="38" font-family="var(--f-data)" font-size="11" font-weight="700" fill="var(--accent)">L1 &middot; PIT DATA</text>
        <rect x="20" y="50" width="155" height="62" rx="7" fill="var(--surface)" stroke="var(--border)"/>
        <text x="28" y="70" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--text)">Official Filings</text>
        <text x="28" y="88" font-family="var(--f-body)" font-size="11" fill="var(--muted)">SSC IDS, HOSE, HNX</text>
        <text x="28" y="103" font-family="var(--f-body)" font-size="11" fill="var(--muted)">VSDC actions, Dual OCR</text>
        <rect x="20" y="122" width="155" height="62" rx="7" fill="var(--surface)" stroke="var(--border)"/>
        <text x="28" y="142" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--text)">Market &amp; Flow</text>
        <text x="28" y="160" font-family="var(--f-body)" font-size="11" fill="var(--muted)">WiFeed / VNDirect</text>
        <text x="28" y="175" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Insider &amp; margin notices</text>
        <rect x="20" y="194" width="155" height="128" rx="7" fill="var(--accent-soft)" stroke="var(--accent)"/>
        <text x="28" y="214" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--accent)">Immutable PIT Store</text>
        <text x="28" y="232" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">knowledge_time &lt;= T</text>
        <text x="28" y="248" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">VAS bridge (core EPS)</text>
        <text x="28" y="264" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">raw price + adj factor</text>
        <text x="28" y="280" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">delisted / UPCoM IDs</text>
        <text x="28" y="302" font-family="var(--f-body)" font-size="10.5" fill="var(--muted)">Blocks look-ahead bias</text>

        <!-- Arrows 1->2 -->
        <line x1="185" y1="80" x2="210" y2="80" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>
        <line x1="185" y1="175" x2="210" y2="175" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>
        <line x1="185" y1="270" x2="210" y2="270" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 2 -->
        <rect x="212" y="16" width="215" height="318" rx="10" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="224" y="38" font-family="var(--f-data)" font-size="11" font-weight="700" fill="var(--accent)">L2 &middot; 3 ALPHA ENGINES</text>
        <rect x="222" y="50" width="195" height="82" rx="7" fill="var(--surface)" stroke="var(--ok)" stroke-width="1.5"/>
        <text x="230" y="70" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--ok)">A. Quant &amp; Flow Scorer</text>
        <text x="230" y="88" font-family="var(--f-body)" font-size="11" fill="var(--text)">EP value + low 12M turnover</text>
        <text x="230" y="103" font-family="var(--f-body)" font-size="11" fill="var(--text)">Insider buys + margin-cut exit</text>
        <text x="230" y="120" font-family="var(--f-data)" font-size="10" fill="var(--muted)">100% deterministic &middot; 112 names</text>

        <rect x="222" y="142" width="195" height="90" rx="7" fill="var(--surface)" stroke="var(--accent)" stroke-width="1.5"/>
        <text x="230" y="162" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--accent)">B. Hybrid LLM Analysts</text>
        <text x="230" y="180" font-family="var(--f-body)" font-size="11" fill="var(--text)">1 cheap thematic sorter (80-112)</text>
        <text x="230" y="195" font-family="var(--f-body)" font-size="11" fill="var(--text)">Deep bull/bear on top 15-25</text>
        <text x="230" y="210" font-family="var(--f-body)" font-size="11" fill="var(--text)">Monthly prints, audits, policy</text>
        <text x="230" y="224" font-family="var(--f-data)" font-size="10" fill="var(--muted)">~$134/wk &middot; cited rationales</text>

        <rect x="222" y="242" width="195" height="80" rx="7" fill="var(--surface)" stroke="var(--warn)" stroke-width="1.5"/>
        <text x="230" y="262" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--warn)">C. Macro Cycle Filter</text>
        <text x="230" y="280" font-family="var(--f-body)" font-size="11" fill="var(--text)">Credit-GDP &gt; 10pp bust watch</text>
        <text x="230" y="295" font-family="var(--f-body)" font-size="11" fill="var(--text)">CPI &gt; 5%, SBV rate cut, VN30F1M basis</text>
        <text x="230" y="312" font-family="var(--f-data)" font-size="10" fill="var(--muted)">Sets equity beta &amp; hedge switch</text>

        <!-- Arrows 2->3 -->
        <line x1="427" y1="90" x2="452" y2="145" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>
        <line x1="427" y1="185" x2="452" y2="185" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>
        <line x1="427" y1="280" x2="452" y2="230" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 3 -->
        <rect x="454" y="16" width="210" height="318" rx="10" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="466" y="38" font-family="var(--f-data)" font-size="11" font-weight="700" fill="var(--accent)">L3 &middot; CODE PM &amp; RISK</text>
        <rect x="464" y="50" width="190" height="126" rx="7" fill="var(--surface)" stroke="var(--border)"/>
        <text x="472" y="69" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--text)">Deterministic Sizer</text>
        <text x="472" y="86" font-family="var(--f-body)" font-size="11" fill="var(--muted)">No LLM sizing allowed</text>
        <text x="472" y="102" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">15-25 names &middot; max 10%/stock</text>
        <text x="472" y="118" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">max 35%/sector &middot; ADTV &ge;20B</text>
        <text x="472" y="134" font-family="var(--f-data)" font-size="10.5" fill="var(--accent)">Idle risk-on &rarr; E1VFVN30</text>
        <text x="472" y="150" font-family="var(--f-data)" font-size="10.5" fill="var(--text)">90 bps RT hurdle &middot; monthly</text>
        <text x="472" y="166" font-family="var(--f-data)" font-size="10.5" fill="var(--bad)">Event override: margin-cut</text>

        <rect x="464" y="186" width="190" height="63" rx="7" fill="var(--warn-bg)" stroke="var(--warn)"/>
        <text x="472" y="205" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--warn)">VN30F1M Regime Switch</text>
        <text x="472" y="222" font-family="var(--f-body)" font-size="11" fill="var(--text)">OFF in normal/bull tape</text>
        <text x="472" y="237" font-family="var(--f-body)" font-size="11" fill="var(--text)">ON on trend/vol break (08:45)</text>

        <rect x="464" y="259" width="190" height="63" rx="7" fill="var(--surface)" stroke="var(--border)"/>
        <text x="472" y="278" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--text)">Decaying Post-Mortem</text>
        <text x="472" y="295" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Keyed by regime + ticker</text>
        <text x="472" y="310" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Retire beliefs after 2 OOS fails</text>

        <!-- Arrow 3->4 -->
        <line x1="664" y1="175" x2="690" y2="175" stroke="var(--accent)" stroke-width="2" marker-end="url(#arr)"/>

        <!-- Layer 4 -->
        <rect x="692" y="16" width="278" height="318" rx="10" fill="var(--surface-2)" stroke="var(--border)" stroke-width="1.5"/>
        <text x="704" y="38" font-family="var(--f-data)" font-size="11" font-weight="700" fill="var(--accent)">L4 &middot; SUPERVISED EXECUTION</text>
        <rect x="702" y="50" width="258" height="82" rx="7" fill="var(--bad-bg)" stroke="var(--bad)" stroke-width="1.5"/>
        <text x="712" y="70" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--bad)">Human Approval + 8h OTP</text>
        <text x="712" y="88" font-family="var(--f-body)" font-size="11" fill="var(--text)">Review proposed rebalance batch</text>
        <text x="712" y="103" font-family="var(--f-body)" font-size="11" fill="var(--text)">1 SmartOTP unlocks 8h trading token</text>
        <text x="712" y="120" font-family="var(--f-data)" font-size="10" fill="var(--bad)">Aligns with 2023 SSC directive</text>

        <rect x="702" y="142" width="258" height="90" rx="7" fill="var(--surface)" stroke="var(--ok)" stroke-width="1.5"/>
        <text x="712" y="162" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--ok)">Broker Execution Rail</text>
        <text x="712" y="180" font-family="var(--f-body)" font-size="11" fill="var(--text)">Primary: DNSE (Sandbox + Eq + VN30F)</text>
        <text x="712" y="195" font-family="var(--f-body)" font-size="11" fill="var(--text)">Alt: SSI FastConnect v3 (WS signed)</text>
        <text x="712" y="210" font-family="var(--f-body)" font-size="11" fill="var(--text)">Idempotent refId + kill switch</text>
        <text x="712" y="224" font-family="var(--f-data)" font-size="10" fill="var(--muted)">LO / ATO / ATC / STOP / OCO</text>

        <rect x="702" y="242" width="258" height="80" rx="7" fill="var(--surface)" stroke="var(--border)"/>
        <text x="712" y="262" font-family="var(--f-display)" font-size="12.5" font-weight="700" fill="var(--text)">Weekly Audit &amp; Attribution</text>
        <text x="712" y="280" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Score vs. E1VFVN30 &amp; ex-VIC</text>
        <text x="712" y="295" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Check every citation &amp; factor beta</text>
        <text x="712" y="310" font-family="var(--f-body)" font-size="11" fill="var(--muted)">Deflated Sharpe over 26-39 weeks</text>
      </svg>
    </div>
  </div>

  <div class="two">
    <div class="panel">
      <h3>2024-2026 Agentic Frameworks: Reported Sharpe vs. Reality</h3>
      <div class="chart short"><canvas id="cAgents"></canvas></div>
      <p class="cap">MarketSenseAI 2.0 (LLM signal + rule portfolio) is the only cost-adjusted winner (123% vs 73.5% S&amp;P 100).{fn(21,22,23,24,25,26)}</p>
    </div>
    <div class="card">
      <div class="card-top"><h3>Why Most LLM Trading Bots Fail OOS</h3><span class="chip bad">AUDIT WARNING</span></div>
      <div class="rule bad"><b>FINSABER (20-yr, 100+ stocks):</b> FinMem &amp; FinAgent lose their edge over full cycles; too timid in rallies, too aggressive in crashes.{fn(24)}</div>
      <div class="rule warn"><b>rta-bench-1 (91 runs, Nov 2026):</b> With publication-minute news cutoffs, zero LLM alpha passed a t-test; beta explained the spread.{fn(25)}</div>
      <div class="rule"><b>Design Fix:</b> Never let an LLM pick portfolio weights or trade intraday bars. Use LLMs strictly for Vietnamese PDF parsing, catalyst scoring, and adversarial red-teaming.{fn(20,21,26)}</div>
    </div>
  </div>
</section>

<!-- ACT 5 -->
<section id="exec" class="act">
  <div class="act-head">
    <span class="kicker">Act 5 &middot; Live Rails &amp; Compliance</span>
    <h2>Three brokers offer Equity + VN30F1M APIs; only DNSE has a self-serve sandbox</h2>
  </div>

  <div class="panel">
    <div class="tw">
      <table class="t stackable">
        <thead>
          <tr><th>Broker</th><th>Equity + VN30F1M</th><th>Sandbox</th><th>Auth / Automation</th><th>Costs &amp; Rate Limits</th><th>Fit</th></tr>
        </thead>
        <tbody>
          <tr>
            <td data-l="Broker"><strong>DNSE LightSpeed</strong>{fn(27)}</td>
            <td data-l="APIs">YES + YES (NORMAL, STOP, OCO, close/reverse)</td>
            <td data-l="Sandbox"><span class="chip ok">YES &middot; SELF-SERVE</span></td>
            <td data-l="Auth">API key + HMAC + <strong>8h trading token</strong> via daily OTP</td>
            <td data-l="Costs">50k/hr, 100k/day; HNX 2.7k + VSDC 2.55k + progressive ladder</td>
            <td data-l="Fit"><span class="chip ok">PRIMARY</span></td>
          </tr>
          <tr>
            <td data-l="Broker"><strong>SSI FastConnect v3</strong>{fn(28)}</td>
            <td data-l="APIs">YES + YES (LO/ATO/ATC/FCO, WS RSA+SHA256)</td>
            <td data-l="Sandbox"><span class="chip warn">UAT ON REQUEST</span></td>
            <td data-l="Auth">API key + JWT + OTP via SMS/Email</td>
            <td data-l="Costs">0.15% online eq; 500-2,000 VND/ctr + 5,250 exch/VSDC</td>
            <td data-l="Fit"><span class="chip ok">HEDGE ALT</span></td>
          </tr>
          <tr>
            <td data-l="Broker"><strong>TCBS iFlash</strong>{fn(29)}</td>
            <td data-l="APIs">YES + YES (SLP stop/take-profit, ABI offset)</td>
            <td data-l="Sandbox"><span class="chip bad">NOT FOUND</span></td>
            <td data-l="Auth">API key + iOTP &rarr; <strong>8h JWT</strong></td>
            <td data-l="Costs">0 broker fut fee (pass-through 5,250 VND/ctr); limits n/f</td>
            <td data-l="Fit"><span class="chip warn">LOW-FEE ALT</span></td>
          </tr>
          <tr>
            <td data-l="Broker"><strong>VPBankS / VPS / MBS / Vietcap</strong></td>
            <td data-l="APIs">VPBankS claimed (403 blocked); others NO public API</td>
            <td data-l="Sandbox"><span class="chip neu">NONE</span></td>
            <td data-l="Auth">N/A</td>
            <td data-l="Costs">Retail app only</td>
            <td data-l="Fit"><span class="chip bad">SKIP</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="rule warn">
      <b>Compliance Posture (2026-11-30):</b> The 10 Sep 2023 SSC directive ordered brokers to halt unattended automated order placement.{fn(31)}
      The National Assembly passed the amended Securities Law with a regulatory sandbox on 13 Nov 2026, but implementing decrees are not yet issued.{fn(32)}
      <strong>Rule:</strong> Run as supervised decision-support where the human approves each session's order batch via the daily 8-hour OTP token.
    </div>
  </div>
</section>

<!-- ACT 6 -->
<section id="plan" class="act">
  <div class="act-head">
    <span class="kicker">Act 6 &middot; Execution Roadmap</span>
    <h2>4 phases sized in build sessions and pass/fail checks</h2>
  </div>

  <div class="lane">
    <div class="ms">
      <div class="card-top"><span class="kicker">Phase 0</span><span class="chip acc">2-3 SESSIONS</span></div>
      <h3>PIT Store &amp; Security Master</h3>
      <ul>
        <li>DuckDB/Postgres schema with <code>knowledge_time</code>, <code>doc_hash</code>, raw close + adj factors.</li>
        <li>Ingest 112 liquid names (&ge;20B VND ADTV), E1VFVN30/FUEVN100 NAV, insider &amp; margin-cut feeds.</li>
        <li>VAS core-earnings bridge (strip Acct 413 FX &amp; RE pre-sales).</li>
      </ul>
      <div class="rule"><b>Check:</b> Zero look-ahead violations on 3 restated BCTC test cases (incl. BGE).</div>
    </div>

    <div class="ms">
      <div class="card-top"><span class="kicker">Phase 1</span><span class="chip acc">2-3 SESSIONS</span></div>
      <h3>Quant Core + Avoidance Backtest</h3>
      <ul>
        <li>Code EP value + low 12M turnover + insider buys + margin-cut exit.</li>
        <li>Apply 45 bps one-way cost, T+2.5, 7% limit-lock rules, and E1VFVN30 idle parking.</li>
        <li>Test regime-switched VN30F1M hedge across 2022 bust &amp; 2025 tariff shock.</li>
      </ul>
      <div class="rule"><b>Check:</b> Positive net alpha vs. E1VFVN30 (0.81% TER), FUEVN100, and VESAF/DCDS.</div>
    </div>

    <div class="ms">
      <div class="card-top"><span class="kicker">Phase 2</span><span class="chip warn">3-4 SESSIONS</span></div>
      <h3>Hybrid LLM Analysts + DNSE Sandbox</h3>
      <ul>
        <li>Weekly thematic sorter (80-112 names) &rarr; frontier deep analyst on top 15-25.</li>
        <li>Wire deterministic sizer to DNSE LightSpeed Sandbox API.</li>
        <li>Run 8-12 weeks of paper shadow with citation &amp; PBO audit.</li>
      </ul>
      <div class="rule warn"><b>Human Checkpoint:</b> Open DNSE account, verify sandbox fills, audit 20 cited claims.</div>
    </div>

    <div class="ms">
      <div class="card-top"><span class="kicker">Phase 3</span><span class="chip ok">LIVE PILOT</span></div>
      <h3>Supervised Live Capital</h3>
      <ul>
        <li>Deploy pilot capital with daily 8h OTP approval workflow.</li>
        <li>Monthly base rebalance + same-day margin-cut / insider event overrides.</li>
        <li>Score live IR vs. E1VFVN30 over 26-39 weeks before scaling position size.</li>
      </ul>
      <div class="rule"><b>Kill Switch:</b> Auto-flatten VN30F1M and halt new buys if drawdown breaches -10% vs. E1VFVN30.</div>
    </div>
  </div>
</section>

<!-- SOURCES -->
<section id="sources" class="act">
  <div class="act-head">
    <span class="kicker">Verified Primary Sources</span>
    <h2>{len(SOURCES)} direct factsheets, index rulebooks, papers, legal texts, and broker APIs</h2>
  </div>
  <div class="panel">
    <ol class="src-list">
      {sources_html}
    </ol>
  </div>
</section>

</main>
<script>
const root = document.documentElement;
const btn = document.getElementById('themeToggle');
let mode = 'auto';
function applyTheme() {{
  if (mode === 'auto') {{ root.removeAttribute('data-theme'); btn.textContent = 'Theme: Auto'; }}
  else {{ root.setAttribute('data-theme', mode); btn.textContent = mode === 'dark' ? 'Theme: Dark' : 'Theme: Light'; }}
  renderCharts();
}}
btn.addEventListener('click', () => {{
  mode = mode === 'auto' ? 'dark' : (mode === 'dark' ? 'light' : 'auto');
  applyTheme();
}});

function cssVar(n) {{ return getComputedStyle(root).getPropertyValue(n).trim(); }}
let charts = [];
function renderCharts() {{
  charts.forEach(c => c.destroy());
  charts = [];
  const text = cssVar('--text'), muted = cssVar('--muted'), grid = cssVar('--grid');
  const acc = cssVar('--accent'), ok = cssVar('--ok'), warn = cssVar('--warn'), bad = cssVar('--bad'), s2 = cssVar('--s2');

  Chart.defaults.color = muted;
  Chart.defaults.font.family = 'Inter, system-ui, sans-serif';
  Chart.defaults.font.size = 11.5;

  // Chart 1: 5Y Fund + FUEVN100 ETF Returns vs VN-Index
  charts.push(new Chart(document.getElementById('cFund5Y'), {{
    type: 'bar',
    data: {{
      labels: ['VCBF-BCF (VND)', 'VEOF (VND)', 'VESAF (VND)', 'FUEVN100 ETF (VND)', 'VN-Index (VND)', 'DCDS (VND)', 'VN-Index (USD)', 'Lumen (USD)', 'DCDE (VND)', 'VEIL (USD)'],
      datasets: [{{
        label: '5Y Cumulative Return (%)',
        data: [31.6, 30.7, 27.6, 25.2, 20.6, 17.8, 16.0, 5.1, -4.3, -10.2],
        backgroundColor: [ok, ok, ok, acc, s2, warn, s2, warn, bad, bad],
        borderRadius: 5
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }}, tooltip: {{ callbacks: {{ label: ctx => (ctx.raw > 0 ? '+' : '') + ctx.raw + '%' }} }} }},
      scales: {{
        x: {{ grid: {{ color: grid }}, ticks: {{ callback: v => v + '%' }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text }} }}
      }}
    }}
  }}));

  // Chart 2: Structural Edges (/15)
  charts.push(new Chart(document.getElementById('cEdges'), {{
    type: 'bar',
    data: {{
      labels: ['Fee drag avoided (150-250 bps)', 'Mid/small-cap capacity (300-500)', 'Zero impact <$1M (100-250)', 'No 10-12% cash drag (50-120)', 'No redemption panics (50-150)', 'Ex-VIC freedom (80-200)', 'CEF discount buy (VEIL -12.7%)', 'Event/flow timing (50-150)'],
      datasets: [{{
        label: 'Score (/15)',
        data: [15, 14, 14, 12, 11, 11, 11, 8],
        backgroundColor: [ok, ok, ok, acc, acc, acc, warn, muted],
        borderRadius: 5
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }} }},
      scales: {{
        x: {{ min: 0, max: 16, grid: {{ color: grid }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text }} }}
      }}
    }}
  }}));

  // Chart 3: 2026 YTD Return: Passive ETFs vs Active Median
  charts.push(new Chart(document.getElementById('cEtfYtd'), {{
    type: 'bar',
    data: {{
      labels: [
        'VN-Index (uncapped VIC)',
        'E1VFVN30 ETF (0.81% TER)',
        'FUEVN100 ETF (0.67% fee)',
        'FUESSV30 ETF (0.55% fee)',
        'FUESSVFL ETF (0.65% fee)',
        'Active VND Median (~2.1% TER)',
        'VNM Offshore ETF (0.66% TER)',
        'DCDS Active (2.1% TER)',
        'FUEVFVND Diamond (1.05% TER)'
      ],
      datasets: [{{
        label: '2026 YTD NAV Return (%)',
        data: [-2.4, -7.3, -7.3, -7.8, -8.7, -9.3, -10.8, -14.8, -18.0],
        backgroundColor: [s2, acc, acc, acc, warn, warn, bad, bad, bad],
        borderRadius: 5
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }}, tooltip: {{ callbacks: {{ label: ctx => ctx.raw + '% YTD' }} }} }},
      scales: {{
        x: {{ min: -20, max: 0, grid: {{ color: grid }}, ticks: {{ callback: v => v + '%' }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text }} }}
      }}
    }}
  }}));

  // Chart 4: Domestic HOSE ETF Liquidity Desert (10d median ADTV, VND bn)
  charts.push(new Chart(document.getElementById('cEtfLiq'), {{
    type: 'bar',
    data: {{
      labels: [
        'E1VFVN30 (0.03% spread)',
        'FUEVFVND (0.37% spread)',
        'FUEVN100 (0.04% spread)',
        'FUESSVFL (1.48% spread)',
        'FUESSV30 (2.83% spread)',
        'FUEDCMID Midcap (n/f)',
        'FUESSV50 (0.23% spread)',
        'FUEKIV30 (2.55% spread)',
        'FUEIP100 (5.15%, halted)'
      ],
      datasets: [{{
        label: '10-Day Median ADTV (VND bn)',
        data: [23.1, 15.7, 1.01, 0.33, 0.20, 0.07, 0.06, 0.03, 0.00],
        backgroundColor: [ok, ok, warn, bad, bad, bad, bad, bad, bad],
        borderRadius: 5
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }}, tooltip: {{ callbacks: {{ label: ctx => ctx.raw + 'B VND/day' }} }} }},
      scales: {{
        x: {{ min: 0, max: 25, grid: {{ color: grid }}, ticks: {{ callback: v => v + 'B' }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text }} }}
      }}
    }}
  }}));

  // Chart 5: Quant & Flow Signals (/20)
  const qLabels = [
    'Insider pre-trade buy', 'Earnings-yield value (EP)', 'Margin-cut avoidance',
    'Low 12M turnover leg', 'Nominal low price', 'Size (small-cap tilt)',
    'Low volatility', 'VN30F1M basis (hedge)', '52-week high proximity',
    'Foreign net flow (20d)', 'Profitability (OP/ROE)', 'Accruals avoidance',
    '1-month reversal (HNX)', 'Momentum 6-12M', 'Amihud illiquidity',
    'Prop-desk net flow', 'Weekly 4W/1W mom', 'Limit-hit chasing'
  ];
  const qScores = [18,17,17,16,16,15,15,15,14,14,14,14,13,13,12,11,10,8];
  const qColors = qScores.map(s => s >= 15 ? ok : (s >= 13 ? warn : bad));
  charts.push(new Chart(document.getElementById('cQuant'), {{
    type: 'bar',
    data: {{
      labels: qLabels,
      datasets: [{{ label: 'Score (/20)', data: qScores, backgroundColor: qColors, borderRadius: 4 }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }} }},
      scales: {{
        x: {{ min: 0, max: 20, grid: {{ color: grid }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text, font: {{ size: 11 }} }} }}
      }}
    }}
  }}));

  // Chart 6: Agentic Frameworks VN Transferability (/5)
  charts.push(new Chart(document.getElementById('cAgents'), {{
    type: 'bar',
    data: {{
      labels: ['MarketSenseAI 2.0 (cost-adj)', 'TradingAgents (no cost)', 'FinCon (no cost)', 'AlphaAgents (qual.)', 'AI-Trader (live)', 'InvestorBench (1-agent)', 'FinRobot (demo)', 'QuantHarness (intraday)'],
      datasets: [{{
        label: 'VN Transferability (/5)',
        data: [4, 3, 3, 3, 3, 2, 2, 1],
        backgroundColor: [ok, warn, warn, warn, warn, muted, muted, bad],
        borderRadius: 5
      }}]
    }},
    options: {{
      indexAxis: 'y', responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ display: false }} }},
      scales: {{
        x: {{ min: 0, max: 5, ticks: {{ stepSize: 1 }}, grid: {{ color: grid }} }},
        y: {{ grid: {{ display: false }}, ticks: {{ color: text }} }}
      }}
    }}
  }}));
}}
renderCharts();
</script>
</body>
</html>
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(f"Wrote {OUT} ({OUT.stat().st_size} bytes, {len(SOURCES)} sources)")
