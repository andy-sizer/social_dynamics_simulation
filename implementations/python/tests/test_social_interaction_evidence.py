"""API and invariant tests for the V3 typed interaction evidence ledger."""

from dataclasses import FrozenInstanceError

import pytest

from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryRecorder,
)
from social_dynamics_simulation.social.evidence.interaction import (
    INTERACTION_TYPES,
    SocialInteractionEvidence,
)


def test_empty_ledger_snapshots_and_counts():
    ledger = SocialInteractionEvidence()
    assert ledger.windows == ()
    assert ledger.events == ()
    assert ledger.counts() == ()
    assert ledger.complete_windows_without_events() == ()


def test_record_window_canonicalises_pair_and_preserves_completeness():
    ledger = SocialInteractionEvidence()
    window = ledger.record_window("b", "a", 1, complete=True)
    assert (window.pair, window.tick, window.complete) == (("a", "b"), 1, True)
    assert ledger.record_window("c", "d", 1).complete is False


@pytest.mark.parametrize(
    "first,second", [("", "b"), ("a", " "), (None, "b"), (3, "b"), ("a", "a")]
)
def test_window_rejects_invalid_ids(first, second):
    with pytest.raises(ValueError):
        SocialInteractionEvidence().record_window(first, second, 0)


@pytest.mark.parametrize("tick", [-1, True, 1.5, "1"])
def test_window_rejects_invalid_ticks(tick):
    with pytest.raises(ValueError):
        SocialInteractionEvidence().record_window("a", "b", tick)


def test_window_rejects_non_boolean_completeness_and_duplicate():
    ledger = SocialInteractionEvidence()
    with pytest.raises(ValueError, match="boolean"):
        ledger.record_window("a", "b", 0, complete=1)
    ledger.record_window("a", "b", 0)
    with pytest.raises(ValueError, match="duplicate"):
        ledger.record_window("b", "a", 0)


def test_record_directed_typed_interaction_and_event_id():
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 2, complete=True)
    event = ledger.record_interaction("b", "a", 2, "care")
    assert (event.event_id, event.actor_id, event.target_id, event.pair) == (
        1,
        "b",
        "a",
        ("a", "b"),
    )


@pytest.mark.parametrize("kind", INTERACTION_TYPES)
def test_all_interaction_types_are_distinct_streams(kind):
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0)
    event = ledger.record_interaction("a", "b", 0, kind)
    assert event.interaction_type == kind
    assert ledger.counts()[0].interaction_type == kind


@pytest.mark.parametrize(
    "actor,target", [("", "b"), ("a", " "), (None, "b"), (4, "b"), ("a", "a")]
)
def test_interaction_rejects_invalid_ids(actor, target):
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0)
    with pytest.raises(ValueError):
        ledger.record_interaction(actor, target, 0, "care")


@pytest.mark.parametrize("tick", [-1, True, 1.2])
def test_interaction_rejects_invalid_ticks(tick):
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0)
    with pytest.raises(ValueError):
        ledger.record_interaction("a", "b", tick, "care")


def test_interaction_requires_window_and_known_type():
    ledger = SocialInteractionEvidence()
    with pytest.raises(ValueError, match="observation window"):
        ledger.record_interaction("a", "b", 0, "care")
    ledger.record_window("a", "b", 0)
    with pytest.raises(ValueError, match="unknown"):
        ledger.record_interaction("a", "b", 0, "friendship")


def test_duplicate_typed_event_rejected_but_other_type_and_direction_allowed():
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0)
    ledger.record_interaction("a", "b", 0, "cooperation")
    with pytest.raises(ValueError, match="duplicate"):
        ledger.record_interaction("a", "b", 0, "cooperation")
    ledger.record_interaction("a", "b", 0, "care")
    ledger.record_interaction("b", "a", 0, "cooperation")
    assert tuple(event.event_id for event in ledger.events) == (1, 2, 3)


def test_counts_are_sorted_and_aggregate_by_undirected_pair_and_type():
    ledger = SocialInteractionEvidence()
    for pair in (("z", "a"), ("a", "b")):
        ledger.record_window(*pair, 0)
    ledger.record_interaction("z", "a", 0, "care")
    ledger.record_interaction("a", "z", 0, "care")
    ledger.record_interaction("b", "a", 0, "conflict")
    assert tuple(
        (row.pair, row.interaction_type, row.count) for row in ledger.counts()
    ) == (
        (("a", "b"), "conflict", 1),
        (("a", "z"), "care", 2),
    )


def test_complete_empty_window_is_distinguished_from_partial_and_missing():
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0, complete=True)
    ledger.record_window("a", "c", 0, complete=False)
    assert tuple(item.pair for item in ledger.complete_windows_without_events()) == (
        ("a", "b"),
    )


def test_event_does_not_remove_window_from_empty_window_result_for_other_dyad():
    ledger = SocialInteractionEvidence()
    ledger.record_window("a", "b", 0, complete=True)
    ledger.record_window("a", "c", 0, complete=True)
    ledger.record_interaction("a", "b", 0, "avoidance")
    assert tuple(item.pair for item in ledger.complete_windows_without_events()) == (
        ("a", "c"),
    )


def test_records_are_immutable_and_failed_operations_are_atomic():
    ledger = SocialInteractionEvidence()
    window = ledger.record_window("a", "b", 0)
    with pytest.raises(FrozenInstanceError):
        window.complete = True
    before = (ledger.windows, ledger.events)
    with pytest.raises(ValueError):
        ledger.record_interaction("a", "b", 0, "not-a-type")
    assert (ledger.windows, ledger.events) == before


def test_interaction_evidence_records_observation_history():
    history = RunHistory("interaction-history")
    history.start_segment("fixed_step", 0)
    ledger = SocialInteractionEvidence()
    ledger.bind_history_recorder(RunHistoryRecorder(history))
    ledger.record_window("a", "b", 1, complete=True)
    ledger.record_interaction("a", "b", 1, "cooperation")

    observations = [
        item.payload for item in history.records if item.kind == "observation"
    ]
    assert [item["observation_type"] for item in observations] == [
        "interaction_observation_window",
        "typed_social_interaction",
    ]
    assert observations[1]["data"]["interaction_type"] == "cooperation"


def test_history_recorder_binding_validation():
    with pytest.raises(TypeError, match="history_recorder"):
        SocialInteractionEvidence(object())

    ledger = SocialInteractionEvidence()
    with pytest.raises(TypeError, match="recorder"):
        ledger.bind_history_recorder(object())
