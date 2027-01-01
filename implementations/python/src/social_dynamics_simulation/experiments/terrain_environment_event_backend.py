"""Concrete event-runner adapter for the existing terrain/environment runtime.

This first adapter connects storm lifecycle events to the existing storm,
rainfall, water and optional river/floodplain processes. It deliberately
rejects event types that do not yet have a physical process adapter.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import replace
from typing import Protocol, runtime_checkable

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentObservation,
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
)
from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
)


@runtime_checkable
class EnvironmentalEventHandler(Protocol):
    """Translate one portable event into a runtime-owned event value."""

    event_type: str

    def translate(self, event: EnvironmentalEvent) -> StormLifecycleEvent: ...


class StormLifecycleEventHandler:
    """Validate and translate the storm lifecycle event payload."""

    event_type = "storm_lifecycle"

    def translate(self, event: EnvironmentalEvent) -> StormLifecycleEvent:
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != self.event_type:
            raise ValueError("event type does not match the storm handler")
        payload = dict(event.payload)
        action = payload.get("action")
        if action not in {"start", "intensity_change", "end"}:
            raise ValueError("storm_lifecycle action must be start, intensity_change or end")
        expected = (
            {"action", "intensity_multiplier"}
            if action == "intensity_change"
            else {"action"}
        )
        if set(payload) != expected:
            raise ValueError("storm_lifecycle payload fields do not match its action")
        return StormLifecycleEvent(
            event.tick, action, payload.get("intensity_multiplier")
        )


class EnvironmentalEventHandlerRegistry:
    """Explicit event-type registry; unknown event types fail closed."""

    def __init__(self, handlers: Iterable[EnvironmentalEventHandler] = ()) -> None:
        self._handlers: dict[str, EnvironmentalEventHandler] = {}
        for handler in handlers:
            self.register(handler)

    def register(self, handler: EnvironmentalEventHandler) -> None:
        if not isinstance(handler, EnvironmentalEventHandler):
            raise TypeError("handler must implement event_type and translate()")
        if not isinstance(handler.event_type, str) or not handler.event_type.strip():
            raise ValueError("handler event_type must be a non-empty string")
        if handler.event_type in self._handlers:
            raise ValueError(f"handler already registered: {handler.event_type}")
        self._handlers[handler.event_type] = handler

    def resolve(self, event_type: str) -> EnvironmentalEventHandler:
        try:
            return self._handlers[event_type]
        except KeyError as exc:
            raise ValueError(
                f"no terrain/environment handler is registered for {event_type!r}"
            ) from exc


class TerrainEnvironmentEventBackend:
    """Execute storm lifecycle plans through TerrainEnvironmentSimulation."""

    def __init__(
        self,
        *,
        scenario_id: str = "valley_storm",
        rng_seed: int = 42,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        simulation: TerrainEnvironmentSimulation | None = None,
        handlers: EnvironmentalEventHandlerRegistry | None = None,
    ) -> None:
        if scenario_id not in {"valley_storm", "river_floodplain", "spatial_soil"}:
            raise ValueError("unsupported terrain/environment scenario_id")
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        if type(route_runoff) is not bool or type(boundary_cells_are_outlets) is not bool:
            raise ValueError("runoff options must be booleans")
        if boundary_cells_are_outlets and not route_runoff:
            raise ValueError("boundary outlets require runoff routing")
        if simulation is not None and not isinstance(
            simulation, TerrainEnvironmentSimulation
        ):
            raise TypeError("simulation must be a TerrainEnvironmentSimulation")
        self._scenario_id = scenario_id
        self._rng_seed = rng_seed
        self._route_runoff = route_runoff
        self._boundary_cells_are_outlets = boundary_cells_are_outlets
        self._simulation = simulation or TerrainEnvironmentSimulation()
        if handlers is not None and not isinstance(handlers, EnvironmentalEventHandlerRegistry):
            raise TypeError("handlers must be an EnvironmentalEventHandlerRegistry")
        self._handlers = handlers or EnvironmentalEventHandlerRegistry(
            (StormLifecycleEventHandler(),)
        )
        self._events: list[tuple[EnvironmentalEvent, StormLifecycleEvent]] = []
        self._run_id: str | None = None

    def schedule(self, event: EnvironmentalEvent) -> None:
        if self._run_id is not None:
            raise RuntimeError("events cannot be scheduled after the run starts")
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        handler = self._handlers.resolve(event.event_type)
        lifecycle = handler.translate(event)
        if self._events and event.tick < self._events[-1][0].tick:
            raise ValueError("events must be scheduled in non-decreasing tick order")
        self._events.append((event, lifecycle))

    def start(self) -> None:
        if self._run_id is not None:
            raise RuntimeError("backend has already started")
        if not self._events:
            raise ValueError("at least one storm lifecycle event is required")
        lifecycle = tuple(item[1] for item in self._events)
        created = self._simulation.create_event_run(
            lifecycle,
            rng_seed=self._rng_seed,
            scenario_id=self._scenario_id,
            route_runoff=self._route_runoff,
            boundary_cells_are_outlets=self._boundary_cells_are_outlets,
        )
        self._run_id = created.run_id
        self._simulation.start_run(self._run_id)

    def advance_to(self, exclusive_tick: int) -> TerrainEnvironmentObservation:
        if self._run_id is None:
            raise RuntimeError("backend has not started")
        if type(exclusive_tick) is not int or exclusive_tick < 0:
            raise ValueError("exclusive_tick must be a non-negative integer")
        _, observation = self._simulation.advance_run(self._run_id, exclusive_tick)
        return observation

    def observe(self) -> TerrainEnvironmentObservation:
        if self._run_id is None:
            raise RuntimeError("backend has not started")
        observation = self._simulation.observe(self._run_id, history_limit=500)
        records = list(observation.history.records)
        cursor = observation.history.next_cursor
        snapshot_count = observation.history.snapshot_count
        while cursor is not None:
            page = self._simulation.observe(
                self._run_id, history_limit=500, cursor=cursor
            ).history
            if page.snapshot_count != snapshot_count:
                raise RuntimeError("history pagination snapshot changed during read")
            records.extend(page.records)
            cursor = page.next_cursor
        if len(records) != snapshot_count:
            raise RuntimeError("complete history pagination returned missing records")
        complete_history = replace(
            observation.history,
            records=tuple(records),
            next_cursor=None,
            has_more=False,
        )
        return replace(observation, history=complete_history)
