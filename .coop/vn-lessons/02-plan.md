# Plan: vn-lessons

**Chosen:** agy Approach 1 "Regime Playbook" + claude A. Agreement: three linear acts (Lessons / Insights / Foresights), each opens with a chart, every finding ends in an `IF … THEN …` Agent Rule tied to the old page's T0/T2/T3 layers, attributed forecast dot plot, link back to the companion page instead of repeating it.
**Rejected:** Regime switchboard (JS state, static screenshots miss states, chrome before first chart). Episode-by-episode timeline (wordy, weak on foresights). Ultra-compact 3-panel (no rulebook / no house divergence view).

**Execution: single** (claude builds the page). Prose slices owned by agy (below).

## Data sources
`vnlessons-houses.md`, `vnlessons-brokers.md`, `vnlessons-credit.md` (necro lanes, verified by claude before use), plus already-verified rows in `vnalpha-vn-*.md` where the footnote points to the original source. Only VERIFIED/PARTIAL rows go on the page; forecasts carry house + date.

## Slices
| # | Slice | Owner | Files | Check |
|---|---|---|---|---|
| S1 | Data layer: `_vnlessons/data.json` (episodes, macro series, scoreboard, house views, rules, sources) extracted from lane files after verify | claude | `_vnlessons/data.json` | every row has src id; script asserts no row without URL |
| S2 | Fact-first draft of all copy (hero tiles, captions, lesson/insight/foresight cards, rule text) with numbers + footnote ids | claude | `_vnlessons/copy-draft.md` | each card cites ≥1 src id |
| S3 | Prose rewrite (unslop), ≤2 lines per caption, ≤3 lines per card | **agy** | `_vnlessons/copy.md` | `fact_guard.py copy-draft.md copy.md` clean |
| S4 | Builder `_vnlessons/build_lessons.py` → `.lavish/2026-11-28-vietnam-lessons.html`: hero 4 tiles; Act 1 drawdown bar + recovery months + SVG regime rail + lesson cards; Act 2 pulse tiles + credit/flow chart + broker target scoreboard (target vs actual) + house agree/split matrix; Act 3 forecast dot plot + 2026-2028 catalyst swimlane + falsifier watch-list; Act 4 filterable rulebook; sources | claude | builder + html | file builds; ≤1000 lines per code file; numbers in HTML == data.json |
| S5 | QA: shot.py phones, dark mode, publish Artifact after Verify | claude | - | shot.py no overflow flags |

## Risks
- Lanes return thin/unverifiable series → chart degrades to discrete episode bars (no interpolation); drop any chart with < 4 verified points.
- DeepSeek lanes invent figures/URLs → claude re-opens ≥3 cited pages per lane before using; un-reproducible rows dropped.
- Broker 2027 outlooks may not be out yet (late Nov) → label "latest available" with date.
- Copy bloat → caps above; Review checks word count.

## Critique r1 changes
- C1: S1 script-fetches **every** unique URL entering data.json and checks the figure appears (normalised); rows failing are dropped or marked PARTIAL. Output `_vnlessons/url_check.csv`.
- C2: copy-draft.md / copy.md use stable `## <slot_id>` headings (ids match data.json); agy keeps headings verbatim; build_lessons.py reads copy.md + data.json; CSS in a separate template file so each code file stays < 1000 lines.
- C3: companion page is not published; hero carries a plain-text companion reference (title + date). If the user wants, publish it and swap in the URL.
- C4: broker scoreboard renders only with ≥4 verified target-vs-actual pairs, else folds into house matrix.
- C5: S3 check = `python -X utf8 C:/Users/tukum/.claude/skills/unslop/scripts/fact_guard.py _vnlessons/copy-draft.md _vnlessons/copy.md`.
