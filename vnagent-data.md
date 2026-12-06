# Free Vietnam market data for a 2016-2026 survivorship-free backtest

Lane: data. Date: 4 December 2026 (UTC+7). Scope: where daily prices, fund NAV, fundamentals, macro and news come from at zero or near-zero cost, how far back they go, and how clean they are. No trading code, no edits to other lanes.

## Method and evidence limits

I fetched each page or endpoint by script on 4 December 2026, kept status codes and short excerpts, and discarded raw HTML and JSON. Vietnamese and English sources were both read. Every table row carries an access date of 2026-12-04.

What could not be read from this machine: investing.com refused the connection, FRED reset it, the IMF DataMapper returned 403, TradingEconomics returned 403, gso.gov.vn failed DNS (the statistics office now answers at nso.gov.vn), and hnx.vn presented an invalid TLS chain. HOSE, SSC, FiinTrade and Fmarket terms pages render only through JavaScript, so their terms of use are NOT FOUND rather than assumed. Search budget used: about 20 queries.

Labels: VERIFIED means the primary page or endpoint was seen and fetched today; PARTIAL means part of the claim is verified and part is missing; CLAIMED means only the vendor's own marketing page supports it; NOT FOUND means I looked and did not find it. No figure below is estimated. Fund NAV values are VND per certificate.

## Source table, part 1: prices, fund NAV and trading data

| # | Source | Data type | Start | Freq | Delisted | PIT | Access | Cost and limits | ToS | Reliability | Label | Score | URL |
|---:|---|---|---|---|---|---|---|---|---|---|---|---:|---|
| 1 | Fmarket NAV JSON endpoint | Open-end fund NAV, holdings | 2004 (DCDS) | weekly then daily | n/a | Yes (navDate) | POST JSON (undocumented) | Free; limits unknown | None found | Works; values in VND | PARTIAL | 10 | https://api.fmarket.vn/res/product/get-nav-history |
| 2 | Fmarket fund pages | Fund NAV, returns, fees | 2004 | daily | n/a | Yes | HTML plus same JSON | Free | Terms page is JS-only | Latest NAV shown with date | PARTIAL | 9 | https://fmarket.vn/quy/veof |
| 3 | VinaCapital daily NAV reports | Daily NAV and portfolio xlsx | 2026 seen | daily | n/a | Yes (as-at and filing date) | XLSX links | Free | No licence stated | Official manager file | VERIFIED | 8 | https://vinacapital.com/investment-solutions/onshore-funds/veof/ |
| 4 | VinaCapital monthly factsheets | Monthly NAV, returns, holdings | 2014 | monthly | n/a | Month-end | PDF | Free | No licence stated | Official manager file | VERIFIED | 9 | https://vinacapital.com/investment-solutions/onshore-funds/veof/ |
| 5 | Dragon Capital latest-NAV API | Latest NAV for 8 funds | 2026 snapshot | daily | n/a | Yes (nav_date) | JSON GET | Free | No docs | Official manager feed | VERIFIED | 9 | https://api.dragoncapital.com.vn/nav/getAllLatestNav.php |
| 6 | Dragon Capital fund page | NAV history and performance | 2004 (DCDS) | daily | n/a | Yes | HTML chart | Free | No licence stated | Official manager page | PARTIAL | 9 | https://dautu.dragoncapital.com.vn/dcds |
| 7 | CafeF stock data page | OHLCV, foreign room, events | 2006 (VNM) | daily | Yes (ROS, KSA pages) | Yes (trade dates) | HTML scrape, Excel export | Free; export max 1 year | Scraping not licensed explicitly | Recent rows server-rendered | VERIFIED | 9 | https://cafef.vn/du-lieu/DuLieu.aspx?cat_id=1009&symbol=VNM |
| 8 | CafeF financial statements | Quarterly and annual statements | NOT FOUND (current years only) | quarterly | No | No (restated) | HTML | Free | Scraping unclear | No original release dates | PARTIAL | 7 | https://cafef.vn/du-lieu/BaoCaoTaiChinh_V2.aspx |
| 9 | CafeF dividend and event pages | GDKHQ dates, dividends | 2026 seen | event | n/a | Yes (ex-date) | HTML | Free | Scraping unclear | Dated event notices | VERIFIED | 9 | https://cafef.vn/du-lieu/DuLieu.aspx?cat_id=1009&symbol=VNM |
| 10 | Vietstock DataFeed demo API | OHLCV plus adjustment factor | 25 years claimed | daily | No (3 delisted returned null) | Yes (trade date) | JSON GET | Free demo; production paid | Commercial feed | Sample fields include TotalAdjustRate | VERIFIED | 8 | https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13 |
| 11 | Vietstock DataFeed commercial | Full history, fundamentals | 25 years claimed | daily | NOT FOUND | Yes | API and streaming | Paid | Commercial licence | Institutional product | PARTIAL | 6 | https://datafeed.vietstock.vn/ |
| 12 | Yahoo Finance chart API | OHLCV, adjusted close, dividends | 2012 (VNM.VN) | daily | No (ROS.VN 404) | Yes | JSON (unofficial) | Free; throttled | Personal use; no redistribution | Last bar 2026-09-21 in tests | VERIFIED | 8 | https://query1.finance.yahoo.com/v8/finance/chart/VNM.VN |
| 13 | vnstock library (Gen 6) | Wrapper over broker sources | source-dependent | daily | No | No | Python package | Free community tier; paid tiers | Vnstock licence plus source terms | Old repo archived; Gen 6 needs own keys | PARTIAL | 7 | https://github.com/thinh-vu/vnstock |
| 14 | VCI source via vnstock | Prices and financials | NOT FOUND | daily | NOT FOUND | No | API via library | Free tier | Source terms unknown | Direct endpoint tests returned 404 | NOT FOUND | 6 | https://vnstocks.com/docs/vnstock/vnstock-data-v3/data-sources |
| 15 | TCBS source via vnstock | Prices | NOT FOUND | daily | No | No | API via library | Free tier | Source terms unknown | Direct endpoint tests returned 404 | NOT FOUND | 4 | https://vnstocks.com/docs/vnstock/vnstock-data-v3/data-sources |
| 16 | SSI iBoard | Price board, charts, foreign flow | NOT FOUND | daily | NOT FOUND | No | Web, undocumented internal API | Free web access (login not tested) | Broker terms | API hosts seen in JS, no docs | PARTIAL | 6 | https://iboard.ssi.com.vn/ |

