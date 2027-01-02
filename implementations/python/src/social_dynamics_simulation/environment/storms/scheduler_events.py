"""Runtime-owned, portable storm lifecycle events for V3 scenarios.

The module registers discrete storm transitions with the existing portable
MASON event queue. It deliberately does not advance the simulation clock or
perform rainfall/water updates; those remain scheduler/runtime responsibilities.
"""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Mapping
import math
from dataclasses import dataclass, field, replace
from typing import Literal

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.scheduling.runtime import RunContext
from social_dynamics_simulation.scheduling.contracts import PortableEventRef
from .model import StormState

StormAction = Literal["start", "intensity_change", "end"]
_CALLBACK_SCHEMA = "storm-lifecycle-callback-v1"


@dataclass(frozen=True, slots=True)
class StormLifecycleEvent:
    """One discrete storm transition at an absolute integer model tick."""

    tick: int
    action: StormAction
    intensity_multiplier: float | None = None
    event_id: str | None = None
    storm_id: str = "demo-storm"
    initial_state: StormState | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.storm_id, str) or not self.storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        if self.initial_state is not None:
            if self.action != "start":
                raise ValueError("only storm start events may define initial state")
            if not isinstance(self.initial_state, StormState):
                raise TypeError("initial_state must be a StormState or None")
            if self.initial_state.storm_id != self.storm_id:
                raise ValueError("initial_state storm ID must match event storm_id")
        if self.event_id is not None and (
            not isinstance(self.event_id, str) or not self.event_id.strip()
        ):
            raise ValueError("event_id must be a non-empty string when supplied")
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("storm event tick must be a non-negative integer")
        if not isinstance(self.action, str) or self.action not in {
            "start",
            "intensity_change",
            "end",
        }:
            raise ValueError("unsupported storm lifecycle action")
        if self.action == "intensity_change":
            if (
                isinstance(self.intensity_multiplier, bool)
                or not isinstance(self.intensity_multiplier, (int, float))
                or not math.isfinite(self.intensity_multiplier)
                or self.intensity_multiplier < 0
            ):
                raise ValueError("intensity changes require a non-negative multiplier")
        elif self.intensity_multiplier is not None:
            raise ValueError(
                "only intensity_change events may specify an intensity multiplier"
            )


@dataclass(slots=True)
class StormScenarioState:
    """Mutable run-owned state changed only by dispatched storm events."""

    storm: StormState
    event_plan: tuple[StormLifecycleEvent, ...]
    active: bool = False
    event_trace: list[tuple[int, str, float]] = field(default_factory=list)
    record_history: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.storm, StormState):
            raise TypeError("storm must be a StormState")
        if type(self.record_history) is not bool:
            raise TypeError("record_history must be a boolean")
        if not isinstance(self.event_plan, tuple) or not all(
            isinstance(event, StormLifecycleEvent) for event in self.event_plan
        ):
            raise TypeError("event_plan must be a tuple of StormLifecycleEvent values")
        if any(event.storm_id != self.storm.storm_id for event in self.event_plan):
            raise ValueError("all lifecycle events must match the scenario storm ID")
        if tuple(sorted(event.tick for event in self.event_plan)) != tuple(
            event.tick for event in self.event_plan
        ):
            raise ValueError("storm lifecycle events must be ordered by tick")
        if sum(event.action == "start" for event in self.event_plan) != 1:
            raise ValueError("the initial storm plan requires exactly one start event")
        if sum(event.action == "end" for event in self.event_plan) != 1:
            raise ValueError("the initial storm plan requires exactly one end event")


def _state_from_context(run_context: RunContext) -> StormScenarioState:
    state = run_context.simulation_state
    if not isinstance(state, StormScenarioState):
        raise TypeError("run simulation_state must be StormScenarioState")
    return state


def build_storm_callback_registry(run_context: RunContext) -> CallbackRegistry:
    """Create portable callback bindings scoped to one runtime-owned run."""
    state = _state_from_context(run_context)
    registry = CallbackRegistry()

    def make_callback(action: StormAction):
        def factory(payload: Mapping[str, object]):
            if set(payload) != {"storm_id", "intensity_multiplier"}:
                raise ValueError("storm callback payload fields are invalid")
            if payload["storm_id"] != state.storm.storm_id:
                raise ValueError("storm callback refers to a different storm")
            multiplier = payload["intensity_multiplier"]
            if action == "intensity_change":
                if (
                    isinstance(multiplier, bool)
                    or not isinstance(multiplier, (int, float))
                    or multiplier < 0
                ):
                    raise ValueError("storm intensity multiplier is invalid")
            elif multiplier is not None:
                raise ValueError("unexpected intensity multiplier for storm event")

            def callback(_event_ref: PortableEventRef, tick: int) -> None:
                if action == "start":
                    if state.active:
                        raise RuntimeError("storm is already active")
                    state.active = True
                elif action == "intensity_change":
                    if not state.active:
                        raise RuntimeError(
                            "cannot change intensity of an inactive storm"
                        )
                    state.storm = replace(
                        state.storm, intensity_multiplier=float(multiplier)
                    )
                else:
                    if not state.active:
                        raise RuntimeError("cannot end an inactive storm")
                    state.active = False
                state.event_trace.append(
                    (tick, action, state.storm.intensity_multiplier)
                )

            return callback

        return factory

    for action in ("start", "intensity_change", "end"):
        registry.register(
            f"sds.storm.{action}", _CALLBACK_SCHEMA, make_callback(action)
        )
    return registry


def provide_storm_lifecycle_events(
    run_context: RunContext, scheduler: PortableMasonEventScheduler
) -> None:
    """Register the scenario's discrete storm transitions with the run queue."""
    state = _state_from_context(run_context)
    if not isinstance(scheduler, PortableMasonEventScheduler):
        raise TypeError("storm events require the portable MASON event queue")
    for event in state.event_plan:
        scheduler.schedule_portable_at(
            event.tick,
            f"sds.storm.{event.action}",
            {
                "storm_id": state.storm.storm_id,
                "intensity_multiplier": event.intensity_multiplier,
            },
        )
