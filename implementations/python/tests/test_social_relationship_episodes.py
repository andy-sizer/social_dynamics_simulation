"""API, lifecycle and invariant tests for explicit relationship episodes."""

from dataclasses import FrozenInstanceError

import pytest

from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryError,
    RunHistoryRecorder,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


def test_empty_ledger_and_immutable_snapshots():
    ledger = RelationshipEpisodeLedger()
    assert ledger.episodes == ()
    assert ledger.events == ()
    assert ledger.active_at(0) == ()
    assert ledger.history_for("a") == ()


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_id", ""),
        ("source_id", " "),
        ("source_id", None),
        ("source_id", 2),
        ("target_id", ""),
        ("target_id", " "),
        ("target_id", None),
        ("relationship_type", ""),
        ("relationship_type", " "),
        ("evidence_ref", ""),
        ("evidence_ref", " "),
    ],
)
def test_start_rejects_invalid_text_fields(field, value):
    values = dict(
        source_id="a",
        target_id="b",
        relationship_type="kinship",
        start_tick=0,
        evidence_ref="dataset:1",
    )
    values[field] = value
    with pytest.raises(ValueError):
        RelationshipEpisodeLedger().start_episode(**values)


@pytest.mark.parametrize("tick", [-1, True, 1.5, "1"])
def test_start_rejects_invalid_ticks(tick):
    with pytest.raises(ValueError):
        RelationshipEpisodeLedger().start_episode("a", "b", "kinship", tick, "src")


def test_start_rejects_self_relationship_and_non_boolean_direction():
    ledger = RelationshipEpisodeLedger()
    with pytest.raises(ValueError, match="distinct"):
        ledger.start_episode("a", "a", "kinship", 0, "src")
    with pytest.raises(ValueError, match="boolean"):
        ledger.start_episode("a", "b", "kinship", 0, "src", directed=1)


def test_undirected_pair_is_canonical_and_directional_pair_is_preserved():
    ledger = RelationshipEpisodeLedger()
    undirected = ledger.start_episode("z", "a", "kinship", 0, "genealogy")
    directed = ledger.start_episode(
        "z", "a", "caregiver", 0, "field-note", directed=True
    )
    assert (undirected.source_id, undirected.target_id, undirected.directed) == (
        "a",
        "z",
        False,
    )
    assert (directed.source_id, directed.target_id, directed.directed) == (
        "z",
        "a",
        True,
    )


def test_same_undirected_identity_rejects_reversed_duplicate_while_active():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "source-1")
    before = (ledger.episodes, ledger.events)
    with pytest.raises(ValueError, match="already active"):
        ledger.start_episode("b", "a", "kinship", 1, "source-2")
    assert (ledger.episodes, ledger.events) == before


def test_directed_relationships_are_not_collapsed():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 0, "source-1", directed=True)
    reverse = ledger.start_episode("b", "a", "care", 0, "source-2", directed=True)
    assert reverse.episode_id == 2


def test_different_types_can_coexist_for_same_pair():
    ledger = RelationshipEpisodeLedger()
    first = ledger.start_episode("a", "b", "kinship", 0, "source-1")
    second = ledger.start_episode("b", "a", "cooperation", 0, "source-2")
    assert (first.episode_id, second.episode_id) == (1, 2)


def test_start_rejects_time_regression_atomically():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 3, "source-1")
    before = (ledger.episodes, ledger.events)
    with pytest.raises(ValueError, match="precede"):
        ledger.start_episode("c", "d", "care", 2, "source-2")
    assert (ledger.episodes, ledger.events) == before


@pytest.mark.parametrize("episode_id", [0, -1, True, 1.5, "1"])
def test_end_rejects_invalid_episode_ids(episode_id):
    with pytest.raises(ValueError):
        RelationshipEpisodeLedger().end_episode(episode_id, 2, "source")


@pytest.mark.parametrize("tick", [-1, True, 2.5, "2"])
def test_end_rejects_invalid_end_ticks(tick):
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "source")
    with pytest.raises(ValueError):
        ledger.end_episode(1, tick, "end-source")


def test_end_rejects_invalid_evidence_and_unknown_episode():
    ledger = RelationshipEpisodeLedger()
    with pytest.raises(ValueError, match="non-empty"):
        ledger.end_episode(1, 1, "")
    with pytest.raises(ValueError, match="unknown"):
        ledger.end_episode(1, 1, "source")


def test_end_rejects_end_at_or_before_start():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 2, "source")
    with pytest.raises(ValueError, match="after its start"):
        ledger.end_episode(1, 2, "end")
    assert ledger.events[-1].event_type == "RELATIONSHIP_STARTED"


