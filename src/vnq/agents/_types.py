"""P5 agent-layer shared types and critic adapters.

Frozen dataclasses carry every proposal, vote, macro brief, post-mortem and
ablation result between the agent modules. ``CriticModel`` is the protocol
every critic voter implements; ``DeterministicCritic`` is the pure rule-based
default (zero network) and ``ScriptedCritic`` replays fixed votes in tests.
No module here imports the store, sim, trials or strategies, so this file is
safe to load from any registration path.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Literal, Protocol, runtime_checkable

Verdict = Literal["approve", "reject", "abstain"]
Regime = Literal["risk_on", "neutral", "risk_off"]

_VERDICTS = ("approve", "reject", "abstain")
_REGIMES = ("risk_on", "neutral", "risk_off")


def _as_mapping_tuple(value: Mapping[str, Any] | None) -> dict[str, Any]:
    return dict(value or {})


@dataclass(frozen=True)
class FactorProposal:
    """A researcher proposal: one strategy configuration plus its evidence."""

    strategy: str = ""
    params: Mapping[str, Any] = field(default_factory=dict)
    hypothesis: str = ""
    rationale: str = ""
    evidence: Mapping[str, Any] = field(default_factory=dict)
    config_hash: str = ""
    rank: int = 0
    start: date | None = None
    end: date | None = None
    cost: str = "ssi"

    def __post_init__(self) -> None:
        object.__setattr__(self, "params", _as_mapping_tuple(self.params))
        object.__setattr__(self, "evidence", _as_mapping_tuple(self.evidence))


@dataclass(frozen=True)
class SeedRunSummary:
    """One config's trial result plus the batch-wide spread statistics.

    The spread fields (``cagr_min``/``cagr_median``/``cagr_max``,
    ``sharpe_std``, ``mdd_worst``) describe the whole multi-seed batch this
    summary came from and are identical on every record of the batch.
    ``sharpe_std`` is the sample standard deviation (ddof=1), 0.0 for a
    single-config batch. ``mdd_worst`` is the minimum (most negative) MDD.
    """

    strategy: str = ""
    params: Mapping[str, Any] = field(default_factory=dict)
    start: date | None = None
    end: date | None = None
    cost: str = "ssi"
    cagr: float = 0.0
    sharpe: float = 0.0
    mdd: float = 0.0
    turnover: float = 0.0
    config_hash: str = ""
    rank: int = 0
    cagr_min: float = 0.0
    cagr_median: float = 0.0
    cagr_max: float = 0.0
    sharpe_std: float = 0.0
    mdd_worst: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "params", _as_mapping_tuple(self.params))


@dataclass(frozen=True)
class MacroBrief:
    """Point-in-time macro/regime brief. ``realized_vol`` is annualized."""

    as_of: datetime | None = None
    regime: Regime = "neutral"
    trailing_return: float = 0.0
    realized_vol: float = 0.0
    lookback_days: int = 30
    news_count: int = 0
    filings_count: int = 0
    headlines: tuple[str, ...] = ()
    filing_tickers: tuple[str, ...] = ()
    summary: str = ""

    def __post_init__(self) -> None:
        if self.regime not in _REGIMES:
            raise ValueError(f"regime must be one of {_REGIMES}, got {self.regime!r}")
        object.__setattr__(self, "headlines", tuple(self.headlines or ()))
        object.__setattr__(self, "filing_tickers", tuple(self.filing_tickers or ()))


@dataclass(frozen=True)
class CriticVote:
    """One sealed critic vote on a proposal."""

    voter: str = ""
    verdict: Verdict = "abstain"
    confidence: float = 0.5
    reasons: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.verdict not in _VERDICTS:
            raise ValueError(f"verdict must be one of {_VERDICTS}, got {self.verdict!r}")
        if not 0.0 <= float(self.confidence) <= 1.0:
            raise ValueError(f"confidence must be in [0, 1], got {self.confidence!r}")
        object.__setattr__(self, "confidence", float(self.confidence))
        object.__setattr__(self, "reasons", tuple(str(r) for r in (self.reasons or ())))


@dataclass(frozen=True)
class PanelDecision:
    """Aggregate of one critic-panel round.

    ``agreement_rate`` is the fraction of voters matching the majority
    (plurality) verdict. ``rolling_agreement_rate`` is the cumulative mean
    agreement across every decision recorded for the panel (in memory plus
    any prior ``critic_log.jsonl`` rows); ``martingale_alert`` is True when
    that rolling rate exceeds 0.90 over at least 5 decisions (Open Question
    #5: many critics sharing one opinion are in effect one critic).
    """

    proposal: FactorProposal | None = None
    votes: tuple[CriticVote, ...] = ()
    consensus: bool = False
    majority_verdict: str = "abstain"
    agreement_rate: float = 0.0
    rolling_agreement_rate: float = 0.0
    martingale_alert: bool = False
    high_confidence_reject_veto: bool = False
    n_decisions: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "votes", tuple(self.votes or ()))
        if not 0.0 <= float(self.agreement_rate) <= 1.0:
            raise ValueError(f"agreement_rate must be in [0, 1], got {self.agreement_rate!r}")
        rate = float(self.rolling_agreement_rate)
        if not 0.0 <= rate <= 1.0:
            raise ValueError(f"rolling_agreement_rate must be in [0, 1], got {rate!r}")
        object.__setattr__(self, "agreement_rate", float(self.agreement_rate))
        object.__setattr__(self, "rolling_agreement_rate", rate)


@dataclass(frozen=True)
class PostMortemReport:
    """Structured monthly post-mortem over one strategy NAV vs benchmark.

    Drawdowns follow the simulator convention: ``dd_depth`` is negative
    (trough/peak - 1), so ``mdd``/``max_drawdown`` alias it directly.
    ``cost_drag`` is total trade cost over mean NAV (both in NAV currency).
    """

    strategy: str = ""
    period_label: str = ""
    period_start: date | None = None
    period_end: date | None = None
    total_return: float = 0.0
    benchmark_return: float = 0.0
    active_return: float = 0.0
    tracking_error: float = 0.0
    volatility: float = 0.0
    sharpe: float = 0.0
    cagr: float = 0.0
    benchmark_cagr: float = 0.0
    dd_start: date | None = None
    dd_trough: date | None = None
    dd_depth: float = 0.0
    turnover: float = 0.0
    total_cost: float = 0.0
    cost_drag: float = 0.0
    n_trades: int = 0
    action_items: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not -1.0 <= float(self.dd_depth) <= 0.0:
            raise ValueError(f"dd_depth must be in [-1, 0], got {self.dd_depth!r}")
        object.__setattr__(self, "dd_depth", float(self.dd_depth))
        object.__setattr__(self, "action_items", tuple(str(a) for a in (self.action_items or ())))

    @property
    def mdd(self) -> float:
        return float(self.dd_depth)

    @property
    def max_drawdown(self) -> float:
        return float(self.dd_depth)


@dataclass(frozen=True)
class AblationResult:
    """Baseline vs agent-overlay ablation over one primary IS window.

    All deltas are overlay minus baseline (so a positive ``delta_mdd`` means
    the overlay's drawdown was shallower). The ``*_spread`` fields are
    max-min spreads of the per-window deltas across every window run
    (0.0 when only the primary window ran).
    """

    baseline_strategy: str = ""
    overlay_strategy: str = ""
    start: date | None = None
    end: date | None = None
    cost: str = "ssi"
    baseline_cagr: float = 0.0
    overlay_cagr: float = 0.0
    delta_cagr: float = 0.0
    baseline_sharpe: float = 0.0
    overlay_sharpe: float = 0.0
    delta_sharpe: float = 0.0
    baseline_mdd: float = 0.0
    overlay_mdd: float = 0.0
    delta_mdd: float = 0.0
    baseline_turnover: float = 0.0
    overlay_turnover: float = 0.0
    delta_turnover: float = 0.0
    baseline_config_hash: str = ""
    overlay_config_hash: str = ""
    n_windows: int = 1
    delta_cagr_spread: float = 0.0
    delta_sharpe_spread: float = 0.0
    delta_mdd_spread: float = 0.0


@runtime_checkable
class CriticModel(Protocol):
    """A sealed critic voter: sees proposal + macro + evidence, casts one vote."""

    def vote(
        self, proposal: FactorProposal, macro: MacroBrief, evidence: Mapping[str, Any]
    ) -> CriticVote:
        ...


def _metric(
    name: str, evidence: Mapping[str, Any], proposal: FactorProposal
) -> float | None:
    source: Mapping[str, Any] = evidence if name in evidence else proposal.evidence
    value = source.get(name)
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if number == number and abs(number) != float("inf") else None


class DeterministicCritic:
    """Pure rule-based voter (zero network) over Sharpe/MDD/turnover/regime.

    Rules, in order: missing Sharpe evidence abstains; a deep drawdown
    (MDD <= -0.35), negative Sharpe, or extreme turnover (> 3.0) rejects;
    Sharpe >= 0.5 with MDD > -0.25 and turnover <= 2.0 approves. Anything in
    between abstains. A risk-off regime downgrades an otherwise-approving
    vote whose MDD is worse than -0.20 to an abstention.
    """

    def __init__(self, voter: str = "deterministic"):
        self.voter = str(voter)

    def vote(
        self, proposal: FactorProposal, macro: MacroBrief, evidence: Mapping[str, Any]
    ) -> CriticVote:
        evidence = dict(evidence or {})
        sharpe = _metric("sharpe", evidence, proposal)
        mdd = _metric("mdd", evidence, proposal)
        turnover = _metric("turnover", evidence, proposal)
        cagr = _metric("cagr", evidence, proposal)
        if sharpe is None:
            return CriticVote(
                voter=self.voter,
                verdict="abstain",
                confidence=0.5,
                reasons=("no sharpe evidence supplied; abstaining",),
            )
        reasons: list[str] = []
        if sharpe is not None:
            reasons.append(f"sharpe={sharpe:.2f}")
        if mdd is not None:
            reasons.append(f"mdd={mdd:.2f}")
        if turnover is not None:
            reasons.append(f"turnover={turnover:.2f}")
        if cagr is not None:
            reasons.append(f"cagr={cagr:.2f}")

        if (mdd is not None and mdd <= -0.35) or sharpe < 0.0 or (
            turnover is not None and turnover > 3.0
        ):
            hard = float(min(0.95, 0.65 + max(0.0, -sharpe) * 0.1))
            return CriticVote(
                voter=self.voter,
                verdict="reject",
                confidence=hard,
                reasons=tuple(reasons + ["breaches a hard risk threshold"]),
            )

        approves = (
            sharpe >= 0.5
            and (mdd is None or mdd > -0.25)
            and (turnover is None or turnover <= 2.0)
        )
        if approves:
            if macro.regime == "risk_off" and mdd is not None and mdd <= -0.20:
                return CriticVote(
                    voter=self.voter,
                    verdict="abstain",
                    confidence=0.55,
                    reasons=tuple(reasons + ["risk-off regime with drawdown worse than -0.20"]),
                )
            confidence = float(min(0.90, 0.55 + 0.25 * sharpe))
            return CriticVote(
                voter=self.voter,
                verdict="approve",
                confidence=confidence,
                reasons=tuple(reasons + ["meets sharpe/drawdown/turnover thresholds"]),
            )
        return CriticVote(
            voter=self.voter,
            verdict="abstain",
            confidence=0.5,
            reasons=tuple(reasons + ["evidence is mixed; abstaining"]),
        )


class ScriptedCritic:
    """Deterministic test voter.

    Either repeats one fixed verdict, or replays a predetermined sequence
    of votes (``CriticVote`` objects or verdict strings) in order. An
    exhausted sequence raises ``RuntimeError`` so under-scripted tests fail
    loudly instead of silently repeating a vote.
    """

    def __init__(
        self,
        voter: str = "scripted",
        *,
        verdict: Verdict = "approve",
        confidence: float = 0.9,
        reasons: Sequence[str] = ("scripted vote",),
        votes: Sequence[CriticVote | str] | None = None,
    ):
        self.voter = str(voter)
        self._fixed = CriticVote(
            voter=self.voter,
            verdict=verdict,
            confidence=float(confidence),
            reasons=tuple(reasons),
        )
        self._had_script = votes is not None
        self._queue: list[CriticVote] = []
        for item in votes or ():
            if isinstance(item, CriticVote):
                self._queue.append(item)
            else:
                self._queue.append(
                    CriticVote(
                        voter=self.voter,
                        verdict=item,  # type: ignore[arg-type]
                        confidence=float(confidence),
                        reasons=tuple(reasons),
                    )
                )

    def vote(
        self, proposal: FactorProposal, macro: MacroBrief, evidence: Mapping[str, Any]
    ) -> CriticVote:
        if self._queue:
            return self._queue.pop(0)
        if not self._had_script:
            return self._fixed
        raise RuntimeError(f"ScriptedCritic {self.voter!r} exhausted its scripted votes")
