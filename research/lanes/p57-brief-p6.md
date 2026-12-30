# Brief p57-p6: Build P6 Paper Ledger G1, Approve-List UI & Weekly Cycle (`src/vnq/paper/`)

Worktree: `C:\Users\tukum\.treehouse\viet-stonk-432880\2\viet-stonk` (branch `necro/p57-p6`, cut from `necro/p57`). Work, edit and run every command there.
Notes file: `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p6.md`.
Today is 2026-12-08 (ICT, UTC+7).

Context: `vnq` is an own-account point-in-time VN quant system (P0–P4 complete: PIT DuckDB/Parquet store, sources, market, VN friction simulator, costs, trials log, G0 gate). You own **Phase P6 (Paper Trading G1 & Approve-List UI)** per `research/2026-12-04_vn-agentic-beat-funds.md` §§6, 7, 9. Two other parallel lanes own P5 (`src/vnq/agents/`) and P7 (`src/vnq/broker/`). Stay strictly on P6.

Out of scope:
- Do NOT touch `src/vnq/agents/`, `src/vnq/broker/`, `src/vnq/cli.py`, `pyproject.toml`, `activeContext.md`, `CLAUDE.md`, `trials.tsv`, `docs/`, `research/`, or any P0–P4 module.
- Do NOT import `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` (enforced by `import-linter`).
- Do NOT auto-register any Windows Task Scheduler job (write `scripts/register_p6_task.ps1` and parse-check it only).
- Do NOT run or touch any strategy backtest window with `end >= 2025-01-01` (DEC-007). All tests use synthetic/in-sample data on `tmp_path`.

Decided (do not re-open):
- VN rules: long-only, 100-share board lots, T+2 afternoon settlement (shares bought on T cannot be sold before T+2), HOSE ±7% / HNX ±10% / UPCoM ±15% price bands, 10% ADTV participation cap, costs from `vnq.costs.COSTS` (`ssi`, `tcbs`, `retail`), 0.1% sale tax, 5% cash dividend tax.
- Circular 121 Art. 16(3)(b)-(c): human approves every order line before execution; immutable audit record of approver, timestamp, payload, status.
- G1 Paper kill/demote rules: flag drawdown worse than backtest worst over same horizon, any order that could not have filled (locked limit / insufficient settled shares / >10% ADTV), or unresolved data incident.
- Every `.py` file under `src/` and `tests/` MUST be <= 1,000 lines (`tests/test_repo_rules.py`).

## Task

Build a clean, modular, deeply tested `src/vnq/paper/` package (each module <= 400 lines) + P6 weekly PowerShell scripts:

1. `src/vnq/paper/_types.py`:
   - Typed dataclasses: `Position` (ticker, total_shares, settled_shares, avg_cost_vnd), `PendingSettlement` (ticker, shares, settle_date, side), `ProposedOrder` (order_id, trade_date, ticker, side: Literal["BUY","SELL"], shares, limit_price_vnd, est_notional_vnd, est_fee_vnd, reason, band_low, band_high, adtv_pct), `ApprovalRecord` (order_id, status: Literal["pending","approved","rejected","edited"], approver, timestamp_utc, approved_shares, approved_price_vnd, payload_sha256, note), `FillRecord` (order_id, fill_date, ticker, side, shares, fill_price_vnd, fee_vnd, tax_vnd, slippage_vnd), `NavSnapshot` (as_of_date, cash_vnd, equity_vnd, total_nav_vnd, drawdown, benchmark_nav_vnd), `G1HealthReport` (healthy: bool, alerts: tuple[str, ...], max_drawdown: float, unfillable_count: int, data_incidents: int).

2. `src/vnq/paper/ledger.py`:
   - `PaperLedger(state_dir: Path, initial_cash_vnd: float = 20_000_000.0, cost_name: str = "ssi")`:
     - Persists state in JSON + append-only JSONL files under `state_dir` (`state.json`, `fills.jsonl`, `nav.jsonl`, `incidents.jsonl`) — zero `duckdb` dependency.
     - `settle(as_of: date)`: matures pending T+2 buy shares into `settled_shares` and pending T+2 sell cash into `cash_vnd`.
     - `apply_fill(order: ProposedOrder, fill_price: float, fill_date: date, *, prev_close: float | None = None, band_limit: float = 0.07, locked_limit: bool = False) -> FillRecord`:
       - Enforces 100-share board lot, refuses sell > `settled_shares`, refuses locked-limit fill (raises `ValueError` and logs unfillable order), deducts commission + 0.1% sale tax via `vnq.costs.COSTS[cost_name]`, schedules T+2 business-day settlement.
     - `apply_cash_dividend(ticker: str, gross_per_share_vnd: float, ex_date: date)` (applies 5% dividend tax).
     - `mark_to_market(as_of: date, prices: Mapping[str, float], benchmark_nav: float | None = None) -> NavSnapshot`: updates NAV & running max drawdown and appends to `nav.jsonl`.
     - `monthly_report(market: Market | None = None) -> pd.DataFrame`: monthly NAV table vs benchmark/funds if provided.