## Source table, part 2: fundamentals, filings, macro and news

| # | Source | Data type | Start | Freq | Delisted | PIT | Access | Cost and limits | ToS | Reliability | Label | Score | URL |
|---:|---|---|---|---|---|---|---|---|---|---|---|---:|---|
| 17 | FireAnt | Prices, news, fundamentals | NOT FOUND | daily | No | No | Web and authenticated API | Free basic; member from 3,300 VND per day | Vendor terms | API returned 401 | CLAIMED | 5 | https://fireant.vn/ |
| 18 | WiData (wichart) | Market and macro data, MCP | NOT FOUND | daily | NOT FOUND | No | Web plus MCP connector | Free tier NOT FOUND | Vendor terms | Markets an MCP connection | CLAIMED | 6 | https://wichart.vn/ |
| 19 | 24hmoney | Prices, news, fundamentals | NOT FOUND | daily | NOT FOUND | No | Web | Free (no price seen) | Vendor terms | Server-rendered home page | PARTIAL | 6 | https://24hmoney.vn/ |
| 20 | Simplize | Fundamentals and valuation | NOT FOUND | quarterly | No | No | Web | Free (no price seen) | Vendor terms | Mostly client-side | PARTIAL | 5 | https://simplize.vn/ |
| 21 | FiinTrade | Prices, fundamentals, signals | NOT FOUND | daily | No | No | Desktop and web | Paid; trial only | Commercial licence | Price table shows Premium tiers | CLAIMED | 4 | https://web.fiintrade.vn/chinh-sach-gia |
| 22 | HOSE official site | Official prices, indices, lists | pre-2016 (exact NOT FOUND) | daily | NOT FOUND | Filings | Web app (JavaScript) | Free | Exchange terms | No bulk API documented | PARTIAL | 7 | https://www.hsx.vn/ |
| 23 | HNX and UPCoM official site | Official prices, indices | NOT FOUND | daily | NOT FOUND | Filings | Web | Free | Exchange terms | TLS chain failed from this machine | PARTIAL | 6 | https://www.hnx.vn/ |
| 24 | SSC disclosure portal | Filings with publication dates | NOT FOUND | event | Yes (issuer filings) | Yes (filing date) | Web app (JavaScript) | Free | Regulator terms | JS-only shell when fetched | PARTIAL | 8 | https://www.ssc.gov.vn/ |
| 25 | VSDC | Corporate actions and rights | NOT FOUND | event | n/a | Yes (record dates) | Web lookup | Free | Depository terms | No bulk export seen | PARTIAL | 6 | https://vsdc.vn/ |
| 26 | NSO (formerly GSO) | Monthly CPI, gold and USD index | pre-2016 (exact NOT FOUND) | monthly | n/a | Yes (release date) | HTML | Free | Government terms | Monthly release 03/12/2026 | VERIFIED | 7 | https://www.nso.gov.vn/ |
| 27 | State Bank of Vietnam | Policy rates, central FX rate | pre-2016 (exact NOT FOUND) | daily to monthly | n/a | Yes | HTML; data pages behind WAF | Free | Government terms | Home links verified; data page 403 | PARTIAL | 7 | https://www.sbv.gov.vn/ |
| 28 | World Bank API | Annual macro indicators | 1960 | annual | n/a | Revisions possible | JSON API | Free | Open data | 66 CPI observations | VERIFIED | 8 | https://api.worldbank.org/v2/country/VNM/indicator/FP.CPI.TOTL |
| 29 | DCVFM ETF monthly report | ETF NAV, AUM, holdings | 2014 (E1VFVN30) | monthly | n/a | Month-end | PDF | Free | No licence stated | Official issuer report | VERIFIED | 7 | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf |
| 30 | SSIAM ETF monthly report | ETF performance, holdings | NOT FOUND | monthly | n/a | Month-end | PDF | Free | No licence stated | Issuer report | PARTIAL | 7 | https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf |
| 31 | VnExpress RSS | Business news with timestamps | pre-2016 (exact NOT FOUND) | realtime | n/a | Yes (pubDate) | RSS | Free | Publisher terms | Feed parsed OK | VERIFIED | 8 | https://vnexpress.net/rss/kinh-doanh.rss |
| 32 | Vietstock news | Financial news archive | 2002 | realtime | n/a | Yes | HTML | Free | Publisher terms | Page served 340 KB HTML | PARTIAL | 8 | https://vietstock.vn/ |

