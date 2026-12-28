"""Runtime-owned terrain/environment scenario with UI observation history.

The facade serializes run mutations, records process observations at scheduler
activations, and publishes immutable environment snapshots at completed
advancement boundaries. It does not add a second simulation clock.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from threading import RLock

from checkpointing import CheckpointEnvelope, StateCodecRegistry
from environment_state import EnvironmentalState
from environment_step_process import (
    EnvironmentalProcessConfig,
    EnvironmentalStepProcess,
)
from fixed_step_abm import StepContext
from fixed_step_scheduler_adapter import build_fixed_step_registration
from geography_world import RasterLayer, World, build_demo_world
from observation_history import HistoryPage, ObservationHistory
from scheduler_runtime import (
    AdvanceResult,
    RunConfig,
    RunContext,
    RunSnapshot,
    SchedulerRegistry,
    SchedulerRuntime,
)
from storm_model import StormState
from ui_observation_contracts import (
    EnvironmentSnapshot,
    EventObservation,
    ProcessObservation,
    build_environment_snapshot,
)


@dataclass(slots=True)
class TerrainEnvironmentRunState:
    """Mutable model state owned by one runtime run."""

    world: World
    process: EnvironmentalStepProcess
    observations: ObservationHistoryRecorder | None = None


class ObservationHistoryRecorder:
    """Thread-safe mutable owner for an immutable append-only history value."""

    def __init__(self, run_id: str) -> None:
        self._history = ObservationHistory(run_id)
        self._lock = RLock()

    @property
    def history(self) -> ObservationHistory:
        with self._lock:
            return self._history

    def append(
        self, record_id: str, observation: EventObservation | ProcessObservation
    ) -> None:
        with self._lock:
            self._history = self._history.append(record_id, observation)

    def replace(self, history: ObservationHistory) -> None:
        if not isinstance(history, ObservationHistory):
            raise TypeError("history must be an ObservationHistory")
        with self._lock:
            if history.run_id != self._history.run_id:
                raise ValueError("replacement history must belong to the same run")
            self._history = history


class _ObservationRecordingProcess:
    """Decorate one recurring process without changing its model equations."""

    name = "environmental_water_step"
    stage = 20
    state_schema_version = "terrain-observation-wrapper-v1"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self,
        delegate: EnvironmentalStepProcess,
        run_id: str,
        recorder: ObservationHistoryRecorder,
    ) -> None:
        self._delegate = delegate
        self._run_id = run_id
        self._recorder = recorder

    def step(self, context: StepContext) -> None:
        storm_before = self._delegate.storm
        self._delegate.step(context)
        result = self._delegate.last_result
        if result is None:
            raise RuntimeError(
                "environment process did not publish its completed result"
            )
        diagnostics = {
            "water_balance_error_mm": result.water_balance_error_mm,
            "steps_completed": self._delegate.steps_completed,
            "runoff_cell_depth_sum_mm": self._delegate.runoff_cell_depth_sum_mm,
            "runoff_routing_enabled": self._delegate.config.route_runoff,
            "storm_centre_before": {
                "row": storm_before.centre_row,
                "column": storm_before.centre_column,
            },
            "storm_centre_after": {
                "row": self._delegate.storm.centre_row,
                "column": self._delegate.storm.centre_column,
            },
        }
        observation = ProcessObservation(
            schema_version="sds-process-observation-v1",
            run_id=self._run_id,
            tick=context.tick,
            process_id="environmental-water-step",
            process_name=self.name,
            protocol_version=self._delegate.process_protocol_version,
            label="Rainfall, infiltration and surface-water state updated",
            diagnostics_json=json.dumps(
                diagnostics, sort_keys=True, separators=(",", ":"), allow_nan=False
            ),
        )
        self._recorder.append(
            f"process:environmental-water-step:{context.tick}", observation
        )

    def export_state(self) -> dict[str, object]:
        """Checkpoint delegate continuation and the UI history together."""
        return {
            "schema_version": self.state_schema_version,
            "delegate_state": dict(self._delegate.export_state()),
            "observation_history_json": self._recorder.history.to_json(),
        }

    def import_state(self, state: object) -> None:
        if not isinstance(state, dict) or set(state) != {
            "schema_version",
            "delegate_state",
            "observation_history_json",
        }:
            raise ValueError("observation recording process state fields are invalid")
        if state["schema_version"] != self.state_schema_version:
            raise ValueError("unsupported observation recording process state schema")
        history = ObservationHistory.from_json(state["observation_history_json"])
        if history.run_id != self._run_id:
            raise ValueError("checkpoint observation history belongs to another run")
        if not isinstance(state["delegate_state"], dict):
            raise ValueError("delegate process state must be an object")
        self._delegate.import_state(state["delegate_state"])
        self._recorder.replace(history)


@dataclass(frozen=True, slots=True)
class TerrainEnvironmentObservation:
    """One coherent UI read model at a completed runtime safe point."""

    run: RunSnapshot
    environment: EnvironmentSnapshot
    history: HistoryPage

    def __post_init__(self) -> None:
        if (
            self.run.run_id != self.environment.run_id
            or self.run.tick != self.environment.tick
        ):
            raise ValueError(
                "run and environment observations must share run/tick identity"
            )


class _TerrainEnvironmentStateCodec:
    """Codec for the deterministic demo scenario's immutable construction inputs."""

    component_id = "terrain_environment"
    schema_version = "terrain-environment-demo-v1"

    def encode(self, state: object) -> dict[str, object]:
        if not isinstance(state, TerrainEnvironmentRunState):
            raise TypeError("terrain environment checkpoint requires run state")
        return {
            "scenario_id": "deterministic-valley-storm-v1",
            "route_runoff": state.process.config.route_runoff,
            "boundary_cells_are_outlets": (
                state.process.config.boundary_cells_are_outlets
            ),
        }

    def decode(self, payload: object) -> dict[str, object]:
        if not isinstance(payload, dict) or set(payload) != {
            "scenario_id",
            "route_runoff",
            "boundary_cells_are_outlets",
        }:
            raise ValueError("terrain environment model state fields are invalid")
        if payload["scenario_id"] != "deterministic-valley-storm-v1":
            raise ValueError("unsupported terrain environment scenario")
        if type(payload["route_runoff"]) is not bool or type(
            payload["boundary_cells_are_outlets"]
        ) is not bool:
            raise ValueError("terrain environment routing options must be booleans")
        if payload["boundary_cells_are_outlets"] and not payload["route_runoff"]:
            raise ValueError("boundary outlets require runoff routing")
        return dict(payload)


