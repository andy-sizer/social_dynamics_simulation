"""Deterministic multi-boundary runner for the V3 terrain/environment demo.

The runner orchestrates the existing runtime facade. It owns no clock,
scheduler, process equations, or environmental state.
"""

from __future__ import annotations

from dataclasses import dataclass

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentObservation,
    TerrainEnvironmentSimulation,
)


@dataclass(frozen=True, slots=True)
class DeterministicScenarioPlan:
    """Validated sequence of exclusive tick boundaries for one demo run."""

    target_ticks: tuple[int, ...]
    rng_seed: int = 42
    route_runoff: bool = False
    boundary_cells_are_outlets: bool = False
    history_limit: int = 500

    def __post_init__(self) -> None:
        if not isinstance(self.target_ticks, tuple) or not self.target_ticks:
            raise ValueError("target_ticks must be a non-empty tuple")
        previous = 0
        for tick in self.target_ticks:
            if type(tick) is not int or tick <= previous:
                raise ValueError(
                    "target_ticks must be strictly increasing positive integers"
                )
            previous = tick
        if type(self.rng_seed) is not int or not 0 <= self.rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        if type(self.route_runoff) is not bool:
            raise ValueError("route_runoff must be a boolean")
        if type(self.boundary_cells_are_outlets) is not bool:
            raise ValueError("boundary_cells_are_outlets must be a boolean")
        if self.boundary_cells_are_outlets and not self.route_runoff:
            raise ValueError("boundary outlets require runoff routing")
        if type(self.history_limit) is not int or not 1 <= self.history_limit <= 500:
            raise ValueError("history_limit must be an integer from 1 to 500")


@dataclass(frozen=True, slots=True)
class ScenarioFrame:
    """One completed scenario boundary and its observation-history size."""

    tick: int
    observation: TerrainEnvironmentObservation

    def __post_init__(self) -> None:
        if type(self.tick) is not int or self.tick <= 0:
            raise ValueError("frame tick must be a positive integer")
        if self.observation.run.tick != self.tick:
            raise ValueError("frame tick must match the runtime observation boundary")


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    """Immutable result of a deterministic multi-step demo scenario."""

    run_id: str
    plan: DeterministicScenarioPlan
    frames: tuple[ScenarioFrame, ...]
    final_observation: TerrainEnvironmentObservation

    def __post_init__(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must be non-empty")
        if tuple(frame.tick for frame in self.frames) != self.plan.target_ticks:
            raise ValueError("scenario frames must match the planned tick boundaries")
        if self.final_observation.run.run_id != self.run_id:
            raise ValueError("final observation must belong to the scenario run")
        if self.final_observation.run.tick != self.plan.target_ticks[-1]:
            raise ValueError("final observation must match the final planned boundary")


def run_deterministic_demo_scenario(
    plan: DeterministicScenarioPlan,
    *,
    simulation: TerrainEnvironmentSimulation | None = None,
) -> ScenarioResult:
    """Run the deterministic valley/storm fixture at each requested boundary.

    Each target is an exclusive tick boundary. All execution and time
    advancement remain owned by TerrainEnvironmentSimulation/SchedulerRuntime.
    """
    if not isinstance(plan, DeterministicScenarioPlan):
        raise TypeError("plan must be a DeterministicScenarioPlan")
    runtime = simulation if simulation is not None else TerrainEnvironmentSimulation()
    if not isinstance(runtime, TerrainEnvironmentSimulation):
        raise TypeError("simulation must be a TerrainEnvironmentSimulation")

    created = runtime.create_demo_run(
        rng_seed=plan.rng_seed,
        route_runoff=plan.route_runoff,
        boundary_cells_are_outlets=plan.boundary_cells_are_outlets,
    )
    runtime.start_run(created.run_id)

    frames: list[ScenarioFrame] = []
    for target_tick in plan.target_ticks:
        _, observation = runtime.advance_run(created.run_id, target_tick)
        frames.append(ScenarioFrame(target_tick, observation))

    final_observation = runtime.observe(
        created.run_id, history_limit=plan.history_limit
    )
    if final_observation.history.snapshot_count > plan.history_limit:
        raise ValueError(
            "scenario history exceeds history_limit; increase the plan limit"
        )
    return ScenarioResult(
        run_id=created.run_id,
        plan=plan,
        frames=tuple(frames),
        final_observation=final_observation,
    )
