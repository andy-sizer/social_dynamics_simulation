"""Contract, isolation, determinism and invariant tests for H0."""

# ruff: noqa: I001

from dataclasses import FrozenInstanceError, replace

import pytest
from hypothesis import given
from hypothesis import strategies as st

from social_dynamics_simulation.social.collective_action.h0 import (
    CommitmentInput,
    ContributionInput,
    CoordinationEventInput,
    DistributionInput,
    EpisodeInput,
    H0Ledger,
    H0Scenario,
    InterestClaimInput,
    InterestGroupInput,
    InterestMembershipInput,
    OutcomeInput,
    ParticipationInput,
    build_h0_ledger,
    summarise_h0,
    validate_scenario,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


def scenario() -> H0Scenario:
    return H0Scenario(
        actor_ids=("a1", "a2"),
        interest_groups=(InterestGroupInput("g1", "shared claim"),),
        memberships=(InterestMembershipInput("m1", "g1", "a1", 1, 5),),
        claims=(
            InterestClaimInput(
                "c1", "g1", "water access", 0, actor_positions=(("a1", "support"),)
            ),
        ),
        episodes=(
            EpisodeInput("e1", "repair a channel", 2, 8, related_group_ids=("g1",)),
            EpisodeInput("e2", "ad hoc task", 0),
        ),
        participation=(ParticipationInput("p1", "e1", "a2", "ACTIVE", 3, 8),),
        commitments=(
            CommitmentInput("k1", "e1", "a1", "provide labour", "PROMISED", 4, "hours"),
        ),
        contributions=(
            ContributionInput("d1", "e1", "a1", "labour", "PARTIAL", 4, 2, "hours"),
        ),
        coordination_events=(
            CoordinationEventInput("x1", "e1", 1, 3, "ASSEMBLED", ("a1", "a2")),
        ),
        outcomes=(OutcomeInput("o1", "e1", "SUCCESS", 7),),
        distributions=(DistributionInput("z1", "e1", "a2", "benefit", "UNKNOWN", 7),),
    )


def test_valid_scenario_and_ad_hoc_episode_are_accepted():
    validate_scenario(scenario())
    ledger = build_h0_ledger(scenario())
    assert len(ledger.scenario.episodes) == 2
    assert ledger.scenario.episodes[1].related_group_ids == ()


def test_non_member_can_participate_and_membership_does_not_imply_participation():
    data = scenario()
    ledger = build_h0_ledger(data)
    membership_actor_ids = {item.actor_id for item in ledger.scenario.memberships}
    participation_actor_ids = {item.actor_id for item in ledger.scenario.participation}
    assert membership_actor_ids == {"a1"}
    assert "a2" in participation_actor_ids
    assert "a2" not in membership_actor_ids


@pytest.mark.parametrize("actor_ids", [("",), (" ",), ("a", "a"), (None,)])
def test_actor_ids_must_be_nonempty_and_unique(actor_ids):
    with pytest.raises(ValueError):
        validate_scenario(H0Scenario(actor_ids=actor_ids))


@pytest.mark.parametrize(
    "collection",
    [
        "interest_groups",
        "memberships",
        "claims",
        "episodes",
        "participation",
        "commitments",
        "contributions",
        "coordination_events",
        "outcomes",
        "distributions",
    ],
)
def test_record_identifiers_must_be_unique(collection):
    data = scenario()
    records = getattr(data, collection)
    if not records:
        pytest.skip("fixture collection unexpectedly empty")
    duplicate = replace(records[0])
    with pytest.raises(ValueError, match="duplicate"):
        validate_scenario(replace(data, **{collection: records + (duplicate,)}))


def test_membership_rejects_unknown_actor_or_group():
    data = scenario()
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(
            replace(
                data, memberships=(replace(data.memberships[0], actor_id="missing"),)
            )
        )
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(
            replace(
                data, memberships=(replace(data.memberships[0], group_id="missing"),)
            )
        )


def test_episode_can_reference_no_group_but_rejects_unknown_group():
    data = scenario()
    validate_scenario(
        H0Scenario(actor_ids=data.actor_ids, episodes=(data.episodes[1],))
    )
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(
            replace(
                data,
                episodes=(replace(data.episodes[0], related_group_ids=("missing",)),),
            )
        )


@pytest.mark.parametrize("start,end", [(2, 2), (3, 2), (-1, 4), (True, 4), (1, 2.5)])
def test_invalid_membership_intervals_are_rejected(start, end):
    data = scenario()
    item = replace(data.memberships[0], start_tick=start, end_tick=end)
    with pytest.raises(ValueError):
        validate_scenario(replace(data, memberships=(item,)))


def test_claim_actor_positions_are_explicit_and_validated():
    data = scenario()
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(
            replace(
                data,
                claims=(
                    replace(data.claims[0], actor_positions=(("unknown", "support"),)),
                ),
            )
        )
    with pytest.raises(ValueError, match="duplicate actor position"):
        validate_scenario(
            replace(
                data,
                claims=(
                    replace(
                        data.claims[0],
                        actor_positions=(("a1", "support"), ("a1", "oppose")),
                    ),
                ),
            )
        )


def test_episode_status_and_event_type_are_preserved_without_causal_inference():
    data = scenario()
    failed = replace(data.episodes[0], declared_status="FAILED_BEFORE_EXECUTION")
    ledger = build_h0_ledger(replace(data, episodes=(failed, data.episodes[1])))
    assert ledger.scenario.episodes[0].declared_status == "FAILED_BEFORE_EXECUTION"


def test_participation_interval_must_be_within_episode():
    data = scenario()
    invalid = replace(data.participation[0], start_tick=1)
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(data, participation=(invalid,)))


