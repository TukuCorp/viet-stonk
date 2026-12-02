ISSUES

SCORE 8/10
CONCERNS: 24 uncited sources in HTML `<ol>` (ST-5), adjacent superscript footnotes visually colliding (`12`/`13`/`4619`), 2025 broker average miss tile `−18.5%` vs recomputed `−18.6%`, and `viewsChart` omitting SHS range / report dates on static labels. All factual claims traced (20/20), drawdowns, broker errors, file-size caps, `fact_guard.py`, and `shot.py` mobile/dark layout checks passed.

---

## 1. Automated checks (from `04-checks.md`)

### A. S1 data & `url_check.csv` integrity — PASS
Command: `python -X utf8 C:/Users/tukum/Downloads/viet-stonk/.coop/vn-lessons/scratch/verify_all.py`
Output:
```text
url_check.csv rows: 87, cols: ['id', 'label', 'status', 'chars', 'result', 'url']
  status: Counter({'cached': 59, '200': 24, '404': 1, '401': 1, 'ERR ConnectionError': 1, '403': 1})
  label: Counter({'VERIFIED': 77, 'PARTIAL': 10})
  result: Counter({'PASS': 78, 'NOFETCH': 8, 'MISS credit': 1})
cited sources not in url_check.csv: []
```
All 54 cited sources have `http(s)` URLs and passed `url_check.csv`.

### B. S3 `fact_guard.py` & `lexicon_scan.py` — PASS
Command: `python -X utf8 C:/Users/tukum/.claude/skills/unslop/scripts/fact_guard.py _vnlessons/copy-draft.md _vnlessons/copy.md`
Output: `no fact drift` (exit 0); `lexicon_scan.py`: `no lexicon hits` (exit 0); word-cap scan: 0 captions >35 words, 0 card bodies >55 words.

### C. S4 code-file line cap (`≤ 1000` lines) — PASS
Command: `Get-ChildItem _vnlessons -File | Where-Object { $_.Extension -in '.py','.html','.css','.js' } | ...`
Output: `build_data.py: 111`, `build_lessons.py: 167`, `charts.js: 87`, `template.css: 101`, `facts.py: 105`, `write_brokers.py: 275` (max 275 lines, all `≤ 1000`).

### D. S4 build reproducibility — PASS (with unused-source warning)
Command: `python -X utf8 _vnlessons/build_lessons.py`
Output:
```text
WARN sources never cited: [17, 22, 23, 24, 26, 28, 30, 32, 47, 48, 49, 50, 53, 61, 62, 79, 100, 102, 105, 106, 107, 108, 118, 119]
wrote C:\Users\tukum\Downloads\viet-stonk\.lavish\2026-11-28-vietnam-lessons.html 70110 bytes; 19 rules; 54 sources cited; scoreboard True
```

### E. HTML structural checks (ST-1..ST-7) — ISSUES (ST-5 unused sources)
Command: `verify_all.py`
Output:
```text
sections (5): ['lessons', 'insights', 'foresights', 'rulebook', 'sources']
canvases (5): ['ddChart', 'recChart', 'macroChart', 'sbChart', 'viewsChart']
svgs: 1
footnotes cited: 54, sources rendered: 78
missing targets: []
unused sources in HTML <ol>: 24 -> [17, 22, 23, 24, 26, 28, 30, 32, 47, 48, 49, 50, 53, 61, 62, 79, 100, 102, 105, 106, 107, 108, 118, 119]
local/self links: []
rule cards: 19, missing IF..THEN: 0
```
- ST-1 (3 acts + rulebook + sources): PASS
- ST-2 (each act opens with ≥1 chart/visual): PASS (5 canvases + 1 SVG)
- ST-3 (every card has `IF … THEN …` rule tagged `T0`/`T2`/`T3`): PASS (19/19)
- ST-4 (plain-text companion reference, no broken `.lavish/` href): PASS (`local/self links: []`)
- ST-5 (footnote wiring, no unused `#sN` IDs): **FAIL** — 24 uncited sources remain in `<ol class="src">`; plus visual inspection of `phone.png`/`desktop.png` shows adjacent footnotes colliding (`12`, `13`, `4619`).

### F. Mobile & dark-mode visual check (`shot.py --artifact`, ST-8) — PASS (layout) / VISUAL ISSUE (footnotes)
Command: `python -X utf8 C:/Users/tukum/.claude/skills/verify/scripts/shot.py --artifact C:/Users/tukum/Downloads/viet-stonk/.lavish/2026-11-28-vietnam-lessons.html`
Output:
```text
phone (393px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-o__fsigv\phone.png
phone-landscape (852px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-o__fsigv\phone-landscape.png
desktop (1440px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-o__fsigv\desktop.png
```
Inspected `phone.png` and `desktop.png`: zero horizontal overflow, clean dark-mode contrast, legible charts and tiles, clean 16px phone gutter; spotted adjacent superscript footnote collision (`12`, `13`, `4619`).