_TERRAIN_ENVIRONMENT_CODECS = StateCodecRegistry([_TerrainEnvironmentStateCodec()])


class TerrainEnvironmentSimulation:
    """Small runtime facade for deterministic terrain/environment experiments."""

    def __init__(self) -> None:
        self._states: dict[str, TerrainEnvironmentRunState] = {}
        self._lock = RLock()
        registry = SchedulerRegistry(default_scheduler_id="fixed_step")
        registry.register(build_fixed_step_registration(self._provide_processes))
        self._runtime = SchedulerRuntime(registry)

    def _provide_processes(
        self, context: RunContext
    ) -> tuple[_ObservationRecordingProcess, ...]:
        state = context.simulation_state
        if not isinstance(state, TerrainEnvironmentRunState):
            raise TypeError("run initial_state must be a TerrainEnvironmentRunState")
        if context.run_id is None:
            raise ValueError("runtime did not supply a run ID")
        recorder = ObservationHistoryRecorder(context.run_id)
        state.observations = recorder
        return (_ObservationRecordingProcess(state.process, context.run_id, recorder),)

    @staticmethod
    def _demo_state(
        *,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
    ) -> TerrainEnvironmentRunState:
        world = build_demo_world()
        rows, columns = world.grid.rows, world.grid.columns
        environmental = EnvironmentalState(
            temperature_c=RasterLayer(
                "temperature",
                "temperature",
                "degC",
                tuple(tuple(20.0 for _ in range(columns)) for _ in range(rows)),
            ),
            soil_moisture_mm=RasterLayer(
                "soil_moisture",
                "soil_moisture",
                "mm",
                tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows)),
            ),
            surface_water_mm=RasterLayer(
                "surface_water",
                "surface_water",
                "mm",
                tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows)),
            ),
        )
        storm = StormState(
            storm_id="demo-storm",
            centre_row=4.0,
            centre_column=5.0,
            radius_cells=3.0,
            peak_rainfall_mm_per_tick=8.0,
            velocity_columns_per_tick=0.5,
        )
        config = EnvironmentalProcessConfig(
            infiltration_capacity_mm=2.0,
            soil_capacity_mm=5.0,
            surface_water_capacity_mm=3.0,
            route_runoff=route_runoff,
            boundary_cells_are_outlets=boundary_cells_are_outlets,
        )
        return TerrainEnvironmentRunState(
            world, EnvironmentalStepProcess(world, environmental, storm, config)
        )

    def create_demo_run(
        self,
        *,
        rng_seed: int = 42,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
    ) -> RunSnapshot:
        """Create a fresh deterministic valley/storm run in the fixed-step runtime."""
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        state = self._demo_state(
            route_runoff=route_runoff,
            boundary_cells_are_outlets=boundary_cells_are_outlets,
        )
        with self._lock:
            created = self._runtime.create_run(
                RunConfig(scheduler_id="fixed_step", rng_seed=rng_seed),
                initial_state=state,
            )
            self._states[created.run_id] = state
            return created

    def start_run(self, run_id: str) -> RunSnapshot:
        with self._lock:
            return self._runtime.start_run(run_id)

    def pause_run(self, run_id: str) -> RunSnapshot:
        with self._lock:
            return self._runtime.pause_run(run_id)

    def resume_run(self, run_id: str) -> RunSnapshot:
        with self._lock:
            return self._runtime.resume_run(run_id)

    def advance_run(
        self, run_id: str, target_tick: int
    ) -> tuple[AdvanceResult, TerrainEnvironmentObservation]:
        """Advance to an exclusive tick boundary and return its coherent read model."""
        with self._lock:
            result = self._runtime.advance_run(run_id, target_tick)
            return result, self._observe_locked(run_id)

    def observe(
        self, run_id: str, *, history_limit: int = 100, cursor: str | None = None
    ) -> TerrainEnvironmentObservation:
        with self._lock:
            return self._observe_locked(
                run_id, history_limit=history_limit, cursor=cursor
            )

    def _observe_locked(
        self, run_id: str, *, history_limit: int = 100, cursor: str | None = None
    ) -> TerrainEnvironmentObservation:
        run = self._runtime.inspect_run(run_id)
        state = self._states.get(run_id)
        if state is None or state.observations is None:
            raise KeyError(f"unknown terrain/environment run: {run_id}")
        environment = build_environment_snapshot(
            run_id, run.tick, state.world, state.process.environmental_state
        )
        return TerrainEnvironmentObservation(
            run, environment, state.observations.history.page(history_limit, cursor)
        )

    def record_event(self, run_id: str, observation: EventObservation) -> None:
        """Record a discrete event at the current completed runtime safe point."""
        with self._lock:
            run = self._runtime.inspect_run(run_id)
            state = self._states.get(run_id)
            if state is None or state.observations is None:
                raise KeyError(f"unknown terrain/environment run: {run_id}")
            if not isinstance(observation, EventObservation):
                raise TypeError("observation must be an EventObservation")
            if observation.run_id != run_id or observation.tick != run.tick:
                raise ValueError(
                    "event observation must match current run ID and safe-point tick"
                )
            state.observations.append(f"event:{observation.event_id}", observation)

    def checkpoint_run(self, run_id: str) -> CheckpointEnvelope:
        """Capture the complete demo run at a runtime-owned safe point."""
        with self._lock:
            state = self._states.get(run_id)
            if state is None:
                raise KeyError(f"unknown terrain/environment run: {run_id}")
            return self._runtime.checkpoint_run(
                run_id,
                state_codecs=_TERRAIN_ENVIRONMENT_CODECS,
                model_components={"terrain_environment": state},
            )

    def restore_checkpoint(self, checkpoint: CheckpointEnvelope) -> RunSnapshot:
        """Restore a demo checkpoint into this fresh simulation facade.

        Restoration creates a paused run. The caller must explicitly resume it.
        A checkpoint's run identity cannot already exist in this facade.
        """
        if not isinstance(checkpoint, CheckpointEnvelope):
            raise TypeError("checkpoint must be a CheckpointEnvelope")
        try:
            manifest = json.loads(checkpoint.run_manifest)
            rng = manifest["rng"]
            config = RunConfig(
                scheduler_id="fixed_step",
                rng_seed=(
                    int(rng["root_seed"])
                    if rng["seed_origin"] == "caller"
                    else None
                ),
                rng_seed_source=rng["seed_origin"],
                source_config_fingerprint=manifest["source_config_fingerprint"],
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ValueError("checkpoint run manifest is invalid") from exc

        restored_state: TerrainEnvironmentRunState | None = None

        def build_state(decoded: dict[str, object]) -> TerrainEnvironmentRunState:
            nonlocal restored_state
            component = decoded["terrain_environment"]
            if not isinstance(component, dict):
                raise ValueError("decoded terrain environment state is invalid")
            restored_state = self._demo_state(
                route_runoff=component["route_runoff"],
                boundary_cells_are_outlets=component["boundary_cells_are_outlets"],
            )
            return restored_state

        with self._lock:
            snapshot = self._runtime.restore_checkpoint(
                checkpoint,
                config=config,
                state_codecs=_TERRAIN_ENVIRONMENT_CODECS,
                model_state_factory=build_state,
            )
            if restored_state is None:
                raise RuntimeError("checkpoint restore did not construct model state")
            self._states[snapshot.run_id] = restored_state
            return snapshot

    def stop_run(self, run_id: str) -> RunSnapshot:
        with self._lock:
            return self._runtime.stop_run(run_id)
