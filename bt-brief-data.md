# Lane btdata: backtest pipeline

Goal: one command that backtests our strategies against the market and Vietnamese funds and writes a visual HTML page. You build the data side and the CLI; lane btviz builds the renderer (src/vnq/report/html.py) in parallel.
Why: the owner wants to see at a glance whether any strategy beats just buying an ETF or a fund.

## Your files
src/vnq/report/collect.py, tests/test_report_collect.py, tests/test_report_cli.py, src/vnq/cli.py (add one subcommand), pyproject.toml (add vnq.report to import-linter layers, just below vnq.cli).

## Tasks
1. collect(): per bt-contract.md. Strategies: c1_etf_trend {} and c2_mom_lowvol {"top_n":50,"n_hold":20}, plus c3_quality_value {} ; run each through vnq.trials.run() with the given trials_path. If a strategy raises, or never takes a position (flat NAV), put it in "skipped" with the reason, not in "series".
2. Benchmarks: vnq.bench.fund_series (funds + E1VFVN30), vnq.bench.blend with and without DCDE, VNINDEX from the Market (see how src/vnq/g0.py and bench read prices and build a Market from a Store). Slice every series to <= end.
3. "costs": from vnq.trials.history(trials_path): rows with end == the window end, start == window start, touches_oos False, default params as above; latest row per (strategy, cost). No extra runs.
4. "gate": parse reports_dir/g0-c1.md and g0-c2.md ("Passed (all criteria must hold): NO" and the Criteria table yes/no). Only pass/fail counts and failed criterion names; copy no OOS numbers. Missing file -> omit.
5. Raise ValueError if end >= 2025-01-01 BEFORE running anything. Test this.
6. CLI `vnq report [--out reports/backtest.html] [--json reports/backtest.json] [--from-json PATH]`: collect, save JSON, render with vnq.report.html.render (import inside the command), save HTML. --from-json skips collect (re-render without new trials). Follow cli.py's existing options for the data dir and trials path. In your CLI test, stub render via sys.modules since html.py is not in your worktree.

## Rules (hard)
- Read CLAUDE.md and bt-contract.md first. CLAUDE.md is law: in-sample only (end <= 2024-12-31), never run or inspect any strategy result touching 2025+, files <= 1000 lines, import-linter layering, red/green tests.
- NEVER run a backtest on real data and never edit trials.tsv. Test with synthetic data on tmp_path (see existing tests/ for how a Store and Market are faked). The caller does the real run.
- You are in a git worktree. Run everything with PYTHONPATH=src and confirm `python -c "import vnq; print(vnq.__file__)"` points inside this folder.
- No new dependencies. Touch only the files listed under "Your files". Do not push.

## Done when
`PYTHONPATH=src python -m pytest -q`, `PYTHONPATH=src lint-imports` (if you own pyproject.toml) and `ruff check src tests` all pass, and your work is committed on the current branch.

## Last action (mandatory)
`hc send t1mn "btdata finished: <commit sha>, <tests result>, <anything the caller must know>"`