---

## 2. Independent arithmetic recomputation (`verify_all.py`)

- **Act 1 Drawdowns (7/7 exact match, 0.0 pp diff):**
  `2007-09: -79.9%`, `2011: -32.7%`, `2018: -27.1%`, `2020: -33.5%`, `2022: -40.3%`, `2025: -17.0%`, `2026: -15.5%`.
- **Act 1 Recovery months (4/4 match within ≤0.8m rounding of `trough -> recovery_date`):**
  `2007-09: 108.8m` (exact day-count from `24 Feb 2009` to `22 Mar 2018` in `build_data.py:35`), `2018: 26.9m`, `2020: 8.0m`, `2022: 32.3m`. Axis/legend explicitly labels `"Months peak to trough"` and `"Months trough to prior peak"`.
- **Act 2 Broker forecast errors (15/15 exact match):**
  2022 (`+48.9%`, `+44.0%`, `+68.8%`), 2023 (`-9.0%`, `+7.7%`), 2024 (`+15.3%`, `+12.5%`, `+7.8%`, `+4.6%`), 2025 (`-19.5%`, `-18.7%`, `-18.7%`, `-12.9%`, `-21.0%`, `-21.0%`).
  **Minor discrepancy:** 2025 exact average miss = **`-18.64%`** (`-18.6%`), while hero tile (`data.json:23`) displays **`−18.5%`** (0.14 pp off; within ±0.5 pp tolerance, but should be `-18.6%`).
- **Act 3 2027 upside from 1,653.90 (4/4 match):**
  SSI `1,940` (`+17.3%`), SHS `1,900–2,000` (`+17.9%` at `1,950` midpoint), HSC `2,055` (`+24.3%`), Vietcap `2,280` (`+37.9%`) → caption `"17-38% upside"` matches.

---

## 3. Source-traced claims (20 claims across all 4 classes — 20/20 VERIFIED)

All verified via `python -X utf8 _vnlessons/urlcheck/grep_src.py <id> "<kw>"` against cached source pages:

### Class A: Crisis drawdowns & recoveries (5 claims)
1. **2007 peak `1,170.67` on 12 Mar 2007 (`[1]` CafeF):** `"ngay 12/3/2007 danh dau cot moc lich su cua TTCK Viet Nam khi chi so VnIndex dong cua tai 1.170,67 diem"`
2. **2009 trough `235.5` on 24 Feb 2009 (`[2]` VnExpress):** `"tuot doc xuong 235,5 diem (ngay 24/2/2009)... Muc day xac lap cua Vn-Index nam 2009 la 235,5 diem."`
3. **2018 recovery past 2007 peak on 22 Mar 2018 (`[3]` Baochinhphu):** `"Chot phien giao dich ngay 22/3, VN-Index dong cua tai 1.172,36 diem... vuot qua dinh cu ngay 12/2/2007 tai 1.170,67 diem."`
4. **2022 peak `1,528.57` (6 Jan 2022), trough `911.9` (15 Nov 2022), year-end `1,007.09` (`[9]` GSO/NSO):** `"dat muc dinh lich su la 1.528,57 diem vao ngay 06/01/2022... thap nhat vao ngay 15/11/2022 khi chi so dong cua o muc 911,9 diem. Chi so VN-Index dong cua ngay 30/12/2022 la 1.007,09 diem"`
5. **2025 tariff shock `-17%` to `1,094.3` on 3–9 Apr (`[11]` Vietcap) & 2026 peak `1,927.94` / trough `1,629.68` / 27 Nov close `1,653.90` (`[12]` Tuoi Tre, `[13]` OpenBDS):** `[11]`: `"dropped a total of 17% between April 3 and 9, reaching 1,094.3 points"`; `[13]`: `"VN-Index dong cua 1.653,90 diem ngay 27/11/2026... dinh 1.927,94 diem (18/5/2026)... phien 26/11 (1.629,68 diem), khoang cach la 15,5%."`

### Class B: Broker targets vs. actual closes (4 claims)
6. **VNDIRECT 2022 target `1,500` (`[40]` VNDIRECT):** `"Chung toi dubao VN-INDEX sedat 1.500 diem vao cuoi nam 2022"`
7. **BSC 2023 target `1,028` (`[43]` BSC):** `"VN-Index du bao tang 2.0% len muc 1,028 diem theo KB 1"`
8. **2025 broker targets (`[46]` DNSE):** `"BSC dua ra co so 1.436 diem... VNDirect nang du bao len 1.450 diem... VCBS... kich ban co so 1.555 diem"`
9. **Actual closes 2023 `1,129.93`, 2024 `1,266.78` (`[80]` HOSE AR 2024) & 2025 `1,784.49` (`[19]` Shinhan):** `[80]`: `"VNINDEX 1,266.78 1,129.93 12.11"`; `[19]`: `"VN-Index rose 17.59 points (+1%) to finish at 1,784.49 points"`

