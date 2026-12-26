"""Append-only, portable history for one logical simulation run.

Scheduler changes create execution segments inside a run; they never create a
replacement run or erase earlier history. Records contain JSON data only.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any


RUN_HISTORY_SCHEMA_VERSION = "sds-run-history-v1"
_ALLOWED_KINDS = frozenset(
    {"segment_started", "segment_ended", "model_event", "observation", "switch_attempt"}
)


class RunHistoryError(ValueError):
    """Raised when a run-history record is malformed or inconsistent."""


def _canonical_json(value: Any) -> str:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise RunHistoryError("history payload must be finite JSON data") from exc


def _json_copy(value: Any) -> Any:
    return json.loads(_canonical_json(value))


@dataclass(frozen=True, slots=True)
class RunHistoryRecord:
    sequence: int
    run_id: str
    kind: str
    tick: int
    payload_json: str

    @property
    def payload(self) -> dict[str, Any]:
        value = json.loads(self.payload_json)
        if not isinstance(value, dict):
            raise RunHistoryError("history payload must be an object")
        return value

    def to_record(self) -> dict[str, Any]:
        return {
            "sequence": self.sequence,
            "run_id": self.run_id,
            "kind": self.kind,
            "tick": self.tick,
            "payload": self.payload,
        }


class RunHistory:
    """Append-only history shared by every scheduler segment of one run."""

    def __init__(self, run_id: str) -> None:
        if not isinstance(run_id, str) or not run_id.strip():
            raise RunHistoryError("run_id must be a non-empty string")
        self._run_id = run_id
        self._records: list[RunHistoryRecord] = []
        self._active_scheduler: str | None = None
        self._last_tick = 0

    @property
    def run_id(self) -> str:
        return self._run_id

    @property
    def active_scheduler(self) -> str | None:
        return self._active_scheduler

    @property
    def records(self) -> tuple[RunHistoryRecord, ...]:
        return tuple(self._records)

    def _append(
        self, kind: str, tick: int, payload: dict[str, Any]
    ) -> RunHistoryRecord:
        if type(tick) is not int or tick < self._last_tick:
            raise RunHistoryError("history tick must be a non-decreasing integer")
        record = RunHistoryRecord(
            sequence=len(self._records),
            run_id=self._run_id,
            kind=kind,
            tick=tick,
            payload_json=_canonical_json(payload),
        )
        self._records.append(record)
        self._last_tick = tick
        return record

    def start_segment(self, scheduler_id: str, tick: int) -> RunHistoryRecord:
        if not isinstance(scheduler_id, str) or not scheduler_id.strip():
            raise RunHistoryError("scheduler_id must be a non-empty string")
        if self._active_scheduler is not None:
            raise RunHistoryError("an execution segment is already active")
        record = self._append("segment_started", tick, {"scheduler_id": scheduler_id})
        self._active_scheduler = scheduler_id
        return record

    def end_segment(
        self, scheduler_id: str, tick: int, reason: str
    ) -> RunHistoryRecord:
        if scheduler_id != self._active_scheduler:
            raise RunHistoryError("only the active scheduler segment may be ended")
        if not isinstance(reason, str) or not reason.strip():
            raise RunHistoryError("segment end reason must be non-empty")
        record = self._append(
            "segment_ended", tick, {"scheduler_id": scheduler_id, "reason": reason}
        )
        self._active_scheduler = None
        return record

    def record_model_event(
        self, tick: int, event_type: str, data: dict[str, Any]
    ) -> RunHistoryRecord:
        if self._active_scheduler is None:
            raise RunHistoryError("model events require an active scheduler segment")
        if not isinstance(event_type, str) or not event_type.strip():
            raise RunHistoryError("event_type must be a non-empty string")
        copied = _json_copy(data)
        if not isinstance(copied, dict):
            raise RunHistoryError("model event data must be an object")
        return self._append(
            "model_event", tick, {"event_type": event_type, "data": copied}
        )

    def record_observation(
        self, tick: int, observation_type: str, data: dict[str, Any]
    ) -> RunHistoryRecord:
        if self._active_scheduler is None:
            raise RunHistoryError("observations require an active scheduler segment")
        if not isinstance(observation_type, str) or not observation_type.strip():
            raise RunHistoryError("observation_type must be a non-empty string")
        copied = _json_copy(data)
        if not isinstance(copied, dict):
            raise RunHistoryError("observation data must be an object")
        return self._append(
            "observation", tick, {"observation_type": observation_type, "data": copied}
        )

    def record_switch_attempt(
        self,
        tick: int,
        source_scheduler: str,
        target_scheduler: str,
        outcome: str,
        reason_code: str | None = None,
    ) -> RunHistoryRecord:
        if not source_scheduler or not target_scheduler:
            raise RunHistoryError("source and target scheduler IDs are required")
        if not isinstance(outcome, str) or not outcome.strip():
            raise RunHistoryError("switch outcome must be non-empty")
        return self._append(
            "switch_attempt",
            tick,
            {
                "source_scheduler": source_scheduler,
                "target_scheduler": target_scheduler,
                "outcome": outcome,
                "reason_code": reason_code,
            },
        )

    def to_json(self) -> str:
        body = {
            "schema_version": RUN_HISTORY_SCHEMA_VERSION,
            "run_id": self._run_id,
            "active_scheduler": self._active_scheduler,
            "records": [item.to_record() for item in self._records],
        }
        canonical = _canonical_json(body)
        envelope = {
            "body": body,
            "sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        }
        return _canonical_json(envelope)

    @classmethod
    def from_json(cls, encoded: str) -> RunHistory:
        try:
            envelope = json.loads(
                encoded,
                object_pairs_hook=lambda pairs: _reject_duplicate_keys(pairs),
                parse_constant=lambda value: (_ for _ in ()).throw(
                    RunHistoryError(f"invalid JSON constant: {value}")
                ),
            )
        except (TypeError, json.JSONDecodeError) as exc:
            raise RunHistoryError("invalid run-history JSON") from exc
        if not isinstance(envelope, dict) or set(envelope) != {"body", "sha256"}:
            raise RunHistoryError("invalid run-history envelope")
        body = envelope["body"]
        if not isinstance(body, dict) or set(body) != {
            "schema_version",
            "run_id",
            "active_scheduler",
            "records",
        }:
            raise RunHistoryError("invalid run-history body")
        if body["schema_version"] != RUN_HISTORY_SCHEMA_VERSION:
            raise RunHistoryError("unsupported run-history schema")
        digest = hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()
        if envelope["sha256"] != digest:
            raise RunHistoryError("run-history integrity check failed")
        records = body["records"]
        if not isinstance(records, list):
            raise RunHistoryError("records must be a list")
        result = cls(body["run_id"])
        for index, item in enumerate(records):
            if not isinstance(item, dict) or set(item) != {
                "sequence",
                "run_id",
                "kind",
                "tick",
                "payload",
            }:
                raise RunHistoryError("malformed history record")
            if (
                type(item["sequence"]) is not int
                or item["sequence"] != index
                or item["run_id"] != result.run_id
            ):
                raise RunHistoryError("history sequence or run identity mismatch")
            if (
                not isinstance(item["kind"], str)
                or item["kind"] not in _ALLOWED_KINDS
            ):
                raise RunHistoryError("unknown history record kind")
            payload = item["payload"]
            if not isinstance(payload, dict):
                raise RunHistoryError("history record payload must be an object")
            result._append(item["kind"], item["tick"], payload)
            if item["kind"] == "segment_started":
                if result._active_scheduler is not None:
                    raise RunHistoryError("overlapping scheduler segments")
                result._active_scheduler = payload.get("scheduler_id")
            elif item["kind"] == "segment_ended":
                if result._active_scheduler != payload.get("scheduler_id"):
                    raise RunHistoryError("scheduler segment close mismatch")
                result._active_scheduler = None
            elif item["kind"] in {"model_event", "observation"}:
                if result._active_scheduler is None:
                    raise RunHistoryError("model record outside an execution segment")
        if result._active_scheduler != body["active_scheduler"]:
            raise RunHistoryError("active scheduler does not match history")
        return result


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RunHistoryError(f"duplicate JSON key: {key}")
        result[key] = value
    return result
