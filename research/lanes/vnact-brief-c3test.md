# Brief vnact-c3test: Run `c3_quality_value` In-Sample (2016–2024) Backtest & Grid Search

Folder: `C:\Users\tukum\Downloads\viet-stonk`. Output file: `vnact-c3test.md`. Throwaway files go in `_vnact/`. Today is 2026-12-08 (ICT, UTC+7).

Context: Baseline C1 (`c1_etf_trend`, IS CAGR 8.14%) and C2 (`c2_mom_lowvol`, IS CAGR 4.79%) both failed G0 against the IS fund blend (15.56%) and VN30 ETF (+17.22% OOS). The 48-option screen ranked `c3_quality_value` (E/P + quality/steadiness) and TCBS Zero Fee (`--cost tcbs`, 0.03% + 0.1% sale tax) as the top quant upgrade candidates. You are running the honest **in-sample only (2016–2024)** test of `c3_quality_value` to see whether it even earns a one-shot OOS G0 run or should be shelved.

Out of scope:
- **HARD RULE (DEC-007):** NEVER run, tune, or inspect ANY window with `end >= 2025-01-01`! All runs MUST have `--start 2016-01-01 --end 2024-12-31` (or sub-windows strictly inside 2016–2024).
- Do NOT edit `src/`, `tests/`, `pyproject.toml`, or delete/rewrite any existing row of `trials.tsv` (append-only via `vnq trial` / `vnq agents research` only!).
- Do NOT touch other lanes' files (`vnact-verify.md`, `vnact-core.md`).

## Task
1. Run `vnq trial` on `c3_quality_value` default params (`{"top_n": 50, "n_hold": 20}`) for `2016-01-01` to `2024-12-31` at BOTH `--cost ssi` and `--cost tcbs` (using the local `data/` store and `trials.tsv`).
2. Run a compact, disciplined `vnq agents research` grid on `c3_quality_value` (`2016-01-01` to `2024-12-31`, `--cost tcbs`) testing 4 sensible configs max (e.g. `n_hold` in `[10, 20]` × `weighting` in `["equal", "inverse_vol"]`) so we measure parameter spread without overfitting.
3. Also note honestly what `c3_quality_value` currently has in `data/` (no historical PIT `filing_scores` yet — only price steadiness + low-vol + liquidity stability from `bars_daily`, and `adj_factors` only for the 5 Vietstock-whitelisted tickers).
4. Compare all IS results side-by-side against:
   - C1 (`c1_etf_trend` IS ssi 8.14% / tcbs 8.8%)
   - C2 (`c2_mom_lowvol` IS ssi 4.79% / tcbs 6.2%)
   - IS 5-fund blend (`15.56%`)
5. Write `vnact-c3test.md` with:
   - Exact commands run and verbatim metrics (`cagr`, `sharpe`, `mdd`, `turnover`, `touches_oos=False`).
   - Parameter spread summary from `vnq agents research`.
   - Clear IS verdict: **GO to one-shot OOS G0** (only if IS CAGR beats 15.56% blend with reasonable MDD/Sharpe) OR **SHELVE active stock-picking** (if IS CAGR < 15.56%).

## Hard rules
1. Confirm every newly appended row in `trials.tsv` has `touches_oos == False`.
2. UTF-8 for all files. Avoid dollar signs in shell text.

## Done when
`vnact-c3test.md` has the exact IS results for `c3_quality_value` (ssi + tcbs + 4-config grid), comparison table vs C1/C2/IS blend, and a clear GO/SHELVE recommendation, with zero OOS touches.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "vnact-c3test finished: C3 IS tested (0 OOS touches), file vnact-c3test.md"
```