Column notes: Start is the earliest coverage I could confirm, not a marketing claim. Freq is the observed publishing frequency. Delisted means the source returns history for tickers that no longer trade. PIT means dates that support point-in-time reconstruction are retained. Score is the rubric total explained below.

## Benchmark fund NAV availability

| Fund | Earliest NAV obtained | Frequency | Latest sample | Factsheet sample | Note | Exact URL |
|---|---|---|---|---|---|---|
| VEOF | 2014-07-01, NAV 10,000 | Weekly, daily from 2022 | 2026-12-04 snapshot: 30,567.22 | 32,281.8 at 30/09/2026 | Fund launch 01 July 2014 | fmarket get-nav-history productId 20; VinaCapital factsheet |
| VESAF | 2017-04-25, NAV 10,000 | Weekly, daily from 2022 | 2026-12-04 snapshot: 29,217.75 | 31,502.1 at 30/09/2026 | Fund launch 18 April 2017 | fmarket productId 23; VinaCapital factsheet |
| VMEEF | 2023-05-09, NAV 9,996.94 | Daily | 2026-12-04 snapshot: 14,199.08 | 14,946.8 at 31/10/2026 | Fund launch 04 May 2023 | fmarket productId 68; VinaCapital factsheet |
| DCDS | 2004-05-20, NAV 10,000 | Weekly, daily from 2014 | 2026-12-04 snapshot: 86,723.43 | 92,240.2 at 31/10/2026 | Managed by Dragon since 2004 | fmarket productId 28; Dragon report |
| DCDE | 2008-02-29, NAV 10,000 | Weekly, daily from 2014 | 2026-12-04 snapshot: 23,151.57 | 24,036.7 at 31/10/2026 | Ticker maps to VFMVF4 in fmarket | fmarket productId 25; Dragon report |

The exact endpoint used for every row is a POST to https://api.fmarket.vn/res/product/get-nav-history with a JSON body carrying productId, fromDate 2000-01-01 and toDate 2026-12-31. Product IDs: VEOF 20, VESAF 23, VMEEF 68, DCDS 28, DCDE 25. The first rows returned were 2014-07-01 at 10,000.0 for VEOF, 2017-04-25 at 10,000.0 for VESAF, 2023-05-09 at 9,996.94 for VMEEF, 2004-05-20 at 10,000.0 for DCDS and 2008-02-29 at 10,000.0 for DCDE.

