"""Generic deterministic orchestration for environmental-event scenarios.

The runner coordinates event adapters and an existing runtime backend. It
never owns model time, environmental equations, or event-specific state.
"""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, Protocol, runtime_checkable


ExecutionMode = Literal["single", "concurrent", "sequential"]


@dataclass(frozen=True, slots=True)
class EnvironmentalEvent:
    """Portable event occurrence with an absolute integer model tick."""

    event_id: str
    event_type: str
    tick: int
    payload_json: str = "{}"

    @classmethod
    def create(
        cls,
        event_id: str,
        event_type: str,
        tick: int,
        payload: Mapping[str, object] | None = None,
    ) -> "EnvironmentalEvent":
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id must be a non-empty string")
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type must be a non-empty string")
        if type(tick) is not int or tick < 0:
            raise ValueError("event tick must be a non-negative integer")
        if payload is None:
            payload = {}
        if not isinstance(payload, Mapping):
            raise TypeError("event payload must be a mapping")
        try:
            encoded = json.dumps(
                dict(payload), sort_keys=True, separators=(",", ":"), allow_nan=False
            )
        except (TypeError, ValueError) as exc:
            raise ValueError(f"event payload must be portable JSON: {exc}") from exc
        return cls(event_id, event_type, tick, encoded)

    def __post_init__(self) -> None:
        if not isinstance(self.event_id, str) or not self.event_id.strip():
            raise ValueError("event_id must be a non-empty string")
        if not isinstance(self.event_type, str) or not self.event_type.strip():
            raise ValueError("event_type must be a non-empty string")
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("event tick must be a non-negative integer")
        try:
            value = json.loads(self.payload_json)
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("payload_json must contain valid JSON") from exc
        if not isinstance(value, dict):
            raise ValueError("event payload JSON must be an object")
        canonical = json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        if canonical != self.payload_json:
            raise ValueError("event payload JSON must use canonical encoding")

    @property
    def payload(self) -> Mapping[str, object]:
        """Return a detached read-only payload mapping."""
        return MappingProxyType(json.loads(self.payload_json))


