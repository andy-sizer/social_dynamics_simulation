"""Canonical social model owners and legacy facade identity tests."""

# ruff: noqa: I001

import social_groups as legacy_groups
import social_relationship_episodes as legacy_relationships
import social_interaction_evidence as legacy_interactions
import social_observation_evidence as legacy_observations
from social_dynamics_simulation.social.groups import model as canonical_groups
from social_dynamics_simulation.social.relationships import (
    episodes as canonical_relationships,
)
from social_dynamics_simulation.social.evidence import (
    interaction as canonical_interactions,
    observation as canonical_observations,
)


def test_legacy_group_facade_reexports_canonical_objects():
    for name in (
        "SocialGroup",
        "GroupMembership",
        "Party",
        "PartyMembership",
        "RegistryEvent",
        "GroupRegistry",
    ):
        assert getattr(legacy_groups, name) is getattr(canonical_groups, name)


def test_legacy_relationship_facade_reexports_canonical_objects():
    for name in (
        "RelationshipEpisode",
        "RelationshipEvent",
        "RelationshipEpisodeLedger",
    ):
        assert getattr(legacy_relationships, name) is getattr(
            canonical_relationships, name
        )


def test_legacy_interaction_evidence_facade_reexports_canonical_objects():
    for name in (
        "ObservationWindow",
        "InteractionEvent",
        "InteractionCount",
        "SocialInteractionEvidence",
    ):
        assert getattr(legacy_interactions, name) is getattr(
            canonical_interactions, name
        )


def test_legacy_observation_evidence_facade_reexports_canonical_objects():
    for name in (
        "ObservationReport",
        "ObservationConflict",
        "ReplicateSummary",
        "ObservationEvidenceLedger",
    ):
        assert getattr(legacy_observations, name) is getattr(
            canonical_observations, name
        )


def test_legacy_group_diagnostics_facade_reexports_canonical_objects():
    import social_group_diagnostics as legacy
    from social_dynamics_simulation.social.groups import diagnostics as canonical

    for name in (
        "group_size_series",
        "party_members_at",
        "party_affiliation_profile",
        "membership_durations",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_group_scenarios_facade_reexports_canonical_objects():
    import social_group_scenarios as legacy
    from social_dynamics_simulation.social.groups import scenarios as canonical

    for name in (
        "GroupPlan",
        "PartyPlan",
        "ScenarioPlan",
        "scenario_catalogue",
        "build_scenario",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_group_schedule_diagnostics_facade_reexports_canonical_objects():
    import social_group_schedule_diagnostics as legacy
    from social_dynamics_simulation.social.groups import (
        schedule_diagnostics as canonical,
    )

    for name in (
        "RosterTurnover",
        "party_size_series",
        "individual_party_presence",
        "party_roster_turnover",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_affiliation_experiment_facade_reexports_canonical_objects():
    import social_affiliation_experiments as legacy
    from social_dynamics_simulation.social.interactions import affiliation as canonical

    for name in (
        "EncounterOpportunity",
        "AssociationObservation",
        "PairEvidence",
        "AffiliationAssessment",
        "ExplicitMembershipBaseline",
        "RecurrentAssociationPolicy",
        "AffiliationExperiment",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_affiliation_scenario_facade_reexports_canonical_objects():
    import social_affiliation_scenarios as legacy
    from social_dynamics_simulation.social.interactions import (
        affiliation_scenarios as canonical,
    )

    for name in (
        "SyntheticPairScenario",
        "SyntheticScenarioResult",
        "counterexample_scenarios",
        "run_counterexample_scenarios",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_collective_action_h0_facade_reexports_canonical_objects():
    import collective_action_h0 as legacy
    from social_dynamics_simulation.social.collective_action import h0 as canonical

    for name in (
        "H0Scenario",
        "H0Ledger",
        "H0Summary",
        "build_h0_ledger",
        "summarise_h0",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)