The endpoint has a window quirk that matters for archiving. A full-range request ending 2026-12-31 returned data only through 2025-10-31; the same request with toDate 2027-06-30 returned through 2026-12-04. A request from 2026-11-01 to 2026-12-04 returned an empty array. Treat the window as unreliable and pull monthly slices, then deduplicate by navDate. Latest values above come from the product detail response at https://api.fmarket.vn/res/products/20 (nav field, updateAt 2026-12-04).

Official manager checks: VinaCapital publishes a daily report per valuation date (the 2 December 2026 file is titled as at 02 December and filed 03 December) and a monthly factsheet with the launch date. Dragon Capital publishes a price board for eight funds and a latest-NAV JSON for all of them. DCDE is stored under the legacy code VFMVF4 in Fmarket; the chain from VFMVF4 to DCBC to DCDE is not proven here, so treat DCDE's pre-2026 history as PARTIAL.

## Scores

Rubric: free 3 points, history reaching 2016 3 points, delisted or point-in-time 2 points, machine access 2 points. Ranking uses only these four components.

| Rank | Source | Free (3) | History 2016+ (3) | Delisted or PIT (2) | Machine (2) | Total |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Fmarket NAV JSON endpoint | 3 | 3 | 2 | 2 | 10 |
| 2 | Fmarket fund pages | 3 | 3 | 2 | 1 | 9 |
| 3 | VinaCapital monthly factsheets | 3 | 3 | 2 | 1 | 9 |
| 4 | Dragon Capital latest-NAV API | 3 | 3 | 2 | 1 | 9 |
| 5 | Dragon Capital fund page | 3 | 3 | 2 | 1 | 9 |
| 6 | CafeF stock data page | 3 | 3 | 2 | 1 | 9 |
| 7 | CafeF dividend and event pages | 3 | 3 | 2 | 1 | 9 |
| 8 | VinaCapital daily NAV reports | 3 | 1 | 2 | 2 | 8 |
| 9 | Vietstock DataFeed demo API | 2 | 3 | 1 | 2 | 8 |
| 10 | Yahoo Finance chart API | 3 | 3 | 0 | 2 | 8 |
| 11 | SSC disclosure portal | 3 | 3 | 2 | 0 | 8 |
| 12 | World Bank API | 3 | 3 | 0 | 2 | 8 |
| 13 | VnExpress RSS | 3 | 3 | 1 | 1 | 8 |
| 14 | Vietstock news | 3 | 3 | 1 | 1 | 8 |
| 15 | CafeF financial statements | 3 | 3 | 0 | 1 | 7 |
| 16 | vnstock library (Gen 6) | 3 | 2 | 0 | 2 | 7 |
| 17 | HOSE official site | 3 | 3 | 1 | 0 | 7 |
| 18 | NSO (formerly GSO) | 3 | 3 | 1 | 0 | 7 |
| 19 | State Bank of Vietnam | 3 | 3 | 1 | 0 | 7 |
| 20 | DCVFM ETF monthly report | 3 | 2 | 1 | 1 | 7 |
| 21 | SSIAM ETF monthly report | 3 | 2 | 1 | 1 | 7 |
| 22 | Vietstock DataFeed commercial | 0 | 3 | 1 | 2 | 6 |
| 23 | VCI source via vnstock | 3 | 2 | 0 | 1 | 6 |
| 24 | SSI iBoard | 3 | 2 | 0 | 1 | 6 |
| 25 | WiData (wichart) | 1 | 2 | 1 | 2 | 6 |
| 26 | 24hmoney | 3 | 2 | 0 | 1 | 6 |
| 27 | HNX and UPCoM official site | 3 | 2 | 1 | 0 | 6 |
| 28 | VSDC | 3 | 2 | 1 | 0 | 6 |
| 29 | FireAnt | 2 | 2 | 0 | 1 | 5 |
| 30 | Simplize | 3 | 2 | 0 | 0 | 5 |
| 31 | TCBS source via vnstock | 3 | 1 | 0 | 0 | 4 |
| 32 | FiinTrade | 0 | 3 | 1 | 0 | 4 |

