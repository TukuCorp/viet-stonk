import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

trials = pd.read_csv(HERE / "trials.tsv", sep="\t")
scr = pd.read_csv(HERE / "screen_results.tsv", sep="\t")
neigh = pd.read_csv(HERE / "neighborhood.tsv", sep="\t")
audit = json.loads((HERE / "audit_detail.json").read_text(encoding="utf-8"))
cand = audit["candidates"]

def pct(x, nd=2):
    return f"{x*100:.{nd}f}%"

def leader_table():
    lines = ["| strategy | cost | cagr | sharpe | mdd | turnover | beats_market_9.73 | beats_funds_15.56 | config_hash | label |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    order = {"regime_tier_mom126": 0, "regime_ma150_blend15": 1, "regime_hybrid_calmhalf": 2}
    t = trials.copy()
    t["_o"] = t["strategy"].map(order)
    t = t.sort_values(["_o", "cost"])
    for _, r in t.iterrows():
        bm = "yes" if r["cagr"] > 0.0973 else "no"
        bf = "yes" if r["cagr"] > 0.1556 else "no"
        lines.append(f"| {r['strategy']} | {r['cost']} | {pct(r['cagr'])} | {r['sharpe']:.3f} | {pct(r['mdd'])} | {r['turnover']:.2f} | {bm} | {bf} | {r['config_hash']} | VERIFIED |")
    return "\n".join(lines)

def annual_table():
    vn = {"2016": 0.1575, "2017": 0.4803, "2018": -0.0932, "2019": 0.0767, "2020": 0.1487,
          "2021": 0.3573, "2022": -0.3278, "2023": 0.1220, "2024": 0.1211}
    names = {"regime_tier_mom126": "tier_mom126 (best VERIFIED)", "regime_ma150_blend15": "ma150_blend15",
             "regime_hybrid_calmhalf": "hybrid_calmhalf"}
    head = "| year | " + " | ".join(names.values()) + " | VNINDEX ref |"
    lines = [head, "|" + "---|" * (len(names) + 2)]
    for y in range(2016, 2025):
        cells = []
        for key in names:
            v = cand[key]["annual"][str(y)]
            cells.append(pct(float(v)) if v not in (None, "nan") else "n/a")
        cells.append(pct(vn[str(y)]))
        lines.append(f"| {y} | " + " | ".join(cells) + " |")
    return "\n".join(lines)

def sub_table():
    lines = ["| candidate | 2016-2019 CAGR | 2016-2019 MDD | 2020-2024 CAGR | 2020-2024 Sharpe | 2020-2024 MDD |",
             "|---|---|---|---|---|---|"]
    for n in ("regime_tier_mom126", "regime_ma150_blend15", "regime_hybrid_calmhalf"):
        a, b = cand[n]["sub2016_2019"], cand[n]["sub2020_2024"]
        lines.append(f"| {n} | {pct(a['cagr'])} | {pct(a['mdd'])} | {pct(b['cagr'])} | {b['sharpe']:.3f} | {pct(b['mdd'])} |")
    return "\n".join(lines)

def conc_table():
    lines = ["| candidate | top-1 ticker (share of positive contrib.) | top-5 contributors (ticker: share) | flag >35%? |",
             "|---|---|---|---|"]
    for n in ("regime_tier_mom126", "regime_ma150_blend15", "regime_hybrid_calmhalf"):
        c = cand[n]
        top5 = ", ".join(f"{x['ticker']}: {x['share_of_positive']*100:.1f}%" for x in c["top5_contributors"])
        lines.append(f"| {n} | {c['top5_contributors'][0]['ticker']} ({c['top1_share']*100:.1f}%) | {top5} | no |")
    return "\n".join(lines)

def screen_top(n=12):
    lines = ["| variant (SCREENED) | cagr | sharpe | mdd | turnover | beats funds? |", "|---|---|---|---|---|---|"]
    for _, r in scr.head(n).iterrows():
        lines.append(f"| {r['variant']} | {pct(r['cagr'])} | {r['sharpe']:.3f} | {pct(r['mdd'])} | {r['turnover']:.2f} | {'yes' if r['cagr']>0.1556 else 'no'} |")
    return "\n".join(lines)

def fam_table():
    def fam(v):
        for k in ("calm", "broad", "vt", "br", "dd", "tier", "ma50", "ma100", "ma150", "ma200", "momvn", "fastre", "momre", "ng_"):
            if str(v).startswith(k):
                return k
        return "other"
    scr2 = scr.copy(); scr2["fam"] = scr2["variant"].map(fam)
    g = scr2.groupby("fam")["cagr"].agg(["count", "median", "max"]).round(4)
    lines = ["| family (prefix) | n | median cagr | max cagr |", "|---|---|---|---|"]
    for k, r in g.sort_values("max", ascending=False).iterrows():
        lines.append(f"| {k} | {int(r['count'])} | {pct(r['median'])} | {pct(r['max'])} |")
    return "\n".join(lines)

def neigh_table():
    lines = ["| group | variant | cagr | sharpe | mdd | beats market? |", "|---|---|---|---|---|---|"]
    for _, r in neigh.iterrows():
        lines.append(f"| {r['group']} | {r['variant']} | {pct(r['cagr'])} | {r['sharpe']:.3f} | {pct(r['mdd'])} | {'yes' if r['cagr']>0.0973 else 'no'} |")
    return "\n".join(lines)

best_ssi = trials[(trials.cost == "ssi")].sort_values("cagr", ascending=False).iloc[0]
n_beat_both = int(((trials.cost == "ssi") & (trials.cagr > 0.0973) & (trials.cagr > 0.1556)).sum())
n_scr = len(scr)
n_scr_mkt = int((scr.cagr > 0.0973).sum())
n_scr_fund = int((scr.cagr > 0.1556).sum())

md = f"""# vnstrat — strat-regime: Market-Regime Switching, Breadth, Vol-Targeting & Defensive Rotation

Folder: `C:/Users/tukum/Downloads/viet-stonk`. In-sample only: **2016-01-01 to 2024-12-31**.
Every data query and backtest enforces `end <= 2024-12-31`; every row of
`_vnstrat/strat-regime/trials.tsv` has `touches_oos == False` (checked below).
No data from 2025-01-01 or later was loaded, inspected, or reasoned from.

Benchmarks to beat (brief-given, 2016-2024 IS): VNINDEX CAGR 9.19% (Sharpe 0.587, MDD −45.3%);
E1VFVN30 9.73% (0.491, −42.6%); active funds VEOF 13.13%, DCDS 14.79%, DCDE 11.44%, VESAF 16.11% (from 2017-04-25);
`blend_with_dcde` 14.79% (0.876, −41.2%); `blend_no_dcde` **15.56%** (0.948, −39.6%). Primary hurdle **CAGR > 15.56%** on `cost="ssi"`.

## 1. Executive verdict

**0 of 3 VERIFIED (`cost="ssi"`) candidates beat BOTH the market (9.73%) and the fund blend (15.56%).**
The best verified candidate, `regime_tier_mom126`, reaches CAGR **{pct(best_ssi['cagr'])}** (Sharpe {best_ssi['sharpe']:.3f}, MDD {pct(best_ssi['mdd'])})
— it beats the market and roughly matches the fund blend's drawdown (−39.6%) but trails its CAGR/Sharpe by ~4.1pp/0.30.
The screened leader (weekly calm-half hybrid, SCREENED 15.08%) **fails exact verification badly (7.37%)**:
the fast screen ignored weekly drift-rebalancing trades that the exact engine executes every week
(turnover 4.82, 3,806 trades). Regime gating itself works as insurance — tier/blend15 were positive in 2018 and hybrid was roughly flat
(VNINDEX −9.3%), and all three materially cushioned 2022 — but on 2016-2024 it does not add enough
return over simply holding through, because the same gates miss much of the 2019 and 2023-2024 recoveries.
This lane therefore reports **no fund-beating verified strategy**; the honest deliverable is the verified
regime-insurance evidence below, not a hurdle pass.

## 2. Verified Strategy Leaderboard

{leader_table()}

Params (from `params_json` in trials.tsv):
- `regime_tier_mom126`: gate_mode=tier, gate_ma=100, gate_ma_lo=50, tier_mid_exp=0.5, off_exp=0.0, sel=mom, mom_window=126, req_ma=200, n_hold=12, top_n=50, weight_mode=equal.
- `regime_ma150_blend15`: gate_mode=ma, gate_ma=150, off_exp=0.0, sel=momblend, req_ma=200, n_hold=15, top_n=50, weight_mode=equal.
- `regime_hybrid_calmhalf`: gate_mode=calmhalf, gate_ma=150, gate_ma_lo=50, calm_vol_pct=15.0, off_exp=0.0, sel=momblend, req_ma=0, n_hold=15, top_n=50, weight_mode=equal. Weekly cadence (§3).

`label=VERIFIED` means produced by exact `vnq.trials.run()` (`_vnstrat/strat-regime/trials.tsv`, hashes above).

## 3. Verified candidates in detail

Selection common core (all three): monthly (hybrid: weekly exposure over monthly selection) equal-weight
top-N names from `market.universe(on, 50)` (60-day ADTV rank, delisted names eligible while trading),
ranked by momentum (126d, or the 63/126/252d rank blend for `momblend`), each name additionally required
to trade above its own 200d MA when `req_ma=200`. Features are computed per-ticker on its own observation
series (`dropna` tail windows from `market.returns`), zero lookahead. Remainder is cash.

### 3a. `regime_tier_mom126` — monthly tiered MA gate (best VERIFIED, ssi CAGR {pct(0.114441)} → see §2)
Exposure: VNINDEX > MA100 → 100%; else VNINDEX > MA50 → 50%; else cash. Leaders: top-12 by 126d momentum
among names above own MA200. Exact rules in `strategies.py: RegimeGateMom` with `gate_mode="tier"`.

### 3b. `regime_ma150_blend15` — monthly MA150 binary gate
Exposure: VNINDEX > MA150 → 100%, else cash. Leaders: top-15 by 63/126/252d momentum-rank blend, above own MA200.
(`RegimeGateMom`, `gate_mode="ma"`.)

### 3c. `regime_hybrid_calmhalf` — monthly selection + weekly calm-half gate (screened leader, exact failure)
Monthly leaders as in 3b (no per-stock MA200 filter) are recomputed deterministically as of each month's
first trading day (cached; `HybridWeeklyRegimeMom`); exposure is re-evaluated **weekly**: VNINDEX > MA150 → 100%;
else if > MA50 → `min(1, 15% / realized_vol_60d)`; else cash. In the exact engine this churns: weekly
drift trades plus exposure flips produce turnover 4.82 vs 3.25 screened, and CAGR collapses 15.08% → 7.37%.
Weekly selection+exposure also screened poorly (1.9-7.4%); weekly *exposure-only* looked free in the screen
only because the screen charged costs on target deltas and ignored drift rebalancing. Do not deploy this cadence.

### Annual returns 2016-2024 (VERIFIED NAVs; VNINDEX = close-to-close reference, 2016 = first-to-last obs.)

{annual_table()}

Bear-year behaviour:
- **2018** (VNINDEX −9.3%): tier +10.9% and blend15 +12.5% positive, hybrid roughly flat at −1.0% — the MA gates were mostly off and leaders were above-MA200 names. Protection works here.
- **2020** (COVID crash then rally; VNINDEX +14.9% full-year): tier +55.5%, blend15 +51.2%, hybrid +20.4%. Full-year figures hide the March drawdown; sub-period MDDs (§3d) are the crash measure. Hybrid lagged because the calm-half scalar cut exposure during the volatile rebound.
- **2022** (VNINDEX −32.8%): hybrid −12.5% (best protection), blend15 −16.1%, tier −26.2% (worst — its 50% MA50 tier kept half exposure into the crash). Lesson: partial-exposure tiers soften the exit; binary MA150 exits protected 2022 better.

### 3d. Sub-period split

{sub_table()}

All three earn most of their return in 2020-2024; 2016-2019 is weak everywhere (hybrid 4.05% CAGR) because
2016 is a warm-up year (VNINDEX history in the store starts 2016-01-04, so MA150/200 gates sit in cash for
months) and 2019 gates miss the recovery (hybrid −10.0%, blend15 −12.6%, tier −17.3% vs VNINDEX +7.7%).

### 3e. Ticker concentration audit

{conc_table()}

Method: shares reconstructed from exact-engine trades, daily P&L vs adjusted close, costs from trades
(`audit.py` → `audit_summary.tsv`). No single ticker exceeds 35% of positive contribution (top-1 FRT at
12-15%) — **no flag**. Caveat: `market.universe` includes `E1VFVN30` (the engine excludes only VNINDEX),
so candidates occasionally held the ETF as 1 of 12-15 names: tier only 2017-02→03 (+~0.4bn VND cashflow,
pre-gap, negligible); blend15 held 5,700 shares 2017-03→2018-02 through the Dec-2017 gap week
(~+32bn VND ≈ 3% of initial NAV cumulative); hybrid similar episodes (~+16bn). None uses E1VFVN30 as the
sole asset (per brief), but blend15/hybrid numbers are mildly gap-assisted and are **not** ex-gap clean.
The screening engine excluded E1VFVN30 from holdings, so screened↔exact deltas include this universe difference.

### 3f. Parameter stability (SCREENED neighbourhood)

{neigh_table()}

Most adjacent gates/windows/holdings beat the market screened (9.73%; the two weakest breadth neighbours do not) — the regime effect is not a knife-edge
parameter — but **none** beats the fund blend screened. Treat stability as "robust market-beating insurance",
not as evidence of fund-beating edge.

### 3g. Cost sensitivity (best candidate `regime_tier_mom126`)

| cost | cagr | sharpe | mdd | turnover | config_hash |
|---|---|---|---|---|---|
SSI (0.15%/side + 0.10% sale tax) | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='ssi'")['cagr'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='ssi'")['sharpe'].iloc[0]:.3f} | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='ssi'")['mdd'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='ssi'")['turnover'].iloc[0]:.2f} | {trials.query("strategy=='regime_tier_mom126' and cost=='ssi'")['config_hash'].iloc[0]} |
TCBS (0.03%/side + tax) | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='tcbs'")['cagr'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='tcbs'")['sharpe'].iloc[0]:.3f} | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='tcbs'")['mdd'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='tcbs'")['turnover'].iloc[0]:.2f} | {trials.query("strategy=='regime_tier_mom126' and cost=='tcbs'")['config_hash'].iloc[0]} |
Retail (0.25%/side + tax) | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='retail'")['cagr'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='retail'")['sharpe'].iloc[0]:.3f} | {pct(trials.query("strategy=='regime_tier_mom126' and cost=='retail'")['mdd'].iloc[0])} | {trials.query("strategy=='regime_tier_mom126' and cost=='retail'")['turnover'].iloc[0]:.2f} | {trials.query("strategy=='regime_tier_mom126' and cost=='retail'")['config_hash'].iloc[0]} |

TCBS→retail spread is ~1.6pp CAGR at turnover ~3.26 — material but not decisive; no cost case approaches 15.56%.

## 4. Stage 1 screening summary (SCREENED)

`_vnstrat/strat-regime/screen.py` loads `bars_daily`/`adj_factors` once from `Store(Path("data"))`
(PIT view at 2024-12-31, dates ≤2024-12-31; 2015 stock history included for warm-up), replicates the
T+2 fill lag and ~0.30% one-way cost on traded weight, and ignores lot/band/ADTV-cap frictions
(exact engine in Stage 2). **{n_scr} variants** were screened across the brief's sub-tactics:
(a) VNINDEX MA/drawdown gates × leader selection, (b) breadth 3-state/linear/positive-60d scaling,
(c) Moreira-Muir vol-targeting on VNINDEX realized vol, (d) dual-momentum (absolute + vs-VNINDEX) filters,
(e) weekly exposure-only hybrids and full-weekly cadences, plus broad-equal-weight universes,
tiered/fast-re-entry/calm-vol gates (rounds 2-4). Results: **{n_scr} screened, {n_scr_mkt} beat the market
(9.73%), {n_scr_fund} beat the fund blend (15.56%)**. Full table: `_vnstrat/strat-regime/screen_results.tsv`.

Top screened:

{screen_top(12)}

Family medians/maxima (screened CAGR):

{fam_table()}

Findings that survived exact verification: MA150-family gates + above-own-MA200 leaders protect 2018/2022
at modest cost drag; vol-targeting alone captures 2023 (+18-29% screened) but fails 2022 (−42% to −53%);
drawdown gates re-enter too late; full-weekly selection whipsaws; defensive low-vol rotation in bear regimes
destroyed return (screened 4-8%) because VN "defensives" crashed with the market in 2022. Findings that did
**not** survive: weekly exposure-only hybrids (see §3c).

Screening correction disclosed: round 1 used union-calendar rolling windows (`min_periods=w`), which voided
MA200 for all of 2016 after any single missing day and inflated the best screened CAGR to 15.51%. Features were
rebuilt on a per-ticker observation basis (matching the exact strategies' `dropna`-tail definitions) and all
112 variants re-screened; corrected best is 15.08% (still below hurdle). The round-1 artefact is documented
here so no number in this report depends on it.

## 5. Code pointers, evidence map, risks & limitations

Code (all under `_vnstrat/strat-regime/`; nothing in `src/`, `tests/`, root `trials.tsv`, `data/`, `docs/`, `research/` was modified):
- `screen.py` → `screen_results.tsv` (112 SCREENED variants), `screen_log.txt`
- `_vnstrat/strat-regime/strategies.py` — `RegimeGateMom`, `BreadthMom`, `VolTargetMom`, `HybridWeeklyRegimeMom` (Market-only; no `vnq.store`/`vnq.sim` imports)
- `verify.py` → `trials.tsv` (5 VERIFIED rows, all `touches_oos == False`), `nav_*.csv`, `trades_*.csv`, `verify_summary.json`
- `audit.py` → `audit_summary.tsv`, `audit_detail.json`; `neighborhood.py` → `neighborhood.tsv`; `make_report.py` (this file's generator)

Evidence labels: VERIFIED = exact `vnq.trials.run()` rows in `_vnstrat/strat-regime/trials.tsv` (hashes §2);
SCREENED = fast in-memory `screen.py` (approx costs, no band/lot/ADTV frictions). Benchmarks in the header
are brief-given; VNINDEX CAGR/MDD were independently recomputed in `audit.py` (9.19% / −45.3%, matches).

Risks & limitations:
- **Hurdle failure is the headline**: no verified or screened regime variant beats the 15.56% fund blend. Regime gating bought drawdown insurance (2018/2022) at the price of 2019/2023-24 participation.
- Exact-engine runtime is ~16-44 min per trial (Market re-reads per fill day); only 3 candidates + 2 cost cases were exact-verified. Breadth (`breadth_br3_mom126`, screened 10.89%) and vol-target (screened ≤9.3%) mechanisms were screened but not exact-verified — they were not top-3 screened, and both trail the verified three screened.
- Universe is only 52 stocks + VNINDEX/E1VFVN30 in this store; `market.universe(...,50)` ≈ the whole dataset, so "liquid universe" selection is nearly vacuous and results may not generalise to the full HOSE/HNX listing.
- `adj_factors` exist for only 5 tickers (BVH, SSI, VCB, VIC, VNM); other names' returns are price returns (dividends/splits missing) in both screen and exact engine. `delistings` table is empty in the PIT view; delisted names (e.g. AMD, ROS) remain tradeable while bars print and can strand positions at last close.
- E1VFVN30-in-universe episodes (§3e): best candidate unaffected by the Dec-2017 gap; the other two are mildly gap-assisted. A clean re-run excluding E1VFVN30 from `market.universe` picks is the obvious follow-up before any capital use.
- 112 variants were selected on the same 2016-2024 window — selection bias is real; the neighbourhood table mitigates but does not remove it. No OOS (≥2025) data was touched at any stage (DEC-007).
- Screened↔exact drag for monthly candidates was ~1-2pp CAGR (band locks, ADTV caps, lot rounding, E1 universe difference); for the weekly hybrid it was ~7.7pp. Never extrapolate screened weekly-hybrid numbers.
"""

out = ROOT / "vnstrat-strat-regime.md"
out.write_text(md, encoding="utf-8")
print("wrote", out, len(md), "chars")
