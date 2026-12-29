"""Shared, versioned runtime event and process observation records."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass


def _require_identifier(value: object, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")


def _require_tick(value: object) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("tick must be a non-negative integer")


def _validate_json_object(value: str, label: str) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a JSON object string")
    try:
        decoded = json.loads(value)
        if not isinstance(decoded, dict):
            raise ValueError(f"{label} must encode a JSON object")
        json.dumps(decoded, allow_nan=False)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a finite JSON object") from exc


@dataclass(frozen=True, slots=True)
class EventObservation:
    """Immutable, versioned record of one discrete runtime event."""

    schema_version: str
    event_id: str
    run_id: str
    tick: int
    event_type: str
    label: str
    source_subsystem: str
    data_schema_version: str
    data_json: str
    related_feature_ids: tuple[str, ...] = ()
    related_layer_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.schema_version != "sds-event-observation-v1":
            raise ValueError("unsupported event observation schema")
        for label, value in (
            ("event_id", self.event_id),
            ("run_id", self.run_id),
            ("event_type", self.event_type),
            ("label", self.label),
            ("source_subsystem", self.source_subsystem),
            ("data_schema_version", self.data_schema_version),
        ):
            _require_identifier(value, label)
        _require_tick(self.tick)
        _validate_json_object(self.data_json, "event data")
        for label, identifiers in (
            ("related_feature_ids", self.related_feature_ids),
            ("related_layer_ids", self.related_layer_ids),
        ):
            if not isinstance(identifiers, tuple) or any(
                not isinstance(identifier, str) or not identifier.strip()
                for identifier in identifiers
            ):
                raise ValueError(f"{label} must contain non-empty string IDs")
            if len(identifiers) != len(set(identifiers)):
                raise ValueError(f"{label} must be unique")


@dataclass(frozen=True, slots=True)
class ProcessObservation:
    """Immutable, versioned display/audit record for one process activation."""

    schema_version: str
    run_id: str
    tick: int
    process_id: str
    process_name: str
    protocol_version: str
    label: str
    diagnostics_json: str | None = None

    def __post_init__(self) -> None:
        if self.schema_version != "sds-process-observation-v1":
            raise ValueError("unsupported process observation schema")
        for label, value in (
            ("run_id", self.run_id),
            ("process_id", self.process_id),
            ("process_name", self.process_name),
            ("protocol_version", self.protocol_version),
            ("label", self.label),
        ):
            _require_identifier(value, label)
        _require_tick(self.tick)
        if self.diagnostics_json is not None:
            _validate_json_object(self.diagnostics_json, "process diagnostics")


def event_observation_payload(
    observation: EventObservation,
) -> dict[str, object]:
    """Return a JSON-compatible payload for one event observation."""
    if not isinstance(observation, EventObservation):
        raise TypeError("observation must be an EventObservation")
    return asdict(observation)


def process_observation_payload(
    observation: ProcessObservation,
) -> dict[str, object]:
    """Return a JSON-compatible payload for one process observation."""
    if not isinstance(observation, ProcessObservation):
        raise TypeError("observation must be a ProcessObservation")
    return asdict(observation)
