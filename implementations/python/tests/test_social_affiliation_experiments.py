import pytest

from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryError,
    RunHistoryRecorder,
)
from social_dynamics_simulation.social.interactions.affiliation import (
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


def test_pair_order_is_normalised_and_evidence_is_observation_adjusted():
    evidence = populated().evidence()
    assert evidence[0].pair == ("a", "b")
    assert evidence[0].opportunity_count == 4
    assert evidence[0].observation_count == 4
    assert evidence[0].association_count == 3
    assert evidence[0].association_rate == 0.75
    assert evidence[0].observation_coverage == 1.0
    assert evidence[1].pair == ("a", "c")
    assert evidence[1].association_rate == 1.0


def test_non_association_is_an_explicit_negative_observation():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 0)
    experiment.record_association("a", "b", 0, False)
    item = experiment.evidence()[0]
    assert item.association_rate == 0.0
    assert item.observation_count == 1
    assert len(experiment.observations) == 1


def test_missing_observations_are_excluded_from_rate_and_reported_in_coverage():
    experiment = AffiliationExperiment()
    for tick in range(4):
        experiment.record_opportunity("a", "b", tick)
    experiment.record_association("a", "b", 0, True)
    experiment.record_association("a", "b", 2, False)
    item = experiment.evidence()[0]
    assert item.opportunity_count == 4
    assert item.observation_count == 2
    assert item.association_count == 1
    assert item.association_rate == 0.5
    assert item.observation_coverage == 0.5


def test_zero_observations_produce_undefined_rate_and_zero_coverage():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 0)
    item = experiment.evidence()[0]
    assert item.association_rate is None
    assert item.observation_count == 0
    assert item.observation_coverage == 0.0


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


def test_recurrent_policy_requires_minimum_observed_opportunities():
    experiment = populated()
    policy = RecurrentAssociationPolicy(
        minimum_opportunities=3, candidate_threshold=0.6
    )
    assessments = dict(experiment.compare((policy,)))[policy.name]
    assert assessments[0].candidate is True
    assert assessments[0].score == 0.75
    assert assessments[1].candidate is False
    assert assessments[1].score == 0.0


def test_missing_observations_cannot_create_a_candidate():
    experiment = AffiliationExperiment()
    for tick in range(5):
        experiment.record_opportunity("a", "b", tick)
    experiment.record_association("a", "b", 0, True)
    policy = RecurrentAssociationPolicy(minimum_opportunities=3)
    assessment = experiment.compare((policy,))[0][1][0]
    assert assessment.candidate is False
    assert assessment.score == 0.0
    assert "Insufficient observed" in assessment.rationale


def test_zero_observations_are_not_classified_as_zero_association():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 0)
    policy = RecurrentAssociationPolicy(minimum_opportunities=1)
    assessment = experiment.compare((policy,))[0][1][0]
    assert assessment.candidate is False
    assert assessment.score == 0.0
    assert "missing data are not negative" in assessment.rationale


@pytest.mark.parametrize(
    "kwargs",
    [
        {"minimum_opportunities": 0},
        {"minimum_opportunities": True},
        {"candidate_threshold": -0.1},
        {"candidate_threshold": 1.1},
        {"candidate_threshold": "0.5"},
    ],
)
def test_policy_configuration_validation(kwargs):
    with pytest.raises(ValueError):
        RecurrentAssociationPolicy(**kwargs)


def test_policy_comparison_preserves_policy_and_pair_order():
    experiment = populated()
    results = experiment.compare(
        (
            ExplicitMembershipBaseline(),
            RecurrentAssociationPolicy(minimum_opportunities=1),
        )
    )
    assert [name for name, _ in results] == [
        "H0-explicit-membership",
        "H1-recurrent-association",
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


def test_sufficient_observations_below_threshold_are_not_candidates():
    experiment = AffiliationExperiment()
    for tick in range(3):
        experiment.record_opportunity("a", "b", tick)
        experiment.record_association("a", "b", tick, False)
    policy = RecurrentAssociationPolicy(
        minimum_opportunities=3, candidate_threshold=0.6
    )
    assessment = experiment.compare((policy,))[0][1][0]
    assert assessment.score == 0.0
    assert assessment.candidate is False
    assert "below screening threshold" in assessment.rationale


def test_affiliation_opportunities_and_observations_append_to_run_history():
    history = RunHistory("affiliation-evidence")
    history.start_segment("fixed_step", 0)
    experiment = AffiliationExperiment(RunHistoryRecorder(history))
    experiment.record_opportunity("b", "a", 1)
    experiment.record_association("a", "b", 1, associated=False)

    records = [item for item in history.records if item.kind == "observation"]
    assert [item.payload["observation_type"] for item in records] == [
        "encounter_opportunity",
        "association_observation",
    ]
    assert records[0].payload["data"]["pair"] == ["a", "b"]
    assert records[1].payload["data"]["associated"] is False


def test_affiliation_history_failure_does_not_partially_append_opportunity():
    history = RunHistory("affiliation-history-failure")
    history.start_segment("fixed_step", 2)
    experiment = AffiliationExperiment(RunHistoryRecorder(history))

    with pytest.raises(RunHistoryError, match="non-decreasing"):
        experiment.record_opportunity("a", "b", 1)

    assert experiment.opportunities == ()
    assert experiment.observations == ()


def test_affiliation_history_failure_does_not_partially_append_observation():
    experiment = AffiliationExperiment()
    experiment.record_opportunity("a", "b", 0)
    history = RunHistory("affiliation-observation-failure")
    history.start_segment("fixed_step", 1)
    experiment.bind_history_recorder(RunHistoryRecorder(history))

    with pytest.raises(RunHistoryError, match="non-decreasing"):
        experiment.record_association("a", "b", 0, associated=True)

    assert len(experiment.opportunities) == 1
    assert experiment.observations == ()


def test_affiliation_experiment_rejects_invalid_history_recorder():
    with pytest.raises(TypeError, match="history_recorder"):
        AffiliationExperiment(object())

    experiment = AffiliationExperiment()
    with pytest.raises(TypeError, match="recorder"):
        experiment.bind_history_recorder(object())