The top of the ranking is narrow: one undocumented fund endpoint scores 10, and six sources score 9. Three of those nine-point rows are official fund-manager publications, which is the strongest evidence in this slice. The price rows that score well still fail on one axis each: CafeF has delisted pages but caps export at one year, Vietstock has 25 years and adjustment factors but excludes delisted tickers in the demo, Yahoo has adjusted prices but stopped updating in September 2026 and has no delisted names.

## Gap list: what no free source covers

- A survivorship-free daily OHLCV panel for all HOSE, HNX and UPCoM tickers from 2016, with delisted names and corporate-action factors in one machine-readable feed. CafeF has delisted pages, Vietstock has 25 years plus TotalAdjustRate, and each covers only part of the requirement.
- Historical index membership with effective dates for VN30, VNDiamond, VNFinLead and VNAllShare. Current ETF baskets are free; point-in-time constituent lists are not. A 2016-2026 backtest that ranks today's index members is survivorship-biased.
- Point-in-time fundamentals with original filing timestamps. CafeF shows restated statements without release dates, and no free vendor feed I saw carries original filing timestamps; SSC and HOSE hold the dated filings but expose them through JavaScript portals and PDFs.
- Daily VN-Index history through a documented free API. Official exchange and SSC pages are JavaScript-only, and the free broker endpoints I tested returned 404 or null for index codes.
- Historical foreign-ownership room and foreign-flow series. Current room is visible per stock on CafeF and SSI iBoard; a clean daily history was not found free.
- A licensed, documented fund-NAV feed. Fmarket works but is an internal endpoint with no public contract, and its date window behaves inconsistently; VinaCapital archives daily files but only recent ones were visible; Dragon exposes history on a page, not as a documented series.

## Implications for the design

- Build the price spine from Vietstock DataFeed's demo endpoint for adjusted OHLCV plus TotalAdjustRate, then fill delisted names from CafeF pages (row 7 and row 10). Vietstock returned null for ROS, KSA and HVG in my tests, so it cannot be the only universe source.
- Archive Fmarket NAV history now, in monthly slices, for all five benchmark funds (row 1). The endpoint returns the right values but its window shifts with toDate, and there is no contract to rely on.
- Use VinaCapital daily xlsx and Dragon's latest-NAV JSON as the authoritative cross-check on fund values (rows 3 and 5). Both are official manager publications, which is stronger evidence than a fund platform.
- Treat Yahoo as a convenience feed for liquid names only. VNM.VN history starts 2012, carries adjusted close and dividends, but ends 2026-09-21 and ROS.VN returns 404 (row 12).
- For point-in-time fundamentals, capture SSC and HOSE filings when they are published and store the PDF plus filing date (row 24). CafeF statements are restated and undated, so they cannot support a no-look-ahead test on their own (row 8).
- Reconstruct index membership from HOSE announcements and monthly ETF holdings for the current basket (rows 22, 29). Accept that pre-2020 membership is a documented gap, and run the first walk-forward with an explicit survivorship caveat.
- Drive the macro agent from NSO monthly CPI releases, SBV policy-rate and central-rate pages, and the World Bank annual API (rows 26 to 28). No free monthly credit-growth or broad-money series was found.
- Feed the sentiment agent from VnExpress RSS and CafeF or Vietstock archives, which carry timestamps (rows 31 and 32). Store the fetch time alongside each item so the backtest can cut off knowledge at each date.

## What the sources agree on

- VNM's first trading day is 19 January 2006 on CafeF, and the same page anchors the price unit at 1,000 VND.
- VinaCapital's launch dates line up with Fmarket's first NAV dates within the same month: VEOF 1 July 2014 and first NAV 2014-07-01, VESAF 18 April 2017 and first NAV 2017-04-25, VMEEF 4 May 2023 and first NAV 2023-05-09.
- Dragon Capital has managed DCDS since 2004, and Fmarket's first DCDS NAV is 20 May 2004 at 10,000.
- All five benchmark funds publish NAV per certificate in VND, and Dragon's October 2026 reports use the same convention: NAV/CCQ for DCDS 92,240.2 and DCDE 24,036.7.
- Both CafeF and Vietstock expose daily trading history with trade dates at no cost for evaluation; the difference is export depth and licence, not the existence of the data.

## Where sources conflict or are thin

