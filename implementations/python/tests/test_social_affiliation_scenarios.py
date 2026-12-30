import pytest

from social_dynamics_simulation.social.interactions.affiliation import (
    RecurrentAssociationPolicy,
)
from social_dynamics_simulation.social.interactions.affiliation_scenarios import (
    counterexample_scenarios,
    run_counterexample_scenarios,
)


def test_scenario_catalog_contains_six_distinct_counterexamples():
    scenarios = counterexample_scenarios()
    assert len(scenarios) == 6
    assert len({item.scenario_id for item in scenarios}) == 6


def test_scenarios_include_kin_and_nonkin_cases():
    scenarios = counterexample_scenarios()
    assert any(item.kinship for item in scenarios)
    assert any(not item.kinship for item in scenarios)


def test_scenarios_include_association_cooperation_and_sparse_contexts():
    signals = {
        signal for item in counterexample_scenarios() for signal in item.context_signals
    }
    assert "no-cooperation" in signals
    assert "reciprocal-cooperation" in signals
    assert "sparse-network" in signals
    assert "changing-parties" in signals


def test_runner_returns_one_result_per_scenario_in_stable_order():
    results = run_counterexample_scenarios()
    assert [item.scenario.scenario_id for item in results] == [
        item.scenario_id for item in counterexample_scenarios()
    ]


def test_frequent_incidental_association_is_false_positive_for_h1():
    result = run_counterexample_scenarios()[0]
    assert result.evidence.association_rate == 1.0
    assert result.assessment.candidate is True
    assert result.scenario.persistent_affiliation_expected is False
    assert result.agrees_with_stipulated_affiliation is False


def test_rare_cooperation_is_not_detected_due_to_minimum_opportunities():
    result = run_counterexample_scenarios()[1]
    assert result.evidence.opportunity_count == 2
    assert result.assessment.candidate is False
    assert result.scenario.persistent_affiliation_expected is True
    assert result.agrees_with_stipulated_affiliation is False


def test_kinship_does_not_prevent_candidate_but_is_not_sufficient():
    result = run_counterexample_scenarios()[2]
    assert result.scenario.kinship is True
    assert result.assessment.candidate is True
    assert result.scenario.persistent_affiliation_expected is False


def test_strong_nonkin_relationship_can_pass_association_screen():
    result = run_counterexample_scenarios()[3]
    assert result.scenario.kinship is False
    assert result.assessment.candidate is True
    assert result.scenario.persistent_affiliation_expected is True


def test_fission_fusion_context_is_not_encoded_as_group_boundary():
    result = run_counterexample_scenarios()[4]
    assert "changing-parties" in result.scenario.context_signals
    assert result.scenario.persistent_affiliation_expected is True
    assert result.assessment.candidate is False


def test_sparse_tie_does_not_require_dense_group():
    result = run_counterexample_scenarios()[5]
    assert result.evidence.association_count == 1
    assert result.scenario.persistent_affiliation_expected is True
    assert result.assessment.candidate is False


def test_custom_policy_threshold_changes_screen_not_scenario_conditions():
    policy = RecurrentAssociationPolicy(
        minimum_opportunities=1, candidate_threshold=0.2
    )
    results = run_counterexample_scenarios(policy)
    assert results[1].assessment.candidate is True
    assert results[1].scenario.persistent_affiliation_expected is True


def test_scenario_records_are_immutable():
    scenario = counterexample_scenarios()[0]
    with pytest.raises((AttributeError, TypeError)):
        scenario.kinship = True
