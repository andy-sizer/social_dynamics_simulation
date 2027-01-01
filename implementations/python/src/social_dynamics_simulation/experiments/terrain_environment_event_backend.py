"""Concrete event-runner adapter for the existing terrain/environment runtime.

This first adapter connects storm lifecycle events to the existing storm,
rainfall, water and optional river/floodplain processes. It deliberately
rejects event types that do not yet have a physical process adapter.
"""

from __future__ import annotations

from collections.abc import Mapping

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
        self._events: list[EnvironmentalEvent] = []
        self._run_id: str | None = None

    def schedule(self, event: EnvironmentalEvent) -> None:
        if self._run_id is not None:
            raise RuntimeError("events cannot be scheduled after the run starts")
        if not isinstance(event, EnvironmentalEvent):
            raise TypeError("event must be an EnvironmentalEvent")
        if event.event_type != "storm_lifecycle":
            raise ValueError(
                f"no terrain/environment adapter is registered for {event.event_type!r}"
            )
        payload = dict(event.payload)
        action = payload.get("action")
        if action not in {"start", "intensity_change", "end"}:
            raise ValueError("storm_lifecycle action must be start, intensity_change or end")
        expected = {"action", "intensity_multiplier"} if action == "intensity_change" else {"action"}
        if set(payload) != expected:
            raise ValueError("storm_lifecycle payload fields do not match its action")
        intensity = payload.get("intensity_multiplier")
        lifecycle = StormLifecycleEvent(event.tick, action, intensity)
        if self._events and (event.tick, event.event_id) < (
            self._events[-1].tick,
            self._events[-1].event_id,
        ):
            # The orchestration runner guarantees sorted dispatch. Direct callers
            # receive the same deterministic ordering requirement.
            raise ValueError("events must be scheduled in deterministic order")
        self._events.append(event)
        if lifecycle.tick != event.tick:
            raise ValueError("event tick mismatch")

    def start(self) -> None:
        if self._run_id is not None:
            raise RuntimeError("backend has already started")
        if not self._events:
            raise ValueError("at least one storm lifecycle event is required")
        lifecycle = tuple(
            StormLifecycleEvent(
                event.tick,
                event.payload["action"],
                event.payload.get("intensity_multiplier"),
            )
            for event in self._events
        )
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
        return self._simulation.observe(self._run_id, history_limit=500)
