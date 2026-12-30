"""Contract tests for pure explicit registry-event adapters."""

from dataclasses import FrozenInstanceError, replace

import pytest

from social_dynamics_simulation.application.registry_event_adapters import (
    EventEntityReference,
    adapt_group_registry_events,
    adapt_relationship_events,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


def test_group_adapter_maps_all_registry_event_types_and_preserves_sequence():
    registry = GroupRegistry()
    registry.add_individual("i1")
    registry.create_group("g1", 0)
    registry.join_group("i1", "g1", 1, "voluntary")
    registry.leave_group("i1", "g1", 2, "departure")
    registry.dissolve_group("g1", 2)
    registry.create_party("p1", 3, "foraging")
    registry.join_party("i1", "p1", 4)
    registry.leave_party("i1", "p1", 5)
    registry.close_party("p1", 5)

    records = adapt_group_registry_events(
        registry.events,
        run_id="run-a",
        producer_stream_id="groups-1",
        time_unit="tick",
    )
    assert [record.event_type_id for record in records] == [
        "sds.registry.group.created",
        "sds.registry.group.member_joined",
        "sds.registry.group.member_left",
        "sds.registry.group.dissolved",
        "sds.registry.party.created",
        "sds.registry.party.member_joined",
        "sds.registry.party.member_left",
        "sds.registry.party.closed",
    ]
    assert [record.producer_sequence for record in records] == list(range(1, 9))
    assert records[4].payload == (("activity", "foraging"),)
    assert records[1].provenance_kind == "unknown"
    assert records[0].event_id == ("run-a", "groups-1", 1)


def test_relationship_adapter_uses_episode_direction_and_preserves_end_evidence():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 1, "source-start", directed=True)
    ledger.end_episode(1, 4, "source-end")

    records = adapt_relationship_events(
        ledger.events,
        ledger.episodes,
        run_id="run-a",
        producer_stream_id="relationships-1",
        time_unit="tick",
    )
    assert [record.event_type_id for record in records] == [
        "sds.registry.relationship.started",
        "sds.registry.relationship.ended",
    ]
    assert records[0].payload == (
        ("episode_id", 1),
        ("relationship_type", "care"),
        ("directed", True),
        ("evidence_ref", "source-start"),
    )
    assert records[1].payload[-1] == ("evidence_ref", "source-end")
    assert records[0].provenance_kind == "externally_supplied"


def test_adapters_are_pure_and_return_immutable_records():
    registry = GroupRegistry()
    registry.create_group("g1", 0)
    before = registry.events
    records = adapt_group_registry_events(
        registry.events,
        run_id="r",
        producer_stream_id="s",
        time_unit="tick",
    )
    assert registry.events == before
    with pytest.raises(FrozenInstanceError):
        records[0].producer_sequence = 99


@pytest.mark.parametrize(
    "run_id,stream,time_unit",
    [
        ("", "s", "tick"),
        ("r", "", "tick"),
        ("r", "s", ""),
    ],
)
def test_group_adapter_requires_caller_supplied_context(run_id, stream, time_unit):
    with pytest.raises(ValueError, match="non-empty"):
        adapt_group_registry_events(
            (),
            run_id=run_id,
            producer_stream_id=stream,
            time_unit=time_unit,
        )


def test_adapter_rejects_non_increasing_sequence():
    registry = GroupRegistry()
    registry.create_group("g1", 0)
    registry.create_group("g2", 1)
    bad = (registry.events[0], replace(registry.events[1], sequence=1))
    with pytest.raises(ValueError, match="strictly increasing"):
        adapt_group_registry_events(
            bad,
            run_id="r",
            producer_stream_id="s",
            time_unit="tick",
        )


def test_relationship_adapter_rejects_missing_or_mismatched_episode():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "source")
    event = ledger.events[0]
    with pytest.raises(ValueError, match="missing relationship episode"):
        adapt_relationship_events(
            (event,),
            (),
            run_id="r",
            producer_stream_id="s",
            time_unit="tick",
        )
    with pytest.raises(ValueError, match="does not match"):
        adapt_relationship_events(
            (replace(event, source_id="x"),),
            ledger.episodes,
            run_id="r",
            producer_stream_id="s",
            time_unit="tick",
        )


def test_relationship_adapter_rejects_unknown_event_type():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "kinship", 0, "source")
    event = replace(ledger.events[0], event_type="UNRECOGNISED")
    with pytest.raises(ValueError, match="unsupported relationship event"):
        adapt_relationship_events(
            (event,),
            ledger.episodes,
            run_id="r",
            producer_stream_id="s",
            time_unit="tick",
        )


def test_distinct_streams_have_no_cross_stream_sequence_or_ordering():
    groups = GroupRegistry()
    groups.create_group("g1", 1)
    relationships = RelationshipEpisodeLedger()
    relationships.start_episode("a", "b", "kinship", 1, "source")
    group_record = adapt_group_registry_events(
        groups.events,
        run_id="r",
        producer_stream_id="groups",
        time_unit="tick",
    )[0]
    relationship_record = adapt_relationship_events(
        relationships.events,
        relationships.episodes,
        run_id="r",
        producer_stream_id="relationships",
        time_unit="tick",
    )[0]
    assert group_record.simulation_time == relationship_record.simulation_time
    assert group_record.event_id[1] != relationship_record.event_id[1]
    assert group_record.producer_sequence == relationship_record.producer_sequence == 1
    assert not hasattr(group_record, "global_sequence")
    assert not hasattr(relationship_record, "global_sequence")