def test_commitment_is_not_delivery_and_numeric_unit_rules_apply():
    data = scenario()
    assert data.commitments and not data.contributions == ()
    invalid = replace(data.commitments[0], expected_value=3, unit=None)
    with pytest.raises(ValueError, match="unit"):
        validate_scenario(replace(data, commitments=(invalid,)))


def test_contribution_can_explicitly_link_to_matching_commitment():
    data = scenario()
    linked = replace(data.contributions[0], commitment_id="k1")
    ledger = build_h0_ledger(replace(data, contributions=(linked,)))
    assert ledger.scenario.contributions[0].commitment_id == "k1"


@pytest.mark.parametrize(
    "commitment",
    [
        CommitmentInput("other", "e2", "a1", "different episode", "PROMISED"),
        CommitmentInput("other", "e1", "a2", "different actor", "PROMISED"),
    ],
)
def test_contribution_commitment_link_must_match_episode_and_actor(commitment):
    data = scenario()
    linked = replace(data.contributions[0], commitment_id="other")
    with pytest.raises(ValueError, match="different"):
        validate_scenario(
            replace(
                data,
                commitments=data.commitments + (commitment,),
                contributions=(linked,),
            )
        )


def test_contribution_rejects_unknown_commitment_reference():
    data = scenario()
    linked = replace(data.contributions[0], commitment_id="missing")
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(replace(data, contributions=(linked,)))


@given(st.integers(min_value=0, max_value=10_000))
def test_property_episode_end_boundary_is_excluded_from_point_records(tick_offset):
    data = scenario()
    terminal = 9 + tick_offset
    episode = replace(data.episodes[0], end_tick=terminal)
    event = replace(data.coordination_events[0], tick=terminal)
    outcome = replace(data.outcomes[0], tick=terminal)
    distribution = replace(data.distributions[0], tick=terminal)
    base = replace(data, episodes=(episode, data.episodes[1]))
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(base, coordination_events=(event,)))
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(base, outcomes=(outcome,)))
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(base, distributions=(distribution,)))


@given(st.integers(min_value=0, max_value=10_000))
def test_property_half_open_contribution_excludes_episode_end(offset):
    data = scenario()
    end_tick = offset + 3
    episode = replace(data.episodes[0], end_tick=end_tick)
    contribution = replace(data.contributions[0], tick=end_tick)
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(
            replace(
                data,
                episodes=(episode, data.episodes[1]),
                contributions=(contribution,),
            )
        )


@pytest.mark.parametrize("value", [True, float("inf"), float("nan"), "3"])
def test_nonfinite_or_non_numeric_contributions_are_rejected(value):
    data = scenario()
    invalid = replace(data.contributions[0], value=value)
    with pytest.raises(ValueError):
        validate_scenario(replace(data, contributions=(invalid,)))


def test_qualitative_contribution_can_omit_value_and_unit():
    data = scenario()
    item = replace(data.contributions[0], value=None, unit=None)
    validate_scenario(replace(data, contributions=(item,)))


