# What idle cash could earn, 2016-2024

**A dated source holds up: the State Bank's own decisions on the most a bank may pay for dong deposits with no term or under one month.** Eleven decisions cover every day from 29 October 2014 to the end of 2024 with no gap: each one replaces the one before it. A decision is signed before it takes effect, so using the rate from its effective date never looks ahead.

| In force from | Most a bank may pay, a year | Decision | Signed |
|---|---|---|---|
| 17 Mar 2020 | 0.5% | [419/QĐ-NHNN](https://hoatieu.vn/phap-luat/quyet-dinh-419-qd-nhnn-2020-ve-muc-lai-suat-tien-gui-toi-da-tai-ngan-hang-196023) | 16 Mar 2020 |
| 3 Apr 2023 | 0.5% | [575/QĐ-NHNN](https://hethongphapluat.com/quyet-dinh-575-qd-nhnn-221a7d3d3759bbd4b6b4298b6bf0b195.html) | 31 Mar 2023 |
| 13 May 2020 | 0.2% | [919/QĐ-NHNN](https://caselaw.vn/van-ban-phap-luat/348126-quyet-dinh-so-919-qd-nhnn-ngay-12-05-2020-ve-muc-lai-suat-toi-da-doi-voi-tien-gui-bang-dong-viet-nam-cua-to-chuc-ca-nhan-tai-to-chuc-tin-dung-chi-nhanh-ngan-hang-nuoc-ngoai-theo-quy-dinh-tai-thong-tu-07-2014-tt-nhnn-ban-hanh-boi-ngan-hang-nha-nuoc-viet-nam) | 12 May 2020 |
| 25 May 2023 | 0.5% | [951/QĐ-NHNN](https://english.luatvietnam.vn/tai-chinh/decision-951-qd-nhnn-2023-maximum-interest-rate-applicable-to-deposits-in-vnd-253280-d1.html) | 23 May 2023 |
| 19 Jun 2023 | 0.5% | [1124/QĐ-NHNN](https://hoatieu.vn/phap-luat/quyet-dinh-1124-qd-nhnn-2023-221367) | 16 Jun 2023 |
| 23 Sep 2022 | 0.5% | [1607/QĐ-NHNN](https://hethongphapluat.com/quyet-dinh-1607-qd-nhnn-16289cee66d71405e203a6e289ddbf35.html) | 22 Sep 2022 |
| 1 Oct 2020 | 0.2% | [1729/QĐ-NHNN](https://caselaw.vn/van-ban-phap-luat/374034-quyet-dinh-so-1729-qd-nhnn-ngay-30-09-2020-ve-muc-lai-suat-toi-da-doi-voi-tien-gui-bang-dong-viet-nam-cua-to-chuc-ca-nhan-tai-to-chuc-tin-dung-chi-nhanh-ngan-hang-nuoc-ngoai-theo-quy-dinh-tai-thong-tu-07-2014-tt-nhnn-ban-hanh-boi-ngan-ha-ng-nha-nuo-c-vie-t-nam) | 30 Sep 2020 |
| 25 Oct 2022 | 1.0% | [1812/QĐ-NHNN](https://hethongphapluat.com/quyet-dinh-1812-qd-nhnn-5b304da99610284124a7ab0367f32814.html) | 24 Oct 2022 |
| 29 Oct 2014 | 1.0% | [2173/QĐ-NHNN](https://caselaw.vn/van-ban-phap-luat/160675-quyet-dinh-so-2173-qd-nhnn-ngay-28-10-2014-cua-thong-doc-ngan-hang-nha-nuoc-viet-nam-ve-muc-lai-suat-toi-da-doi-voi-tien-gui-bang-dong-viet-nam-cua-to-chuc-ca-nhan-tai-to-chuc-tin-dung-chi-nhanh-ngan-hang-nuoc-ngoai-theo-quy-dinh-tai-thong-tu-07-2014-tt-nhnn-van-ban-het-hieu-luc) | 28 Oct 2014 |
| 20 Nov 2024 | 0.5% | [2411/QĐ-NHNN](https://hethongphapluat.com/quyet-dinh-2411-qd-nhnn-d6f075a2bb5057f03d6ee629af2f3bec.html) | 1 Nov 2024 |
| 19 Nov 2019 | 0.8% | [2415/QĐ-NHNN](https://hoatieu.vn/phap-luat/quyet-dinh-2415-qd-nhnn-2019-188714) | 18 Nov 2019 |

The rate and the effective date were read in the text of each decision on 1 January 2027. The links go to public law libraries. The signed originals at the State Bank were not compared.

## What this number is, and is not

- It is a legal maximum. A bank or broker may pay less, and nothing here shows what any broker paid. With interest on, a backtest gives the best case for idle cash.
- It fits cash that waits a few days between trades. Money locked away for months could earn more, but it could not be used to trade.
- It stops at 31 December 2024. A later day raises an error until someone checks the later decisions.

## How to use it

Interest is off unless a run names the cost preset `ssi_cash`. That preset is `ssi` plus interest, so the trial log shows which runs had it. Cash earns the rate in force on the previous session for the nights until the next one, on a 365-day year. The frozen agent and the ETF rule keep using `ssi`.

## What was tried and dropped

| Source | Why not |
|---|---|
| [World Bank deposit rate](https://data.worldbank.org/indicator/FR.INR.DPST?locations=VN), from the IMF | One number a year, published after the year, and none for 2024 as of 16 December 2026 |
| State Bank weekly average rates | No complete public series found for 2016-2023 |
