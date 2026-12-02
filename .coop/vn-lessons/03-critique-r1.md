VERDICT: APPROVE

Plan is sound, visual-first, and aligned with `00-brief.md` Checks #1–#4. No blockers; three `should` items below will prevent rework during S3–S5 and Verify.

- **C1 [should] S1 only re-opens ≥3 URLs per lane, which is weaker than Check #1.**
  Evidence: `02-plan.md:22` says "claude re-opens ≥3 cited pages per lane before using" (≥9 pages total) and `02-plan.md:14` only asserts every row has a URL, whereas `00-brief.md:25` Check #1 requires *every* number/date on the page to trace to a footnoted source URL that says it (with Verify sampling ≥15 claims and quoting the source line). Leaving unchecked DeepSeek URLs in `_vnlessons/data.json` risks Verify failures after S3/S4 are complete.
  Fix: In S1, script-fetch and quote-verify **every unique source URL** that enters `_vnlessons/data.json` (dropping any row whose URL 404s or does not contain the figure) rather than sampling 3 per lane.

- **C2 [should] No machine-parseable slot schema between S2 (`copy-draft.md`), S3 (`copy.md`), and S4 (`build_lessons.py`).**
  Evidence: `02-plan.md:15-17` assigns S2 to claude, S3 to agy, and S4 to claude, while requiring `≤1000 lines per code file`. For reference, the previous single-file builder `_vnalpha/build_artifact.py` is **1,206 lines** because prose and HTML were inlined. Without fixed slot IDs in `copy-draft.md` / `copy.md`, S4 either hand-copies prose into Python (risking line-cap breach and drift) or relies on fragile parsing.
  Fix: Define stable `## <slot_id>` headings in `_vnlessons/copy-draft.md` (matching `data.json` IDs) that S3 preserves verbatim, and have `build_lessons.py` read `_vnlessons/copy.md` + `_vnlessons/data.json` directly (keeping CSS/HTML template clean and well under 1,000 lines).

- **C3 [should] Companion-page link is omitted from S4 and will break if left as a local `.lavish/` path.**
  Evidence: `00-brief.md:19` ("link back rather than repeat") and `02-plan.md:3` commit to linking back to `.lavish/2026-11-27-vietnam-agent-alpha.html`, but `02-plan.md:17` omits the link, and `00-brief.md:28` publishes the new page as a claude.ai Artifact where relative local paths do not resolve.
  Fix: Include the companion-page back-link in the Hero of S4 using its published Artifact URL (or a plain-text companion citation if the old page has no public URL yet).

- **C4 [nit] Act 2 stacks five blocks (pulse tiles, credit/flow chart, broker target scoreboard, house agree/split matrix, insight cards).**
  Evidence: `02-plan.md:17` puts 4 visual widgets plus insight cards inside Act 2 alone, and `02-plan.md:21,23` already notes thin/missing broker series risk.
  Fix: Explicitly treat the broker target-vs-actual scoreboard as conditional on ≥4 verified target-vs-actual pairs; if thinner, fold those rows into the house agree/split matrix to keep Act 2 scannable on phone widths.

- **C5 [nit] Spell out the `fact_guard.py` invocation for S3 on Windows.**
  Evidence: `02-plan.md:16` writes `fact_guard.py copy-draft.md copy.md`; the script lives at `C:/Users/tukum/.gemini/config/skills/unslop/scripts/fact_guard.py` (mirrored under `.claude/skills/unslop/scripts/fact_guard.py`).
  Fix: Run `python -X utf8 C:/Users/tukum/.gemini/config/skills/unslop/scripts/fact_guard.py _vnlessons/copy-draft.md _vnlessons/copy.md` in S3.
