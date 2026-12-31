# vnact-core: Actionable Core-Satellite Blueprint

**For:** VND 100m–500m VN own-account investor, low weekly effort, zero/low data spend.
**Date:** 2026-12-08 (ICT). **Notation:** "100m" = VND 100,000,000. All money amounts are VND.
**Companion lanes (not edited here):** `vnact-verify` (audit of `research/lanes/vnopt-sample.tsv`), `vnact-c3test` (C3 IS backtests).

## Decision in one page

| Sleeve | Option A — Pure Low-Effort (default start) | Option B — Core-Satellite (only after §5 triggers) |
|---|---|---|
| Core 75% | **E1VFVN30** (Dragon Capital DCVFMVN30) via TCBS | Same |
| Satellite / diversifier 15% | **VEOF** open-end, each tranche held ≥730 days | C3/PEAD satellite basket (paper-first, §2.4) |
| Liquidity 10% | 12m term deposit ladder (§2.2) | Cash / short deposit ladder |

**Do not switch the core to FUEKIV30 or FUEMAV30 on fee grounds today.** At the only like-for-like fee gap that can be verified (management fee, 10 bps/yr vs E1VFVN30), FUEKIV30 needs ~25 years lump-sum (~50 years of monthly DCA) to repay its wider spread; FUEMAV30 needs ~14 years at a 5 bp gap and its all-in cost is probably ~equal to E1VFVN30 anyway (§1.3). A VND 50m DCA ticket is also ~155% of FUEKIV30's entire 01/12/2026 session value.

**Start with Option A.** Run Option B's satellite on paper only until the §5 triggers fire; until then its 15% sits in E1VFVN30/deposit, i.e. Option B collapses into Option A.

**Evidence labels:** `VERIFIED` = read in a primary source (URL + date in §6). `PARTIAL` = primary underlying data via an aggregator/republisher, or official but stale/incomplete. `CLAIMED` = aggregator/marketing figure with conflicting or no primary backing. `NOT FOUND` = searched, not published in an accessible primary source. `COMPUTED` = arithmetic from labelled inputs (script: `_vnact/calc.py`). Never treat a `CLAIMED` fee as a TER.

---

## 1. ETF liquidity & spread check: E1VFVN30 vs FUEKIV30 vs FUEMAV30

### 1.1 Comparison table

| Field | E1VFVN30 (DCVFM, Dragon Capital) | FUEKIV30 (KIM Growth VN30) | FUEMAV30 (MAFM, Mirae Asset) | Label |
|---|---|---|---|---|
| Benchmark | VN30 Total Return (VN30 TRI) | VN30 Index | VN30 (price index) | VERIFIED (AMC pages, §6 S1/S16/S14) |
| Fund size (NAV) | VND 5,532.1bn at 04/12/2026; VND 5,769.4bn at 31/10/2026 | VND 2,597.6bn at 30/06/2026 (factsheet); ~VND 2,094bn AUM at 01/12/2026 | ~VND 521.5bn total assets at 31/10/2026 (OCR of filing); VND 464bn AUM at 01/12/2026 | VERIFIED (E1 Dec, KIM Jun); PARTIAL (Dec AUMs, MA Oct OCR) |
| NAV/unit (latest dated) | VND 31,748.42 at 07/12/2026 | VND 12,928.22 (KIM page; date block on page is stale/conflicting) | VND 21,666.93 at 30/11/2026 | VERIFIED (E1, MA); PARTIAL (KIM) |
| Management fee | 0.65%/yr | 0.55%/yr | 0.60%/yr (ex-VAT) | VERIFIED (AMC/ prospectus) |
| TER (total expense ratio) | **0.81%** (Oct-2026 monthly report) | **NOT FOUND** in a KIM primary document. KIM page prints "expense ratio 0.9%" at 31/10/2025; aggregators print 1.47% (TradingView/StockAnalysis) or repeat 0.55% as "TER" (etf.com.vn FAQ) — all conflicting | **NOT FOUND** as a printed TER. Prospectus fee stack (eff. 29/07/2026) sums to ~0.83%/yr before small fixed items: mgmt 0.60 + admin 0.03 + iNAV/TE service 0.05 + supervisory 0.02 + custody 0.05 + index fee 0.05 + transfer agency VND 10m/month. Mirae publishes a "total expense ratio" announcement (2025 annual, H1-2026) but the value was not retrievable | VERIFIED (E1 0.81%); NOT FOUND (KIM, MA TER); COMPUTED ~0.83% MA stack |
| Tracking difference / error | TD 0.25% (Oct-2026 report) | Tracking diff vs VN30 TRI 0.05% at 31/10/2025 (KIM page stats block) | NOT FOUND (no TE/TD figure published in sources checked) | VERIFIED (E1); PARTIAL-stale (KIM); NOT FOUND (MA) |
| ADTV — 10-session median to 27/11/2026 | VND 23.1bn/day | VND 0.03bn/day | VND 0.04bn/day | PARTIAL (COMPUTED in prior dated survey from etf.com.vn = HOSE/VCI session data; short window, can include creation blocks) |
| Session value 01/12/2026 | 510,000 units ≈ VND 16.4bn (VWAP 31,745) | 2,600 units ≈ VND 32m (close 12,400) | 3,000 units ≈ VND 67m (close 22,310) | PARTIAL (etf.com.vn republishing HOSE/VCI, 02/12/2026) |
| Typical bid-ask spread (late Nov 2026) | **0.03%** | **2.55%** | **0.74%** | PARTIAL (etf.com.vn per-fund pages at 27–30/11/2026, via prior survey) |
| Price vs NAV premium (aggregator snapshots) | — | +1.90% premium printed by TradingView (undated in capture) | +1.43% discount/premium snapshot (TradingView, undated) | CLAIMED (undated aggregator; do not capitalise into the break-even, §1.3) |
| Reference market price used for lot tables (§2) | VND 31,640 (CafeF HOSE page, 07/12/2026) | VND 12,350 (close, 04/12/2026) | VND 22,310 (close, 01/12/2026) | PARTIAL (dated closes; recompute lots at execution price — formula in §2.1) |