- Fmarket's NAV endpoint contradicts itself on date windows: a full-range call stops at 2025-10-31 while a call with toDate 2027-06-30 returns through 2026-12-04. The latest NAV is also available only from the product-detail object, not from the history call.
- VMEEF looks older than it is. The factsheet says launch 04 May 2023, and Fmarket starts in May 2023, so the 2023 date is the current fund, not a data gap.
- DCDE's identity chain is unresolved. Fmarket stores it as VFMVF4 with history from 2008; Dragon's current product is DCDE, formerly DCBC. I could not fetch the rename notice (404), so pre-2026 DCDE history is labelled PARTIAL.
- Yahoo Finance ends at 2026-09-21 for VNM.VN and VIC.VN in my tests, roughly two and a half months before today, while CafeF shows 4 December 2026 trading. Yahoo is stale for live signals.
- CafeF's delisted pages exist (ROS and KSA both render), but the export dialog refuses ranges longer than one year, so a 2016-2026 pull means many small requests and a scraper that survives layout changes.
- Vietstock's demo API is free and deep, but it returned null for ROS, KSA and HVG, so its delisted coverage is unproven, and its index codes (VNINDEX, VN30) also returned null. Production access is a paid institutional contract.
- vnstock is no longer the free library the older guides describe. The GitHub README says the repo is historical, generations before 6 stopped working on 10 November 2026, and Gen 6 expects the user to bring source keys. Direct VCI and TCBS endpoint guesses returned 404 today.
- Official sites are the weakest machine sources despite being the strongest authority: HOSE, SSC and FiinTrade return JavaScript shells, HNX fails TLS from this machine, and SBV's statistics page returns 403 while its home page works.
- Terms of use are largely NOT FOUND. CafeF, Vietstock, Fmarket, FireAnt and the fund managers do not publish a machine-readable API licence that I could fetch; commercial redistribution should be treated as restricted until a human reads the Vietnamese terms.

## Quotes behind key claims

| Claim | Exact sentence or value | URL |
|---|---|---|
| CafeF export limit | Xuất dữ liệu tối đa trong khoảng 1 năm | https://cafef.vn/du-lieu/lich-su-giao-dich-api-4.chn |
| CafeF export dialogue | Vui lòng chọn tối đa 1 năm để xuất dữ liệu. | https://cafef.vn/du-lieu/lich-su-giao-dich-api-4.chn |
| CafeF listing date | Ngày giao dịch đầu tiên: 19/01/2006 | https://cafef.vn/du-lieu/DuLieu.aspx?cat_id=1009&symbol=VNM |
| VEOF launch | Fund launch date 01 July 2014 | https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VEOF_Monthly-Factsheet_Sep-2026-EN.pdf |
| VinaCapital daily file | Tại ngày 02 tháng 12 năm 2026 | https://vinacapital.com/wp-content/uploads/2026/12/20261203_VEOF_BC_Ngay_Ky-so_20261202.xlsx |
| Vietstock depth | Cơ sở dữ liệu số hóa gần 25 năm | https://datafeed.vietstock.vn/ |
| Vietstock demo call | GET https://api-demo.vietstock.vn/demo/stocktradinghistory?code=VNM&FromDate=2023-07-15&ToDate=2023-08-02&Page=1&PageSize=20 | https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13 |
| vnstock status | Các phiên bản trước thế hệ 6 ngừng hoạt động từ ngày 10/11/2026. | https://github.com/thinh-vu/vnstock |
| FireAnt pricing | Miễn phí với gói cơ bản | https://fireant.vn/ |
| WiData MCP | Kết nối MCP ngay | https://wichart.vn/ |
| CPI release | Chỉ số giá tiêu dùng, chỉ số giá vàng và chỉ số giá đô la Mỹ tháng Mười Một và mười một tháng năm 2026 (03/12/2026) | https://www.nso.gov.vn/ |
| ETF NAV | Tổng NAV 5.769,4 tỷ VNĐ | https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf |
| Dragon weekly NAV | Số liệu NAV được cập nhật hằng tuần từ công bố chính thức của Dragon Capital | https://dautu.dragoncapital.com.vn/tin-tuc/cap-nhat-danh-muc-dau-tu-quy-co-phieu-dcds-moi-nhat-thang-2-2026 |
| Dragon since 2004 | Số liệu từ Dragon Capital — đơn vị quản lý quỹ DCDS từ 2004. | https://dautu.dragoncapital.com.vn/dcds |
| HOSE shell | You need to enable JavaScript to run this app. | https://www.hsx.vn/ |
| SSC shell | This page uses JavaScript and requires a JavaScript enabled browser. | https://www.ssc.gov.vn/ |
| Fmarket NAV date | Theo NAV tại 03/12 | https://fmarket.vn/ |