def test_event_same_tick_sequence_must_be_unique_and_positive():
    data = scenario()
    second = replace(data.coordination_events[0], event_id="x2")
    with pytest.raises(ValueError, match="duplicate event sequence"):
        validate_scenario(
            replace(data, coordination_events=(data.coordination_events[0], second))
        )
    with pytest.raises(ValueError, match="positive integer"):
        validate_scenario(
            replace(
                data,
                coordination_events=(replace(data.coordination_events[0], sequence=0),),
            )
        )


def test_event_must_fall_within_episode_and_actor_references_resolve():
    data = scenario()
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(
            replace(
                data,
                coordination_events=(replace(data.coordination_events[0], tick=9),),
            )
        )
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(
            replace(
                data,
                coordination_events=(
                    replace(data.coordination_events[0], actor_ids=("missing",)),
                ),
            )
        )


def test_outcome_and_distribution_ticks_are_validated():
    data = scenario()
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(data, outcomes=(replace(data.outcomes[0], tick=9),)))
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(
            replace(data, distributions=(replace(data.distributions[0], tick=9),))
        )


def test_distribution_unknown_is_not_converted_to_zero():
    data = scenario()
    ledger = build_h0_ledger(data)
    record = ledger.scenario.distributions[0]
    assert record.status == "UNKNOWN"
    assert record.value is None


def test_collections_must_be_tuples():
    with pytest.raises(ValueError, match="must be a tuple"):
        validate_scenario(H0Scenario(actor_ids=["a1"]))


def test_ledger_is_detached_sorted_and_records_are_frozen():
    data = H0Scenario(
        actor_ids=("z", "a"),
        interest_groups=(
            InterestGroupInput("z-group", "z"),
            InterestGroupInput("a-group", "a"),
        ),
    )
    ledger = build_h0_ledger(data)
    assert ledger.scenario.actor_ids == ("a", "z")
    assert tuple(item.group_id for item in ledger.scenario.interest_groups) == (
        "a-group",
        "z-group",
    )
    with pytest.raises(FrozenInstanceError):
        ledger.scenario.interest_groups[0].description = "changed"


def test_build_is_deterministic_for_permuted_unordered_inputs():
    data = scenario()
    permuted = replace(
        data,
        actor_ids=tuple(reversed(data.actor_ids)),
        interest_groups=tuple(reversed(data.interest_groups)),
        episodes=tuple(reversed(data.episodes)),
    )
    assert build_h0_ledger(data) == build_h0_ledger(permuted)


def test_nested_unordered_fields_are_canonicalised():
    data = scenario()
    second_group = InterestGroupInput("g2", "another claim")
    claim = replace(
        data.claims[0],
        actor_positions=(("a2", "oppose"), ("a1", "support")),
    )
    episode = replace(data.episodes[0], related_group_ids=("g2", "g1"))
    event = replace(data.coordination_events[0], actor_ids=("a2", "a1"))
    expanded = replace(
        data,
        interest_groups=data.interest_groups + (second_group,),
        claims=(claim,),
        episodes=(episode, data.episodes[1]),
        coordination_events=(event,),
    )
    permuted = replace(
        expanded,
        claims=(
            replace(claim, actor_positions=tuple(reversed(claim.actor_positions))),
        ),
        episodes=(
            replace(
                episode, related_group_ids=tuple(reversed(episode.related_group_ids))
            ),
            data.episodes[1],
        ),
        coordination_events=(
            replace(event, actor_ids=tuple(reversed(event.actor_ids))),
        ),
    )
    left = build_h0_ledger(expanded)
    right = build_h0_ledger(permuted)
    assert left == right
    assert left.scenario.episodes[0].related_group_ids == ("g1", "g2")
    assert left.scenario.claims[0].actor_positions == (
        ("a1", "support"),
        ("a2", "oppose"),
    )
    assert left.scenario.coordination_events[0].actor_ids == ("a1", "a2")


def test_coordination_event_rejects_duplicate_actor_ids():
    data = scenario()
    event = replace(data.coordination_events[0], actor_ids=("a1", "a1"))
    with pytest.raises(ValueError, match="actor_ids contains duplicates"):
        validate_scenario(replace(data, coordination_events=(event,)))


