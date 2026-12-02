PASS

SCORE 9/10
CONCERNS: none (R1–R4 verified fixed; R5–R7 minor nits intentionally declined per ledger; ready to publish as a claude.ai Artifact).

---

## Re-verified checks (all PASS)

### 1. Rebuild & ST-5 footnote wiring (R2) — PASS
Command: `python -X utf8 _vnlessons/build_lessons.py` + `python -X utf8 C:/Users/tukum/Downloads/viet-stonk/.coop/vn-lessons/scratch/verify_all.py`
Output:
```text
wrote C:\Users\tukum\Downloads\viet-stonk\.lavish\2026-11-28-vietnam-lessons.html 63714 bytes; 19 rules; 55 sources cited; scoreboard True
EXIT:0
sections (5): ['lessons', 'insights', 'foresights', 'rulebook', 'sources']
canvases (5): ['ddChart', 'recChart', 'macroChart', 'sbChart', 'viewsChart']
svgs: 1
footnotes cited: 55, sources rendered: 55
missing targets: []
unused sources in HTML <ol>: 0 -> []
local/self links: []
rule cards: 19, missing IF..THEN: 0
```

### 2. Footnote visual separation & mobile/dark layout (R1, ST-8) — PASS
Command: `python -X utf8 C:/Users/tukum/.claude/skills/verify/scripts/shot.py --artifact C:/Users/tukum/Downloads/viet-stonk/.lavish/2026-11-28-vietnam-lessons.html`
Output:
```text
phone (393px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-7e9vqpvb\phone.png
phone-landscape (852px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-7e9vqpvb\phone-landscape.png
desktop (1440px): OK -> C:\Users\tukum\AppData\Local\Temp\shot-7e9vqpvb\desktop.png
EXIT:0
```
Visually inspected `phone.png` and `desktop.png`: adjacent superscripts now render cleanly separated (`1, 2`, `1, 3`, `46, 19`); zero overflow, clean dark-mode contrast and 16px phone gutter.

### 3. Hero tile `−18.5%` vs. 2025 scoreboard mean (R3) — PASS
- Added HSC 2025 target `1,468` (source `[49]`), verified verbatim via `python -X utf8 _vnlessons/urlcheck/grep_src.py 49 "1,468|1.468|1468|HSC"`:
  `[49] 1,468 | ... VND 1,500 1,450 1,850–1,900 2,099 HSC 1,468 1,430 1,958 ...`
- Recomputed 7-desk 2025 mean (`verify_all.py`):
  `2025 BSC -19.5%, VNDIRECT -18.7%, SSI -18.7%, VCBS -12.9%, MBS -21.0%, VPBankS -21.0%, HSC -17.7%` -> **`-18.51%`**, matching hero tile **`−18.5%`**.

### 4. `viewsChart` static range & date labels (R4) — PASS
Verified in `_vnlessons/charts.js:75`:
`labels: v.map((r) => r.who + ' ' + (r.low === r.high ? r.base : r.low + '-' + r.high) + ' (' + r.date + ')')`
SHS range (`1900-2000 (Oct 2026)`) and every house's report date (`Oct 2026` / `Jun 2026`) now render directly on the y-axis without hover.