Three warnings before using this table:

1. **The brief's "~10–27 bps/yr lower fee" for FUEKIV30 mixes two different things.** 10 bps = management-fee gap vs E1VFVN30 (0.65 − 0.55) — like-for-like, VERIFIED. 26 bps = E1VFVN30's *TER* (0.81%) minus KIM's *management fee* (0.55%) — not like-for-like. KIM's true TER is NOT FOUND; if the KIM page's own 0.9% expense-ratio figure is right, KIM is *more* expensive than E1VFVN30 all-in by ~9 bps/yr and the switch never pays back on fees at any horizon.
2. **Price returns ≠ tracking.** etf.com.vn's price-based 2026 YTD to 01/12 spans 200 bps across the identical VN30 basket (FUEMAV30 −9.75%, FUEKIV30 −10.01%, E1VFVN30 −11.75%) — far wider than any fee gap, driven by rebalance timing, cash and premium/discount noise in thin prints. PARTIAL.
3. **AUM is not liquidity.** FUEKIV30 is the second-largest VN30 ETF by assets yet trades ~1/770th of E1VFVN30's median daily value. Size helps the AP mechanism; it does not give a retail DCA ticket a tight spread.

### 1.2 The execution reality for VND 10m–50m DCA tickets (COMPUTED)

| Ticket | As % of that fund's 01/12/2026 session value — E1VFVN30 | FUEKIV30 | FUEMAV30 |
|---|---|---|---|
| VND 10m | 0.1% | 31% | 15% |
| VND 25m | 0.2% | 78% | 37% |
| VND 50m | 0.3% | 155% | 75% |

Against the 10-day median ADTV the picture is the same: a VND 50m ticket is ~1.7× FUEKIV30's entire median day and ~0.2% of E1VFVN30's. In FUEKIV30/FUEMAV30 a monthly ticket cannot be executed at the quoted spread in one session — it must queue patiently, slice over days, or move the price. That execution slippage is *additional* to the quoted-spread cost in §1.3 and is not captured by any bps table.

### 1.3 Break-even holding period (COMPUTED from §1.1 inputs)

Method (lump sum, new money): one-time extra cost of the thin fund ≈ round-trip spread disadvantage Δs (buy half-spread + sell half-spread ≈ full quoted spread), i.e. (2.55 − 0.03)% = **252 bps** for FUEKIV30, (0.74 − 0.03)% = **71 bps** for FUEMAV30. Annual saving = fee gap *g*. Break-even *T* = Δs / *g*. Premium/discount at entry (CLAIMED up to ~1.9% for FUEKIV30) is excluded from the base case — if you pay it and it mean-reverts, add it to Δs and every *T* below roughly doubles at the 10 bp gap.

