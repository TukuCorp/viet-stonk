# Lane btviz: visual HTML report

Goal: render(data) -> one self-contained HTML page that shows backtested strategies against the Vietnam market and funds. Lane btdata produces the data in parallel; build against bt-contract.md with a synthetic fixture.
Why: the owner wants FEW WORDS, MOSTLY VISUALS, readable on a phone.

## Your files
src/vnq/report/html.py (plus src/vnq/report/_assets.py or _charts.py if you need to split), tests/test_report_html.py, tests/golden/report/sample.json (synthetic: 8+ series, 9 years of weekly dates, realistic shapes, a series that starts late, 2 strategies, gate, costs, skipped).

## Page, top to bottom
1. Short title + one-line subtitle "Backtest 2016-2024, net of costs". Dates come from meta.
2. Verdict stat tiles: best strategy CAGR vs E1VFVN30 CAGR vs best fund CAGR vs VNINDEX; one gate badge per entry in "gate" (FAIL 6/9 in red, PASS in green).
3. Growth of 1 line chart (all series; strategies thick and coloured, funds thin, benchmarks dashed), log-scale toggle, tap legend chips to show/hide, hover/touch crosshair with values.
4. Drawdown chart (same chips).
5. Risk vs return scatter (x = max drawdown or vol, y = CAGR), labelled points.
6. Calendar-year heatmap: series x year, green/red.
7. Ranked bar leaderboard by CAGR with Sharpe and MaxDD columns, sortable.
8. Cost sensitivity small bars (ssi/tcbs/retail) from "costs".
9. Footnotes: "skipped" strategies, and sources as numbered links: fund NAVs https://fmarket.vn , stock prices https://finance.vietstock.vn and https://dchart-api.vndirect.com.vn , ETF prices https://cafef.vn . Mark footnote numbers on the charts that use them.
Prose total under 80 words (labels not counted). No filler text, no explanations of what a chart is.

## Technical
- render() is pure, stdlib only. Embed data as JSON in a <script type="application/json"> (escape </). Charts = hand-written vanilla JS drawing inline SVG. NO external scripts, fonts or images.
- Full document: <!DOCTYPE html>, <title>, then <meta name="claude:search" content="two plain sentences about the page">, viewport meta.
- Light and dark via CSS variables and prefers-color-scheme, plus :root[data-theme="dark"] / [data-theme="light"] overrides. Colour-blind-safe palette.
- No horizontal page scroll at 393px width; wide tables/heatmap scroll inside their own box. Chart text stays >= 11px on a phone (size SVG to container width and redraw on resize; do not just scale a wide viewBox).
- Handle null values, empty "costs"/"gate"/"skipped", missing series kinds.
- Check your page: write a sample HTML into _bt/ from the fixture and run `python -X utf8 C:/Users/tukum/.claude/skills/verify/scripts/shot.py <file>`, LOOK at the PNGs, fix what is broken. Also confirm no JS errors.

## Rules (hard)
- Read CLAUDE.md and bt-contract.md first. CLAUDE.md is law: in-sample only (end <= 2024-12-31), never run or inspect any strategy result touching 2025+, files <= 1000 lines, import-linter layering, red/green tests.
- NEVER run a backtest on real data and never edit trials.tsv. Test with synthetic data on tmp_path (see existing tests/ for how a Store and Market are faked). The caller does the real run.
- You are in a git worktree. Run everything with PYTHONPATH=src and confirm `python -c "import vnq; print(vnq.__file__)"` points inside this folder.
- No new dependencies. Touch only the files listed under "Your files". Do not push.

## Done when
`PYTHONPATH=src python -m pytest -q` and `ruff check src tests` all pass, and your work is committed on the current branch.

## Last action (mandatory)
`hc send t1mn "btviz finished: <commit sha>, <tests result>, <anything the caller must know>"`