@dataclass(frozen=True, slots=True)
class EnvironmentalEventPlan:
    """Validated event timeline and exclusive run horizon."""

    events: tuple[EnvironmentalEvent, ...]
    horizon_exclusive: int
    execution_mode: ExecutionMode

    def __post_init__(self) -> None:
        if not isinstance(self.events, tuple) or not self.events:
            raise ValueError("events must be a non-empty tuple")
        if not all(isinstance(event, EnvironmentalEvent) for event in self.events):
            raise TypeError("events must contain EnvironmentalEvent values")
        if len({event.event_id for event in self.events}) != len(self.events):
            raise ValueError("event IDs must be unique within a plan")
        if type(self.horizon_exclusive) is not int or self.horizon_exclusive <= 0:
            raise ValueError("horizon_exclusive must be a positive integer")
        if any(event.tick >= self.horizon_exclusive for event in self.events):
            raise ValueError("every event tick must be before the exclusive horizon")
        if self.execution_mode not in {"single", "concurrent", "sequential"}:
            raise ValueError("unsupported event execution mode")
        ticks = [event.tick for event in self.events]
        event_types = {event.event_type for event in self.events}
        if self.execution_mode == "single" and len(event_types) != 1:
            raise ValueError("single mode requires one event type")
        if self.execution_mode == "concurrent":
            types_by_tick: dict[int, set[str]] = {}
            for event in self.events:
                types_by_tick.setdefault(event.tick, set()).add(event.event_type)
            if not any(len(types) > 1 for types in types_by_tick.values()):
                raise ValueError(
                    "concurrent mode requires different event types at the same tick"
                )
        if self.execution_mode == "sequential" and len(set(ticks)) != len(ticks):
            raise ValueError("sequential mode requires distinct event ticks")

    @property
    def fingerprint(self) -> str:
        """Return a stable SHA-256 fingerprint of this portable event plan."""
        canonical = {
            "schema_version": "sds-environmental-event-plan-v1",
            "horizon_exclusive": self.horizon_exclusive,
            "execution_mode": self.execution_mode,
            "events": [
                {
                    "event_id": event.event_id,
                    "event_type": event.event_type,
                    "tick": event.tick,
                    "payload": dict(event.payload),
                }
                for event in self.events
            ],
        }
        encoded = json.dumps(
            canonical, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @property
    def boundaries(self) -> tuple[int, ...]:
        """Exclusive boundaries immediately after each event tick."""
        return tuple(sorted({event.tick + 1 for event in self.events}))

    @property
    def target_ticks(self) -> tuple[int, ...]:
        """Compatibility name for the event-boundary frames used by replay."""
        return self.boundaries


@runtime_checkable
class EnvironmentalEventBackend(Protocol):
    """Adapter over an existing runtime and event-specific registration layer."""

    def schedule(self, event: EnvironmentalEvent) -> None: ...
    def start(self) -> None: ...
    def advance_to(self, exclusive_tick: int) -> object: ...
    def observe(self) -> object: ...


@dataclass(frozen=True, slots=True)
class EnvironmentalEventFrame:
    """Observation captured immediately after one or more same-tick events."""

    tick: int
    observation: object


@dataclass(frozen=True, slots=True)
class EnvironmentalEventResult:
    """Immutable orchestration result; runtime state remains backend-owned."""

    plan: EnvironmentalEventPlan
    frames: tuple[EnvironmentalEventFrame, ...]
    final_observation: object

    @property
    def run_id(self) -> str:
        """Return the runtime run identity for observation/replay consumers."""
        run = getattr(self.final_observation, "run", None)
        run_id = getattr(run, "run_id", None)
        if not isinstance(run_id, str) or not run_id:
            raise ValueError("final observation does not expose a runtime run ID")
        return run_id


class EnvironmentalEventRunner:
    """Schedule and execute a portable event plan through a runtime adapter."""

    def run(
        self,
        plan: EnvironmentalEventPlan,
        backend: EnvironmentalEventBackend,
    ) -> EnvironmentalEventResult:
        if not isinstance(plan, EnvironmentalEventPlan):
            raise TypeError("plan must be an EnvironmentalEventPlan")
        if not isinstance(backend, EnvironmentalEventBackend):
            raise TypeError(
                "backend must implement schedule(), start(), advance_to() and observe()"
            )

        configure_horizon = getattr(backend, "configure_horizon", None)
        if callable(configure_horizon):
            configure_horizon(plan.horizon_exclusive)
        configure_plan = getattr(backend, "configure_plan_fingerprint", None)
        if callable(configure_plan):
            configure_plan(plan.fingerprint, plan.execution_mode)

        # Stable ordering makes same-tick dispatch deterministic across replays.
        # Python sorting is stable: same-tick events retain the explicit plan
        # order, matching scheduler priority/insertion-order semantics.
        for event in sorted(plan.events, key=lambda item: item.tick):
            backend.schedule(event)
        backend.start()

        frames: list[EnvironmentalEventFrame] = []
        for boundary in plan.boundaries:
            backend.advance_to(boundary)
            observation = backend.observe()
            observed_tick = getattr(getattr(observation, "run", None), "tick", None)
            if observed_tick is not None and observed_tick != boundary:
                raise ValueError(
                    "event boundary observation does not match its requested tick"
                )
            frames.append(EnvironmentalEventFrame(boundary, observation))

        if frames[-1].tick < plan.horizon_exclusive:
            backend.advance_to(plan.horizon_exclusive)
        final_observation = backend.observe()
        final_tick = getattr(getattr(final_observation, "run", None), "tick", None)
        if final_tick is not None and final_tick != plan.horizon_exclusive:
            raise ValueError(
                "backend final observation does not match the exclusive horizon"
            )
        history = getattr(final_observation, "history", None)
        if history is not None and (
            getattr(history, "has_more", False)
            or getattr(history, "next_cursor", None) is not None
        ):
            raise ValueError("backend returned truncated event/process history")
        return EnvironmentalEventResult(plan, tuple(frames), final_observation)
