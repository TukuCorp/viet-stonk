# Coop: vn-lessons

Driver: claude (terminal t47) · Peer: coop-agy-vn · Started: 2026-11-28
Root: C:/Users/tukum/Downloads/viet-stonk · Branch: n/a (not a repo) · Task type: non-code

## Goal
A new, visual-first HTML artifact (fewer words, more charts/timelines/stat tiles) that builds on the existing "Agentic Fundamental Alpha in Vietnam" page (`.lavish/2026-11-27-vietnam-agent-alpha.html`, built by `_vnalpha/build_artifact.py`) and adds **lessons (history), insights (what drives the market now) and foresights (2026-2028 outlook)** for the Vietnam stock market, each tied to what an AI-agent alpha strategy should do about it.

## Why
The user (VC investor in Vietnam) wants a shareable page that turns credible local institutional research into decision rules for an agentic alpha strategy. The old page covered Catalyst Bench mechanics; this one adds market memory and outlook.

## Sources (research in progress)
Three necro research lanes write to the project folder: `vnlessons-houses.md` (VinaCapital, Dragon Capital, Dynam), `vnlessons-brokers.md` (bank-affiliated and major brokerages' research: SSI, Vietcap, HSC, VNDirect, VCBS, BSC, MBS, ACBS, KBSV etc.), `vnlessons-credit.md` (FiinRatings/FiinGroup, SBV/bond-market history, crisis timeline data). Old research: `vnalpha-vn-*.md`.

## Constraints
- Every factual claim cited to its original source in a footnote (fund-manager/broker/rating report, regulator, exchange, named outlet). Never cite our own md files.
- Visual-first: each section leads with a chart/timeline/tile; prose in short captions. Mobile-friendly (phone width, 16px gutter, no horizontal scroll), light+dark tokens.
- Prose by agy (unslop); facts/structure/code by claude. Keep evidence labels honest; forecasts are attributed as forecasts ("Dragon Capital expects..."), with date.
- Reuse the old page's design tokens and key stats (link back rather than repeat).

## Out of scope
Editing the old artifact; new Catalyst Bench analysis; individual stock recommendations.

## Check
1. Every number/date in the page traces to a footnoted source URL that says it (Verify samples ≥15 claims and quotes the source line).
2. Page has ≥3 sections Lessons / Insights / Foresights, each with ≥1 chart or visual, and an "agent rule" per lesson.
3. `python -X utf8 C:/Users/tukum/.claude/skills/verify/scripts/shot.py <file>` shows no overflow at phone widths.
4. Published as a claude.ai Artifact.

## Peer rules
- You are the coop peer. The driver does the editing. Write only inside C:/Users/tukum/Downloads/viet-stonk/.coop/vn-lessons (repro scripts in C:/Users/tukum/Downloads/viet-stonk/.coop/vn-lessons/scratch/), except during Execute (split mode or prose slices owned by you), when you may also edit exactly the files 02-plan.md assigns to agy (you), and nothing else. Ask for changes to shared files in your report instead.
- Read the files each prompt names. Write the file it asks for, starting with the header line it gives.
- Run commands freely to gather evidence, but change nothing outside C:/Users/tukum/Downloads/viet-stonk/.coop/vn-lessons: no edits, commits, pushes, installs, or PR comments. Do not start subagents.
- Your job is to make the result correct, not to agree. Back every finding with file:line, command output, or a source quote. Leave out what you did not check.
- Hold to the Goal. Other paths, rare cases, style, and small costs are nits.
- Last action of every turn, even on failure: run the report-back command the prompt gives, without --wait.
