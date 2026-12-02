VERDICT: CHANGES

No blockers on factual accuracy or mobile layout (`shot.py` passes with 0 overflow; 20 traced claims match their cited sources verbatim; all code files are well under 1,000 lines). Four concrete `should` fixes below (all small edits in `build_lessons.py`, `build_data.py`, and `charts.js`) resolve footnote collisions visible in the screenshots, unused `<ol>` sources, a 0.1 pp tile rounding mismatch, and missing forecast dates/ranges on `viewsChart`.

- **R1 [should] `_vnlessons/build_lessons.py:41,56,88` + `_vnlessons/template.css:35` Adjacent superscript footnotes collide into misleading multi-digit numbers (`12`, `13`, `4619`).**
  Confirmed visually in `phone.png` and `desktop.png`: `Worst fall: 2007-09 peak to trough` renders superscript `12` (sources `[1]` and `[2]`, indistinguishable from real source `#12`), `Years to regain the 2007 peak` renders `13` (`[1]` and `[3]`, indistinguishable from `#13`), and the 2025 miss tile renders `4619` (`[46]` and `[19]`).
  Fix: Render each footnote with brackets `[{n}]` (matching the companion page) or join adjacent `.fn` links with `,` and `margin-left: 3px`.

- **R2 [should] `_vnlessons/build_lessons.py:127-129` 24 uncited sources are rendered in the HTML `<ol class="src">` footer, failing `04-checks.md` ST-5.**
  `build_lessons.py:200-202` prints `WARN sources never cited: [17, 22, 23, 24, 26, 28, 30, 32, 47, 48, 49, 50, 53, 61, 62, 79, 100, 102, 105, 106, 107, 108, 118, 119]` (54 cited vs 78 rendered in HTML).
  Fix: Build `src_list` after rendering all sections and filter `D["sources"]` to `if s["id"] in used`.

- **R3 [should] `_vnlessons/build_data.py:96` Hero tile `−18.5%` ("Average miss on 2025 broker year-end targets") disagrees by 0.14 pp with the recomputed mean of the 6 scoreboard rows (`−18.64%`, rounds to `−18.6%`).**
  Exact errors for the 6 verified 2025 desks against `1,784.49`: BSC `-19.53%`, VNDIRECT `-18.74%`, SSI `-18.74%`, VCBS `-12.86%`, MBS `-20.99%`, VPBankS `-20.99%`; mean = `-18.64%` (and mean of 1-decimal rounded errors = `-18.58%`, both `-18.6%`).
  Fix: Compute the 2025 mean miss dynamically from `scoreboard` in `build_data.py` so the tile prints `−18.6%` and stays reconciled with the chart.

- **R4 [should] `_vnlessons/charts.js:75-80` + `_vnlessons/build_lessons.py:136` `viewsChart` drops SHS's `1,900–2,000` range and hides report dates (`Oct 2026` vs `Jun 2026`) in hover tooltips only.**
  `data.json:374-377` stores `SHS: low=1900, base=1950, high=2000`, yet `charts.js:76` only plots `[close, r.base]` and y-axis labels omit `r.date`, so static/phone readers cannot see that HSC/Vietcap are June 2026 calls while SSI/SHS are October 2026. Also `close = 1653.90` is hardcoded in `build_lessons.py:136` instead of stored in `data.json`.
  Fix: Format y-axis labels as `r.who + ' (' + r.date + ')'`, plot the `[r.low, r.high]` band (or annotate range on the bar) for range forecasts like SHS, and move `close: 1653.90` into `data.json`.

- **R5 [nit] `_vnlessons/build_lessons.py:127` Curly quotes (`“”`) in `src_list` HTML.**
  Fix: Use straight quotes `"` to match the unslopped `copy.md` house style.

- **R6 [nit] `_vnlessons/build_data.py:102` SVG rail node 2 still says `"retail and leverage"`.**
  `copy.md` replaced `"leverage"` with `"margin"` to clear `lexicon_scan.py`, and `"Margin melt-up"` already names the mechanism.
  Fix: Change subtitle to `"retail margin surge"` or `"crowded retail margin"`.

- **R7 [nit] `_vnlessons/build_lessons.py:139-146` Output HTML is a fragment without `<!doctype html>` / `<meta name="viewport">`.**
  Intentional for the claude.ai Artifact wrapper (`shot.py --artifact` passed cleanly), though opening `.lavish/2026-11-28-vietnam-lessons.html` directly on a phone browser outside the wrapper would lack viewport scaling. Leave as-is if required by the Artifact host.
