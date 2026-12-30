"""API and invariant tests for the provisional V3 group registry."""

from dataclasses import FrozenInstanceError

import pytest
from hypothesis import given
from hypothesis import strategies as st

from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryError,
    RunHistoryRecorder,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry


def populated():
    registry = GroupRegistry()
    registry.add_individual("i1")
    registry.add_individual("i2")
    registry.create_group("g1", 0)
    return registry


def test_individual_validation_and_uniqueness():
    registry = GroupRegistry()
    with pytest.raises(ValueError):
        registry.add_individual("")
    with pytest.raises(ValueError):
        registry.add_individual("  ")
    registry.add_individual("i1")
    with pytest.raises(ValueError, match="already exists"):
        registry.add_individual("i1")


def test_group_creation_and_duplicate_and_time_validation():
    registry = GroupRegistry()
    with pytest.raises(ValueError):
        registry.create_group("", 0)
    with pytest.raises(ValueError):
        registry.create_group("g", True)
    with pytest.raises(ValueError):
        registry.create_group("g", -1)
    group = registry.create_group("g", 0)
    assert group.status == "ACTIVE"
    assert registry.groups == (group,)
    assert registry.events[-1].event_type == "GROUP_CREATED"
    with pytest.raises(ValueError, match="already exists"):
        registry.create_group("g", 1)


def test_group_join_leave_rejoin_and_half_open_query():
    registry = populated()
    registry.join_group("i1", "g1", 1, "birth")
    assert registry.group_members("g1", 0) == ()
    assert registry.group_members("g1", 1) == ("i1",)
    registry.leave_group("i1", "g1", 3, "departure")
    assert registry.group_members("g1", 2) == ("i1",)
    assert registry.group_members("g1", 3) == ()
    second = registry.join_group("i1", "g1", 4, "return")
    assert registry.group_memberships[0].end_tick == 3
    assert second.start_tick == 4
    assert len(registry.group_memberships) == 2
    assert [e.event_type for e in registry.events] == [
        "GROUP_CREATED",
        "MEMBER_JOINED",
        "MEMBER_LEFT",
        "MEMBER_JOINED",
    ]


def test_group_join_rejects_unknown_duplicate_dissolved_and_precreation():
    registry = populated()
    with pytest.raises(ValueError, match="unknown individual"):
        registry.join_group("missing", "g1", 1)
    with pytest.raises(ValueError, match="unknown group"):
        registry.join_group("i1", "missing", 1)
    registry.join_group("i1", "g1", 1)
    with pytest.raises(ValueError, match="already has active"):
        registry.join_group("i1", "g1", 2)
    registry.leave_group("i1", "g1", 3)
    registry.dissolve_group("g1", 3)
    with pytest.raises(ValueError, match="dissolved"):
        registry.join_group("i1", "g1", 4)


def test_group_leave_rejects_missing_and_nonpositive_interval():
    registry = populated()
    with pytest.raises(ValueError, match="no active"):
        registry.leave_group("i1", "g1", 1)
    registry.join_group("i1", "g1", 1)
    with pytest.raises(ValueError, match="after its start"):
        registry.leave_group("i1", "g1", 1)


def test_group_dissolution_requires_empty_and_is_historical():
    registry = populated()
    with pytest.raises(ValueError, match="unknown group"):
        registry.dissolve_group("missing", 0)
    registry.join_group("i1", "g1", 1)
    with pytest.raises(ValueError, match="active members"):
        registry.dissolve_group("g1", 2)
    registry.leave_group("i1", "g1", 3)
    group = registry.dissolve_group("g1", 3)
    assert group.status == "DISSOLVED"
    assert group.dissolved_tick == 3
    with pytest.raises(ValueError, match="already dissolved"):
        registry.dissolve_group("g1", 4)


def test_group_member_query_validates_group_and_tick():
    registry = populated()
    with pytest.raises(ValueError, match="unknown group"):
        registry.group_members("missing", 0)
    with pytest.raises(ValueError):
        registry.group_members("g1", True)
    with pytest.raises(ValueError):
        registry.group_members("g1", -1)


