import pytest

from social_affiliation_experiments import (
    AffiliationExperiment,
    ExplicitMembershipBaseline,
    RecurrentAssociationPolicy,
)


def populated():
    experiment = AffiliationExperiment()
    for tick, associated in enumerate((True, True, False, True), start=1):
        experiment.record_opportunity("a", "b", tick)
        experiment.record_association("b", "a", tick, associated)
    for tick in (1, 2):
        experiment.record_opportunity("a", "c", tick)
        experiment.record_association("a", "c", tick, True)
    return experiment


def test_pair_order_is_normalised_and_evidence_is_opportunity_adjusted():
    evidence = populated().evidence()
    assert evidence[0].pair == ("a", "b")
    assert evidence[0].opportunity_count == 4
    assert evidence[0].association_count == 3
    assert evidence[0].association_rate == 0.75
    assert evidence[1].pair == ("a", "c")
    assert evidence[1].association_rate == 1.0


def test_non_association_is_recorded_as_an_observation():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 0)
    experiment.record_association("a", "b", 0, False)
    assert experiment.evidence()[0].association_rate == 0.0
    assert len(experiment.observations) == 1


def test_association_requires_same_pair_and_tick_opportunity():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 1)
    with pytest.raises(ValueError):
        experiment.record_association("a", "c", 1)
    with pytest.raises(ValueError):
        experiment.record_association("a", "b", 2)


@pytest.mark.parametrize("first,second", [("", "b"), ("a", " "), ("a", "a")])
def test_invalid_dyads_rejected(first, second):
    with pytest.raises(ValueError):
        AffiliationExperiment().record_opportunity(first, second, 0)


@pytest.mark.parametrize("tick", [-1, True, 1.5])
def test_invalid_ticks_rejected(tick):
    with pytest.raises(ValueError):
        AffiliationExperiment().record_opportunity("a", "b", tick)


def test_non_boolean_association_rejected():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 1)
    with pytest.raises(ValueError):
        experiment.record_association("a", "b", 1, 1)


def test_baseline_does_not_infer_affiliation():
    result = populated().compare((ExplicitMembershipBaseline(),))
    assert result[0][0] == "H0-explicit-membership"
    assert all(not item.candidate and item.score == 0.0 for item in result[0][1])


def test_recurrent_policy_requires_minimum_opportunities():
    experiment = populated()
    policy = RecurrentAssociationPolicy(minimum_opportunities=3, candidate_threshold=0.6)
    assessments = dict(experiment.compare((policy,)))[policy.name]
    assert assessments[0].candidate is True
    assert assessments[0].score == 0.75
    assert assessments[1].candidate is False
    assert assessments[1].score == 0.0


@pytest.mark.parametrize("kwargs", [
    {"minimum_opportunities": 0},
    {"minimum_opportunities": True},
    {"candidate_threshold": -0.1},
    {"candidate_threshold": 1.1},
])
def test_policy_configuration_validation(kwargs):
    with pytest.raises(ValueError):
        RecurrentAssociationPolicy(**kwargs)


def test_policy_comparison_preserves_policy_and_pair_order():
    experiment = populated()
    results = experiment.compare((
        ExplicitMembershipBaseline(),
        RecurrentAssociationPolicy(minimum_opportunities=1),
    ))
    assert [name for name, _ in results] == [
        "H0-explicit-membership", "H1-recurrent-association"
    ]
    assert [item.pair for item in results[1][1]] == [("a", "b"), ("a", "c")]


def test_event_ledgers_expose_immutable_tuple_snapshots():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 1)
    experiment.record_association("a", "b", 1)
    assert isinstance(experiment.opportunities, tuple)
    assert isinstance(experiment.observations, tuple)
    assert len(experiment.opportunities) == 1
    assert len(experiment.observations) == 1

 
def test_duplicate_opportunity_for_pair_and_tick_rejected():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 1)
    with pytest.raises(ValueError):
        experiment.record_opportunity("b", "a", 1)


def test_duplicate_association_observation_for_opportunity_rejected():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 1)
    experiment.record_association("a", "b", 1)
    with pytest.raises(ValueError):
        experiment.record_association("b", "a", 1, False)


def test_invalid_threshold_type_rejected():
    with pytest.raises(ValueError):
        RecurrentAssociationPolicy(candidate_threshold="0.5")
