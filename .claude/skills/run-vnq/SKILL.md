---
name: run-vnq
description: Start and check the vnq package in viet-stonk. Use before claiming a change to vnq works, or when asked to run, start or test it.
---

# Run vnq

From the repo root. If `vnq` is missing: `python -m pip install -e .[dev]`.

**Safe to run any time**

```bash
vnq --help            # the package loads
vnq paper health      # state of the paper run; says so when there is none
ruff check src tests
lint-imports          # layer rules
python -m pytest -q   # about 5 minutes; every test brings its own prices
```

These are the checks CI runs, plus the two `vnq` commands. `trials.tsv` must be unchanged afterwards: `git diff --stat trials.tsv`.

**Never as a smoke test**

- `vnq trial`, `vnq g0` and `vnq report` append to `trials.tsv`, which is append-only. `g0` also touches the protected 2025-26 window (see `CLAUDE.md`).
- `vnq live submit`, `vnq live halt` and `vnq approve` belong to the user.
- `scripts/start_paper_run.ps1` without `-DryRun` starts the real run and schedules jobs.
