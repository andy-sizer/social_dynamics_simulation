"""Append-only, run-scoped event/process observation history and timeline pages."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import TypeAlias

from social_dynamics_simulation.core.observability import (
    EventObservation,
    ProcessObservation,
)

Observation: TypeAlias = EventObservation | ProcessObservation
_CURSOR_PREFIX = "sds-history-v1"
_MAX_PAGE_SIZE = 500


@dataclass(frozen=True, slots=True)
class HistoryRecord:
    """One immutable history entry; sequence records append order."""

    sequence: int
    record_id: str
    kind: str
    observation: Observation

    def __post_init__(self) -> None:
        if type(self.sequence) is not int or self.sequence < 0:
            raise ValueError("sequence must be a non-negative integer")
        if not isinstance(self.record_id, str) or not self.record_id.strip():
            raise ValueError("record_id must be a non-empty string")
        if self.kind == "event":
            if not isinstance(self.observation, EventObservation):
                raise ValueError("event records require EventObservation")
        elif self.kind == "process":
            if not isinstance(self.observation, ProcessObservation):
                raise ValueError("process records require ProcessObservation")
        else:
            raise ValueError("kind must be event or process")


@dataclass(frozen=True, slots=True)
class HistoryPage:
    """A stable page from a fixed history prefix."""

    records: tuple[HistoryRecord, ...]
    next_cursor: str | None
    snapshot_count: int
    has_more: bool


@dataclass(frozen=True, slots=True)
class ObservationHistory:
    """Immutable append-only history for one simulation run.

    Timeline order is (authoritative tick, append sequence). A page cursor pins
    the history length observed on the first page, so later appends cannot
    shift the remaining pages of an in-progress read.
    """

    run_id: str
    records: tuple[HistoryRecord, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.run_id, str) or not self.run_id.strip():
            raise ValueError("run_id must be a non-empty string")
        if not isinstance(self.records, tuple):
            raise ValueError("records must be a tuple")
        record_ids: set[str] = set()
        previous_tick = -1
        for expected_sequence, record in enumerate(self.records):
            if not isinstance(record, HistoryRecord):
                raise ValueError("records must contain HistoryRecord values")
            if record.sequence != expected_sequence:
                raise ValueError("history sequence must be contiguous from zero")
            if record.record_id in record_ids:
                raise ValueError("record IDs must be unique")
            record_ids.add(record.record_id)
            observation = record.observation
            if observation.run_id != self.run_id:
                raise ValueError("observation run_id must match history run_id")
            if observation.tick < previous_tick:
                raise ValueError("append ticks must be non-decreasing")
            previous_tick = observation.tick

    def to_json(self) -> str:
        """Serialize the complete typed history as canonical JSON."""
        payload = {
            "schema_version": "sds-observation-history-v1",
            "run_id": self.run_id,
            "records": [
                {
                    "sequence": record.sequence,
                    "record_id": record.record_id,
                    "kind": record.kind,
                    "observation": asdict(record.observation),
                }
                for record in self.records
            ],
        }
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        )

    @classmethod
    def from_json(cls, encoded: str) -> ObservationHistory:
        """Restore and fully validate a typed observation history."""
        if not isinstance(encoded, str):
            raise ValueError("history JSON must be a string")
        try:
            payload = json.loads(encoded)
        except json.JSONDecodeError as exc:
            raise ValueError("history JSON is invalid") from exc
        if not isinstance(payload, dict) or set(payload) != {
            "schema_version",
            "run_id",
            "records",
        }:
            raise ValueError("history JSON fields are invalid")
        if payload["schema_version"] != "sds-observation-history-v1":
            raise ValueError("unsupported observation history schema")
        raw_records = payload["records"]
        if not isinstance(raw_records, list):
            raise ValueError("history records must be a list")
        records = []
        for raw in raw_records:
            if not isinstance(raw, dict) or set(raw) != {
                "sequence",
                "record_id",
                "kind",
                "observation",
            }:
                raise ValueError("history record fields are invalid")
            observation_data = raw["observation"]
            if not isinstance(observation_data, dict):
                raise ValueError("history observation must be an object")
            if raw["kind"] == "event":
                observation_data["related_feature_ids"] = tuple(
                    observation_data.get("related_feature_ids", ())
                )
                observation_data["related_layer_ids"] = tuple(
                    observation_data.get("related_layer_ids", ())
                )
                observation = EventObservation(**observation_data)
            elif raw["kind"] == "process":
                observation = ProcessObservation(**observation_data)
            else:
                raise ValueError("history record kind is invalid")
            records.append(
                HistoryRecord(
                    raw["sequence"], raw["record_id"], raw["kind"], observation
                )
            )
        return cls(payload["run_id"], tuple(records))

    def append(self, record_id: str, observation: Observation) -> ObservationHistory:
        """Return a new history with one record; leave this history unchanged."""
        if not isinstance(observation, (EventObservation, ProcessObservation)):
            raise TypeError("observation must be an event or process observation")
        if observation.run_id != self.run_id:
            raise ValueError("observation run_id must match history run_id")
        if self.records and observation.tick < self.records[-1].observation.tick:
            raise ValueError("append tick cannot move backwards")
        kind = "event" if isinstance(observation, EventObservation) else "process"
        record = HistoryRecord(len(self.records), record_id, kind, observation)
        return ObservationHistory(self.run_id, (*self.records, record))

    def timeline(self) -> tuple[HistoryRecord, ...]:
        """Return records ordered by tick, then stable append sequence."""
        return tuple(
            sorted(
                self.records, key=lambda item: (item.observation.tick, item.sequence)
            )
        )

    def page(self, limit: int = 50, cursor: str | None = None) -> HistoryPage:
        """Read a deterministic timeline page with an append-stable cursor."""
        if type(limit) is not int or not 1 <= limit <= _MAX_PAGE_SIZE:
            raise ValueError(f"limit must be an integer from 1 to {_MAX_PAGE_SIZE}")
        if cursor is None:
            snapshot_count = len(self.records)
            offset = 0
        else:
            snapshot_count, offset = _decode_cursor(cursor)
            if snapshot_count > len(self.records):
                raise ValueError("cursor snapshot is newer than available history")
            if offset > snapshot_count:
                raise ValueError("cursor offset is outside its snapshot")
        ordered = tuple(
            sorted(
                self.records[:snapshot_count],
                key=lambda item: (item.observation.tick, item.sequence),
            )
        )
        selected = ordered[offset : offset + limit]
        next_offset = offset + len(selected)
        has_more = next_offset < snapshot_count
        next_cursor = _encode_cursor(snapshot_count, next_offset) if has_more else None
        return HistoryPage(selected, next_cursor, snapshot_count, has_more)


def _encode_cursor(snapshot_count: int, offset: int) -> str:
    return f"{_CURSOR_PREFIX}:{snapshot_count}:{offset}"


def _decode_cursor(cursor: str) -> tuple[int, int]:
    if not isinstance(cursor, str):
        raise ValueError("cursor must be a string")
    parts = cursor.split(":")
    if len(parts) != 3 or parts[0] != _CURSOR_PREFIX:
        raise ValueError("invalid history cursor")
    try:
        snapshot_count, offset = int(parts[1]), int(parts[2])
    except ValueError as exc:
        raise ValueError("invalid history cursor") from exc
    if snapshot_count < 0 or offset < 0:
        raise ValueError("invalid history cursor")
    return snapshot_count, offset
