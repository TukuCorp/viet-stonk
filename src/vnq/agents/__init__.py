"""vnq.agents: the P5 agent layer (researcher, macro, critics, post-mortem).

Agents propose and argue; deterministic code in ``vnq.trials``/``vnq.market``
still runs every backtest and every point-in-time read. LLM-style critics sit
behind the ``CriticModel`` protocol so tests run entirely offline against
``DeterministicCritic``/``ScriptedCritic``.
"""

from vnq.agents._types import (
    AblationResult,
    CriticModel,
    CriticVote,
    DeterministicCritic,
    FactorProposal,
    MacroBrief,
    PanelDecision,
    PostMortemReport,
    ScriptedCritic,
    SeedRunSummary,
)
from vnq.agents.c3_quality_value import C3QualityValue
from vnq.agents.c4_ablation import run_c4_ablation
from vnq.agents.critic import CriticPanel
from vnq.agents.macro import build_macro_brief
from vnq.agents.postmortem import format_postmortem_md, generate_postmortem
from vnq.agents.researcher import propose_candidates, run_multi_seed

__all__ = [
    "AblationResult",
    "C3QualityValue",
    "CriticModel",
    "CriticPanel",
    "CriticVote",
    "DeterministicCritic",
    "FactorProposal",
    "MacroBrief",
    "PanelDecision",
    "PostMortemReport",
    "ScriptedCritic",
    "SeedRunSummary",
    "build_macro_brief",
    "format_postmortem_md",
    "generate_postmortem",
    "propose_candidates",
    "run_c4_ablation",
    "run_multi_seed",
]