| Switch (new money, lump sum) | Δs one-time | Fee gap *g* | Break-even *T* | Extra one-time cost on a 75% core (100m / 300m / 500m account) | Saving per year at *g* (same cores) |
|---|---|---|---|---|---|
| → FUEKIV30, management-fee gap only (honest like-for-like) | 252 bps | 10 bps/yr | **25.2 years** | VND 1.89m / 5.67m / 9.45m | VND 75k / 225k / 375k |
| → FUEKIV30, brief-premise 26 bps (TER-vs-mgmt-fee, unverified) | 252 bps | 26 bps/yr | 9.7 years | same | VND 195k / 585k / 975k |
| → FUEMAV30, management-fee gap | 71 bps | 5 bps/yr | **14.2 years** | VND 0.53m / 1.60m / 2.66m | VND 37.5k / 112.5k / 187.5k |
| → FUEMAV30, prospectus-stack TER ≈ E1 TER | 71 bps | ~1 bp/yr | ~71 years (never, practically) | same | ~VND 7.5k / 22.5k / 37.5k |

**Monthly DCA makes it worse, roughly 2×.** Each tranche pays its own entry half-spread immediately but only accrues fee savings while held; the average tranche age at programme end is ~half the programme length, so the nominal programme break-even is ~2*T*: ~50 years at 10 bps, ~19 years even at the unverified 26 bps, ~28 years for FUEMAV30 at 5 bps. Ticket *size* (10m vs 50m) does not change the bps maths — spread cost is proportional — but size determines whether the ticket can be executed at all (§1.2).

**Switching an existing E1VFVN30 holding is worse than the new-money case:** sell-side costs on E1VFVN30 (0.13% all-in, §2.1) plus the FUEKIV30 entry half-spread (~1.28%) ≈ 1.4% upfront ≈ 14 years at 10 bps just to recover the switch trade, before the exit spread.

**Verdict:** keep **E1VFVN30** as the core for VND 10m–50m monthly tickets at every account size here. Revisit only if the §5 ETF triggers fire (official TER advantage ≥25 bps sustained *and* spread/ADTV normalised). This is a liquidity conclusion, not a fee conclusion: on management fee alone FUEKIV30 is cheapest, and it still loses.

---

## 2. Exact operational mechanics

### 2.1 Common rules (all options)

| Rule | Detail | Label |
|---|---|---|
| Broker & buy cost | TCBS Zero Fee: TCBS's own trading fee = VND 0 for listed fund certificates for self-opened accounts (excl. iWealth-Partner-referred accounts, which pay 0.03–0.3% by agreement — verify your account is not iWealth-tagged before the first order). You still pay the **0.03% exchange fee** passed through, per side | VERIFIED (TCBS Zero Fee page, updated Nov-2026; TCBS fee schedule) |
| Sell cost | 0.03% exchange fee + **0.1% transfer tax on sale proceeds** = 0.13% sell side. Round trip = 0.16% before spread (COMPUTED: VND 10m ticket → buy VND 3,000, sell VND 13,000) | VERIFIED (TCBS schedule; Circular 111/2013 0.1%; matches `vnq.costs` tcbs preset DEC-013) |
| Fund TER drag | Charged inside NAV: E1VFVN30 0.81%/yr; VEOF management 1.75%/yr (plus admin). This is separate from brokerage above | VERIFIED (§1.1, §6) |
| Board lot | 100 units/lot on HOSE (max 500,000/order; VND 10 tick; ±7% daily band). Lot count = `floor(target_VND / (price × 100))`; residual <1 lot stays in the liquidity sleeve and sweeps into the next tranche | VERIFIED (HOSE rules, Feb-2026, via prior survey S9) |
| Settlement | T+2: shares bought on day T cannot be sold before T+2 afternoon settlement (repo paper-ledger rule, consistent with HOSE practice) — do not plan same/next-day exits | PARTIAL (repo rule file; broker app confirms at trade time) |
| Order placement (the part that actually saves money) | Use a **limit order**, not market. Check the live spread and iNAV/premium in TCBS immediately before sending: for E1VFVN30 send at ≤ iNAV +0.1%; if the quoted spread shows >0.3% or the book is one-sided, wait for the next session. Avoid the first minutes after open on thin funds (not applicable to E1VFVN30 at these sizes) | Operational rule (judgement, not a sourced fact) |
| Rebalancing | Rebalance with **new money first**; only sell if a sleeve is >5pp outside target band (§4). Every sell costs 0.13% + spread | COMPUTED cost; band is a stated policy choice |