def test_very_large_integer_measurements_are_valid_finite_numbers():
    data = scenario()
    large_value = 10**1000
    commitment = replace(data.commitments[0], expected_value=large_value, unit="units")
    validate_scenario(replace(data, commitments=(commitment,)))


def test_summary_counts_records_and_missing_distribution_coverage():
    summary = summarise_h0(build_h0_ledger(scenario()))
    assert summary.actor_count == 2
    assert summary.interest_group_count == 1
    assert summary.episode_count == 2
    assert summary.episodes_without_groups == 1
    assert summary.episodes_without_distribution_records == 1


def test_direct_ledger_construction_validates_and_canonicalises():
    source = H0Scenario(actor_ids=("z", "a"))
    ledger = H0Ledger(scenario=source)
    assert ledger.scenario.actor_ids == ("a", "z")
    assert source.actor_ids == ("z", "a")

    invalid = H0Scenario(actor_ids=["a"])
    with pytest.raises(ValueError, match="actor_ids must be a tuple"):
        H0Ledger(scenario=invalid)


def test_summary_rejects_non_ledger():
    with pytest.raises(ValueError, match="H0Ledger"):
        summarise_h0(object())


@given(st.lists(st.text(min_size=1).filter(str.strip), unique=True, max_size=20))
def test_property_actor_id_permutations_have_canonical_order(actor_ids):
    ledger = build_h0_ledger(H0Scenario(actor_ids=tuple(actor_ids)))
    assert ledger.scenario.actor_ids == tuple(sorted(actor_ids))


@given(st.integers(min_value=0, max_value=10_000))
def test_property_valid_positive_membership_intervals_are_preserved(start):
    data = scenario()
    item = replace(data.memberships[0], start_tick=start, end_tick=start + 1)
    ledger = build_h0_ledger(replace(data, memberships=(item,)))
    assert ledger.scenario.memberships[0].end_tick == start + 1


def test_validation_failure_returns_no_ledger_and_does_not_mutate_input():
    data = scenario()
    before = data
    with pytest.raises(ValueError):
        build_h0_ledger(
            replace(
                data,
                memberships=data.memberships
                + (
                    replace(
                        data.memberships[0], membership_id="bad", actor_id="missing"
                    ),
                ),
            )
        )
    assert data == before


def test_wrong_record_type_is_rejected_with_field_name():
    with pytest.raises(
        ValueError, match="interest_groups contains an invalid record type"
    ):
        validate_scenario(H0Scenario(interest_groups=("not-a-record",)))


def test_malformed_claim_actor_position_is_rejected():
    data = scenario()
    invalid = replace(data.claims[0], actor_positions=(("a1",),))
    with pytest.raises(ValueError, match="actor positions"):
        validate_scenario(replace(data, claims=(invalid,)))


def test_open_participation_cannot_outlive_a_closed_episode():
    data = scenario()
    invalid = replace(data.participation[0], end_tick=None)
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(data, participation=(invalid,)))


def test_contribution_tick_uses_half_open_episode_interval():
    data = scenario()
    invalid = replace(data.contributions[0], tick=8)
    with pytest.raises(ValueError, match="outside episode"):
        validate_scenario(replace(data, contributions=(invalid,)))


def test_distinct_contribution_units_are_preserved_without_aggregation():
    data = scenario()
    second = replace(
        data.contributions[0],
        contribution_id="d2",
        contribution_type="food",
        value=3,
        unit="kg",
    )
    ledger = build_h0_ledger(
        replace(data, contributions=(data.contributions[0], second))
    )
    assert {(item.value, item.unit) for item in ledger.scenario.contributions} == {
        (2, "hours"),
        (3, "kg"),
    }


def test_explicit_zero_distribution_differs_from_unknown_and_missing():
    data = scenario()
    zero = replace(
        data.distributions[0],
        distribution_id="z-zero",
        stakeholder_id="a1",
        status="OBSERVED",
        value=0,
        unit="units",
    )
    ledger = build_h0_ledger(replace(data, distributions=(data.distributions[0], zero)))
    records = {item.distribution_id: item for item in ledger.scenario.distributions}
    assert records["z1"].value is None
    assert records["z1"].status == "UNKNOWN"
    assert records["z-zero"].value == 0
    assert records["z-zero"].status == "OBSERVED"


