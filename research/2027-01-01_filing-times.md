# Do VNDirect filing times match the exchanges?

2027-01-01. Question: `vnq` stamps each company filing with the publish time VNDirect gives. If that time were earlier than the exchange's own, a backtest could read a filing before the market could.

**Answer: they match to the minute.** All 225 sampled filings from 2024 carry the same date and minute on VNDirect and on the exchange's site. VNDirect was never early.

| Check | Filings | Same minute | Largest gap |
|---|---:|---:|---:|
| HOSE sample | 75 | 75 | 0 min |
| HNX sample | 75 | 75 | 0 min |
| UPCOM sample | 75 | 75 | 0 min |
| Every HOSE share notice on the 15 days, matched by title | 1,219 | 1,219 | 0 min |

In the last row, 16 more HOSE notices were left out: 5 had no title match and 11 had a title that appears more than once.

## Safe delay: 60 minutes

Treat a filing as known **60 minutes after its VNDirect time**. Two things make the printed minute slightly early, and neither is VNDirect's doing.

- **Seconds are dropped.** A filing shown at 14:16 may have gone up at 14:16:59.
- **HOSE sometimes approves a notice after the time it prints.** HOSE's own data carries both times. The 2024 rows cannot measure the gap: the 15 HOSE rows before 29 March all carry an approval stamp from 26 April 2024, and in the other 60 the two times are identical. So 270 notices from 2026 were read instead, 30 drawn at random from each of nine days (20 January, 30 March, 20 April, 16 June, 30 July, 15 September, 20 October, 18 November, 10 December). In 261 the two times are identical. Six were approved 1 to 20 minutes later the same day ([longest](https://api.hsx.vn/n/api/v1/1/news/2431802), 09:00 to 09:19:48). Three were posted after 17:00 and approved between 08:12 and 08:18 the next morning ([1](https://api.hsx.vn/n/api/v1/1/news/2497320), [2](https://api.hsx.vn/n/api/v1/1/news/2497353), [3](https://api.hsx.vn/n/api/v1/1/news/2520369)).

Sixty minutes is three times the longest same-day wait. The three overnight cases do no harm at a 15:00 decision: they were posted after one decision and approved before the next.

## How it was checked

- 15 trading days covering all 12 months of 2024, with 5 HOSE, 5 HNX and 5 UPCOM share filings drawn at random from each day (fixed seed).
- VNDirect: its news feed, the source `vnq archive` uses. Each row links the public page for the same item; the feed itself answers at `api-finfo.vndirect.com.vn/v4/news?q=newsId:<id>`.
- HOSE: the site's news service, `api.hsx.vn`. The old HOSE article id inside VNDirect's link is the same id HOSE stores for the item, so rows match by id, not by guesswork.
- HNX and UPCOM: the notice page on `hnx.vn` that VNDirect links to. The page prints its own date and time.
- The 2026 notices were read for their two timestamps only. No price or strategy result was looked at.

## Not covered

- When VNDirect's own page went live. Only the time it prints is on record, so a slow day at VNDirect would not show here.
- Later edits. A few HOSE items in the sample were changed after posting, one the next morning. The feed keeps the first time and the last text.
- Years before 2024.
- Whether HNX, which also runs UPCOM, approves notices later than the time it prints. Its pages show one time only.

## The 225 filings

Times are Vietnam time. Each time links to its source.

### HOSE, 75 filings

