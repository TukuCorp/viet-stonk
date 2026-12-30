# Brief p57-p7: Build P7 Live Broker Adapter G2, Risk Guard & Reconciliation (`src/vnq/broker/`)

Worktree: `C:\Users\tukum\.treehouse\viet-stonk-432880\3\viet-stonk` (branch `necro/p57-p7`, cut from `necro/p57`). Work, edit and run every command there.
Notes file: `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p7.md`.
Today is 2026-12-08 (ICT, UTC+7).

Context: `vnq` is an own-account point-in-time VN quant system (P0–P4 complete). You own **Phase P7 (Live Broker Adapter G2, Pre-Trade Risk Guard, Kill Switch, Circular 121 Reconciliation & Pre-Live Readiness Gate)** per `research/2026-12-04_vn-agentic-beat-funds.md` §§6, 7, 9. Two other parallel lanes own P5 (`src/vnq/agents/`) and P6 (`src/vnq/paper/`). Stay strictly on P7.

Out of scope:
- Do NOT touch `src/vnq/agents/`, `src/vnq/paper/`, `src/vnq/cli.py`, `pyproject.toml`, `activeContext.md`, `CLAUDE.md`, `trials.tsv`, `docs/`, `research/`, or any P0–P4 module.
- Do NOT import `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` (enforced by `import-linter` — `httpx`/`requests` are forbidden outside `vnq.sources._http`!). Use Python stdlib `urllib.request` inside `src/vnq/broker/_transport.py` behind an injectable `Transport` protocol.
- Do NOT make any live network or broker API calls in tests.
- Do NOT import `vnq.paper` directly (parallel lane; keep P7 self-contained with its own typed `OrderRequest` & `ApprovalProof` dataclasses so `cli.py` can bridge P6 -> P7 cleanly).

Decided (do not re-open):
- Own account only; human approves every order before submission (Circular 121 Art. 16(3)(b)-(c)).
- Broker choices: **TCBS iFlash OpenAPI** (default, 0.03% exchange fee, `< 10 req/s` rate limit) and **SSI FastConnect** (UAT supported, per-order PIN/OTP callback hook, 0.15% online fee).
- G2 Small Live defaults: **ETF-only** (`allowed_tickers = ("E1VFVN30", "FUEVFVND")`), max account/order notional VND 20,000,000, **1% daily loss cap**, 100-share board lots, code-enforced kill switch (cancel open orders + halt).
- Safe by default: live order submission MUST fail closed unless explicitly armed (`LIVE_TRADING_ARMED=1` env var AND `G2Gate` readiness checks pass).
- Every `.py` file under `src/` and `tests/` MUST be <= 1,000 lines (`tests/test_repo_rules.py`).

## Task

Build a clean, modular, deeply tested `src/vnq/broker/` package (each module <= 400 lines):

1. `src/vnq/broker/_types.py`:
   - Typed frozen dataclasses: `OrderRequest` (order_id, ticker, side: Literal["BUY","SELL"], shares, limit_price_vnd, exchange: str = "HOSE"), `ApprovalProof` (order_id, approver, timestamp_utc, payload_sha256), `BrokerOrderAck` (broker, broker_order_id, order_id, status, submitted_at_utc, raw_response), `BrokerFill` (broker_order_id, order_id, ticker, side, filled_shares, avg_price_vnd, fee_vnd, tax_vnd, filled_at_utc), `AccountSnapshot` (cash_vnd, equity_vnd, daily_pnl_pct, positions: Mapping[str, int], open_order_ids: tuple[str, ...]), `RiskLimits` (allowed_tickers, max_order_notional_vnd, max_position_weight, daily_loss_cap_pct, lot_size=100), `ReconcileReport` (reconcile_date, matched, unmatched_approvals, unexpected_broker_orders, ok: bool), `G2ReadinessReport` (ready: bool, checks: tuple[tuple[str, bool, str], ...]).
   - Canonical `order_payload_sha256(order: OrderRequest) -> str` helper so approval proofs are cryptographically bound to `(order_id, ticker, side, shares, limit_price_vnd)`.

