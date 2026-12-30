"""Pure adapters for explicit V3 registry lifecycle events.

These adapters expose existing registry records as structured event records.
They do not generate social events, mutate registries, persist output, or
establish chronology between different producer streams.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

from social_dynamics_simulation.social.groups.model import RegistryEvent
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisode,
    RelationshipEvent,
)

PayloadValue: TypeAlias = str | int | bool | None


@dataclass(frozen=True)
class EventEntityReference:
    """Typed reference to an entity represented by a registry event."""

    entity_type: str
    entity_id: str


@dataclass(frozen=True)
class RegistryEventRecord:
    """Immutable, structured view of one explicit registry state change."""

    event_id: tuple[str, str, int]
    run_id: str
    producer_stream_id: str
    producer_sequence: int
    event_type_id: str
    schema_version: int
    record_class: str
    provenance_kind: str
    producer_operation: str
    simulation_time: int
    time_unit: str
    entity_refs: tuple[EventEntityReference, ...]
    payload: tuple[tuple[str, PayloadValue], ...]


_GROUP_EVENT_TYPES = {
    "GROUP_CREATED": "sds.registry.group.created",
    "MEMBER_JOINED": "sds.registry.group.member_joined",
    "MEMBER_LEFT": "sds.registry.group.member_left",
    "GROUP_DISSOLVED": "sds.registry.group.dissolved",
    "PARTY_CREATED": "sds.registry.party.created",
    "PARTY_MEMBER_JOINED": "sds.registry.party.member_joined",
    "PARTY_MEMBER_LEFT": "sds.registry.party.member_left",
    "PARTY_CLOSED": "sds.registry.party.closed",
}

_RELATIONSHIP_EVENT_TYPES = {
    "RELATIONSHIP_STARTED": "sds.registry.relationship.started",
    "RELATIONSHIP_ENDED": "sds.registry.relationship.ended",
}


def _require_context(run_id: str, producer_stream_id: str, time_unit: str) -> None:
    for name, value in (
        ("run_id", run_id),
        ("producer_stream_id", producer_stream_id),
        ("time_unit", time_unit),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")


def _validate_sequence(sequence: int, previous: int) -> None:
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 1:
        raise ValueError("producer sequence must be a positive integer")
    if sequence <= previous:
        raise ValueError("producer sequences must be strictly increasing")


def _record(
    *,
    run_id: str,
    producer_stream_id: str,
    sequence: int,
    event_type_id: str,
    producer_operation: str,
    tick: int,
    time_unit: str,
    entity_refs: tuple[EventEntityReference, ...],
    payload: tuple[tuple[str, PayloadValue], ...] = (),
    provenance_kind: str,
) -> RegistryEventRecord:
    if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
        raise ValueError("simulation tick must be a non-negative integer")
    return RegistryEventRecord(
        event_id=(run_id, producer_stream_id, sequence),
        run_id=run_id,
        producer_stream_id=producer_stream_id,
        producer_sequence=sequence,
        event_type_id=event_type_id,
        schema_version=1,
        record_class="registry_state_change",
        provenance_kind=provenance_kind,
        producer_operation=producer_operation,
        simulation_time=tick,
        time_unit=time_unit,
        entity_refs=entity_refs,
        payload=payload,
    )


def adapt_group_registry_events(
    events: tuple[RegistryEvent, ...] | list[RegistryEvent],
    *,
    run_id: str,
    producer_stream_id: str,
    time_unit: str,
) -> tuple[RegistryEventRecord, ...]:
    """Adapt group/party registry events, preserving their local sequence."""
    _require_context(run_id, producer_stream_id, time_unit)
    records: list[RegistryEventRecord] = []
    previous = 0

    for event in events:
        _validate_sequence(event.sequence, previous)
        previous = event.sequence
        event_type_id = _GROUP_EVENT_TYPES.get(event.event_type)
        if event_type_id is None:
            raise ValueError(f"unsupported group registry event: {event.event_type}")

        refs: list[EventEntityReference] = []
        if event.individual_id is not None:
            refs.append(EventEntityReference("individual", event.individual_id))
        if event.group_id is not None:
            refs.append(EventEntityReference("group", event.group_id))
        if event.party_id is not None:
            refs.append(EventEntityReference("party", event.party_id))

        payload: list[tuple[str, PayloadValue]] = []
        if event.membership_id is not None:
            payload.append(("membership_id", event.membership_id))
        if event.party_membership_id is not None:
            payload.append(("party_membership_id", event.party_membership_id))
        if event.reason is not None:
            key = "activity" if event.event_type == "PARTY_CREATED" else "reason"
            payload.append((key, event.reason))

        records.append(
            _record(
                run_id=run_id,
                producer_stream_id=producer_stream_id,
                sequence=event.sequence,
                event_type_id=event_type_id,
                producer_operation=event.event_type,
                tick=event.tick,
                time_unit=time_unit,
                entity_refs=tuple(refs),
                payload=tuple(payload),
                provenance_kind="unknown",
            )
        )

    return tuple(records)


def adapt_relationship_events(
    events: tuple[RelationshipEvent, ...] | list[RelationshipEvent],
    episodes: tuple[RelationshipEpisode, ...] | list[RelationshipEpisode],
    *,
    run_id: str,
    producer_stream_id: str,
    time_unit: str,
) -> tuple[RegistryEventRecord, ...]:
    """Adapt relationship events, resolving direction from episode snapshots."""
    _require_context(run_id, producer_stream_id, time_unit)
    episode_by_id: dict[int, RelationshipEpisode] = {}
    for episode in episodes:
        if episode.episode_id in episode_by_id:
            raise ValueError(f"duplicate relationship episode: {episode.episode_id}")
        episode_by_id[episode.episode_id] = episode

    records: list[RegistryEventRecord] = []
    previous = 0
    for event in events:
        _validate_sequence(event.sequence, previous)
        previous = event.sequence
        event_type_id = _RELATIONSHIP_EVENT_TYPES.get(event.event_type)
        if event_type_id is None:
            raise ValueError(f"unsupported relationship event: {event.event_type}")
        episode = episode_by_id.get(event.episode_id)
        if episode is None:
            raise ValueError(f"missing relationship episode: {event.episode_id}")
        if (
            event.source_id != episode.source_id
            or event.target_id != episode.target_id
            or event.relationship_type != episode.relationship_type
        ):
            raise ValueError("relationship event does not match its episode")

        if event.event_type == "RELATIONSHIP_STARTED":
            if event.tick != episode.start_tick:
                raise ValueError(
                    "relationship start event tick does not match episode start_tick"
                )
        else:
            if episode.end_tick is None:
                raise ValueError("relationship end event refers to an active episode")
            if event.tick != episode.end_tick:
                raise ValueError(
                    "relationship end event tick does not match episode end_tick"
                )

        records.append(
            _record(
                run_id=run_id,
                producer_stream_id=producer_stream_id,
                sequence=event.sequence,
                event_type_id=event_type_id,
                producer_operation=event.event_type,
                tick=event.tick,
                time_unit=time_unit,
                entity_refs=(
                    EventEntityReference("individual", episode.source_id),
                    EventEntityReference("individual", episode.target_id),
                ),
                payload=(
                    ("episode_id", episode.episode_id),
                    ("relationship_type", episode.relationship_type),
                    ("directed", episode.directed),
                    ("evidence_ref", event.evidence_ref),
                ),
                provenance_kind="externally_supplied",
            )
        )

    return tuple(records)
