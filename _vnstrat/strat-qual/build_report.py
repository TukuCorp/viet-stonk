"""Assemble vnstrat-strat-qual.md from trials.tsv + audit + screen files.

All numbers are read from generated TSVs (no hand transcription).
Narrative verdicts are computed from the VERIFIED ssi rows.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "vnstrat-strat-qual.md"

MKT = 0.0973       # E1VFVN30 CAGR (brief)
FUNDS = 0.1556     # blend_no_dcde CAGR (brief)


def pct(x, d=2):
    return f"{x*100:.{d}f}%"


def main():
    trials = pd.read_csv(HERE / "trials.tsv", sep="\t")
    trials["touches_oos"] = trials["touches_oos"].astype(str).str.lower() == "true"
    screen = pd.read_csv(HERE / "screen_results.tsv", sep="\t")
    audit = pd.read_csv(HERE / "audit_summary.tsv", sep="\t") if (HERE / "audit_summary.tsv").exists() else pd.DataFrame()
    ssi = trials[trials["cost"] == "ssi"].copy()
    ssi["beats_market"] = ssi["cagr"] > MKT
    ssi["beats_funds"] = ssi["cagr"] > FUNDS
    n_beat_both = int((ssi["beats_market"] & ssi["beats_funds"]).sum())
    best = ssi.sort_values("cagr", ascending=False).iloc[0] if len(ssi) else None

    L = []
    L.append("# strat-qual: Price-Action Quality, Low-Beta/BAB, Return Consistency & Downside Risk")
    L.append("")
    L.append("In-sample 2016-01-01..2024-12-31 only (`touches_oos` checked below). Costs per `vnq.costs` presets. "
             "Benchmarks (brief, cost=ssi): VNINDEX 9.19% CAGR, E1VFVN30 9.73%, fund blend (`blend_no_dcde`) 15.56% "
             "(Sharpe 0.948, MDD -39.6%). Primary hurdle: CAGR > 15.56%.")
    L.append("")
    L.append("## 1. Executive verdict")
    L.append("")
    if best is not None:
        L.append(
            f"- VERIFIED (`vnq.trials.run`, cost=ssi) strategies beating BOTH market (9.73%) and fund blend (15.56%): **{n_beat_both} of {len(ssi)}** ssi candidates."
        )
        L.append(
            f"- Best VERIFIED ssi: `{best['strategy']}` CAGR {pct(best['cagr'])}, Sharpe {best['sharpe']:.3f}, MDD {pct(best['mdd'],1)}, "
            f"turnover {best['turnover']:.2f}, config_hash `{best['config_hash']}`."
        )
        L.append(
            f"- Beats market: {int(ssi['beats_market'].sum())}/{len(ssi)}; beats funds: {int(ssi['beats_funds'].sum())}/{len(ssi)}. "
            f"Ideal Sharpe > 0.95 and MDD better than -39.6% are reported per row below (none assumed)."
        )
    L.append(f"- Stage 1 screened {len(screen)} variants (SCREENED, approximate costs); best screened `{screen.iloc[screen['cagr'].idxmax()]['variant']}` at {pct(screen['cagr'].max())} CAGR.")
    L.append(f"- OOS discipline: {int(trials['touches_oos'].sum())} of {len(trials)} rows in `_vnstrat/strat-qual/trials.tsv` have `touches_oos=True` (must be 0).")
    L.append("")

    L.append("## 2. Verified Strategy Leaderboard (exact `vnq.trials.run`)")
    L.append("")
    L.append("| strategy | params | cost | cagr | sharpe | mdd | turnover | beats_market | beats_funds | config_hash | label |")
    L.append("|---|---|---|---:|---:|---:|---:|:---:|:---:|---|---|")
    labmap = {}
    vs_path = HERE / "verify_summary.tsv"
    if vs_path.exists():
        vs = pd.read_csv(vs_path, sep="\t")
        labmap = {(r["strategy"], r["config_hash"]): r["label"] for _, r in vs.iterrows()}
    for _, r in trials.sort_values(["cost", "cagr"], ascending=[True, False]).iterrows():
        lab = labmap.get((r["strategy"], r["config_hash"]), "")
        L.append(
            f"| {r['strategy']} | `{r['params_json']}` | {r['cost']} | {pct(r['cagr'])} | {r['sharpe']:.3f} | {pct(r['mdd'],1)} | {r['turnover']:.2f} | "
            f"{'yes' if r['cagr'] > MKT else 'no'} | {'yes' if r['cagr'] > FUNDS else 'no'} | `{r['config_hash']}` | {lab} |"
        )
    L.append("")

    L.append("## 3. Candidate breakdowns")
    L.append("")
    rules = {
        "qual_bab": "Monthly. Universe = top-50 ADTV (Market.universe). Per ticker: rolling beta and alpha vs VNINDEX (beta_window), "
                    "keep only cum>0 over trend_window. Score = beta_weight*rank(-beta) + (1-beta_weight)*rank(alpha). "
                    "Rank-buffer retention (keep if rank <= buffer_top), fill to n_hold by score. Weighting equal/inverse_vol/score/score2, capped at max_weight.",
        "qual_wfrog": "Monthly. Universe = top-50 ADTV. Weekly Frog-in-the-Pan: sign(26w cumret) * (frac positive weeks - frac negative weeks), "
                      "daily cum>0 filter over trend_window. Rank-buffer retention, fill to n_hold. Weighting by params.",
        "qual_capture": "Monthly. Universe = top-50 ADTV. Score = upside capture - downside capture vs VNINDEX over window; "
                        "optional blend with BAB ranks (bab_weight) and SMA200 eligibility (close > SMA). Rank-buffer retention.",
        "qual_clenow": "Monthly. Universe = top-50 ADTV. Clenow quality = slope*R^2 of log(adj-close) OLS over window (annualised), "
                       "optional SMA200 eligibility. Rank-buffer retention.",
    }
    audit_by_label = {}
    if len(audit):
        audit_by_label = {r["label"]: r for _, r in audit.iterrows()}
    if vs_path.exists():
        vs = pd.read_csv(vs_path, sep="\t")
        ssi_labels = vs[vs["cost"] == "ssi"].sort_values("cagr", ascending=False)
        for _, r in ssi_labels.iterrows():
            lab = r["label"]
            L.append(f"### {lab} (`{r['strategy']}`, config_hash `{r['config_hash']}`)")
            L.append("")
            L.append(f"Rules: {rules.get(r['strategy'], 'see strategies.py')}")
            L.append(f"Params: `{r['params']}`. CAGR {pct(r['cagr'])}, Sharpe {r['sharpe']:.3f}, MDD {pct(r['mdd'],1)}, turnover {r['turnover']:.2f}.")
            a = audit_by_label.get(lab)
            if a is not None:
                ann = " ".join(
                    f"{y}={a[f'ann_{y}']*100:+.1f}%" for y in range(2016, 2025) if f"ann_{y}" in a and pd.notna(a[f"ann_{y}"]))
                L.append(f"Annual returns: {ann}.")
                L.append(
                    f"Split: 2016-2019 CAGR {pct(a['cagr_1619'])}, 2020-2024 CAGR {pct(a['cagr_2024'])}. "
                    f"Ticker concentration: top contributor {a['top1_ticker']} = {a['top1_share']*100:.1f}% of profit ({a['flag']}; >35% flagged). "
                    f"Detail: `_vnstrat/strat-qual/audit_{lab}.txt` (cash-flow contribution method)."
                )
            L.append("")
        # cost sensitivity for best ssi label family
        L.append("### Cost sensitivity")
        L.append("")
        baselab = str(ssi_labels.iloc[0]["label"]) if len(ssi_labels) else ""
        base = baselab.replace("_ssi", "")
        for _, r in trial_rows_for(trials, vs, base):
            L.append(
                f"- {r['label']}: cost={r['cost']} CAGR {pct(r['cagr'])}, Sharpe {r['sharpe']:.3f}, MDD {pct(r['mdd'],1)}, hash `{r['config_hash']}`.")
        L.append("")
        L.append("Parameter neighborhood: see screening neighbours in §4 (same family, varied n_hold/buffer/window/weighting) "
                 "plus exact neighbours in the leaderboard where run. Screened neighbours are SCREENED evidence, not VERIFIED.")
        L.append("")

    L.append("## 4. Stage 1 Screening Summary (SCREENED, approximates exact frictions)")
    L.append("")
    L.append("Method: factors from bars <=2024-12-31 loaded once; monthly signals, T+2 fill lag, cost = sum|dw|*0.225% "
             "(~0.45% round trip on replaced capital); universe = trailing ~60d ADTV top-50 HOSE/HNX, VNINDEX/E1VFVN30 excluded from picks.")
    L.append("")
    L.append("| variant | components | n | buf | trend | weighting | cagr | sharpe | mdd | turnover | 16-19 | 20-24 |")
    L.append("|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|")
    for _, r in screen.sort_values("cagr", ascending=False).iterrows():
        L.append(
            f"| {r['variant']} | {r['components']} | {int(r['n_hold'])} | {int(r['buffer_top'])} | {r['trend_filter']} | {r['weighting']} | "
            f"{pct(r['cagr'])} | {r['sharpe']:.3f} | {pct(r['mdd'],1)} | {r['turnover']:.2f} | {pct(r['cagr_1619'],1)} | {pct(r['cagr_2024'],1)} |"
        )
    L.append("")
    L.append("Findings: daily Frog-in-the-Pan (126d/252d) failed even trend-filtered (smooth decliners / noise dominate daily signs in VN); "
             "weekly frog (26w) worked better. BAB (low-beta + alpha) with score/inverse-vol weighting was the strongest family. "
             "Sortino/Calmar/Martin/Ulcer-only ranks were weak alone. Concentration (n=6-10) helped screened CAGR but raises variance — see exact audit.")
    L.append("")

    L.append("## 5. Code pointers, risks and limitations")
    L.append("")
    L.append("- Strategies: `_vnstrat/strat-qual/strategies.py` (`QualBab`, `QualWeeklyFrog`, `QualCapture`, `QualClenow`).")
    L.append("- Exact runs: `_vnstrat/strat-qual/verify.py` -> `_vnstrat/strat-qual/trials.tsv` (append-only via `vnq.trials.run`); NAV/trades in `_vnstrat/strat-qual/results/`; audit in `_vnstrat/strat-qual/audit*.txt|tsv` via `_vnstrat/strat-qual/audit.py`.")
    L.append("- Screening: `_vnstrat/strat-qual/screen.py` -> `_vnstrat/strat-qual/screen_results.tsv` (SCREENED).")
    L.append("- Data limits: only 54 tickers in store (2015-2024 slice), adj_factors for 5 tickers only (BVH/SSI/VCB/VIC/VNM) so most returns are price returns; delistings table empty in-view (AMD/ROS included while traded); VNINDEX starts 2016-01-04 so 252d betas are unavailable early; E1VFVN30 excluded from picks (2017-12 gap).")
    L.append("- Selection risk: 91 screened variants were compared in-sample; top screened may overfit. Exact VERIFIED rows are the decision evidence; screened neighbours are sensitivity context only.")
    L.append("- Rank-buffer retention is stateful within a run (resets on params change / date restart) because Market exposes no holdings; fills can differ when bands/ADTV cap block trades.")
    L.append("- Not investment advice; no OOS (2025+) data was loaded, inspected or tuned on.")
    L.append("")
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {OUT} lines={len(L)} ssi={len(ssi)} beat_both={n_beat_both}")


def trial_rows_for(trials, vs, base):
    rows = []
    if not len(vs):
        return rows
    lab2hash = {r["label"]: r["config_hash"] for _, r in vs.iterrows()}
    for lab, h in lab2hash.items():
        if lab == base or lab.startswith(base + "_"):
            m = trials[trials["config_hash"] == h]
            if len(m):
                r = m.iloc[0]
                rows.append({"label": lab, "cost": r["cost"], "cagr": r["cagr"],
                             "sharpe": r["sharpe"], "mdd": r["mdd"], "config_hash": h})
    return rows


if __name__ == "__main__":
    main()