3. `src/vnq/paper/proposals.py`:
   - `propose_orders(strategy_name: str, market: Market, ledger: PaperLedger, on: date, *, params: Mapping[str, Any] | None = None, cost_name: str = "ssi") -> list[ProposedOrder]`:
     - Calls `STRATEGIES[strategy_name].target_weights(market, on, params or {})`.
     - Computes current portfolio weights from `ledger` + latest raw prices from `market.bars(...)`.
     - Generates 100-share board-lot `ProposedOrder` list (sells first, capped at `settled_shares`, then buys within available cash), attaches exchange price bands (`band_low`, `band_high`), 10% ADTV participation cap check (`adtv_pct`), and deterministic `order_id` + `payload_sha256`.

4. `src/vnq/paper/approve.py`:
   - `ApproveStore(state_dir: Path)`:
     - `save_batch(batch_date: date, orders: Sequence[ProposedOrder]) -> Path` (writes `approve_list_<YYYYMMDD>.json`).
     - `record_decision(order_id: str, status: Literal["approved","rejected","edited"], approver: str, *, shares: int | None = None, price_vnd: float | None = None, note: str = "") -> ApprovalRecord`: validates 100-share lot on edits, computes canonical `payload_sha256`, appends immutably to `approvals.jsonl`.
     - `latest_decisions(batch_date: date) -> dict[str, ApprovalRecord]`: returns latest approval state per order_id.
   - `render_approve_html(orders: Sequence[ProposedOrder], decisions: Mapping[str, ApprovalRecord], *, batch_date: date, ledger_nav_vnd: float) -> str`:
     - Clean, self-contained, mobile-friendly (responsive viewport, no horizontal overflow on 390px phone screen, zero external CDN dependencies) HTML approve-list UI showing NAV summary, each proposed order (ticker, side, shares, price, notional, band, ADTV%), status badge, and Approve / Reject / Edit forms posting to `/decide`.
   - `serve_approve_ui(state_dir: Path, batch_date: date, *, host: str = "127.0.0.1", port: int = 8765)` using Python stdlib `http.server` (bind `127.0.0.1` only; supports `GET /` and `POST /decide` updating `ApproveStore`).

5. `src/vnq/paper/monitor.py`:
   - `check_g1_health(ledger: PaperLedger, *, backtest_worst_mdd: float = -0.25) -> G1HealthReport`:
     - Evaluates G1 kill/demote rules: drawdown worse than `backtest_worst_mdd`, any unfillable order incident, or unresolved data incident.

6. `src/vnq/paper/__init__.py`:
   - Clean public exports.

7. PowerShell scripts (do NOT register/execute Task Scheduler):
   - `scripts/run_p6_weekly.ps1`: runs `vnq archive`, generates weekly paper proposals via `vnq paper propose`, writes approve-list HTML, logs output cleanly.
   - `scripts/register_p6_task.ps1`: registers `vnq-weekly-paper` in Windows Task Scheduler (Monday 07:30 ICT, `StartWhenAvailable: True`), matching style of `scripts/register_p0_task.ps1`. Parse-check with PowerShell AST only; do NOT execute registration.

8. Tests (write failing tests FIRST, red/green):
   - `tests/test_paper.py`: comprehensive tests on `tmp_path` covering:
     - `PaperLedger` T+2 settlement (buy on T cannot sell on T+1, can sell on T+2), 100-share lot enforcement, locked-limit rejection, SSI/TCBS cost + 0.1% sale tax + 5% dividend tax, persistence reload from `state_dir`.
     - `propose_orders` with `c1_etf_trend` on synthetic `Market` data (respects 100-share lots, bands, 10% ADTV cap).
     - `ApproveStore` immutable JSONL logging, payload hash determinism, edit lot validation.
     - `render_approve_html` produces valid responsive HTML with `<meta name="viewport"` and all order fields, and `serve_approve_ui` handles `GET /` + `POST /decide` on an ephemeral port (`port=0`) cleanly in a test thread.
     - `check_g1_health` triggers alerts on MDD breach and unfillable/data incidents.

## Environment & Checks (run inside your worktree!)

Because the host Python has an editable install pointing to the main checkout, ALWAYS prefix test/lint commands in PowerShell with:
```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest -q
lint-imports
ruff check src tests
```
Verify `python -c "import vnq; print(vnq.__file__)"` points inside your worktree before trusting test results!

## Hard rules
1. Commit on branch `necro/p57-p6` only, staging files by name (never `git add -A`). Never push, merge, rebase, or switch branches.
2. UTF-8 for all files. Every `.py` file <= 1,000 lines. No `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` imports.
3. Leave `git status --porcelain` completely clean in the worktree when done.

## Done when
- `$env:PYTHONPATH = "$PWD\src"; python -m pytest -q` passes (all existing 155+ tests + new `tests/test_paper.py`).
- `$env:PYTHONPATH = "$PWD\src"; lint-imports` exits 0.
- `ruff check src tests` exits 0.
- PowerShell AST syntax check passes for `scripts/run_p6_weekly.ps1` and `scripts/register_p6_task.ps1`.
- `git status --porcelain` is empty in the worktree.
- Notes file `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p6.md` is written with: files changed, commits (`git log --oneline necro/p57..`), exact check commands & outputs, requested shared-file changes (`pyproject.toml` layers, `cli.py` `vnq paper` / `vnq approve` subcommands), and anything unfinished.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "p57-p6 finished: <N> commits on necro/p57-p6, checks <PASS|FAIL>, notes p57-p6.md"
```
(Replace `<N>` and `<PASS|FAIL>` with real values.)
