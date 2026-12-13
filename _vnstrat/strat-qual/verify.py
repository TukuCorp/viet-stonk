"""Stage 2 exact verification via vnq.trials.run() (VERIFIED evidence).

Usage: python verify.py [label ...]   (default: stage-A labels)
Labels map to (strategy, params, cost). Writes trials.tsv (append-only via
vnq.trials.run), per-label nav/trades CSVs under results/, and
verify_summary.tsv. All runs strictly 2016-01-01..2024-12-31.
"""

import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from vnq import strategies as _strat_mod
from vnq.store import Store
from vnq.trials import TrialConfig, run

from strategies import QualBab, QualCapture, QualClenow, QualWeeklyFrog

_strat_mod.STRATEGIES[QualBab.name] = QualBab()
_strat_mod.STRATEGIES[QualWeeklyFrog.name] = QualWeeklyFrog()
_strat_mod.STRATEGIES[QualCapture.name] = QualCapture()
_strat_mod.STRATEGIES[QualClenow.name] = QualClenow()

BAB = {"top_n": 50, "n_hold": 10, "buffer_top": 25, "beta_window": 126,
       "trend_window": 126, "vol_window": 252, "beta_weight": 0.5,
       "max_weight": 0.25}
WFROG = {"top_n": 50, "n_hold": 6, "buffer_top": 20, "weeks": 26,
         "trend_window": 126, "vol_window": 126, "weighting": "equal",
         "max_weight": 0.25}
CAPTURE = {"top_n": 50, "n_hold": 10, "buffer_top": 25, "window": 252,
           "vol_window": 252, "use_sma200": True, "weighting": "equal",
           "max_weight": 0.25}
CLENOW = {"top_n": 50, "n_hold": 10, "buffer_top": 25, "window": 252,
          "vol_window": 252, "use_sma200": True, "weighting": "equal",
          "max_weight": 0.25}

RUNS = {
    "bab_score2_ssi": ("qual_bab", {**BAB, "weighting": "score2"}, "ssi"),
    "bab_score_ssi": ("qual_bab", {**BAB, "weighting": "score"}, "ssi"),
    "bab_invvol_ssi": ("qual_bab", {**BAB, "weighting": "inverse_vol"}, "ssi"),
    "wfrog_ssi": ("qual_wfrog", dict(WFROG), "ssi"),
    "capture_ssi": ("qual_capture", dict(CAPTURE), "ssi"),
    "clenow_ssi": ("qual_clenow", dict(CLENOW), "ssi"),
    "bab_score2_tcbs": ("qual_bab", {**BAB, "weighting": "score2"}, "tcbs"),
    "bab_score2_retail": ("qual_bab", {**BAB, "weighting": "score2"}, "retail"),
    "wfrog_tcbs": ("qual_wfrog", dict(WFROG), "tcbs"),
    "wfrog_retail": ("qual_wfrog", dict(WFROG), "retail"),
    "bab_n12_ssi": ("qual_bab", {**BAB, "weighting": "score2", "n_hold": 12}, "ssi"),
    "bab_n8_ssi": ("qual_bab", {**BAB, "weighting": "score2", "n_hold": 8, "buffer_top": 20}, "ssi"),
    "bab_beta252_ssi": ("qual_bab", {**BAB, "weighting": "score2", "beta_window": 252, "trend_window": 252}, "ssi"),
    "bab_n8_tcbs": ("qual_bab", {**BAB, "weighting": "score2", "n_hold": 8, "buffer_top": 20}, "tcbs"),
    "bab_n8_retail": ("qual_bab", {**BAB, "weighting": "score2", "n_hold": 8, "buffer_top": 20}, "retail"),
    "wfrog_n8_ssi": ("qual_wfrog", {**WFROG, "n_hold": 8}, "ssi"),
}
DEFAULT_A = ["bab_score2_ssi", "wfrog_ssi", "capture_ssi"]


def main():
    labels = sys.argv[1:] or DEFAULT_A
    results_dir = HERE / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    store = Store(ROOT / "data")
    trials_path = HERE / "trials.tsv"
    rows = []
    for label in labels:
        strat_name, params, cost = RUNS[label]
        cfg = TrialConfig(
            strategy=strat_name, params=params,
            start=date(2016, 1, 1), end=date(2024, 12, 31), cost=cost,
        )
        res = run(cfg, store, trials_path=trials_path)
        assert res.touches_oos is False, label
        nav_df = res.nav.rename("nav").reset_index().rename(columns={"index": "date"})
        nav_df.to_csv(results_dir / f"nav_{label}.csv", index=False, encoding="utf-8")
        res.trades.to_csv(results_dir / f"trades_{label}.csv", index=False, encoding="utf-8")
        row = {
            "label": label, "strategy": strat_name, "params": str(params),
            "cost": cost, "cagr": res.cagr, "sharpe": res.sharpe, "mdd": res.mdd,
            "turnover": res.turnover, "config_hash": res.config_hash,
            "touches_oos": res.touches_oos,
        }
        rows.append(row)
        print(
            f"{label}: CAGR {res.cagr*100:.2f}% Sharpe {res.sharpe:.3f} "
            f"MDD {res.mdd*100:.1f}% TO {res.turnover:.2f} hash={res.config_hash}",
            flush=True,
        )
    out = HERE / "verify_summary.tsv"
    new = pd.DataFrame(rows)
    if out.exists():
        old = pd.read_csv(out, sep="\t")
        new = pd.concat([old, new], ignore_index=True).drop_duplicates(
            subset=["label", "cost", "config_hash"], keep="last")
    new.to_csv(out, sep="\t", index=False, encoding="utf-8", float_format="%.6f")
    print("VERIFY DONE", labels, flush=True)


if __name__ == "__main__":
    main()
