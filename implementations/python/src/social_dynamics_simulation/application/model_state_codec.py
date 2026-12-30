"""Portable, versioned data-only codec for the complete V3 provider state.

The codec uses each ledger's public evidence/event surface and reconstructs
ledgers through their public mutation APIs. Recorder bindings are deliberately
excluded: they are run-scoped runtime resources and must be rebound after
restore or scheduler transfer. No Python object or executable code is stored.
"""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
from math import isfinite

from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
)
from social_dynamics_simulation.core.persistence import CheckpointError
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


def _json_value(value: object, path: str = "$") -> object:
    """Copy and validate JSON values without silently coercing mapping keys."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not isfinite(value):
            raise CheckpointError(f"non-finite number at {path}")
        return value
    if isinstance(value, Mapping):
        result: dict[str, object] = {}
        for key, child in value.items():
            if not isinstance(key, str):
                raise CheckpointError(f"non-string mapping key at {path}")
            result[key] = _json_value(child, f"{path}.{key}")
        return result
    if isinstance(value, (list, tuple)):
        return [
            _json_value(child, f"{path}[{index}]") for index, child in enumerate(value)
        ]
    raise CheckpointError(f"non-JSON value at {path}: {type(value).__name__}")


def _records(value: object, label: str) -> list[dict[str, object]]:
    if not isinstance(value, list) or any(
        not isinstance(item, Mapping) for item in value
    ):
        raise CheckpointError(f"{label} must be a list of objects")
    return [dict(item) for item in value]


def _group_state(ledger: GroupRegistry) -> dict[str, object]:
    return {
        "individuals": list(ledger.individuals),
        "events": [_json_value(asdict(item)) for item in ledger.events],
    }


def _restore_groups(payload: Mapping[str, object]) -> GroupRegistry:
    if set(payload) != {"individuals", "events"}:
        raise CheckpointError("group registry state fields are invalid")
    individuals = payload["individuals"]
    if (
        not isinstance(individuals, list)
        or any(not isinstance(item, str) or not item.strip() for item in individuals)
        or len(set(individuals)) != len(individuals)
        or individuals != sorted(individuals)
    ):
        raise CheckpointError("group registry individual inventory is invalid")
    ledger = GroupRegistry()
    events = _records(payload["events"], "group events")
    logged_individuals = {
        event.get("individual_id")
        for event in events
        if event.get("event_type") == "INDIVIDUAL_ADDED"
    }
    if not logged_individuals.issubset(set(individuals)):
        raise CheckpointError("group event log references an unknown individual")
    for individual_id in individuals:
        if individual_id not in logged_individuals:
            ledger.add_individual(individual_id)
    for event in events:
        kind = event.get("event_type")
        tick = event.get("tick")
        if kind == "INDIVIDUAL_ADDED":
            ledger.add_individual(event["individual_id"], tick)
        elif kind == "GROUP_CREATED":
            ledger.create_group(event["group_id"], tick)
        elif kind == "MEMBER_JOINED":
            ledger.join_group(
                event["individual_id"], event["group_id"], tick, event.get("reason")
            )
        elif kind == "MEMBER_LEFT":
            ledger.leave_group(
                event["individual_id"], event["group_id"], tick, event.get("reason")
            )
        elif kind == "GROUP_DISSOLVED":
            ledger.dissolve_group(event["group_id"], tick)
        elif kind == "PARTY_CREATED":
            ledger.create_party(event["party_id"], tick, event.get("reason"))
        elif kind == "PARTY_MEMBER_JOINED":
            ledger.join_party(event["individual_id"], event["party_id"], tick)
        elif kind == "PARTY_MEMBER_LEFT":
            ledger.leave_party(event["individual_id"], event["party_id"], tick)
        elif kind == "PARTY_CLOSED":
            ledger.close_party(event["party_id"], tick)
        else:
            raise CheckpointError(f"unknown group registry event type: {kind!r}")
    if list(ledger.individuals) != individuals:
        raise CheckpointError("group registry individual inventory is inconsistent")
    return ledger


def _relationship_state(ledger: RelationshipEpisodeLedger) -> dict[str, object]:
    return {
        "episodes": [_json_value(asdict(item)) for item in ledger.episodes],
        "events": [_json_value(asdict(item)) for item in ledger.events],
    }


def _restore_relationships(payload: Mapping[str, object]) -> RelationshipEpisodeLedger:
    if set(payload) != {"episodes", "events"}:
        raise CheckpointError("relationship ledger state fields are invalid")
    episodes = _records(payload["episodes"], "relationship episodes")
    by_id = {item["episode_id"]: item for item in episodes}
    ledger = RelationshipEpisodeLedger()
    for event in _records(payload["events"], "relationship events"):
        episode_id = event.get("episode_id")
        episode = by_id.get(episode_id)
        if episode is None:
            raise CheckpointError("relationship event references an unknown episode")
        if event.get("event_type") == "RELATIONSHIP_STARTED":
            ledger.start_episode(
                event["source_id"],
                event["target_id"],
                event["relationship_type"],
                event["tick"],
                event["evidence_ref"],
                directed=episode["directed"],
            )
        elif event.get("event_type") == "RELATIONSHIP_ENDED":
            ledger.end_episode(episode_id, event["tick"], event["evidence_ref"])
        else:
            raise CheckpointError("unknown relationship event type")
    if [_json_value(asdict(item)) for item in ledger.episodes] != episodes:
        raise CheckpointError(
            "relationship episodes are inconsistent with their event log"
        )
    return ledger


def _interaction_state(ledger: SocialInteractionEvidence) -> dict[str, object]:
    return {
        "windows": [_json_value(asdict(item)) for item in ledger.windows],
        "events": [_json_value(asdict(item)) for item in ledger.events],
    }


def _restore_interactions(payload: Mapping[str, object]) -> SocialInteractionEvidence:
    if set(payload) != {"windows", "events"}:
        raise CheckpointError("interaction ledger state fields are invalid")
    ledger = SocialInteractionEvidence()
    for item in _records(payload["windows"], "interaction windows"):
        pair = item.get("pair")
        if not isinstance(pair, list) or len(pair) != 2:
            raise CheckpointError("interaction window pair is invalid")
        ledger.record_window(pair[0], pair[1], item["tick"], complete=item["complete"])
    for item in _records(payload["events"], "interaction events"):
        ledger.record_interaction(
            item["actor_id"],
            item["target_id"],
            item["tick"],
            item["interaction_type"],
        )
    if [_json_value(asdict(item)) for item in ledger.events] != _records(
        payload["events"], "interaction events"
    ):
        raise CheckpointError("interaction event IDs or ordering are inconsistent")
    return ledger


def _observation_state(ledger: ObservationEvidenceLedger) -> dict[str, object]:
    return {"reports": [_json_value(asdict(item)) for item in ledger.reports]}


def _restore_observations(payload: Mapping[str, object]) -> ObservationEvidenceLedger:
    if set(payload) != {"reports"}:
        raise CheckpointError("observation ledger state fields are invalid")
    ledger = ObservationEvidenceLedger()
    for item in _records(payload["reports"], "observation reports"):
        pair = item.get("pair")
        if not isinstance(pair, list) or len(pair) != 2:
            raise CheckpointError("observation report pair is invalid")
        ledger.record(
            pair[0],
            pair[1],
            item["construct"],
            item["status"],
            item["observer_id"],
            item["method"],
            item["protocol_id"],
            item["sample_start_tick"],
            item["sample_end_tick"],
            item["evidence_ref"],
            event_earliest_tick=item["event_earliest_tick"],
            event_latest_tick=item["event_latest_tick"],
            effort=item["effort"],
            effort_unit=item["effort_unit"],
        )
    if [_json_value(asdict(item)) for item in ledger.reports] != _records(
        payload["reports"], "observation reports"
    ):
        raise CheckpointError("observation report IDs or ordering are inconsistent")
    return ledger


def _affiliation_state(ledger: AffiliationExperiment) -> dict[str, object]:
    return {
        "opportunities": [_json_value(asdict(item)) for item in ledger.opportunities],
        "observations": [_json_value(asdict(item)) for item in ledger.observations],
    }


def _restore_affiliations(payload: Mapping[str, object]) -> AffiliationExperiment:
    if set(payload) != {"opportunities", "observations"}:
        raise CheckpointError("affiliation ledger state fields are invalid")
    ledger = AffiliationExperiment()
    for item in _records(payload["opportunities"], "affiliation opportunities"):
        pair = item.get("pair")
        if not isinstance(pair, list) or len(pair) != 2:
            raise CheckpointError("affiliation opportunity pair is invalid")
        ledger.record_opportunity(pair[0], pair[1], item["tick"])
    for item in _records(payload["observations"], "affiliation observations"):
        pair = item.get("pair")
        if not isinstance(pair, list) or len(pair) != 2:
            raise CheckpointError("affiliation observation pair is invalid")
        ledger.record_association(pair[0], pair[1], item["tick"], item["associated"])
    if [_json_value(asdict(item)) for item in ledger.observations] != _records(
        payload["observations"], "affiliation observations"
    ):
        raise CheckpointError(
            "affiliation observations are inconsistent with opportunities"
        )
    return ledger


class V3ModelProviderStateCodec:
    """StateCodec for a complete V3 provider state; schema changes are explicit."""

    component_id = "sds.v3.model-provider-state"
    schema_version = "sds-v3-model-provider-state-v1"

    def encode(self, state: object) -> Mapping[str, object]:
        if not isinstance(state, V3ModelProviderState):
            raise TypeError("state must be a V3ModelProviderState")
        producers = state.history_producers
        return {
            "application_state": _json_value(
                state.application_state, "$.application_state"
            ),
            "producers": {
                "groups": _group_state(producers.groups),
                "relationships": _relationship_state(producers.relationships),
                "interactions": _interaction_state(producers.interactions),
                "observations": _observation_state(producers.observations),
                "affiliations": _affiliation_state(producers.affiliations),
            },
        }

    def decode(self, payload: Mapping[str, object]) -> V3ModelProviderState:
        if not isinstance(payload, Mapping) or set(payload) != {
            "application_state",
            "producers",
        }:
            raise CheckpointError("V3 provider state fields are invalid")
        producers_payload = payload["producers"]
        expected = {
            "groups",
            "relationships",
            "interactions",
            "observations",
            "affiliations",
        }
        if (
            not isinstance(producers_payload, Mapping)
            or set(producers_payload) != expected
        ):
            raise CheckpointError(
                "V3 producer inventory is incomplete or contains unknown roles"
            )
        producers = V3ModelHistoryProducers(
            groups=_restore_groups(producers_payload["groups"]),
            relationships=_restore_relationships(producers_payload["relationships"]),
            interactions=_restore_interactions(producers_payload["interactions"]),
            observations=_restore_observations(producers_payload["observations"]),
            affiliations=_restore_affiliations(producers_payload["affiliations"]),
        )
        application_state = _json_value(
            payload["application_state"], "$.application_state"
        )
        return V3ModelProviderState(application_state, producers)