def test_close_emits_event_and_uses_end_evidence_reference():
    ledger = RelationshipEpisodeLedger()
    original = ledger.start_episode("a", "b", "kinship", 0, "source-start")
    with pytest.raises(FrozenInstanceError):
        original.end_tick = 3
    closed = ledger.end_episode(1, 3, "source-end")
    assert closed.end_tick == 3
    assert closed.evidence_ref == "source-end"
    assert tuple(event.event_type for event in ledger.events) == (
        "RELATIONSHIP_STARTED",
        "RELATIONSHIP_ENDED",
    )
    assert tuple(event.sequence for event in ledger.events) == (1, 2)


def test_cannot_close_episode_twice_or_regress_event_time():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 1, "source")
    ledger.end_episode(1, 3, "end")
    with pytest.raises(ValueError, match="already closed"):
        ledger.end_episode(1, 4, "end-again")
    with pytest.raises(ValueError, match="precede"):
        ledger.start_episode("c", "d", "care", 2, "late-record")


def test_new_episode_can_start_at_previous_half_open_end():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "source-1")
    ledger.end_episode(1, 4, "source-end")
    next_episode = ledger.start_episode("b", "a", "kinship", 4, "source-2")
    assert next_episode.episode_id == 2
    assert ledger.active_at(3) == (ledger.episodes[0],)
    assert ledger.active_at(4) == (next_episode,)


def test_active_at_uses_half_open_intervals_and_is_sorted():
    ledger = RelationshipEpisodeLedger()
    first = ledger.start_episode("a", "b", "kinship", 0, "s1")
    second = ledger.start_episode("a", "c", "care", 1, "s2", directed=True)
    ledger.end_episode(first.episode_id, 3, "s3")
    closed_first = ledger.episodes[0]
    assert ledger.active_at(0) == (closed_first,)
    assert ledger.active_at(1) == (closed_first, second)
    assert ledger.active_at(3) == (second,)


def test_history_for_returns_both_roles_and_rejects_invalid_id():
    ledger = RelationshipEpisodeLedger()
    first = ledger.start_episode("a", "b", "kinship", 0, "s1")
    ledger.start_episode("c", "a", "care", 1, "s2", directed=True)
    assert ledger.history_for("a") == (
        first,
        ledger.episodes[1],
    )
    with pytest.raises(ValueError):
        ledger.history_for(" ")


def test_events_preserve_evidence_and_relationship_identity():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "genealogy:17")
    ledger.end_episode(1, 2, "genealogy:18")
    assert ledger.events[0].evidence_ref == "genealogy:17"
    assert ledger.events[1].evidence_ref == "genealogy:18"
    assert ledger.events[1].relationship_type == "kinship"


def test_relationship_ledger_records_lifecycle_events_in_run_history():
    history = RunHistory("relationship-history")
    history.start_segment("fixed_step", 0)
    ledger = RelationshipEpisodeLedger(RunHistoryRecorder(history))
    episode = ledger.start_episode("a", "b", "kinship", 1, "evidence-1")
    ledger.end_episode(episode.episode_id, 2, "evidence-2")

    events = [item.payload for item in history.records if item.kind == "model_event"]
    assert [item["event_type"] for item in events] == [
        "RELATIONSHIP_STARTED",
        "RELATIONSHIP_ENDED",
    ]
    assert events[0]["data"]["episode_id"] == episode.episode_id


def test_relationship_history_failure_prevents_partial_episode_mutation():
    history = RunHistory("relationship-history-failure")
    history.start_segment("fixed_step", 2)
    ledger = RelationshipEpisodeLedger(RunHistoryRecorder(history))

    with pytest.raises(RunHistoryError, match="non-decreasing"):
        ledger.start_episode("a", "b", "kinship", 1, "evidence-1")

    assert ledger.episodes == ()
    assert ledger.events == ()


def test_history_recorder_binding_validation_and_detach():
    with pytest.raises(TypeError, match="history_recorder"):
        RelationshipEpisodeLedger(object())

    ledger = RelationshipEpisodeLedger()
    with pytest.raises(TypeError, match="recorder"):
        ledger.bind_history_recorder(object())

    history = RunHistory("relationship-recorder-binding")
    history.start_segment("fixed_step", 0)
    ledger.bind_history_recorder(RunHistoryRecorder(history))
    episode = ledger.start_episode("a", "b", "kinship", 1, "start-source")
    ledger.bind_history_recorder(None)
    ledger.end_episode(episode.episode_id, 2, "end-source")

    model_events = [item for item in history.records if item.kind == "model_event"]
    assert [item.payload["event_type"] for item in model_events] == [
        "RELATIONSHIP_STARTED"
    ]
    assert [item.event_type for item in ledger.events] == [
        "RELATIONSHIP_STARTED",
        "RELATIONSHIP_ENDED",
    ]
