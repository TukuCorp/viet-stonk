"""Phase 2: re-run the old strategies and the 2026-12-13 leads on data/honest, 2016-2024."""

import importlib.util
import json
import sys
import time
from datetime import date
from pathlib import Path

from vnq.market import panel_market_factory
from vnq.store import Store
from vnq.strategies import STRATEGIES
from vnq.trials import TrialConfig, run

LANES = {"qual": "qual_bab", "rev": "rev_midmom126_buf", "regime": "regime_tier_mom126", "combo": "combo_compmom_tier"}
CLASS_NAMES = {"regime_tier_mom126": "regime_gate_mom"}  # that lane renamed instances when it registered them


def leads() -> dict[str, dict]:
    """Register each lane's leading strategy; return its logged ssi parameters."""
    out = {}
    for lane, name in LANES.items():
        folder = Path(f"_vnstrat/strat-{lane}")
        spec = importlib.util.spec_from_file_location(f"lane_{lane}", folder / "strategies.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        classes = [c for c in vars(module).values() if isinstance(c, type) and getattr(c, "name", None) == CLASS_NAMES.get(name, name)]
        if not classes:
            print("no class for", name, [getattr(c, "name", None) for c in vars(module).values() if isinstance(c, type)])
            continue
        STRATEGIES[name] = classes[0]()
        STRATEGIES[name].name = name
        rows = [r.split("\t") for r in (folder / "trials.tsv").read_text("utf-8").splitlines()]
        head = rows[0]
        row = next(dict(zip(head, r, strict=True)) for r in rows[1:] if r[head.index("strategy")] == name and "ssi" in r)
        out[name] = json.loads(row["params_json"].strip('"').replace('""', '"'))
    return out


def main(only: list[str]) -> None:
    end = date(2024, 12, 31)
    store = Store(Path("data/honest"))
    factory = panel_market_factory(store, end)
    todo = {"c1_etf_trend": {}, "c2_mom_lowvol": {"top_n": 50, "n_hold": 20}, "c3_quality_value": {}, **leads()}
    for name, params in todo.items():
        if only and name not in only:
            continue
        start = time.time()
        try:
            r = run(TrialConfig(name, params, date(2016, 1, 1), end, "ssi"), store, market_factory=factory)
        except Exception as exc:  # one broken lane must not hide the others
            print(f"{name} FAILED {type(exc).__name__}: {exc}", flush=True)
            continue
        print(f"{name} cagr={r.cagr:.2%} sharpe={r.sharpe:.2f} mdd={r.mdd:.1%} turnover={r.turnover:.2f} [{time.time() - start:.0f}s]", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