def test_relationship_start_event_tick_must_match_episode_start_tick():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 3, "source")
    bad_event = replace(ledger.events[0], tick=4)

    with pytest.raises(ValueError, match="start event tick does not match"):
        adapt_relationship_events(
            (bad_event,),
            ledger.episodes,
            run_id="r",
            producer_stream_id="relationships",
            time_unit="tick",
        )


def test_relationship_end_event_tick_must_match_episode_end_tick():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 3, "source-start")
    ledger.end_episode(1, 7, "source-end")
    bad_event = replace(ledger.events[1], tick=8)

    with pytest.raises(ValueError, match="end event tick does not match"):
        adapt_relationship_events(
            (bad_event,),
            ledger.episodes,
            run_id="r",
            producer_stream_id="relationships",
            time_unit="tick",
        )


def test_relationship_end_event_is_rejected_for_active_episode():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 3, "source-start")
    active_episode = ledger.episodes[0]
    fabricated_end = replace(
        ledger.events[0],
        event_type="RELATIONSHIP_ENDED",
        tick=5,
        evidence_ref="source-end",
    )

    with pytest.raises(ValueError, match="refers to an active episode"):
        adapt_relationship_events(
            (fabricated_end,),
            (active_episode,),
            run_id="r",
            producer_stream_id="relationships",
            time_unit="tick",
        )


def test_group_adapter_returns_empty_tuple_for_empty_events():
    assert (
        adapt_group_registry_events(
            (),
            run_id="r",
            producer_stream_id="groups",
            time_unit="tick",
        )
        == ()
    )


def test_relationship_adapter_handles_empty_events_and_multiple_episodes():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 1, "source-1")
    ledger.start_episode("c", "d", "exchange", 2, "source-2")

    assert (
        adapt_relationship_events(
            (),
            ledger.episodes,
            run_id="r",
            producer_stream_id="relationships",
            time_unit="tick",
        )
        == ()
    )
    records = adapt_relationship_events(
        ledger.events,
        ledger.episodes,
        run_id="r",
        producer_stream_id="relationships",
        time_unit="tick",
    )
    assert len(records) == 2
    assert [record.payload[1] for record in records] == [
        ("relationship_type", "care"),
        ("relationship_type", "exchange"),
    ]


def test_relationship_adapter_rejects_duplicate_episode_identifiers():
    ledger = RelationshipEpisodeLedger()
    ledger.start_episode("a", "b", "care", 1, "source")
    episode = ledger.episodes[0]

    with pytest.raises(ValueError, match="duplicate relationship episode"):
        adapt_relationship_events(
            ledger.events,
            (episode, episode),
            run_id="r",
            producer_stream_id="relationships",
            time_unit="tick",
        )


@pytest.mark.parametrize("sequence", [True, 0, -1, 1.5, "1"])
def test_group_adapter_rejects_invalid_producer_sequences(sequence):
    registry = GroupRegistry()
    registry.create_group("g1", 0)
    invalid_event = replace(registry.events[0], sequence=sequence)

    with pytest.raises(ValueError, match="positive integer"):
        adapt_group_registry_events(
            (invalid_event,),
            run_id="r",
            producer_stream_id="groups",
            time_unit="tick",
        )


@pytest.mark.parametrize("tick", [True, -1, 1.5, "1"])
def test_group_adapter_rejects_invalid_simulation_ticks(tick):
    registry = GroupRegistry()
    registry.create_group("g1", 0)
    invalid_event = replace(registry.events[0], tick=tick)

    with pytest.raises(ValueError, match="non-negative integer"):
        adapt_group_registry_events(
            (invalid_event,),
            run_id="r",
            producer_stream_id="groups",
            time_unit="tick",
        )


def test_group_adapter_preserves_entity_references_for_group_and_party_events():
    registry = GroupRegistry()
    registry.add_individual("i1")
    registry.create_group("g1", 0)
    registry.join_group("i1", "g1", 1)
    registry.create_party("p1", 2, "foraging")

    records = adapt_group_registry_events(
        registry.events,
        run_id="r",
        producer_stream_id="groups",
        time_unit="tick",
    )
    assert records[0].entity_refs == (EventEntityReference("group", "g1"),)
    assert records[1].entity_refs == (
        EventEntityReference("individual", "i1"),
        EventEntityReference("group", "g1"),
    )
    assert records[2].entity_refs == (EventEntityReference("party", "p1"),)


def test_group_adapter_rejects_unsupported_event_type():
    registry = GroupRegistry()
    registry.create_group("g1", 0)
    invalid_event = replace(registry.events[0], event_type="UNRECOGNISED")

    with pytest.raises(ValueError, match="unsupported group registry event"):
        adapt_group_registry_events(
            (invalid_event,),
            run_id="r",
            producer_stream_id="groups",
            time_unit="tick",
        )
