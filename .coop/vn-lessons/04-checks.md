# Acceptance checks

Target artifact: `C:/Users/tukum/Downloads/viet-stonk/.lavish/2026-11-28-vietnam-lessons.html` (non-repo workspace; no base SHA).
Inputs checked alongside the HTML: `_vnlessons/data.json`, `_vnlessons/url_check.csv`, `_vnlessons/copy-draft.md`, `_vnlessons/copy.md`, `_vnlessons/build_lessons.py`.

---

## 1. Claims to trace (≥15 sampled across 4 classes)

Every number and date on the page must carry a footnote `[N]` resolving to an external primary/institutional URL (never a local `vnlessons-*.md` or `vnalpha-*.md` file). In Verify, sample **at least 15 claims** spanning all four classes below, fetch/open the footnoted URL, and quote the exact supporting line:

| Class | Minimum sample | What must be quoted from the footnoted URL |
|---|---:|---|
| **A. Crisis drawdowns & recoveries** | ≥4 | Peak level/date, trough level/date, drawdown %, and recovery date/months for each landmark Vietnam episode in Act 1. |
| **B. Broker targets vs. actual closes** | ≥3 | Broker name, report date, published VN-Index target (e.g., 2024/2025/2026), and the actual VN-Index close from exchange/index reporting. |
| **C. House forecasts with dates (2026–2028)** | ≥4 | Institution name (VinaCapital, Dragon Capital, Dynam, SSI, Vietcap, HSC, etc.), report date, exact forecast figure/range (EPS, GDP, VN-Index, FTSE flow), and framing as an attributed forecast ("X expects..."). |
| **D. Credit, bond-market & macro figures** | ≥4 | SBV credit targets/actuals, corporate bond defaults/maturity walls (FiinRatings/FiinGroup/VBMA), margin debt / foreign net flow, and structural milestone dates (FTSE tranches, HNX→HOSE, CCP target). |

Additional citation integrity checks:
- **Zero self-citations:** No footnote URL or text references `vnlessons-*.md`, `vnalpha-*.md`, or a local `.lavish/` file path.
- **URL liveness & hit rate:** Every unique URL in `_vnlessons/data.json` appears in `_vnlessons/url_check.csv` with a verified status (or the row is explicitly marked `PARTIAL` and not plotted as a hard verified series).
- **Evidence honesty:** Every Act 3 forecast carries both institution name and date; no unverified or interpolated points appear in any chart.

---

## 2. Numbers to recompute independently

Verify must recompute these directly from the sourced raw inputs (not trust pre-computed strings in `data.json` or HTML):

1. **Drawdown % (Act 1):**
   - Formula: `((trough - peak) / peak) * 100`
   - Expected: matches displayed drawdown % within `±0.5` percentage points (rounding tolerance); sign is negative (or explicitly labeled "drawdown").
2. **Recovery duration (Act 1):**
   - Formula: months between `peak_date` (or `trough_date`) and `recovery_date` — Verify must confirm the page's axis/caption states which start date is used and matches the arithmetic within `±1` month.
3. **Broker forecast error % (Act 2, if scoreboard rendered):**
   - Formula: `((broker_target - actual_close) / actual_close) * 100`
   - Expected: matches displayed error % within `±0.5` pp with correct sign (`+` = target above actual / overshoot; `-` = target below actual / undershoot).
4. **Data-to-HTML parity:**
   - Every chart dataset value and table figure in `.lavish/2026-11-28-vietnam-lessons.html` equals its source entry in `_vnlessons/data.json`.
   - Every chart plotted has `≥ 4` verified data points (`02-plan.md:21`); if the broker scoreboard has `< 4` verified target-vs-actual pairs, it is folded into the house matrix (`02-plan.md:30`).

---

## 3. Structural, prose & visual checks

| # | Check | Pass criterion |
|---|---|---|
| **ST-1** | Three linear acts + Rulebook | Page contains distinct sections for **Lessons**, **Insights**, and **Foresights**, plus the **Agent Rulebook** (filterable by `T0` / `T2` / `T3`) and **Sources** footer. |
| **ST-2** | Visual-first per act | Each of the 3 acts leads with ≥1 chart or visual (`<canvas>` or `<svg>`) before its cards. |
| **ST-3** | Agent rule per lesson/finding | Every lesson, insight, and foresight card includes an explicit `IF … THEN …` Agent Rule tagged to a layer (`T0`, `T2 Sorter`, `T2 Analyst`, `T3 PM/Risk`) from the companion page. |
| **ST-4** | Companion-page reference | Hero includes a plain-text companion reference (title + date, `02-plan.md:29`) with no broken local `.lavish/` href. |
| **ST-5** | Footnote wiring | Every inline `<a class="fn" href="#sN">` has a matching `<li id="sN">` in the Sources list with a valid `https://` link, and no unused `#sN` IDs exist. |
| **ST-6** | Prose & fact preservation | `fact_guard.py` exits 0 between `_vnlessons/copy-draft.md` and `_vnlessons/copy.md`; slot headings (`## <slot_id>`) match verbatim; captions ≤ ~35 words (≤2 lines on desktop), cards ≤ ~55 words (≤3 lines). |
| **ST-7** | Code file size cap | Every code/template file in `_vnlessons/` (`.py`, `.html`, `.css`, `.js`) is `≤ 1000` lines. |
| **ST-8** | Mobile & dark-mode layout | `shot.py` at phone widths reports zero horizontal overflow and zero off-screen controls; PNGs visually inspected in light and dark modes (no clipped chart labels, no overlapping text). |
| **ST-9** | Artifact publication | Final HTML is published as a claude.ai Artifact (`00-brief.md:28`) after Verify passes. |