### 2.2 Option A — Pure Low-Effort: 75% E1VFVN30 + 15% VEOF + 10% term deposit

Core lots at the §1.1 reference price VND 31,640 (lot = VND 3,164,000). Recompute with the live price at execution: `lots = floor(target / (price × 100))`.

| Account | Core 75% → E1VFVN30 lots (units; value; residual→deposit) | VEOF 15% (open-end, no lots; min VND 100,000) | Deposit 10% (12m ladder, §below) |
|---|---|---|---|
| VND 100m | 75m → **23 lots** (2,300 units; VND 72,772,000; resid. VND 2,228,000) | VND 15m | VND 10m |
| VND 300m | 225m → **71 lots** (7,100 units; VND 224,644,000; resid. VND 356,000) | VND 45m | VND 30m |
| VND 500m | 375m → **118 lots** (11,800 units; VND 373,352,000; resid. VND 1,648,000) | VND 75m | VND 50m |

TCBS cash cost of putting the core on in one go (COMPUTED): buy fee 0.03% = VND 22,500 / 67,500 / 112,500 for the three accounts; eventual full exit sell side 0.13% = VND 97,500 / 292,500 / 487,500. Plus E1VFVN30 spread ~0.03% round trip if §2.1 placement rules are followed.

**VEOF tranche rule (the detail that costs real money if ignored).** Current official schedule: subscription 0%; redemption fee by holding period of *that subscription tranche* — **Day 1–364: 2%; Day 365–729: 1%; Day 730+: 0%**; management fee 1.75%/yr; trading daily. VERIFIED (VinaCapital VEOF fund page + Feb-2026 factsheet; note older 2022 documents printed 0.5% at ≥24m — superseded). Operationally:

- Invest in tranches (initial lump and/or monthly). **Each tranche carries its own 730-day clock.** Keep every subscription confirmation; record tranche date + amount in a simple log (the §3 routine reviews it monthly).
- Never redeem a tranche before its Day 730 unless the §4 emergency rule fires. Cost of breaking (COMPUTED): on a VND 15m sleeve, redeeming at <1y costs VND 300,000 (2%), at 1–2y VND 150,000 (1%); on 45m: 900k/450k; on 75m: 1.5m/750k — before the 1.75%/yr management fee already paid (VND 262.5k / 787.5k / 1,312.5k per year).
- Verify with VinaCapital/transfer agent (VSDC) how tranches are matched on a partial redemption (FIFO assumption is **NOT FOUND** in sources checked — confirm before assuming oldest-first).
- Do not assume the 2-year clock resets or that switching tranches preserves it; switching fee is 0% but the destination fund's own schedule then applies (operational caution).

**Deposit ladder (10% sleeve).** Posted 12-month online rates at 02/12/2026 span 5.4%/yr (Agribank) to 7.0%/yr (VCBNeo) across 8 representative banks, with Big-4 postings at 6.8% in that survey — but VietinBank's own rate page printed 5.2% for 12m in the same search window, so treat any single number as PARTIAL and read the rate in your bank's app at placement. Illustration only (COMPUTED, gross, pre-tax treatment NOT verified here): at 6.0%/yr the 10% sleeve earns ~VND 600k / 1.8m / 3.0m per year for the three accounts. Ladder so DCA cash is never locked: 100m account → VND 5m at 12m + VND 5m at 3m; 300m → VND 10m each at 3m/6m/12m; 500m → ~VND 17m/17m/16m at 3m/6m/12m. Roll maturing tranches into the core/VEOF per §4 bands rather than renewing by default.

**Build-up path:** if the account is being accumulated by monthly saving rather than held as a lump, run the same percentages whenever income lands: direct ~75% of each monthly ticket to E1VFVN30 (at VND 31,640: VND 10m → 3 lots = VND 9,492,000; VND 25m → 7 lots; VND 50m → 15 lots), 15% to a new VEOF tranche, 10% to deposit until the ladder is full, then redirect the 10% to core.

### 2.3 Alternative-core lot equivalents (only if §5 ETF triggers fire — do not use today)

Same 75% targets at §1.1 reference prices (COMPUTED):