def test_party_lifecycle_allows_outsiders_and_cross_group_composition():
    registry = populated()
    registry.create_group("g2", 0)
    registry.join_group("i1", "g1", 1)
    registry.join_group("i2", "g2", 1)
    party = registry.create_party("p1", 2, "foraging")
    assert party.activity == "foraging"
    registry.join_party("i1", "p1", 3)
    registry.join_party("i2", "p1", 3)
    assert len(registry.party_memberships) == 2
    assert registry.group_members("g1", 3) == ("i1",)
    assert registry.group_members("g2", 3) == ("i2",)
    registry.leave_party("i1", "p1", 4)
    registry.leave_party("i2", "p1", 4)
    registry.close_party("p1", 4)
    assert registry.parties[0].status == "CLOSED"
    assert registry.group_members("g1", 4) == ("i1",)


def test_party_validation_and_atomic_close():
    registry = populated()
    with pytest.raises(ValueError):
        registry.create_party("", 0)
    with pytest.raises(ValueError):
        registry.create_party("p", True)
    registry.create_party("p", 0)
    with pytest.raises(ValueError, match="already exists"):
        registry.create_party("p", 1)
    with pytest.raises(ValueError, match="unknown individual"):
        registry.join_party("missing", "p", 1)
    with pytest.raises(ValueError, match="unknown party"):
        registry.join_party("i1", "missing", 1)
    registry.join_party("i1", "p", 1)
    with pytest.raises(ValueError, match="after its start"):
        registry.leave_party("i1", "p", 1)
    with pytest.raises(ValueError, match="already participates"):
        registry.join_party("i1", "p", 2)
    before_events = registry.events
    with pytest.raises(ValueError, match="active participants"):
        registry.close_party("p", 2)
    assert registry.events == before_events
    registry.leave_party("i1", "p", 3)
    registry.close_party("p", 4)
    with pytest.raises(ValueError, match="already closed"):
        registry.close_party("p", 5)
    with pytest.raises(ValueError, match="closed party"):
        registry.join_party("i2", "p", 5)
    assert registry.parties[0].closed_tick == 4


def test_party_leave_without_membership_and_close_unknown():
    registry = populated()
    with pytest.raises(ValueError, match="unknown party"):
        registry.close_party("missing", 0)
    registry.create_party("p", 0)
    with pytest.raises(ValueError, match="no active"):
        registry.leave_party("i1", "p", 1)


def test_event_sequence_is_monotonic_and_global_tick_cannot_regress():
    registry = populated()
    registry.create_group("g2", 1)
    with pytest.raises(ValueError, match="cannot precede"):
        registry.create_party("p", 0)
    assert [event.sequence for event in registry.events] == [1, 2]
    assert registry.events[-1].event_type == "GROUP_CREATED"


def test_multiple_group_memberships_are_representable():
    registry = populated()
    registry.create_group("g2", 0)
    registry.join_group("i1", "g1", 1)
    registry.join_group("i1", "g2", 1)
    assert registry.group_members("g1", 1) == ("i1",)
    assert registry.group_members("g2", 1) == ("i1",)


@given(
    st.lists(
        st.integers(min_value=1, max_value=100), min_size=1, max_size=20, unique=True
    ).map(sorted)
)
def test_generated_join_leave_sequences_preserve_membership_interval_invariants(ticks):
    registry = populated()
    for index, start in enumerate(ticks):
        # Each generated interval uses the next integer tick as its end.
        if index and start <= ticks[index - 1] + 1:
            continue
        registry.join_group("i1", "g1", start)
        registry.leave_group("i1", "g1", start + 1)
    for membership in registry.group_memberships:
        assert membership.start_tick >= 0
        assert membership.end_tick is not None
        assert membership.end_tick > membership.start_tick
    assert registry.group_members("g1", 10**6) == ()


def test_returned_records_are_immutable_snapshots():
    registry = populated()
    group = registry.groups[0]
    with pytest.raises(FrozenInstanceError):
        group.status = "DISSOLVED"
    membership = registry.join_group("i1", "g1", 1)
    with pytest.raises(FrozenInstanceError):
        membership.end_tick = 2
    event = registry.events[-1]
    with pytest.raises(FrozenInstanceError):
        event.event_type = "ALTERED"
    closed = registry.leave_group("i1", "g1", 2)
    assert closed.end_tick == 2
    assert registry.group_memberships[0].end_tick == 2