def test_member_without_participation_is_not_inferred_as_participant():
    data = scenario()
    no_participation = replace(data, participation=())
    ledger = build_h0_ledger(no_participation)
    assert ledger.scenario.memberships
    assert ledger.scenario.participation == ()


def test_failed_early_episode_can_exist_without_events_or_contributions():
    failed = EpisodeInput(
        "failed", "attempted coordination", 0, 2, declared_status="FAILED_EARLY"
    )
    ledger = build_h0_ledger(H0Scenario(episodes=(failed,)))
    assert ledger.scenario.episodes == (failed,)
    assert ledger.scenario.coordination_events == ()
    assert ledger.scenario.contributions == ()


def test_h0_build_and_summary_do_not_mutate_existing_v3_registries():
    groups = GroupRegistry()
    groups.add_individual("a1")
    groups.add_individual("a2")
    groups.create_group("existing-group", 0)
    groups.join_group("a1", "existing-group", 1)
    groups.create_party("existing-party", 1)

    relationships = RelationshipEpisodeLedger()
    relationships.start_episode("a1", "a2", "cooperation", 1, "evidence-1")

    interactions = SocialInteractionEvidence()
    interactions.record_window("a1", "a2", 1, complete=True)
    interactions.record_interaction("a1", "a2", 1, "cooperation")

    observations = ObservationEvidenceLedger()
    observations.record(
        "a1",
        "a2",
        "cooperation",
        "present",
        "observer-1",
        "direct",
        "protocol-1",
        1,
        2,
        "report-1",
    )

    before = (
        groups.groups,
        groups.group_memberships,
        groups.parties,
        groups.party_memberships,
        groups.events,
        relationships.episodes,
        relationships.events,
        interactions.windows,
        interactions.events,
        observations.reports,
    )

    ledger = build_h0_ledger(scenario())
    summary = summarise_h0(ledger)

    after = (
        groups.groups,
        groups.group_memberships,
        groups.parties,
        groups.party_memberships,
        groups.events,
        relationships.episodes,
        relationships.events,
        interactions.windows,
        interactions.events,
        observations.reports,
    )
    assert summary.episode_count == 2
    assert after == before


@given(
    st.text(min_size=1)
    .filter(str.strip)
    .filter(lambda value: value not in {"a1", "a2"})
)
def test_property_unknown_actor_references_are_always_rejected(actor_id):
    data = scenario()
    invalid = replace(data.memberships[0], actor_id=actor_id)
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(replace(data, memberships=(invalid,)))


@given(st.integers(min_value=1, max_value=10_000))
def test_property_duplicate_event_sequence_at_same_tick_is_rejected(sequence):
    data = scenario()
    first = replace(data.coordination_events[0], sequence=sequence)
    second = replace(first, event_id="second-event")
    with pytest.raises(ValueError, match="duplicate event sequence"):
        validate_scenario(replace(data, coordination_events=(first, second)))


@given(
    st.integers(min_value=0, max_value=10**9),
    st.text(min_size=1).filter(str.strip),
)
def test_property_typed_contribution_value_and_unit_are_preserved(value, unit):
    data = scenario()
    contribution = replace(data.contributions[0], value=value, unit=unit)
    ledger = build_h0_ledger(replace(data, contributions=(contribution,)))
    stored = ledger.scenario.contributions[0]
    assert stored.value == value
    assert stored.unit == unit


@given(st.integers(min_value=0, max_value=10**9))
def test_property_explicit_zero_distribution_is_not_missing_or_unknown(value):
    data = scenario()
    explicit = replace(
        data.distributions[0],
        status="OBSERVED",
        value=value,
        unit="units",
    )
    ledger = build_h0_ledger(replace(data, distributions=(explicit,)))
    stored = ledger.scenario.distributions[0]
    assert stored.value == value
    assert stored.status == "OBSERVED"
    assert summarise_h0(ledger).episodes_without_distribution_records == 1


def test_synthetic_persistent_interest_group_can_exist_without_action():
    data = scenario()
    group_only = replace(
        data,
        episodes=(),
        participation=(),
        commitments=(),
        contributions=(),
        coordination_events=(),
        outcomes=(),
        distributions=(),
    )
    ledger = build_h0_ledger(group_only)
    assert len(ledger.scenario.interest_groups) == 1
    assert ledger.scenario.episodes == ()


