"""Synthetic counterexamples for testing social-affiliation evidence.

All labels are stipulated scenario conditions, not empirical ground truth.
The runner exposes where a simple association screen agrees or conflicts
with independently specified persistent-affiliation conditions.
"""

from __future__ import annotations

from dataclasses import dataclass

from social_affiliation_experiments import (
    AffiliationAssessment,
    AffiliationExperiment,
    PairEvidence,
    RecurrentAssociationPolicy,
)


@dataclass(frozen=True)
class SyntheticPairScenario:
    scenario_id: str
    description: str
    association_by_opportunity: tuple[bool, ...]
    context_signals: tuple[str, ...]
    kinship: bool
    persistent_affiliation_expected: bool
    expected_lesson: str


@dataclass(frozen=True)
class SyntheticScenarioResult:
    scenario: SyntheticPairScenario
    evidence: PairEvidence
    assessment: AffiliationAssessment
    agrees_with_stipulated_affiliation: bool


def counterexample_scenarios() -> tuple[SyntheticPairScenario, ...]:
    """Return deterministic scenarios chosen to challenge association-only inference."""
    return (
        SyntheticPairScenario(
            "frequent-incidental-association",
            "Repeated co-presence caused by shared routine, without cooperation or enduring affiliation.",
            (True, True, True, True, True),
            ("shared-routine", "no-cooperation"),
            False,
            False,
            "High association alone can produce a candidate where persistent affiliation is stipulated absent.",
        ),
        SyntheticPairScenario(
            "rare-cooperation",
            "Infrequent encounters with consequential reciprocal aid and a persistent tie.",
            (True, False),
            ("reciprocal-cooperation", "mutual-aid"),
            False,
            True,
            "Low encounter frequency can hide a meaningful non-kin relationship.",
        ),
        SyntheticPairScenario(
            "kinship-without-affiliation",
            "Close kin encounter often but do not maintain a persistent social affiliation.",
            (True, True, False, True),
            ("kinship", "limited-affiliation"),
            True,
            False,
            "Kinship must not be treated as sufficient evidence of affiliation.",
        ),
        SyntheticPairScenario(
            "strong-nonkin-relationship",
            "Non-kin repeatedly associate and provide care or cooperation.",
            (True, True, True, False),
            ("reciprocal-cooperation", "care", "mutual-aid"),
            False,
            True,
            "A meaningful relationship need not be based on kinship.",
        ),
        SyntheticPairScenario(
            "fission-fusion-party-switching",
            "A persistent community tie spans changing temporary parties; these two members share a party only intermittently.",
            (True, False, False, True, False),
            ("persistent-community", "changing-parties"),
            False,
            True,
            "Party co-participation and persistent community affiliation are different levels.",
        ),
        SyntheticPairScenario(
            "sparse-social-tie",
            "A low-density social system contains one occasional tie and substantial time alone.",
            (True, False, False, False, False),
            ("sparse-network", "time-alone"),
            False,
            True,
            "A sparse network can contain a meaningful tie without requiring a cohesive group.",
        ),
    )


def run_counterexample_scenarios(
    policy: RecurrentAssociationPolicy | None = None,
) -> tuple[SyntheticScenarioResult, ...]:
    """Assess each stipulated scenario without changing any group membership."""
    selected_policy = policy or RecurrentAssociationPolicy(
        minimum_opportunities=3, candidate_threshold=0.6
    )
    results = []
    for scenario in counterexample_scenarios():
        experiment = AffiliationExperiment()
        for tick, associated in enumerate(scenario.association_by_opportunity):
            experiment.record_opportunity("individual-a", "individual-b", tick)
            experiment.record_association(
                "individual-a", "individual-b", tick, associated
            )
        evidence = experiment.evidence()[0]
        assessment = selected_policy.assess(evidence)
        results.append(
            SyntheticScenarioResult(
                scenario,
                evidence,
                assessment,
                assessment.candidate == scenario.persistent_affiliation_expected,
            )
        )
    return tuple(results)