---

## 4. Exact runnable commands & expected results

Run from `C:/Users/tukum/Downloads/viet-stonk` in Windows PowerShell 5.1:

### A. S1 data & URL-check integrity
```powershell
python -X utf8 -c "import json, csv; d=json.load(open('_vnlessons/data.json', encoding='utf-8')); srcs={s['id']:s for s in d['sources']}; assert all(s.get('url','').startswith('http') for s in srcs.values()), 'missing http url'; u=list(csv.DictReader(open('_vnlessons/url_check.csv', encoding='utf-8'))); print('sources:', len(srcs), 'url_check rows:', len(u))"
```
- **Expected:** Exit code `0`; `sources` count > 0, every source has an `http(s)` URL, and `url_check.csv` covers every unique source URL.

### B. S3 prose fact-guard (no dropped/altered numbers or dates)
```powershell
python -X utf8 C:/Users/tukum/.claude/skills/unslop/scripts/fact_guard.py _vnlessons/copy-draft.md _vnlessons/copy.md
```
- **Expected:** Exit code `0` with zero missing/changed numbers, dates, percentages, or citations.

### C. S4 code-file line cap (`≤ 1000` lines per file)
```powershell
Get-ChildItem _vnlessons -File | Where-Object { $_.Extension -in '.py','.html','.css','.js' } | ForEach-Object { $n = (Get-Content $_.FullName | Measure-Object -Line).Lines; "{0}: {1} lines" -f $_.Name, $n; if ($n -gt 1000) { throw "EXCEEDS 1000 LINES: $($_.Name)" } }
```
- **Expected:** Exit code `0`; every listed file prints `≤ 1000 lines`.

### D. S4 build reproducibility
```powershell
python -X utf8 _vnlessons/build_lessons.py
```
- **Expected:** Exit code `0`; writes `.lavish/2026-11-28-vietnam-lessons.html` cleanly with no warnings/errors.

### E. HTML structural, footnote, self-citation & companion-link check
```powershell
python -X utf8 -c "import re; h=open('.lavish/2026-11-28-vietnam-lessons.html', encoding='utf-8').read(); fns=set(re.findall(r'href=\"#(s\d+)\"', h)); lis=set(re.findall(r'id=\"(s\d+)\"', h)); assert fns, 'no footnotes'; assert fns.issubset(lis), f'missing targets: {fns-lis}'; assert not re.search(r'href=\"[^\"]*(\.lavish/|vnlessons-|vnalpha-)', h), 'broken local or self-citation link'; print('sections:', len(re.findall(r'<section\b', h)), 'charts:', len(re.findall(r'<canvas\b', h)), 'svgs:', len(re.findall(r'<svg\b', h)), 'footnotes:', len(fns), 'sources:', len(lis))"
```
- **Expected:** Exit code `0`; `sections >= 4` (3 acts + rulebook), `charts >= 3`, `footnotes` all resolve to `sources`, and zero local `.lavish/` or `.md` links.

### F. Mobile & phone overflow check (`shot.py`)
```powershell
python -X utf8 C:/Users/tukum/.claude/skills/verify/scripts/shot.py C:/Users/tukum/Downloads/viet-stonk/.lavish/2026-11-28-vietnam-lessons.html
```
- **Expected:** Exit code `0`; zero horizontal-overflow flags and zero off-screen-control flags across phone viewports; inspect generated PNGs to confirm charts, SVG rail, cards, and dark mode render cleanly without clipping.

### G. Independent arithmetic & source-quote audit (Verify pass)
- Write a short verification script in `.coop/vn-lessons/scratch/verify_math.py` that loads `_vnlessons/data.json` and recomputes:
  1. Drawdown % `(trough - peak) / peak * 100` for all Act 1 episodes.
  2. Broker forecast error % `(target - actual) / actual * 100` for all Act 2 scoreboard rows (if present).
  3. All numbers in `.lavish/2026-11-28-vietnam-lessons.html` chart datasets against `_vnlessons/data.json`.
- **Expected:** Exit code `0` with zero discrepancies beyond `±0.5` pp rounding, plus ≥15 spot-checked claims with verbatim source quotes from their footnoted URLs logged in the Verify report.