2. `src/vnq/broker/_transport.py`:
   - `Transport` Protocol: `request(method: str, url: str, headers: Mapping[str, str], body: bytes | None = None, timeout: float = 10.0) -> tuple[int, bytes]`.
   - `UrllibTransport`: stdlib `urllib.request` implementation with configurable rate limiter (`max_rps: float = 8.0` to stay safely under TCBS's `< 10 req/s` guidance) and clean error handling (no `httpx` or `requests` imports!).
   - `RecordedTransport`: in-memory test double recording outbound requests and returning scripted responses.

3. `src/vnq/broker/adapters.py`:
   - `BrokerAdapter` Protocol: `name: str`, `place_order(order: OrderRequest, otp: str | None = None) -> BrokerOrderAck`, `cancel_order(broker_order_id: str) -> bool`, `list_open_orders() -> list[BrokerOrderAck]`, `list_fills(on: date) -> list[BrokerFill]`, `account_snapshot() -> AccountSnapshot`.
   - `MockBroker`: deterministic in-memory broker for E2E/integration testing (supports simulated fills, open orders, cancellation, daily PnL).
   - `TcbsBroker(api_key: str, account_no: str, transport: Transport | None = None, base_url: str = "https://openapi.tcbs.com.vn")`:
     - Uses `UrllibTransport(max_rps=8.0)` by default, formats TCBS iFlash order/cancel/account JSON payloads, never logs `api_key`.
   - `SsiBroker(consumer_id: str, consumer_secret: str, account_no: str, *, uat: bool = True, otp_provider: Callable[[OrderRequest], str] | None = None, transport: Transport | None = None)`:
     - Defaults to UAT endpoint, requires per-order PIN/OTP from `otp_provider` (or explicit `otp` arg) before placing orders, never logs secrets.

4. `src/vnq/broker/risk.py`:
   - `KillSwitch(flag_path: Path)`:
     - `is_halted() -> bool`, `engage(reason: str)`, `reset(operator: str)` (logged to append-only `kill_switch.jsonl`).
     - `emergency_halt(broker: BrokerAdapter, reason: str) -> list[str]`: engages kill switch AND cancels every open order on `broker`, returning cancelled `broker_order_id`s.
   - `RiskGuard(limits: RiskLimits, kill_switch: KillSwitch)`:
     - `validate(order: OrderRequest, approval: ApprovalProof | None, account: AccountSnapshot) -> None` (raises `RiskViolationError` with clear reason on any violation):
       1. Kill switch engaged -> reject.
       2. Missing approval OR `approval.order_id != order.order_id` OR `approval.payload_sha256 != order_payload_sha256(order)` -> reject (Circular 121: zero unapproved or tampered orders).
       3. Ticker not in `limits.allowed_tickers` (when non-empty; G2 ETF-only default) -> reject.
       4. `order.shares <= 0` or `order.shares % limits.lot_size != 0` -> reject.
       5. `order.shares * order.limit_price_vnd > limits.max_order_notional_vnd` -> reject.
       6. `account.daily_pnl_pct <= -abs(limits.daily_loss_cap_pct)` (1% daily loss cap) -> reject.
       7. Projected single-position weight > `limits.max_position_weight` (for BUY) -> reject.

5. `src/vnq/broker/executor.py`:
   - `G2Gate`:
     - `check_readiness(*, broker_name: str, env: Mapping[str, str], state_dir: Path, g1_paper_months: int = 0, lawyer_signoff_path: Path | None = None) -> G2ReadinessReport`:
       - Checks: `LIVE_TRADING_ARMED == "1"`, broker API credentials present in `env` (without leaking values), OTP configured if `broker_name == "ssi"`, `lawyer_signoff_path` exists and is non-empty, `g1_paper_months >= 6`, kill switch not engaged.
   - `SafeExecutor(broker: BrokerAdapter, risk_guard: RiskGuard, audit_dir: Path, *, dry_run: bool = True)`:
     - `submit(order: OrderRequest, approval: ApprovalProof, *, env: Mapping[str, str] | None = None) -> BrokerOrderAck`:
       - Always runs `risk_guard.validate(order, approval, broker.account_snapshot())`.
       - If `dry_run=True`, logs a simulated `DRY_RUN` record to `live_audit.jsonl` and returns a `DRY_RUN` `BrokerOrderAck` without calling `broker.place_order`.
       - If `dry_run=False`, refuses unless `(env or os.environ).get("LIVE_TRADING_ARMED") == "1"` (fail closed!), then calls `broker.place_order(...)` and appends full Circular 121 record (approver, approval timestamp, payload_sha256, broker_order_id, status) to `live_audit.jsonl`.
   - `reconcile_daily(audit_dir: Path, broker: BrokerAdapter, on: date) -> ReconcileReport`:
     - Reconciles `live_audit.jsonl` submitted orders against `broker.list_fills(on)` + `broker.list_open_orders()`, flagging any unexpected broker order not in the approval audit log!

6. `src/vnq/broker/__init__.py`:
   - Clean public exports.

7. Tests (write failing tests FIRST, red/green):
   - `tests/test_broker.py`: comprehensive tests on `tmp_path` covering:
     - `RiskGuard` rejects: missing approval, tampered order hash, non-ETF ticker in G2 mode, odd lot (e.g. 50 shares), notional > VND 20m, daily loss cap hit (`-1.0%`), kill switch engaged.
     - `KillSwitch.emergency_halt` engages flag and cancels all open orders on `MockBroker`.
     - `SafeExecutor` dry-run mode never hits `broker.place_order`; live mode fails closed without `LIVE_TRADING_ARMED=1`; live mode with `LIVE_TRADING_ARMED=1` + valid approval submits and writes Circular 121 `live_audit.jsonl`.
     - `TcbsBroker` and `SsiBroker` with `RecordedTransport`: verify request formatting, SSI requires OTP, secrets are not leaked in `repr`/audit.
     - `reconcile_daily` detects matched orders and flags an unexpected unapproved broker order.
     - `G2Gate.check_readiness` fails closed when any prerequisite (armed flag, credentials, lawyer sign-off, 6-month G1 soak) is missing, and passes when all are satisfied.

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
1. Commit on branch `necro/p57-p7` only, staging files by name (never `git add -A`). Never push, merge, rebase, or switch branches.
2. UTF-8 for all files. Every `.py` file <= 1,000 lines. No `duckdb`, `httpx`, `requests`, or `vnq.sim._internal` imports.
3. Leave `git status --porcelain` completely clean in the worktree when done.

## Done when
- `$env:PYTHONPATH = "$PWD\src"; python -m pytest -q` passes (all existing 155+ tests + new `tests/test_broker.py`).
- `$env:PYTHONPATH = "$PWD\src"; lint-imports` exits 0.
- `ruff check src tests` exits 0.
- `git status --porcelain` is empty in the worktree.
- Notes file `C:\Users\tukum\Downloads\viet-stonk\research\lanes\p57-p7.md` is written with: files changed, commits (`git log --oneline necro/p57..`), exact check commands & outputs, requested shared-file changes (`pyproject.toml` layers, `cli.py` `vnq live` subcommand), and anything unfinished.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "p57-p7 finished: <N> commits on necro/p57-p7, checks <PASS|FAIL>, notes p57-p7.md"
```
(Replace `<N>` and `<PASS|FAIL>` with real values.)