| Account (core target) | FUEKIV30 @ VND 12,350 (lot 1,235,000) | FUEMAV30 @ VND 22,310 (lot 2,231,000) |
|---|---|---|
| VND 100m (75m) | 60 lots = 6,000 units, VND 74,100,000 | 33 lots = 3,300 units, VND 73,623,000 |
| VND 300m (225m) | 182 lots = 18,200 units, VND 224,770,000 | 100 lots = 10,000 units, VND 223,100,000 |
| VND 500m (375m) | 303 lots = 30,300 units, VND 374,205,000 | 168 lots = 16,800 units, VND 374,808,000 |

Arithmetically tidier lots do not compensate for §1.2–1.3. Included so a future switch, if triggered, is executable without recomputation.

### 2.4 Option B — Core-Satellite: 75% E1VFVN30 + 15% C3/PEAD satellite + 10% cash/deposit

Core and liquidity sleeves are identical to Option A (same lots, same ladder — label the 10% "dry powder"). Only the 15% sleeve changes: VND 15m / 45m / 75m.

**Satellite operating rules:**

1. **Paper first, always.** Generate proposals with `vnq paper propose --strategy c3_quality_value --cost tcbs --date <last trading day>` (§3) and log fills in the paper ledger. Live money follows only after the §5 C3 trigger (IS + G0 pass) — until then the 15% behaves exactly as Option A's VEOF/deposit.
2. **Manual orders only.** `vnq` proposes; a human approves and places each TCBS order (Circular 121 client-confirmation discipline built into the repo's approve flow). No automated order placement in this blueprint.
3. **Construction caps (repo rules):** 100-share lots; sell settled shares only; ≤10% of a name's ADTV per order; skip limit-locked names; max ~6 names (at VND 15m: 3–4 names — below VND 15m satellite, concentration risk dominates, keep paper-only); rebalance monthly with the §3 routine, sells before buys.
4. **Costs are the satellite's hurdle:** TCBS round trip 0.16% before spread (§2.1) vs 0% incremental brokerage on VEOF tranches (0% subscription; redemption only if <730d). The satellite must beat E1VFVN30 *net of all of this* in paper before going live.
5. **PEAD names enter only through the same paper gate.** A post-earnings-drift candidate needs a point-in-time filing record in the archive (§5 trigger 2); no trading on rumours, social posts, or filings seen after the fact without a PIT timestamp.

If the C3 trigger never fires, Option B is permanently just Option A with extra paperwork — that is an acceptable outcome, not a failure.

---

## 3. Keeping `vnq` useful at zero cost: the 5-minute routine

`vnq` is used here purely as a macro/drawdown dashboard and rebalance discipline check. No stock-picking, no `vnq trial`, no `vnq g0`, no live orders in this routine. All commands run from the repo root (`C:\Users\tukum\Downloads\viet-stonk`) in PowerShell; the `vnq` console script is installed from this repo.

| When | Time | Command | What you read | Decision rule |
|---|---|---|---|---|
| Every Monday morning | ~2 min | `vnq archive --dry-run` (check only), or rely on the scheduled job* | Planned fetches since last run date | Nothing. If the scheduled job ran, do nothing |
| Every Monday morning | ~2 min | `vnq agents macro --date <last trading day>` | `regime:` (risk_on/risk_off), trailing return, realised vol, news/filing counts | **Information only.** Regime does not change the DCA, the core, or the VEOF tranche plan. It exists so a drawdown is never a surprise |
| First trading week of month | ~5 min | `vnq paper health` | `OK` vs flagged drawdown / unfillable orders / data incidents | If not `OK`: fix the data incident before any rebalance. If `OK` on an empty/unused paper ledger it is vacuous — say so in the log rather than claiming a pass |
| First trading week of month | ~5 min | (manual, 1 min) Compare sleeve weights vs 75/15/10 targets; check VEOF tranche ages | Weight drift; nearest tranche Day-730 date | Rebalance with new money first; sell only outside ±5pp bands (§4) |

\* Verified on this machine 2026-12-08: Windows Task `vnq-weekly-archive` is `Ready`, next run 14/12/2026 07:00. If you are on a different machine without the scheduler, run `vnq archive` manually on Mondays instead (add `--backup-drive <dir>` only if you use the Drive-backup script).

**Tested outputs (this session, 2026-12-08, against the local store):**

```text
$ vnq agents macro --date 2026-12-04
as_of: 2026-12-04T15:00:00+07:00
regime: risk_off
trailing_return: -0.045856
realized_vol: 0.176583
news_count: 37 filings_count: 0

$ vnq paper health
G1 health: OK mdd=0.0000 unfillable=0 data_incidents=0
```

Read honestly: the macro line above says the trailing window to 04/12/2026 was risk_off at ~17.7% realised vol — under this blueprint the correct response is *no action* (keep DCA-ing into weakness from the deposit ladder if bands require). The health line is on the default paper state; `mdd=0.0000` means no paper book was being tracked, not that a real book has zero drawdown.

**Option B addition (only when satellite is being paper-run):** once a month, `vnq paper propose --strategy c3_quality_value --cost tcbs --date <last trading day>` and file the output with the monthly log. Never wire propose output straight to orders.

**Explicitly out of the routine:** `vnq trial`, `vnq g0`, `vnq agents research`, `vnq live *`, `vnq approve`. Those belong to the research lanes and gates (§5), not to a 5-minute/week investor routine, and OOS discipline in this repo forbids casual re-runs.

---

## 4. Rebalancing bands and failure rules

- **Bands:** core 75% (70–80), diversifier/satellite 15% (10–20), liquidity 10% (5–15). Review monthly (§3); act only outside a band, and with new money first.
- **VEOF clock rule:** a tranche is untouchable until its Day 730 except: (a) account emergency (job loss / medical — use the deposit sleeve first, then the *oldest* VEOF tranche even at 1–2% fee, then core); (b) fund-level event (manager departure + strategy drift evidenced in two consecutive factsheets — then redeeming at 1% after Day 365 is cheaper than indefinite drift).
- **Drawdown rule:** a −20% core drawdown changes nothing (that is what the deposit ladder is for: keep buying the DCA schedule from maturing deposits). Selling the core into a drawdown to "de-risk" converts a liquidity sleeve problem into a permanent loss.
- **Tax/cost rule:** every rebalance sell costs 0.13% + spread. At VND 100m account scale, a full-sleeve rebalance sell of the 15m satellite costs ≥VND 19,500 in tax/fees before spread — small, but it compounds if bands are traded monthly. Bands exist to prevent that.
- **Deposit rule:** never let the liquidity sleeve fall below 5% (VND 5m/15m/25m) — below that the next DCA ticket forces a sale.

---

## 5. What would change the decision (explicit triggers)

Revisit this blueprint when, and only when, a trigger fires. "Revisit" means re-run §1.3/§2 with then-current primary figures — it does not auto-switch anything.

| # | Trigger | Threshold (all must hold where stated) | Where to check | Action if fired |
|---|---|---|---|---|
| 1 | **C3 passes IS + G0** | C3 quality/value passes the repo G0 gate (all criteria, one-shot OOS discipline intact — no re-runs/tuning after seeing OOS) via `vnq g0`, with TCBS-cost results reported | `reports/g0-*.md`, `trials.tsv` (other lane's files — read only) | Satellite may graduate from paper to live at ≤15%, §2.4 rules. Until then paper-only |
| 2 | **PIT filing archive matures** | ≥2 years of *continuous* archived point-in-time SSC filings actually landing in the store (the `ssc_filings` source has been DNS-blocked; count real archived filings, not attempts), so PEAD signals can be formed without lookahead | `vnq archive` logs / store filing counts (cf. `filings_count` in §3 macro output — was 0 on 04/12/2026) | PEAD candidates may enter the paper satellite (§2.4 rule 5) |
| 3 | **Account crosses VND 1bn** | Total account ≥ VND 1,000m (core ≥ ~750m) sustained one quarter | Own statements | Re-run §1.3 at scale (10 bps on 750m = VND 750k/yr — still < spread cost, so this alone does not switch the core); revisit satellite sizing (15% = 150m supports real diversification) and whether 75% VN30 concentration is still intended |
| 4 | **ETF fee/liquidity regime change** | A challenger publishes an *official TER* ≥25 bps below E1VFVN30's TER for 4 consecutive quarters **and** 20-session median ADTV ≥ VND 5bn/day **and** quoted spread ≤0.25% | AMC monthly reports (primary), HOSE via etf.com.vn/Vietstock/CafeF | Switch *new money* to the challenger (§2.3 lots); do not sell existing E1VFVN30 solely for the switch unless §1.3 re-run at then-current figures says yes |
| 5 | **VEOF sleeve review** | Annual: VEOF trailing 3y net-of-fees return vs E1VFVN30, and tranche ladder maturity | VinaCapital monthly factsheets | If VEOF lags E1 by >3pp/yr over 3y *and* no tranche is within 6 months of Day 730, redeem the oldest eligible tranche at Day 730+ and redirect to core/deposit. Never pay 2% to exit early on a performance hunch |
| 6 | **Deposit-rate regime** | 12m posted rates (Big-4 online) sustained ≥7.0%/yr or ≤4.5%/yr for a quarter | Bank rate pages at placement time | ≥7%: consider raising liquidity sleeve toward 15% within bands. ≤4.5%: shorten ladder (3–6m), sweep idle deposit to core at band edges |
| 7 | **Satellite kill rule (Option B live)** | Paper/live satellite trails E1VFVN30 by >5pp over any rolling 12m, net of TCBS costs | `vnq paper health` + own log | Cut satellite to 5% (redirect to E1VFVN30/deposit); full stop if it trails again over the next 12m |
| 8 | **Broker terms change** | TCBS Zero Fee withdrawn, iWealth tagging applies to your account, or exchange pass-through rises above 0.05%/side | TCBS fee schedule / first-fill fee check | Re-price §2.1; consider direct-opened account at another zero-commission broker before changing the portfolio |

Non-triggers (do not act on): a single risk_off macro print, one month of VEOF underperformance, a challenger ETF's marketing "TER" that is really its management fee, or a price-return league table built on thin prints (§1.1 warning 2).

---

## 6. Sources

Accessed 2026-12-08 unless dated otherwise. Label = evidence grade of the *fact as used*.

| ID | Source | Date | Used for | Label |
|---|---|---|---|---|
| S1 | DCVFM (Dragon Capital) DCVFMVN30 ETF monthly report, Oct-2026 — https://dragoncapitalprod.blob.core.windows.net/cms1public/MR_DCVFM_VN30ETF_202610_VIE.pdf | 31/10/2026 (publ. 20/11/2026) | E1VFVN30 TER 0.81%, mgmt 0.65%, TD 0.25%, NAV VND 5,769.4bn | VERIFIED (machine-extracted in prior survey `vnbeat-etf-dom.md` S1) |
| S2 | Dragon Capital E1VFVN30 product page — https://dautu.dragoncapital.com.vn/product/etf/e1vfvn30 | NAV/size at 04/12/2026 | NAV/unit 31,738.95 @04/12; size VND 5,532.1bn; mgmt 0.65% | VERIFIED |
| S3 | Dragon Capital NAV board — https://dautu.dragoncapital.com.vn/bang-gia-chung-chi-quy | 07/12/2026 | E1VFVN30 NAV/unit 31,748.42 | VERIFIED |
| S4 | KIM Vietnam, KIM Growth VN30 ETF factsheet Jun-2026 — https://koreainvestment.com.vn/storage/etf-fund-docs/factsheet/202606/1784009146_6a55d1baccc006.59003372.pdf | 30/06/2026 | Total NAV VND 2,597.6bn; mgmt 0.55% | VERIFIED |
| S5 | KIM Vietnam FUEKIV30 fund page — https://koreainvestment.com.vn/en/kim-fund/kim-growth-vn30-etf | accessed 08/12/2026 (stats block at 31/10/2025) | Expense ratio 0.9% @31/10/2025; tracking diff vs TRI 0.05%; NAV/unit print (stale date block) | PARTIAL |
| S6 | Mirae Asset (MAFM) VN30 ETF page — https://fundmanagement-miraeasset.com.vn/thong-tin-chung-quy-etf-mafm-vn30 | NAV at 30/11/2026 | NAV/unit VND 21,666.93; licence/listing facts | VERIFIED |
| S7 | MAFM VN30 ETF summary prospectus, 4th amendment — https://fundmanagement-miraeasset.com.vn/Upload/bcb/summary-of-mafm-vn30-etf-4th-prospectus_effective-29072026_signed.pdf | eff. 29/07/2026 | Mgmt 0.60% ex-VAT; full fee stack §1.1 (~0.83% COMPUTED); 100,000-unit creation lot | VERIFIED (stack); COMPUTED (sum) |
| S8 | MAFM VN30 Oct-2026 monthly report (HOSE filing, image-only) — https://cafefnew.mediacdn.vn/download/091126/fuemav30-bao-cao-hoat-dong-dau-tu-thang-10-2026-0.pdf | 31/10/2026 | Total assets ~VND 521.5bn | PARTIAL (OCR) |
| S9 | etf.com.vn (BlackBox ETF), "Foreign Flows … December 2026" — https://etf.com.vn/en/bai-viet/vietnam-etf-foreign-flows-december-2026-aum-vwap-tracking-difference | session 01/12/2026, publ. 02/12/2026 | 01/12 volumes/VWAP/AUM; VN30 YTD price-return dispersion; passive TER band remark | PARTIAL (HOSE/VCI via aggregator) |
| S10 | Prior dated survey `vnbeat-etf-dom.md` (HOSE ETF master table) — repo file | data at 27–31/10/2026, publ. 30/11/2026 | 10d-median ADTVs (23.1 / 0.03 / 0.04 bn), quoted spreads (0.03 / 2.55 / 0.74%), HOSE lot/tick/band rules, Oct NAVs | PARTIAL (computed from HOSE/VCI via etf.com.vn; primary URLs therein) |
| S11 | TCBS Zero Fee programme page — https://www.tcbs.com.vn/ca-nhan/zero-fee-mien-phi-giao-dich/ | updated Nov-2026 | TCBS fee VND 0 (listed certs, excl. iWealth-tagged); 0.03% exchange pass-through | VERIFIED |
| S12 | TCBS securities fee schedule — https://help.tcbs.com.vn/en/securities-service-fees/ | schedule eff. 27/07/2023 (page 2025) | 0.03% without iWealth Partner; 0.03–0.3% with partner; custody 0.3 VND/share/month | VERIFIED |
| S13 | Circular 111/2013/TT-BTC (PIT; 0.1% securities transfer tax) — https://congbao.chinhphu.vn/tai-ve-van-ban-so-111-2013-tt-btc-7822-4293?format=pdf | 15/08/2013 | 0.1% sale tax | VERIFIED |
| S14 | VinaCapital VEOF fund page — https://vinacapital.com/en/investment-solutions/onshore-funds/veof | accessed 08/12/2026 | Mgmt 1.75%; subscription 0%; redemption 2% (D1–364) / 1% (D365–729) / 0% (D730+); min VND 100,000; daily dealing | VERIFIED |
| S15 | VinaCapital VEOF monthly factsheet Feb-2026 — https://wm.vinacapital.com/wp-content/uploads/2026/03/20260316-VINACAPITAL-VEOF_Monthly-Factsheet_Feb-2026-EN.pdf | 28/02/2026 | Cross-check of redemption schedule; NAV/unit 38,955.8 then | VERIFIED |
| S16 | Bank deposit-rate survey (8 banks, 12m online) via Ginity — https://ginity.vn/en/blog/vietnam-deposit-rates-early-december-2026-big4-divergence | 02/12/2026 (citing VietNamNet/Lam Dong 02/12/2026) | 12m range 5.4–7.0%/yr; Big-4 6.8% in survey | PARTIAL (aggregator survey; conflicts with S17) |
| S17 | VietinBank personal deposit-rate page — https://www.vietinbank.vn/en/ca-nhan/cong-cu-tien-ich/lai-suat-khcn | accessed 08/12/2026 | 12m printed 5.2%/yr (counter table) | PARTIAL (single-bank, channel may differ) |
| S18 | CafeF HOSE fund pages (E1VFVN30 price 31,640 @07/12/2026; FUEMAV30 NAV notice @30/11/2026) — https://cafef.vn/du-lieu/e1vfvn30-3037425/ | 07/12/2026 | Reference prices §1.1 | PARTIAL (aggregator republishing HOSE) |
| S19 | This repo: `src/vnq/costs.py` (DEC-013), `src/vnq/cli.py` help + live runs 08/12/2026; Windows Task Scheduler query | 08/12/2026 | TCBS preset 0.03%/0.03%/0.10% tax; tested §3 outputs; scheduler Ready, next run 14/12/2026 07:00 | VERIFIED (local, this session) |

**Not found (searched, §1.1):** official TER for FUEKIV30 and FUEMAV30; FUEMAV30 tracking-error/difference figure; VEOF partial-redemption tranche-matching (FIFO) rule; tax treatment of term-deposit interest for resident individuals (do not assume exemption from this document).

**Method notes.** Break-evens are simple (Δs ÷ *g*, no discounting, no return compounding) — discounting at any positive rate lengthens every break-even further, so the simple figures are the challenger's *best* case. ADTV/spread snapshots are late-Nov/early-Dec 2026 windows; re-measure before any future switch (§5 trigger 4 requires 20 sessions). All lot tables use the dated reference prices in §1.1 and the floor-to-100 formula; live prices move daily.

*Personal research blueprint, not investment advice or a recommendation to any other person. Verify fees, spreads and tax treatment in your broker/bank apps at execution time.*
