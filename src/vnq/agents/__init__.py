"""vnq.agents: macro brief, in-sample research runs, and one question to a language model (vnq.agents.ask).

Deterministic code in ``vnq.trials`` and ``vnq.market`` runs every backtest and every point-in-time read.
"""

from vnq.agents._types import MacroBrief, SeedRunSummary
from vnq.agents.macro import build_macro_brief
from vnq.agents.researcher import run_multi_seed

__all__ = ["MacroBrief", "SeedRunSummary", "build_macro_brief", "run_multi_seed"]