| Ticker | VNDirect | Exchange | Gap |
|---|---|---|---:|
| TPB | [2024-01-16 14:45](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448155) | [2024-01-16 14:45](https://api.hsx.vn/n/api/v1/1/news/1610976) | 0 min |
| HAX | [2024-01-16 16:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448225) | [2024-01-16 16:36](https://api.hsx.vn/n/api/v1/1/news/1614202) | 0 min |
| SHI | [2024-01-16 16:42](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448230) | [2024-01-16 16:42](https://api.hsx.vn/n/api/v1/1/news/1613259) | 0 min |
| PDR | [2024-01-16 16:43](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448231) | [2024-01-16 16:43](https://api.hsx.vn/n/api/v1/1/news/1613285) | 0 min |
| VDS | [2024-01-16 17:32](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448268) | [2024-01-16 17:32](https://api.hsx.vn/n/api/v1/1/news/1612835) | 0 min |
| ABS | [2024-01-30 11:09](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453824) | [2024-01-30 11:09](https://api.hsx.vn/n/api/v1/1/news/1614819) | 0 min |
| NKG | [2024-01-30 14:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453890) | [2024-01-30 14:10](https://api.hsx.vn/n/api/v1/1/news/1615586) | 0 min |
| AGG | [2024-01-30 16:42](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10454162) | [2024-01-30 16:42](https://api.hsx.vn/n/api/v1/1/news/1614164) | 0 min |
| TLG | [2024-01-30 17:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10454198) | [2024-01-30 17:36](https://api.hsx.vn/n/api/v1/1/news/1617075) | 0 min |
| SBG | [2024-01-30 19:39](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10454312) | [2024-01-30 19:39](https://api.hsx.vn/n/api/v1/1/news/1615999) | 0 min |
| VMD | [2024-02-20 15:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458082) | [2024-02-20 15:52](https://api.hsx.vn/n/api/v1/1/news/1610883) | 0 min |
| MIG | [2024-02-20 16:03](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458097) | [2024-02-20 16:03](https://api.hsx.vn/n/api/v1/1/news/1611668) | 0 min |
| CTI | [2024-02-20 17:04](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458148) | [2024-02-20 17:04](https://api.hsx.vn/n/api/v1/1/news/1612709) | 0 min |
| VSC | [2024-02-20 17:05](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458149) | [2024-02-20 17:05](https://api.hsx.vn/n/api/v1/1/news/1612710) | 0 min |
| POM | [2024-02-20 17:14](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458163) | [2024-02-20 17:14](https://api.hsx.vn/n/api/v1/1/news/1611687) | 0 min |
| PDN | [2024-03-29 17:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10473272) | [2024-03-29 17:06](https://api.hsx.vn/n/api/v1/1/news/1694146) | 0 min |
| POM | [2024-03-29 17:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10473274) | [2024-03-29 17:07](https://api.hsx.vn/n/api/v1/1/news/1697724) | 0 min |
| KDH | [2024-03-29 18:21](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10473365) | [2024-03-29 18:21](https://api.hsx.vn/n/api/v1/1/news/1687791) | 0 min |
| TCT | [2024-03-29 18:27](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10473372) | [2024-03-29 18:27](https://api.hsx.vn/n/api/v1/1/news/1698941) | 0 min |
| AGM | [2024-03-29 18:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10473420) | [2024-03-29 18:52](https://api.hsx.vn/n/api/v1/1/news/1693410) | 0 min |
| NHH | [2024-04-19 11:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480234) | [2024-04-19 11:07](https://api.hsx.vn/n/api/v1/1/news/1687377) | 0 min |
| FDC | [2024-04-19 13:39](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480314) | [2024-04-19 13:39](https://api.hsx.vn/n/api/v1/1/news/1698086) | 0 min |
| VMD | [2024-04-19 15:44](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10483214) | [2024-04-19 15:44](https://api.hsx.vn/n/api/v1/1/news/1697650) | 0 min |
| NAB | [2024-04-19 15:47](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10483218) | [2024-04-19 15:47](https://api.hsx.vn/n/api/v1/1/news/1695883) | 0 min |
| DHG | [2024-04-19 17:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10483592) | [2024-04-19 17:59](https://api.hsx.vn/n/api/v1/1/news/1691809) | 0 min |
| HVN | [2024-05-15 14:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494129) | [2024-05-15 14:36](https://api.hsx.vn/n/api/v1/1/news/1692395) | 0 min |
| SCS | [2024-05-15 15:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494148) | [2024-05-15 15:41](https://api.hsx.vn/n/api/v1/1/news/1692608) | 0 min |
| HDC | [2024-05-15 16:22](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494239) | [2024-05-15 16:22](https://api.hsx.vn/n/api/v1/1/news/1692821) | 0 min |
| TLD | [2024-05-15 16:48](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494245) | [2024-05-15 16:48](https://api.hsx.vn/n/api/v1/1/news/1693024) | 0 min |
| OPC | [2024-05-15 17:40](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494287) | [2024-05-15 17:40](https://api.hsx.vn/n/api/v1/1/news/1690080) | 0 min |
| KSB | [2024-06-12 09:34](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10506804) | [2024-06-12 09:34](https://api.hsx.vn/n/api/v1/1/news/1704236) | 0 min |
| MSB | [2024-06-12 17:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507189) | [2024-06-12 17:06](https://api.hsx.vn/n/api/v1/1/news/1705210) | 0 min |
| BCG | [2024-06-12 17:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507192) | [2024-06-12 17:12](https://api.hsx.vn/n/api/v1/1/news/1705445) | 0 min |
| HT1 | [2024-06-12 17:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507210) | [2024-06-12 17:41](https://api.hsx.vn/n/api/v1/1/news/1705414) | 0 min |
| PDR | [2024-06-12 17:50](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507218) | [2024-06-12 17:50](https://api.hsx.vn/n/api/v1/1/news/1705352) | 0 min |
| HDC | [2024-07-18 13:58](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524193) | [2024-07-18 13:58](https://api.hsx.vn/n/api/v1/1/news/1721619) | 0 min |
| SZC | [2024-07-18 14:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524199) | [2024-07-18 14:02](https://api.hsx.vn/n/api/v1/1/news/1717668) | 0 min |
| BAF | [2024-07-18 17:53](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524462) | [2024-07-18 17:53](https://api.hsx.vn/n/api/v1/1/news/1721150) | 0 min |
| HMC | [2024-07-18 18:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524430) | [2024-07-18 18:10](https://api.hsx.vn/n/api/v1/1/news/1721153) | 0 min |
| VCF | [2024-07-18 18:18](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524419) | [2024-07-18 18:18](https://api.hsx.vn/n/api/v1/1/news/1720379) | 0 min |
| RDP | [2024-07-30 14:16](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10531073) | [2024-07-30 14:16](https://api.hsx.vn/n/api/v1/1/news/1719227) | 0 min |
| TSC | [2024-07-30 17:29](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530461) | [2024-07-30 17:29](https://api.hsx.vn/n/api/v1/1/news/1722346) | 0 min |
| MSH | [2024-07-30 17:30](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530459) | [2024-07-30 17:30](https://api.hsx.vn/n/api/v1/1/news/1722349) | 0 min |
| DLG | [2024-07-30 18:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530289) | [2024-07-30 18:36](https://api.hsx.vn/n/api/v1/1/news/1721868) | 0 min |
| DCL | [2024-07-30 18:38](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530286) | [2024-07-30 18:38](https://api.hsx.vn/n/api/v1/1/news/1721873) | 0 min |
| BAF | [2024-08-29 10:21](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545531) | [2024-08-29 10:21](https://api.hsx.vn/n/api/v1/1/news/1713941) | 0 min |
| C47 | [2024-08-29 16:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545930) | [2024-08-29 16:15](https://api.hsx.vn/n/api/v1/1/news/1714548) | 0 min |
| ICT | [2024-08-29 16:37](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545893) | [2024-08-29 16:37](https://api.hsx.vn/n/api/v1/1/news/1715270) | 0 min |
| ASP | [2024-08-29 17:09](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545985) | [2024-08-29 17:09](https://api.hsx.vn/n/api/v1/1/news/1719531) | 0 min |
| OGC | [2024-08-29 17:43](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545966) | [2024-08-29 17:43](https://api.hsx.vn/n/api/v1/1/news/1715076) | 0 min |
| HAG | [2024-09-17 13:44](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553140) | [2024-09-17 13:44](https://api.hsx.vn/n/api/v1/1/news/1728114) | 0 min |
| VSC | [2024-09-17 14:30](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553194) | [2024-09-17 14:30](https://api.hsx.vn/n/api/v1/1/news/1729634) | 0 min |
| OCB | [2024-09-17 16:38](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553364) | [2024-09-17 16:38](https://api.hsx.vn/n/api/v1/1/news/1727475) | 0 min |
| VNM | [2024-09-17 17:01](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553327) | [2024-09-17 17:01](https://api.hsx.vn/n/api/v1/1/news/1730431) | 0 min |
| NVL | [2024-09-17 17:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553414) | [2024-09-17 17:15](https://api.hsx.vn/n/api/v1/1/news/1727875) | 0 min |
| VRC | [2024-10-18 14:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568319) | [2024-10-18 14:02](https://api.hsx.vn/n/api/v1/1/news/1724627) | 0 min |
| TRC | [2024-10-18 16:17](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568478) | [2024-10-18 16:17](https://api.hsx.vn/n/api/v1/1/news/1730954) | 0 min |
| KDH | [2024-10-18 17:00](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568614) | [2024-10-18 17:00](https://api.hsx.vn/n/api/v1/1/news/1725173) | 0 min |
| AGM | [2024-10-18 17:39](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568568) | [2024-10-18 17:39](https://api.hsx.vn/n/api/v1/1/news/1727185) | 0 min |
| APG | [2024-10-18 17:51](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568560) | [2024-10-18 17:51](https://api.hsx.vn/n/api/v1/1/news/1734861) | 0 min |
| DIG | [2024-10-30 10:32](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574216) | [2024-10-30 10:32](https://api.hsx.vn/n/api/v1/1/news/1725400) | 0 min |
| CTI | [2024-10-30 16:45](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574772) | [2024-10-30 16:45](https://api.hsx.vn/n/api/v1/1/news/1733455) | 0 min |
| PLX | [2024-10-30 18:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574679) | [2024-10-30 18:41](https://api.hsx.vn/n/api/v1/1/news/1729335) | 0 min |
| NBB | [2024-10-30 18:43](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574809) | [2024-10-30 18:43](https://api.hsx.vn/n/api/v1/1/news/1728770) | 0 min |
| GVR | [2024-10-30 18:49](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574799) | [2024-10-30 18:49](https://api.hsx.vn/n/api/v1/1/news/1728774) | 0 min |
| TNA | [2024-11-13 09:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580891) | [2024-11-13 09:55](https://api.hsx.vn/n/api/v1/1/news/1724218) | 0 min |
| EVF | [2024-11-13 09:58](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580889) | [2024-11-13 09:58](https://api.hsx.vn/n/api/v1/1/news/1733062) | 0 min |
| SSB | [2024-11-13 16:04](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581068) | [2024-11-13 16:04](https://api.hsx.vn/n/api/v1/1/news/1733066) | 0 min |
| KOS | [2024-11-13 16:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581149) | [2024-11-13 16:07](https://api.hsx.vn/n/api/v1/1/news/1732337) | 0 min |
| BCM | [2024-11-13 17:05](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581226) | [2024-11-13 17:05](https://api.hsx.vn/n/api/v1/1/news/1735082) | 0 min |
| PAC | [2024-12-18 10:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596346) | [2024-12-18 10:59](https://api.hsx.vn/n/api/v1/1/news/1740719) | 0 min |
| KHP | [2024-12-18 16:54](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596652) | [2024-12-18 16:54](https://api.hsx.vn/n/api/v1/1/news/1738828) | 0 min |
| OCB | [2024-12-18 17:09](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596629) | [2024-12-18 17:09](https://api.hsx.vn/n/api/v1/1/news/1735272) | 0 min |
| TCB | [2024-12-18 17:58](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596673) | [2024-12-18 17:58](https://api.hsx.vn/n/api/v1/1/news/1740082) | 0 min |
| AGG | [2024-12-18 17:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596669) | [2024-12-18 17:59](https://api.hsx.vn/n/api/v1/1/news/1736500) | 0 min |

### HNX, 75 filings

| Ticker | VNDirect | Exchange | Gap |
|---|---|---|---:|
| SDT | [2024-01-16 09:27](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448414) | [2024-01-16 09:27](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497697-1.html) | 0 min |
| SGC | [2024-01-16 09:32](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448416) | [2024-01-16 09:32](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497700-1.html) | 0 min |
| DXP | [2024-01-16 17:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448461) | [2024-01-16 17:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497778-1.html) | 0 min |
| INC | [2024-01-16 17:14](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448464) | [2024-01-16 17:14](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497780-1.html) | 0 min |
| PMC | [2024-01-16 17:14](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448465) | [2024-01-16 17:14](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497781-1.html) | 0 min |
| PSE | [2024-01-30 10:00](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452749) | [2024-01-30 10:00](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-499829-1.html) | 0 min |
| L62 | [2024-01-30 10:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452759) | [2024-01-30 10:15](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-499847-1.html) | 0 min |
| GLT | [2024-01-30 13:42](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452794) | [2024-01-30 13:42](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-499944-1.html) | 0 min |
| CSC | [2024-01-30 16:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452940) | [2024-01-30 16:59](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500140-1.html) | 0 min |
| NDX | [2024-01-30 17:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452943) | [2024-01-30 17:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500152-1.html) | 0 min |
| DP3 | [2024-02-20 14:42](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458046) | [2024-02-20 14:42](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502215-1.html) | 0 min |
| LBE | [2024-02-20 15:44](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458076) | [2024-02-20 15:44](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502231-1.html) | 0 min |
| IDV | [2024-02-20 15:54](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458078) | [2024-02-20 15:54](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502234-1.html) | 0 min |
| DTD | [2024-02-20 16:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458091) | [2024-02-20 16:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502237-1.html) | 0 min |
| VCS | [2024-02-20 17:03](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458128) | [2024-02-20 17:03](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502256-1.html) | 0 min |
| TMB | [2024-03-29 13:32](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10471794) | [2024-03-29 13:32](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-507894-1.html) | 0 min |
| GKM | [2024-03-29 15:13](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10471820) | [2024-03-29 15:13](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-507949-1.html) | 0 min |
| HOM | [2024-03-29 17:34](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10471370) | [2024-03-29 17:34](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508045-1.html) | 0 min |
| LHC | [2024-03-29 17:39](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10471875) | [2024-03-29 17:39](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508065-1.html) | 0 min |
| CAP | [2024-03-29 19:01](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10471920) | [2024-03-29 19:01](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508133-1.html) | 0 min |
| SHN | [2024-04-19 10:13](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480041) | [2024-04-19 10:13](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512445-1.html) | 0 min |
| WSS | [2024-04-19 10:26](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480053) | [2024-04-19 10:26](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512461-1.html) | 0 min |
| MBS | [2024-04-19 10:51](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480108) | [2024-04-19 10:51](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512487-1.html) | 0 min |
| APS | [2024-04-19 14:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480544) | [2024-04-19 14:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512585-1.html) | 0 min |
| STP | [2024-04-19 14:30](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10481563) | [2024-04-19 14:30](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512622-1.html) | 0 min |
| SMN | [2024-05-15 10:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10493986) | [2024-05-15 10:06](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517324-1.html) | 0 min |
| CAP | [2024-05-15 15:25](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10495616) | [2024-05-15 15:25](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517365-1.html) | 0 min |
| CTP | [2024-05-15 15:26](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494087) | [2024-05-15 15:26](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517367-1.html) | 0 min |
| API | [2024-05-15 15:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494179) | [2024-05-15 15:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517388-1.html) | 0 min |
| CAP | [2024-05-15 16:38](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494204) | [2024-05-15 16:38](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517392-1.html) | 0 min |
| IDJ | [2024-06-12 14:57](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10506992) | [2024-06-12 14:57](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520213-1.html) | 0 min |
| NAG | [2024-06-12 15:40](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507074) | [2024-06-12 15:40](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520229-1.html) | 0 min |
| TA9 | [2024-06-12 15:47](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507086) | [2024-06-12 15:47](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520234-1.html) | 0 min |
| TIG | [2024-06-12 15:53](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507087) | [2024-06-12 15:53](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520238-1.html) | 0 min |
| KSF | [2024-06-12 17:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507185) | [2024-06-12 17:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520270-1.html) | 0 min |
| DAE | [2024-07-18 10:23](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524074) | [2024-07-18 10:23](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524293-1.html) | 0 min |
| MED | [2024-07-18 10:24](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524076) | [2024-07-18 10:24](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524295-1.html) | 0 min |
| VC2 | [2024-07-18 12:17](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524147) | [2024-07-18 12:17](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524328-1.html) | 0 min |
| VTZ | [2024-07-18 12:17](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524148) | [2024-07-18 12:17](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524329-1.html) | 0 min |
| VGS | [2024-07-18 12:18](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524149) | [2024-07-18 12:18](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524330-1.html) | 0 min |
| SCI | [2024-07-30 09:54](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10531793) | [2024-07-30 09:54](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526364-1.html) | 0 min |
| VNC | [2024-07-30 13:22](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10529887) | [2024-07-30 13:22](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526453-1.html) | 0 min |
| VSM | [2024-07-30 14:57](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10531781) | [2024-07-30 14:57](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526507-1.html) | 0 min |
| TOT | [2024-07-30 16:14](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10531769) | [2024-07-30 16:14](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526594-1.html) | 0 min |
| KSV | [2024-07-30 16:56](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10531515) | [2024-07-30 16:56](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526668-1.html) | 0 min |
| ECI | [2024-08-29 15:24](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545807) | [2024-08-29 15:24](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530787-1.html) | 0 min |
| HMR | [2024-08-29 15:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545794) | [2024-08-29 15:59](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530805-1.html) | 0 min |
| BCF | [2024-08-29 16:25](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545851) | [2024-08-29 16:25](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530837-1.html) | 0 min |
| CAN | [2024-08-29 16:25](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545811) | [2024-08-29 16:25](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530835-1.html) | 0 min |
| CEO | [2024-08-29 16:31](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545850) | [2024-08-29 16:31](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530839-1.html) | 0 min |
| PCG | [2024-09-17 14:26](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553164) | [2024-09-17 14:26](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532370-1.html) | 0 min |
| CAR | [2024-09-17 16:51](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553402) | [2024-09-17 16:51](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-60019522-1.html) | 0 min |
| CTP | [2024-09-17 16:51](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553396) | [2024-09-17 16:51](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532395-0.html) | 0 min |
| AAV | [2024-09-17 16:58](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553395) | [2024-09-17 16:58](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532396-1.html) | 0 min |
| CVN | [2024-09-17 16:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553394) | [2024-09-17 16:59](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532397-1.html) | 0 min |
| SD9 | [2024-10-18 15:13](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568441) | [2024-10-18 15:13](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534782-0.html) | 0 min |
| HMR | [2024-10-18 15:40](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568423) | [2024-10-18 15:40](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534801-1.html) | 0 min |
| VHL | [2024-10-18 15:50](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568421) | [2024-10-18 15:50](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534807-1.html) | 0 min |
| SJ1 | [2024-10-18 15:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568412) | [2024-10-18 15:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534817-1.html) | 0 min |
| TPH | [2024-10-18 15:59](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568408) | [2024-10-18 15:59](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534823-1.html) | 0 min |
| NRC | [2024-10-30 10:32](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574207) | [2024-10-30 10:32](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536197-1.html) | 0 min |
| HMH | [2024-10-30 14:04](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574364) | [2024-10-30 14:04](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536224-0.html) | 0 min |
| INN | [2024-10-30 14:21](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574426) | [2024-10-30 14:21](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536230-1.html) | 0 min |
| VNT | [2024-10-30 16:11](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574608) | [2024-10-30 16:11](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536297-0.html) | 0 min |
| DXP | [2024-10-30 16:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574604) | [2024-10-30 16:36](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536313-0.html) | 0 min |
| PGN | [2024-11-13 09:35](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580885) | [2024-11-13 09:35](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537602-1.html) | 0 min |
| SZB | [2024-11-13 09:45](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580884) | [2024-11-13 09:45](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537606-1.html) | 0 min |
| TTL | [2024-11-13 09:46](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580882) | [2024-11-13 09:46](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537608-1.html) | 0 min |
| GLT | [2024-11-13 16:53](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581155) | [2024-11-13 16:53](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537665-1.html) | 0 min |
| DS3 | [2024-11-13 16:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581153) | [2024-11-13 16:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537667-0.html) | 0 min |
| DHT | [2024-12-18 09:24](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596282) | [2024-12-18 09:24](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540171-0.html) | 0 min |
| SAF | [2024-12-18 11:18](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596358) | [2024-12-18 11:18](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540194-1.html) | 0 min |
| HKT | [2024-12-18 16:47](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596582) | [2024-12-18 16:47](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540242-1.html) | 0 min |
| HLD | [2024-12-18 17:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596569) | [2024-12-18 17:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540252-1.html) | 0 min |
| IDV | [2024-12-18 17:11](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596721) | [2024-12-18 17:11](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540265-0.html) | 0 min |

### UPCOM, 75 filings

| Ticker | VNDirect | Exchange | Gap |
|---|---|---|---:|
| PBC | [2024-01-16 10:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448428) | [2024-01-16 10:06](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497716-1.html) | 0 min |
| NAU | [2024-01-16 16:01](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448476) | [2024-01-16 16:01](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497744-1.html) | 0 min |
| VCP | [2024-01-16 16:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448493) | [2024-01-16 16:15](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497761-1.html) | 0 min |
| ABI | [2024-01-16 16:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448515) | [2024-01-16 16:52](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497777-1.html) | 0 min |
| VQC | [2024-01-16 17:48](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10448516) | [2024-01-16 17:48](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-497784-1.html) | 0 min |
| HU4 | [2024-01-30 16:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453272) | [2024-01-30 16:10](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500075-1.html) | 0 min |
| SDT | [2024-01-30 16:27](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10452837) | [2024-01-30 16:27](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-60018202-1.html) | 0 min |
| EPC | [2024-01-30 17:14](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453319) | [2024-01-30 17:14](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500160-1.html) | 0 min |
| BTB | [2024-01-30 17:45](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453345) | [2024-01-30 17:45](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500184-1.html) | 0 min |
| ABB | [2024-01-30 18:30](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10453360) | [2024-01-30 18:30](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-500199-1.html) | 0 min |
| SNC | [2024-02-20 11:16](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458030) | [2024-02-20 11:16](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502207-1.html) | 0 min |
| IDP | [2024-02-20 14:46](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458049) | [2024-02-20 14:46](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502217-1.html) | 0 min |
| MCH | [2024-02-20 14:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458051) | [2024-02-20 14:52](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502219-1.html) | 0 min |
| MML | [2024-02-20 16:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458101) | [2024-02-20 16:41](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502242-1.html) | 0 min |
| VHD | [2024-02-20 17:47](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10458175) | [2024-02-20 17:47](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-502281-1.html) | 0 min |
| MDF | [2024-03-29 14:23](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10474204) | [2024-03-29 14:23](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-507916-1.html) | 0 min |
| CDR | [2024-03-29 17:43](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10474432) | [2024-03-29 17:43](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508073-1.html) | 0 min |
| KHD | [2024-03-29 17:44](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10474436) | [2024-03-29 17:44](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508077-1.html) | 0 min |
| HGW | [2024-03-29 17:48](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10474454) | [2024-03-29 17:48](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508081-1.html) | 0 min |
| LLM | [2024-03-29 17:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10474458) | [2024-03-29 17:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-508085-1.html) | 0 min |
| VIW | [2024-04-19 12:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480219) | [2024-04-19 12:02](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512532-1.html) | 0 min |
| HNB | [2024-04-19 13:35](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480296) | [2024-04-19 13:35](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512546-1.html) | 0 min |
| BDG | [2024-04-19 13:46](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480301) | [2024-04-19 13:46](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512551-1.html) | 0 min |
| PIS | [2024-04-19 14:19](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10480603) | [2024-04-19 14:19](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512606-1.html) | 0 min |
| CSI | [2024-04-19 14:56](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10481628) | [2024-04-19 14:56](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-512647-1.html) | 0 min |
| AGP | [2024-05-15 09:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10493990) | [2024-05-15 09:10](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517310-1.html) | 0 min |
| VLC | [2024-05-15 14:44](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494060) | [2024-05-15 14:44](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517350-1.html) | 0 min |
| PSL | [2024-05-15 17:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494259) | [2024-05-15 17:02](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517394-1.html) | 0 min |
| HNX | [2024-05-15 17:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494216) | [2024-05-15 17:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-60018782-1.html) | 0 min |
| CMM | [2024-05-15 21:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10494427) | [2024-05-15 21:02](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-517408-1.html) | 0 min |
| HDM | [2024-06-12 09:53](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10506811) | [2024-06-12 09:53](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520158-1.html) | 0 min |
| HSA | [2024-06-12 14:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10506987) | [2024-06-12 14:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520211-1.html) | 0 min |
| VST | [2024-06-12 15:01](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10506998) | [2024-06-12 15:01](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520215-1.html) | 0 min |
| YTC | [2024-06-12 15:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507012) | [2024-06-12 15:10](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520216-1.html) | 0 min |
| BMF | [2024-06-12 16:36](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10507124) | [2024-06-12 16:36](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-520259-1.html) | 0 min |
| GSM | [2024-07-18 09:40](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524409) | [2024-07-18 09:40](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524282-1.html) | 0 min |
| HOT | [2024-07-18 11:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524160) | [2024-07-18 11:41](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524311-1.html) | 0 min |
| UPH | [2024-07-18 12:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524390) | [2024-07-18 12:06](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524321-1.html) | 0 min |
| PSN | [2024-07-18 12:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524171) | [2024-07-18 12:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524322-1.html) | 0 min |
| TDS | [2024-07-18 18:02](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10524316) | [2024-07-18 18:02](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-524450-1.html) | 0 min |
| TV1 | [2024-07-30 10:09](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10529984) | [2024-07-30 10:09](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526376-1.html) | 0 min |
| KLB | [2024-07-30 10:47](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10529957) | [2024-07-30 10:47](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526421-1.html) | 0 min |
| HNF | [2024-07-30 14:06](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10529924) | [2024-07-30 14:06](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526468-1.html) | 0 min |
| G36 | [2024-07-30 16:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530231) | [2024-07-30 16:15](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526596-1.html) | 0 min |
| VSF | [2024-07-30 16:29](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10530218) | [2024-07-30 16:29](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-526621-1.html) | 0 min |
| VET | [2024-08-29 15:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545726) | [2024-08-29 15:15](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530774-1.html) | 0 min |
| VGI | [2024-08-29 15:22](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545722) | [2024-08-29 15:22](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530783-1.html) | 0 min |
| GPC | [2024-08-29 15:49](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545837) | [2024-08-29 15:49](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530802-1.html) | 0 min |
| SD6 | [2024-08-29 16:40](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10545861) | [2024-08-29 16:40](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-60019427-1.html) | 0 min |
| TOS | [2024-08-29 23:31](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10546046) | [2024-08-29 23:31](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-530862-1.html) | 0 min |
| PDV | [2024-09-17 10:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553057) | [2024-09-17 10:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532345-1.html) | 0 min |
| VNH | [2024-09-17 13:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553146) | [2024-09-17 13:52](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532368-0.html) | 0 min |
| CHS | [2024-09-17 14:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553172) | [2024-09-17 14:52](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532379-0.html) | 0 min |
| QNT | [2024-09-17 16:27](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553219) | [2024-09-17 16:27](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532391-1.html) | 0 min |
| SGB | [2024-09-17 16:34](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10553218) | [2024-09-17 16:34](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-532392-1.html) | 0 min |
| PVL | [2024-10-18 16:15](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568740) | [2024-10-18 16:15](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534830-1.html) | 0 min |
| FOC | [2024-10-18 16:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568718) | [2024-10-18 16:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534872-1.html) | 0 min |
| VCX | [2024-10-18 17:09](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568703) | [2024-10-18 17:09](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534894-1.html) | 0 min |
| PQN | [2024-10-18 18:10](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568674) | [2024-10-18 18:10](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534923-1.html) | 0 min |
| CC1 | [2024-10-18 19:08](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10568652) | [2024-10-18 19:08](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-534945-1.html) | 0 min |
| VDN | [2024-10-30 11:04](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574262) | [2024-10-30 11:04](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536207-1.html) | 0 min |
| ICN | [2024-10-30 13:52](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574396) | [2024-10-30 13:52](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536220-1.html) | 0 min |
| PBC | [2024-10-30 14:41](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574494) | [2024-10-30 14:41](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536234-1.html) | 0 min |
| DVN | [2024-10-30 17:23](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574625) | [2024-10-30 17:23](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536345-1.html) | 0 min |
| ABB | [2024-10-30 17:24](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10574624) | [2024-10-30 17:24](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-536346-1.html) | 0 min |
| VBB | [2024-11-13 09:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580880) | [2024-11-13 09:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537601-1.html) | 0 min |
| SHG | [2024-11-13 11:07](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10580970) | [2024-11-13 11:07](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537616-0.html) | 0 min |
| SBD | [2024-11-13 13:48](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581019) | [2024-11-13 13:48](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537620-1.html) | 0 min |
| VCE | [2024-11-13 14:28](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581027) | [2024-11-13 14:28](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537637-1.html) | 0 min |
| PSP | [2024-11-13 15:26](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10581092) | [2024-11-13 15:26](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-537654-1.html) | 0 min |
| TRT | [2024-12-18 11:57](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596404) | [2024-12-18 11:57](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540202-0.html) | 0 min |
| ODE | [2024-12-18 13:46](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596410) | [2024-12-18 13:46](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540214-1.html) | 0 min |
| VDG | [2024-12-18 15:12](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596453) | [2024-12-18 15:12](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540221-1.html) | 0 min |
| PWS | [2024-12-18 16:55](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596662) | [2024-12-18 16:55](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540249-1.html) | 0 min |
| TTG | [2024-12-18 17:58](https://dstock.vndirect.com.vn/tin-tuc/tin-tu-so/10596658) | [2024-12-18 17:58](https://hnx.vn/vi-vn/m-tin-tuc-hnx/tintuc-540278-1.html) | 0 min |
