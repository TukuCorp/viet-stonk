# vnq — project rules

Package: `src/vnq/` (Python >=3.11, src layout). Specs: `research/2026-12-05_vnq-module-design.md`
and `research/2026-12-05_vn-quant-system-brainstorm.md` (DEC-001..018). Design wins on conflict
with this file except where this file is stricter.

## OOS discipline (DEC-007) — hard rule

- In-sample is 2016-2024. The 2025-26 window is out-of-sample and protected by discipline only:
  **do not run, tune, inspect, or reason from any strategy result whose window touches
  2025-01-01 or later**, except the single pre-registered OOS run at the G0 gate (P4).
- A status check that a pipeline runs end-to-end must use in-sample dates only.
- Every backtest run appends to `trials.tsv`; any row with `end >= 2025-01-01` is an OOS touch
  and must be surfaced at the top of the G0 report (`touches_oos`). No silent OOS peeks.

## Trial log (DEC-008)

- `trials.tsv` is append-only. Never edit, delete, reorder, or rewrite existing rows.
- The only writer is `vnq.trials.run()`; it appends before returning, with no opt-out.
- Every simulator run goes through `trials.run()` — never call the sim engine directly.

## Architecture rules (enforced by import-linter, see `pyproject.toml`)

- Layering is downward-only: `cli -> archive -> sources / store`, and (Wave 2)
  `trials -> sim / strategies -> market -> store`, `g0 -> bench / trials`.
- `duckdb` may be imported **only** inside `src/vnq/store/_internal/`.
- `httpx` / `requests` may be imported **only** inside `src/vnq/sources/_http.py`.
- `vnq.store._internal` is private to `vnq.store`; `vnq.sources` never imports `vnq.store`;
  strategies never import `vnq.store` or `vnq.sim` (they receive a `Market` and return weights).
- Point-in-time invariant I1: reads go through `Store.as_of(t)` / `View.read` only.
  Every stored row carries timezone-aware `known_at` and `fetched_at` with `known_at <= fetched_at`.

## File size and tests

- Every `.py` file under `src/` and `tests/` is **at most 1,000 lines** (enforced by
  `tests/test_repo_rules.py`). Split by responsibility instead of growing a file.
- Red/green: write the failing test first, then implement. Golden tests use raw fixtures under
  `tests/golden/<source>/`; store/archive tests run on `tmp_path` with recorded fetch.

## Repo hygiene

- Never import from the probe trees `_vnagent/`, `_vnalpha/`, `_vnbeat/` — port the knowledge,
  not the code. Scratch work goes in `_vnq_necro/`; market data lives in gitignored `data/`.
- Do not edit `docs/` or `research/` from build waves unless the brief says so.
