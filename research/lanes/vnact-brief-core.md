# Brief vnact-core: Actionable Core-Satellite Blueprint (FUEKIV30/E1VFVN30 + VEOF + TCBS + `vnq` Risk Overlay)

Folder: `C:\Users\tukum\Downloads\viet-stonk`. Output file: `vnact-core.md`. Throwaway files go in `_vnact/`. Today is 2026-12-08 (ICT, UTC+7).

Context: The 48-option horde screen identified the lowest-regret path for a **VND 100m–500m VN own-account investor** (low weekly effort, zero/low data spend): a 70–80% VN30 ETF core (`FUEKIV30` 0.55% or `E1VFVN30` 0.65%/0.82% TER) via TCBS Zero Fee (0.03% exchange fee) + 20–30% in `VEOF` (hold >= 2y) / 12m bank term deposit (`5.2–6.8%/yr`) or a capped satellite, keeping `vnq` solely as a zero-cost macro/drawdown & rebalance discipline tool. Two other lanes are auditing `research/lanes/vnopt-sample.tsv` (`vnact-verify`) and running C3 IS backtests (`vnact-c3test`). Stay strictly on the practical core-satellite execution blueprint.

Out of scope: do NOT edit `src/`, `tests/`, `trials.tsv`, or other lanes' files.

## Task
1. **ETF Liquidity & Spread Check (crucial before switching from `E1VFVN30` to `FUEKIV30` or `FUEMAV30`):**
   - Check actual HOSE average daily trading value (ADTV), typical bid-ask spread, NAV size, and tracking error for `E1VFVN30`, `FUEKIV30`, and `FUEMAV30` (using official Dragon Capital / KIM / Mirae Asset factsheets, HOSE, Vietstock, CafeF).
   - Calculate the break-even holding period: does `FUEKIV30`'s ~10–27 bps/yr lower fee beat any wider bid-ask spread on VND 10m–50m monthly DCA tickets?
2. **Exact Operational Mechanics (VND 100m / 300m / 500m):**
   - Allocation table for 3 account sizes (VND 100m, 300m, 500m) under **Option A (Pure Low-Effort: 75% VN30 ETF + 15% VEOF + 10% 12m Term Deposit)** and **Option B (Core-Satellite: 75% VN30 ETF + 15% C3/PEAD Satellite + 10% Cash/Deposit)**, including exact 100-unit board-lot sizes, TCBS 0.03% fee + 0.1% sale tax, and VEOF 2-year redemption-fee-free tranche rule.
3. **Keeping `vnq` Useful at Zero Cost (5 min/week):**
   - Exact weekly/monthly command routine using the already-built `vnq` CLI (`vnq archive`, `vnq agents macro`, `vnq paper health`) purely as a drawdown/regime dashboard and rebalance discipline check (no automated stock-picking).
4. **What Would Change the Decision:**
   - Concrete triggers that would justify revisiting active `vnq` quant sleeves later (e.g., C3 passing IS + G0, 2+ years of archived PIT SSC filings accumulating, or account crossing VND 1bn+).

## Evidence & hard rules
1. Label every key fact `VERIFIED` (primary URL + date), `PARTIAL`, `CLAIMED`, or `NOT FOUND`. Never invent ADTVs, spreads, or fees.
2. Search budget: ~10–12 searches total. Do not paste raw HTML/JSON.
3. UTF-8 for all files. Avoid dollar signs in shell text.

## Done when
`vnact-core.md` has the verified ETF liquidity/spread comparison (`E1VFVN30` vs `FUEKIV30` vs `FUEMAV30`), concrete VND 100m/300m/500m allocation & lot tables, the 5-min/week `vnq` overlay routine, and explicit decision triggers.

## Last action (mandatory)
As your very last action, run:
```powershell
hc send t1bh "vnact-core finished: core-satellite blueprint ready, file vnact-core.md"
```