### Class C: House forecasts with dates (5 claims)
10. **SSI 2027 target `1,940` & FTSE inflow `USD 2.7bn` (`[51]` VnEconomy, 13 Oct 2026):** `"VN-Index co the dat 1.940 diem trong nam 2027... khoang 2,7 ty USD dong von thu dong theo doi chi so FTSE co the duoc giai ngan trong nam 2027"`
11. **SHS 2027 target `1,900–2,000` (`[52]` SHS Research, Oct 2026):** `"Cuoi 2027 VN-Index (diem) ... 1.900–2.000"`
12. **Vietcap 2027 target `2,280` (`[54]` Vietcap, Jun 2026) & HSC 12M target `2,055` (`[55]` HSC, Jun 2026):** `[54]`: `"muc tieu cho nam 2027 duoc xac dinh tai muc 2.280 diem"`; `[55]`: `"set a 12- month VN Index target (through end-1H27) of 2,055 points"`
13. **VinaCapital 2027 `8%` GDP & infrastructure toward `10%` of GDP (`[111]` VinaCapital, 12 Oct 2026):** `"leading us to expect 8% GDP growth in 2027. We would not be surprised to see infrastructure spending rise sharply next year, potentially toward 10% of GDP, versus around 6% in the first nine months of 2026."`
14. **Dragon Capital `<4%` CPI / `$92` Brent / `11.8x` P/E / `51.5%` & `22.3%` Q3 profit (`[114]` Dragon Capital, Nov 2026) & Dynam `18%` EPS / `8.3x` P/E / `4,256 MW` El Niño (`[116]`, `[117]`):** `[114]`: `"Brent has fallen to about $92 a barrel... we expect CPI to fall below 4% in the first half of 2027"`, `"index profit rose 51.5% YoY, or 22.3% excluding the Vingroup family... trailing P/E has dropped to 11.8x"`; `[116]`: `"2027F 18.0% 8.3"`; `[117]`: `"potential national capacity shortfall of about 4,256 MW by 2027"`.

### Class D: Credit, bond-market & macro figures (6 claims)
15. **Credit vs GDP 2011–2025 (`[16]` FiinRatings):** `"8.02% 7.09% 5.05% 8.02% 2.58% ... 19.01% 15.09% 13.79% 14.17% 13.61%"`
16. **Corporate bond default rates `13.8%` (2023), `5.5%` (2024), `2.8%` (2025) (`[25]` FiinRatings & S&P):** `"13,8% 5,5% 2,8% ... 2023 2024 2025 Default Rate"`
17. **Q4 2026 corporate bond maturities `~VND 93 trn` (`[29]` S&I Ratings):** `"Corporate bond maturities are estimated at approximately VND 93 trillion in Q4 2026"`
18. **Margin debt `VND 457,460bn` (`[59]` VietnamBiz) & `30` vs `9` sessions (`[52]` SHS):** `[59]`: `"tong du no margin toan thi truong tai ngay 30/9/2026 dat khoang 457.460 ty dong"`; `[52]`: `"Du no margin hien tuong duong khoang 30 phien giao dich... gap hon 3 lan muc 9 phien cua quy III/2025"`
19. **Foreign 10M 2026 net selling `VND 113,997bn` (`[56]` Vietstock), credit `+12.27%` through Oct (`[58]` TCBS), trailing P/E `10.26x` vs `13.47x` 5Y avg (`[33]` vnsignal):** `[56]`: `"khoi ngoai ban rong tong cong 113,997 ty dong"`; `[58]`: `"tin dung toan he thong da tang khoang 12,27% (dinh huong khoang 15%)"`; `[33]`: `"P/E 10,26 lan , thap hon muc trung binh 5 nam ( 13,47 lan )"`
20. **FTSE 4 tranches (`10%`, `20%`, `35%`, `35%` on 21 Sep 2026 / 22 Mar / 21 Jun / 20 Sep 2027, `[73]` BSC) & Moody's `Ba1` (`[31]` Capital Times) & Vingroup `~30%` index weight (`[110]` VinaCapital):** `[73]`: `"Phase 1 ... 21 September 2026 10% ... Phase 2 ... 22 March 2027 20% ... Phase 3 ... 21 June 2027 35% ... Phase 4 ... 20 September 2027 35%"`; `[31]`: `"Moody's Lifts Vietnam to Ba1, One Notch From Investment Grade"`; `[110]`: `"Vingroup family of companies, which now account for nearly 30% of the VNI's market cap"`.