def test_failed_group_operations_leave_registry_state_and_events_unchanged():
    registry = populated()
    before = (registry.groups, registry.group_memberships, registry.events)
    with pytest.raises(ValueError, match="unknown group"):
        registry.join_group("i1", "missing", 1)
    assert (registry.groups, registry.group_memberships, registry.events) == before
    first = registry.join_group("i1", "g1", 1)
    assert first.membership_id == 1
    before = (registry.groups, registry.group_memberships, registry.events)
    with pytest.raises(ValueError, match="already has active"):
        registry.join_group("i1", "g1", 2)
    assert (registry.groups, registry.group_memberships, registry.events) == before


def test_membership_episode_ids_are_unique_and_logged():
    registry = populated()
    first = registry.join_group("i1", "g1", 1)
    second = registry.join_group("i2", "g1", 1)
    assert (first.membership_id, second.membership_id) == (1, 2)
    assert registry.events[-2].membership_id == first.membership_id
    assert registry.events[-1].membership_id == second.membership_id

    registry.create_party("p1", 1)
    party_first = registry.join_party("i1", "p1", 2)
    party_second = registry.join_party("i2", "p1", 2)
    assert (party_first.party_membership_id, party_second.party_membership_id) == (1, 2)
    assert registry.events[-2].party_membership_id == party_first.party_membership_id
    assert registry.events[-1].party_membership_id == party_second.party_membership_id


def test_group_registry_records_model_events_in_run_history():
    history = RunHistory("group-history")
    history.start_segment("fixed_step", 0)
    registry = GroupRegistry()
    registry.bind_history_recorder(RunHistoryRecorder(history))
    registry.add_individual("i1", tick=0)
    registry.create_group("g1", 1)
    registry.join_group("i1", "g1", 2)
    registry.leave_group("i1", "g1", 3)

    events = [item.payload for item in history.records if item.kind == "model_event"]
    assert [item["event_type"] for item in events] == [
        "INDIVIDUAL_ADDED",
        "GROUP_CREATED",
        "MEMBER_JOINED",
        "MEMBER_LEFT",
    ]
    assert events[0]["data"]["individual_id"] == "i1"
    assert events[2]["data"]["individual_id"] == "i1"


def test_group_registry_history_failure_prevents_partial_group_mutation():
    history = RunHistory("group-history-failure")
    history.start_segment("fixed_step", 2)
    registry = GroupRegistry(RunHistoryRecorder(history))

    with pytest.raises(RunHistoryError, match="non-decreasing"):
        registry.create_group("g1", 1)

    assert registry.groups == ()
    assert registry.events == ()


def test_bound_group_registry_follows_history_recorder_across_scheduler_segments():
    history = RunHistory("group-history-switch")
    history.start_segment("fixed_step", 0)
    recorder = RunHistoryRecorder(history)
    registry = GroupRegistry(recorder)
    registry.create_group("g1", 1)

    continued = RunHistory.from_json(history.to_json())
    continued.end_segment("fixed_step", 1, "scheduler_switch")
    continued.start_segment("mason_event", 1)
    recorder.replace_history(continued)
    registry.create_party("p1", 2, activity="foraging")

    assert len([item for item in history.records if item.kind == "model_event"]) == 1
    continued_events = [
        item.payload for item in continued.records if item.kind == "model_event"
    ]
    assert [item["event_type"] for item in continued_events] == [
        "GROUP_CREATED",
        "PARTY_CREATED",
    ]


def test_recording_group_registry_requires_tick_for_individual_additions():
    history = RunHistory("individual-history")
    history.start_segment("fixed_step", 0)
    registry = GroupRegistry(RunHistoryRecorder(history))

    with pytest.raises(ValueError, match="tick is required"):
        registry.add_individual("i1")

    registry.add_individual("i1", tick=0)
    events = [item for item in history.records if item.kind == "model_event"]
    assert len(events) == 1
    assert events[0].payload["event_type"] == "INDIVIDUAL_ADDED"
    assert events[0].payload["data"]["individual_id"] == "i1"


def test_group_registry_rejects_invalid_history_recorder():
    with pytest.raises(TypeError, match="history_recorder"):
        GroupRegistry(object())

    registry = GroupRegistry()
    with pytest.raises(TypeError, match="recorder"):
        registry.bind_history_recorder(object())


def test_individual_inventory_is_complete_and_stably_ordered():
    registry = GroupRegistry()
    assert registry.individuals == ()
    registry.add_individual("i2")
    registry.add_individual("i1")
    assert registry.individuals == ("i1", "i2")