def test_synthetic_partial_delivery_preserves_promise_and_actual_separately():
    data = scenario()
    linked = replace(data.contributions[0], commitment_id="k1")
    ledger = build_h0_ledger(replace(data, contributions=(linked,)))
    commitment = ledger.scenario.commitments[0]
    contribution = ledger.scenario.contributions[0]
    assert commitment.expected_value == 4
    assert contribution.value == 2
    assert contribution.delivery_status == "PARTIAL"
    assert contribution.commitment_id == commitment.commitment_id


def test_synthetic_success_and_unequal_distribution_are_separate_records():
    data = scenario()
    first = replace(
        data.distributions[0],
        distribution_id="dist-a1",
        stakeholder_id="a1",
        status="OBSERVED",
        value=1,
        unit="shares",
    )
    second = replace(
        data.distributions[0],
        distribution_id="dist-a2",
        stakeholder_id="a2",
        status="OBSERVED",
        value=3,
        unit="shares",
    )
    ledger = build_h0_ledger(replace(data, distributions=(first, second)))
    assert ledger.scenario.outcomes[0].outcome_status == "SUCCESS"
    assert {
        item.stakeholder_id: item.value for item in ledger.scenario.distributions
    } == {"a1": 1, "a2": 3}


def test_synthetic_known_outcome_with_unknown_distribution_stays_unknown():
    data = scenario()
    ledger = build_h0_ledger(data)
    assert ledger.scenario.outcomes[0].outcome_status == "SUCCESS"
    assert ledger.scenario.distributions[0].status == "UNKNOWN"
    assert ledger.scenario.distributions[0].value is None


def test_synthetic_overlapping_groups_and_conflicting_claims_are_preserved():
    data = scenario()
    second_group = InterestGroupInput("g2", "overlapping interest")
    second_membership = InterestMembershipInput("m2", "g2", "a1", 2, 6)
    first_claim = replace(
        data.claims[0],
        actor_positions=(("a1", "support"),),
    )
    second_claim = InterestClaimInput(
        "c2",
        "g2",
        "competing allocation",
        0,
        actor_positions=(("a1", "oppose"),),
    )
    ledger = build_h0_ledger(
        replace(
            data,
            interest_groups=data.interest_groups + (second_group,),
            memberships=data.memberships + (second_membership,),
            claims=(first_claim, second_claim),
        )
    )
    assert {item.group_id for item in ledger.scenario.memberships} == {"g1", "g2"}
    assert {item.description for item in ledger.scenario.claims} == {
        "water access",
        "competing allocation",
    }
    positions = {
        item.claim_id: dict(item.actor_positions) for item in ledger.scenario.claims
    }
    assert positions["c1"]["a1"] == "support"
    assert positions["c2"]["a1"] == "oppose"


@given(st.text(min_size=1).filter(str.strip).filter(lambda value: value != "k1"))
def test_property_unknown_commitment_references_are_rejected(commitment_id):
    data = scenario()
    contribution = replace(data.contributions[0], commitment_id=commitment_id)
    with pytest.raises(ValueError, match="unknown ID"):
        validate_scenario(replace(data, contributions=(contribution,)))


def test_synthetic_cross_community_participants_keep_existing_affiliations():
    groups = GroupRegistry()
    groups.add_individual("a1")
    groups.add_individual("a2")
    groups.create_group("community-a", 0)
    groups.create_group("community-b", 0)
    groups.join_group("a1", "community-a", 1)
    groups.join_group("a2", "community-b", 1)
    before = groups.group_memberships

    data = scenario()
    cross_community = replace(
        data,
        participation=(
            ParticipationInput("p-a1", "e1", "a1", "ACTIVE", 3, 8),
            ParticipationInput("p-a2", "e1", "a2", "ACTIVE", 3, 8),
        ),
    )
    ledger = build_h0_ledger(cross_community)

    assert {item.actor_id for item in ledger.scenario.participation} == {"a1", "a2"}
    assert groups.group_memberships == before


def test_synthetic_commitment_without_delivery_preserves_promise_only():
    data = scenario()
    ledger = build_h0_ledger(
        replace(
            data,
            contributions=(),
            coordination_events=(),
            outcomes=(),
            distributions=(),
        )
    )
    assert ledger.scenario.commitments == data.commitments
    assert ledger.scenario.contributions == ()
