"""Experimental evidence ledger and replaceable affiliation policies.

This module deliberately stops before changing persistent group membership.
Encounter opportunity and observed association are recorded separately.
Policy scores are hypotheses for comparison, not validated social facts.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

Pair = tuple[str, str]


def _pair(first: str, second: str) -> Pair:
    for value in (first, second):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("individual IDs must be non-empty strings")
    if first == second:
        raise ValueError("dyadic events require two distinct individuals")
    return tuple(sorted((first, second)))  # type: ignore[return-value]


def _tick(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("tick must be a non-negative integer")
    return value


@dataclass(frozen=True)
class EncounterOpportunity:
    pair: Pair
    tick: int


@dataclass(frozen=True)
class AssociationObservation:
    pair: Pair
    tick: int
    associated: bool


@dataclass(frozen=True)
class PairEvidence:
    pair: Pair
    opportunity_count: int
    association_count: int
    association_rate: float


@dataclass(frozen=True)
class AffiliationAssessment:
    pair: Pair
    score: float
    candidate: bool
    rationale: str


class AffiliationPolicy(Protocol):
    """Replaceable policy interface; policies assess dyads, not group identity."""
    name: str

    def assess(self, evidence: PairEvidence) -> AffiliationAssessment:
        ...


class ExplicitMembershipBaseline:
    """H0: no inferred affiliation; explicit registry membership remains source."""
    name = "H0-explicit-membership"

    def assess(self, evidence: PairEvidence) -> AffiliationAssessment:
        return AffiliationAssessment(
            evidence.pair, 0.0, False,
            "No affiliation inference; use explicit membership records.",
        )


class RecurrentAssociationPolicy:
    """H1 screening candidate using association conditional on opportunity.

    This deliberately simple ratio is a probe, not a calibrated probability.
    It does not account for sampling bias, directionality, time decay, or
    alternative forms of interaction.
    """
    name = "H1-recurrent-association"

    def __init__(self, *, minimum_opportunities: int = 3,
                 candidate_threshold: float = 0.6) -> None:
        if (isinstance(minimum_opportunities, bool)
                or not isinstance(minimum_opportunities, int)
                or minimum_opportunities < 1):
            raise ValueError("minimum_opportunities must be a positive integer")
        if (isinstance(candidate_threshold, bool)
                or not isinstance(candidate_threshold, (int, float))
                or not 0.0 <= candidate_threshold <= 1.0):
            raise ValueError("candidate_threshold must be between 0 and 1")
        self.minimum_opportunities = minimum_opportunities
        self.candidate_threshold = float(candidate_threshold)

    def assess(self, evidence: PairEvidence) -> AffiliationAssessment:
        eligible = evidence.opportunity_count >= self.minimum_opportunities
        candidate = eligible and evidence.association_rate >= self.candidate_threshold
        rationale = (
            "Threshold met; candidate dyadic evidence only, not group membership."
            if candidate else
            "Insufficient opportunity or association rate below screening threshold."
        )
        return AffiliationAssessment(
            evidence.pair, evidence.association_rate if eligible else 0.0,
            candidate, rationale,
        )


class AffiliationExperiment:
    """Deterministic event ledger for comparing replaceable dyadic policies."""

    def __init__(self) -> None:
        self._opportunities: list[EncounterOpportunity] = []
        self._observations: list[AssociationObservation] = []

    @property
    def opportunities(self) -> tuple[EncounterOpportunity, ...]:
        return tuple(self._opportunities)

    @property
    def observations(self) -> tuple[AssociationObservation, ...]:
        return tuple(self._observations)

    def record_opportunity(self, first: str, second: str, tick: int) -> None:
        pair = _pair(first, second)
        tick = _tick(tick)
        if any(item.pair == pair and item.tick == tick for item in self._opportunities):
            raise ValueError("duplicate opportunity for this pair and tick")
        self._opportunities.append(EncounterOpportunity(pair, tick))

    def record_association(self, first: str, second: str, tick: int,
                           associated: bool = True) -> None:
        if not isinstance(associated, bool):
            raise ValueError("associated must be a boolean")
        pair = _pair(first, second)
        tick = _tick(tick)
        if not any(item.pair == pair and item.tick == tick
                   for item in self._opportunities):
            raise ValueError("association observation requires a matching opportunity")
        if any(item.pair == pair and item.tick == tick for item in self._observations):
            raise ValueError("only one association observation is allowed per opportunity")
        self._observations.append(AssociationObservation(pair, tick, associated))

    def evidence(self) -> tuple[PairEvidence, ...]:
        pairs = sorted({item.pair for item in self._opportunities})
        result = []
        for pair in pairs:
            opportunities = [item for item in self._opportunities if item.pair == pair]
            observed = [item for item in self._observations if item.pair == pair]
            count = sum(item.associated for item in observed)
            result.append(PairEvidence(
                pair, len(opportunities), count, count / len(opportunities),
            ))
        return tuple(result)

    def compare(self, policies: tuple[AffiliationPolicy, ...]
                ) -> tuple[tuple[str, tuple[AffiliationAssessment, ...]], ...]:
        evidence = self.evidence()
        return tuple(
            (policy.name, tuple(policy.assess(item) for item in evidence))
            for policy in policies
        )
