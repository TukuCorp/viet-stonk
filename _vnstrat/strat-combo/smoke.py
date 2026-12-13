import sys, time
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vnq.store import Store
from vnq.strategies import STRATEGIES
from vnq.trials import TrialConfig, run
from strategies import ComboCompositeTier, ComboCoreSatDyn, ComboFunnelMom

objs = {
    "combo_funnel_mom126_nosplit_dd50": (ComboFunnelMom(), {"score": "mom126", "n_hold": 10, "top_n": 50, "weighting": "equal", "max_weight": 0.20, "min_hist": 100, "nosplit": True, "dd_min": 0.5}),
    "combo_compmom_tier": (ComboCompositeTier(), {"score": "compmom", "n_hold": 12, "top_n": 50, "weighting": "equal", "max_weight": 0.20, "min_hist": 100, "regime": "tier100_50"}),
    "combo_coresat_dyn_nosplit": (ComboCoreSatDyn(), {"core": {"score": "mom126", "n_hold": 20, "top_n": 50, "req_ma": 200, "nosplit": True, "weighting": "equal", "max_weight": 0.20, "min_hist": 100}, "sat": {"score": "mom126", "n_hold": 8, "top_n": 50, "nosplit": True, "weighting": "equal", "max_weight": 0.20, "min_hist": 100}, "max_weight": 0.20}),
}
for name, (obj, params) in objs.items():
    obj.name = name
    STRATEGIES[name] = obj
    t0 = time.time()
    res = run(TrialConfig(strategy=name, params=params, start=date(2016, 1, 1), end=date(2016, 12, 31), cost="ssi"),
              Store(ROOT / "data"), trials_path=Path(__file__).parent / "smoke_trials.tsv")
    print(f"{name} 2016 smoke cagr={res.cagr:.4f} sharpe={res.sharpe:.3f} mdd={res.mdd:.4f} to={res.turnover:.2f} trades={len(res.trades)} ({time.time()-t0:.0f}s)", flush=True)