## Sources

S1. Fmarket, fund NAV JSON endpoint and product detail, accessed 2026-12-04: https://api.fmarket.vn/res/product/get-nav-history and https://api.fmarket.vn/res/products/20
S2. Fmarket, VEOF fund page, accessed 2026-12-04: https://fmarket.vn/quy/veof
S3. VinaCapital, VEOF daily NAV file for 2 December 2026, filed 3 December 2026: https://vinacapital.com/wp-content/uploads/2026/12/20261203_VEOF_BC_Ngay_Ky-so_20261202.xlsx
S4. VinaCapital, VEOF monthly factsheet September 2026: https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VEOF_Monthly-Factsheet_Sep-2026-EN.pdf
S5. VinaCapital, VESAF monthly factsheet September 2026: https://vinacapital.com/wp-content/uploads/2026/10/20261015-VINACAPITAL-VESAF_Monthly-Factsheet_Sep-2026-EN.pdf
S6. VinaCapital, VMEEF monthly factsheet October 2026: https://vinacapital.com/wp-content/uploads/2026/11/20261115-VINACAPITAL-VMEEF_Monthly-Factsheet_Oct-2026_EN.pdf
S7. Dragon Capital, latest NAV JSON: https://api.dragoncapital.com.vn/nav/getAllLatestNav.php
S8. Dragon Capital, DCDS NAV and performance page: https://dautu.dragoncapital.com.vn/dcds
S9. Dragon Capital, DCDS October 2026 report: https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcds_DCDS_202610_VN_5f38e94820.pdf
S10. Dragon Capital, DCDE October 2026 report: https://dragonx-cms.dragoncapital.com.vn/uploads/bao_cao_hoat_dong_quy_thang_10_2026_quy_dcde_DCDE_202610_VN_ec7556d6a3.pdf
S11. CafeF, VNM data page: https://cafef.vn/du-lieu/DuLieu.aspx?cat_id=1009&symbol=VNM
S12. CafeF, trading data API page with export limits: https://cafef.vn/du-lieu/lich-su-giao-dich-api-4.chn
S13. CafeF, financial statements page: https://cafef.vn/du-lieu/BaoCaoTaiChinh_V2.aspx
S14. Vietstock DataFeed, API documentation for historical trading: https://datafeed.vietstock.vn/Home/ApiDocumentation?selectedApiId=13
S15. Vietstock DataFeed, home page with 25-year claim and commercial pricing: https://datafeed.vietstock.vn/
S16. Yahoo Finance chart API, VNM.VN: https://query1.finance.yahoo.com/v8/finance/chart/VNM.VN
S17. vnstock repository README, accessed 2026-12-04: https://github.com/thinh-vu/vnstock
S18. vnstock data source documentation: https://www.vnstocks.com/docs/vnstock/vnstock-data-v3/data-sources
S19. SSI iBoard: https://iboard.ssi.com.vn/
S20. FireAnt: https://fireant.vn/
S21. WiData: https://wichart.vn/
S22. 24hmoney: https://24hmoney.vn/
S23. Simplize: https://simplize.vn/
S24. FiinTrade pricing: https://web.fiintrade.vn/chinh-sach-gia
S25. HOSE: https://www.hsx.vn/
S26. HNX: https://www.hnx.vn/
S27. SSC: https://www.ssc.gov.vn/
S28. VSDC: https://vsdc.vn/
S29. NSO (General Statistics Office), CPI release 3 December 2026: https://www.nso.gov.vn/
S30. State Bank of Vietnam: https://www.sbv.gov.vn/
S31. World Bank API, Vietnam CPI: https://api.worldbank.org/v2/country/VNM/indicator/FP.CPI.TOTL
S32. DCVFM VN30 ETF October 2026 report: https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf
S33. SSIAM ETF monthly report October 2026: https://ssiam.com.vn/upload/files/QuanLyQuy/ETF%20Monthly%20Report%20October%202026.pdf
S34. VnExpress business RSS: https://vnexpress.net/rss/kinh-doanh.rss
S35. Vietstock news: https://vietstock.vn/

All URLs were fetched on 2026-12-04 unless the entry states a publication date. This file contains no raw page dumps and no personal contact details.