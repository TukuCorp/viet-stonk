"""Critic panel: sealed votes, strict-majority consensus, martingale tracking.

Each voter sees the same proposal/macro/evidence and votes independently.
Consensus requires a strict majority of *all* voters approving AND no
high-confidence (>= 0.8) reject veto. Every decision is appended to an
append-only JSONL log when ``log_path`` is given; the JSONL history seeds
the rolling agreement rate, so ``martingale_alert`` (rolling agreement
> 0.90 over >= 5 decisions, Open Question #5) survives panel restarts.
"""

import json
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from vnq.agents._types import (
    CriticModel,
    CriticVote,
    FactorProposal,
    MacroBrief,
    PanelDecision,
)

VETO_CONFIDENCE = 0.8
MARTINGALE_THRESHOLD = 0.90
MARTINGALE_MIN_DECISIONS = 5
_VERDICT_PRIORITY = ("approve", "reject", "abstain")


def _load_agreement_history(log_path: Path | None) -> list[float]:
    if log_path is None or not log_path.is_file():
        return []
    rates: list[float] = []
    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            record = json.loads(line)
            rates.append(float(record["agreement_rate"]))
        except (ValueError, TypeError, KeyError):
            continue
    return rates


class CriticPanel:
    """A sealed-vote critic panel with append-only JSONL decision logging."""

    def __init__(
        self, voters: Sequence[CriticModel], log_path: Path | None = None
    ):
        voters = list(voters)
        if not voters:
            raise ValueError("CriticPanel requires at least one voter")
        self.voters = voters
        self.log_path = Path(log_path) if log_path is not None else None
        self._history: list[float] = _load_agreement_history(self.log_path)
        self.decisions: list[PanelDecision] = []

    # -- internals ---------------------------------------------------------

    def _append_log(self, decision: PanelDecision) -> None:
        if self.log_path is None:
            return
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "strategy": decision.proposal.strategy if decision.proposal else "",
            "config_hash": decision.proposal.config_hash if decision.proposal else "",
            "consensus": decision.consensus,
            "majority_verdict": decision.majority_verdict,
            "agreement_rate": decision.agreement_rate,
            "rolling_agreement_rate": decision.rolling_agreement_rate,
            "martingale_alert": decision.martingale_alert,
            "high_confidence_reject_veto": decision.high_confidence_reject_veto,
            "n_decisions": decision.n_decisions,
            "votes": [
                {
                    "voter": vote.voter,
                    "verdict": vote.verdict,
                    "confidence": vote.confidence,
                    "reasons": list(vote.reasons),
                }
                for vote in decision.votes
            ],
        }
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    # -- public API --------------------------------------------------------

    def decide(
        self,
        proposal: FactorProposal,
        macro: MacroBrief,
        evidence: Mapping[str, Any] | None = None,
    ) -> PanelDecision:
        """Collect sealed votes and return (and log) the panel decision."""
        evidence = dict(evidence or {})
        votes: tuple[CriticVote, ...] = tuple(
            voter.vote(proposal, macro, evidence) for voter in self.voters
        )
        counts = {verdict: 0 for verdict in _VERDICT_PRIORITY}
        for vote in votes:
            counts[vote.verdict] = counts.get(vote.verdict, 0) + 1
        top = max(counts.values()) if counts else 0
        winners = [v for v in _VERDICT_PRIORITY if counts.get(v, 0) == top]
        majority_verdict = winners[0] if len(winners) == 1 else "abstain"
        agreement_rate = float(top / len(votes)) if votes else 0.0
        veto = any(v.verdict == "reject" and v.confidence >= VETO_CONFIDENCE for v in votes)
        consensus = counts.get("approve", 0) * 2 > len(votes) and not veto

        self._history.append(agreement_rate)
        rolling = float(sum(self._history) / len(self._history)) if self._history else 0.0
        alert = len(self._history) >= MARTINGALE_MIN_DECISIONS and rolling > MARTINGALE_THRESHOLD

        decision = PanelDecision(
            proposal=proposal,
            votes=votes,
            consensus=bool(consensus),
            majority_verdict=majority_verdict,
            agreement_rate=agreement_rate,
            rolling_agreement_rate=rolling,
            martingale_alert=bool(alert),
            high_confidence_reject_veto=bool(veto),
            n_decisions=len(self._history),
        )
        self.decisions.append(decision)
        self._append_log(decision)
        return decision

    # Aliases: callers (and harnesses) use several natural names for this step.
    def vote(
        self,
        proposal: FactorProposal,
        macro: MacroBrief,
        evidence: Mapping[str, Any] | None = None,
    ) -> PanelDecision:
        return self.decide(proposal, macro, evidence)

    def evaluate(
        self,
        proposal: FactorProposal,
        macro: MacroBrief,
        evidence: Mapping[str, Any] | None = None,
    ) -> PanelDecision:
        return self.decide(proposal, macro, evidence)
