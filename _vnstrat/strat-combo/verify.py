"""Stage 2 exact verification via vnq.trials.run() (2016-2024 IS only).

Registers the three strat-combo candidates into vnq.strategies.STRATEGIES
in-process, runs each on cost="ssi", then cost="tcbs"/"retail" on the best.
Skips configs whose config_hash already exists in the local trials.tsv with
saved nav/trades artifacts. Usage: python verify.py [substr ...] [--no-costs]
"""
import csv
import hashlib
import json
import os
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from vnq.store import Store  # noqa: E402
from vnq.strategies import STRATEGIES  # noqa: E402
from vnq.trials import TrialConfig, run  # noqa: E402
from strategies import ComboCompositeTier, ComboCoreSatDyn, ComboFunnelMom  # noqa: E402

HERE = Path(__file__).resolve().parent
TRIALS = HERE / os.environ.get("COMBO_TRIALS_NAME", "trials.tsv")
START, END = date(2016, 1, 1), date(2024, 12, 31)

FUNNEL_PARAMS = {"score": "mom126", "n_hold": 10, "top_n": 50, "weighting": "equal",
                 "max_weight": 0.20, "min_hist": 100, "nosplit": True, "dd_min": 0.5}
COMP_PARAMS = {"score": "compmom", "n_hold": 12, "top_n": 50, "weighting": "equal",
               "max_weight": 0.20, "min_hist": 100, "regime": "tier100_50"}
CORESAT_PARAMS = {
    "core": {"score": "mom126", "n_hold": 20, "top_n": 50, "req_ma": 200,
             "nosplit": True, "weighting": "equal", "max_weight": 0.20, "min_hist": 100},
    "sat": {"score": "mom126", "n_hold": 8, "top_n": 50, "nosplit": True,
            "weighting": "equal", "max_weight": 0.20, "min_hist": 100},
    "max_weight": 0.20,
}


def _reg(name, obj):
    obj.name = name
    STRATEGIES[name] = obj
    return obj


CANDIDATES = {
    "combo_funnel_mom126_nosplit_dd50": (_reg("combo_funnel_mom126_nosplit_dd50", ComboFunnelMom()), FUNNEL_PARAMS),
    "combo_compmom_tier": (_reg("combo_compmom_tier", ComboCompositeTier()), COMP_PARAMS),
    "combo_coresat_dyn_nosplit": (_reg("combo_coresat_dyn_nosplit", ComboCoreSatDyn()), CORESAT_PARAMS),
}


def _params_json(params):
    return json.dumps(dict(params or {}), sort_keys=True, separators=(",", ":"), default=str)


def config_hash(strategy, params, cost):
    payload = json.dumps(
        {"strategy": strategy, "params_json": _params_json(params),
         "start": START.isoformat(), "end": END.isoformat(), "cost": cost},
        sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def existing_hashes():
    if not TRIALS.is_file() or TRIALS.stat().st_size == 0:
        return {}
    with TRIALS.open(encoding="utf-8") as fh:
        return {r["config_hash"]: r for r in csv.DictReader(fh, delimiter="\t")}


def run_one(name, params, cost):
    h = config_hash(name, params, cost)
    nav_path = HERE / f"nav_{name}_{cost}.csv"
    trades_path = HERE / f"trades_{name}_{cost}.csv"
    prev = existing_hashes().get(h)
    if prev is not None and nav_path.is_file() and trades_path.is_file():
        print(f"SKIP {name} cost={cost} hash={h} cagr={float(prev['cagr']):.4f}", flush=True)
        return dict(strategy=name, cost=cost, config_hash=h, cagr=float(prev["cagr"]),
                    sharpe=float(prev["sharpe"]), mdd=float(prev["mdd"]), turnover=float(prev["turnover"]))
    t0 = time.time()
    cfg = TrialConfig(strategy=name, params=params, start=START, end=END, cost=cost)
    res = run(cfg, Store(ROOT / "data"), trials_path=TRIALS)
    assert res.config_hash == h, (res.config_hash, h)
    assert res.touches_oos is False
    res.nav.rename_axis("date").to_csv(nav_path, encoding="utf-8")
    res.trades.to_csv(trades_path, index=False, encoding="utf-8")
    print(f"RUN {name} cost={cost} hash={h} cagr={res.cagr:.4f} sharpe={res.sharpe:.3f} "
          f"mdd={res.mdd:.4f} turnover={res.turnover:.3f} ({time.time()-t0:.0f}s) trades={len(res.trades)}", flush=True)
    return dict(strategy=name, cost=cost, config_hash=h, cagr=res.cagr, sharpe=res.sharpe,
                mdd=res.mdd, turnover=res.turnover)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    no_costs = "--no-costs" in sys.argv
    names = list(CANDIDATES)
    if args:
        names = [n for n in names if any(a in n for a in args)]
    results = []
    for n in names:
        _obj, params = CANDIDATES[n]
        results.append(run_one(n, params, "ssi"))
    if not no_costs and results:
        best = max(results, key=lambda r: r["cagr"])
        for cost in ("tcbs", "retail"):
            _obj, params = CANDIDATES[best["strategy"]]
            results.append(run_one(best["strategy"], params, cost))
    summary = HERE / os.environ.get("COMBO_SUMMARY", "verify_summary.json")
    summary.write_text(json.dumps(results, indent=1), encoding="utf-8")
    print(f"wrote {summary.name}", len(results), "rows", flush=True)


if __name__ == "__main__":
    main()
