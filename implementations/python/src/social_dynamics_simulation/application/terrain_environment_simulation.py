"""Runtime-owned terrain/environment scenario with UI observation history.

The facade serializes run mutations, records process observations at scheduler
activations, and publishes immutable environment snapshots at completed
advancement boundaries. It does not add a second simulation clock.
"""

# ruff: noqa: I001

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from threading import RLock

from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
    EnvironmentalStepProcess,
)
from social_dynamics_simulation.scheduling.engines.fixed_step_abm import StepContext
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    build_fixed_step_registration,
)
from social_dynamics_simulation.geography.world import (
    RasterLayer,
    World,
    build_demo_river_floodplain_world,
    build_demo_world,
)
from social_dynamics_simulation.environment.water.rainfall_river_floodplain import (
    RainfallRiverFloodplainStepProcess,
)
from social_dynamics_simulation.environment.water.river_floodplain_config import (
    RiverFloodplainConfiguration,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink
from social_dynamics_simulation.core.history import HistoryPage, ObservationHistory
from social_dynamics_simulation.core.persistence import (
    CheckpointEnvelope,
    StateCodecRegistry,
)
from social_dynamics_simulation.scheduling.runtime import (
    AdvanceResult,
    RunConfig,
    RunContext,
    RunSnapshot,
    SchedulerRegistry,
    SchedulerRuntime,
)
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
    StormScenarioState,
)
from social_dynamics_simulation.ui.ui_observation_contracts import (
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
    storm_lifecycle: StormScenarioState
    scenario_id: str = "valley_storm"
    river_floodplain_process: RainfallRiverFloodplainStepProcess | None = None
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
    state_schema_version = "terrain-observation-wrapper-v2"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self,
        delegate: EnvironmentalStepProcess,
        run_id: str,
        recorder: ObservationHistoryRecorder,
        lifecycle: StormScenarioState,
    ) -> None:
        self._delegate = delegate
        self._run_id = run_id
        self._recorder = recorder
        self._lifecycle = lifecycle
        self._initial_intensity_multiplier = lifecycle.storm.intensity_multiplier
        self._next_event_index = 0

    def step(self, context: StepContext) -> None:
        dispatched_event_ids = []
        while self._next_event_index < len(self._lifecycle.event_plan):
            event = self._lifecycle.event_plan[self._next_event_index]
            if event.tick > context.tick:
                break
            if event.tick < context.tick:
                raise ValueError("storm lifecycle event was missed by the runtime")
            if event.action == "start":
                if self._lifecycle.active:
                    raise RuntimeError("storm is already active")
                self._lifecycle.active = True
            elif event.action == "intensity_change":
                if not self._lifecycle.active:
                    raise RuntimeError("cannot change intensity of an inactive storm")
                self._lifecycle.storm = replace(
                    self._lifecycle.storm,
                    intensity_multiplier=float(event.intensity_multiplier),
                )
            else:
                if not self._lifecycle.active:
                    raise RuntimeError("cannot end an inactive storm")
                self._lifecycle.active = False

            event_type, label = {
                "start": ("storm_started", "Storm started"),
                "intensity_change": (
                    "storm_intensity_changed",
                    "Storm intensity changed",
                ),
                "end": ("storm_ended", "Storm ended"),
            }[event.action]
            event_id = f"storm-lifecycle:{self._lifecycle.storm.storm_id}:{event.tick}:{event.action}"
            event_data = {
                "storm_id": self._lifecycle.storm.storm_id,
                "active": self._lifecycle.active,
                "intensity_multiplier": self._lifecycle.storm.intensity_multiplier,
            }
            self._recorder.append(
                f"event:{event_id}",
                EventObservation(
                    schema_version="sds-event-observation-v1",
                    event_id=event_id,
                    run_id=self._run_id,
                    tick=context.tick,
                    event_type=event_type,
                    label=label,
                    source_subsystem="storm_model",
                    data_schema_version="storm-lifecycle-event-v1",
                    data_json=json.dumps(
                        event_data,
                        sort_keys=True,
                        separators=(",", ":"),
                        allow_nan=False,
                    ),
                ),
            )
            self._lifecycle.event_trace.append(
                (
                    context.tick,
                    event.action,
                    self._lifecycle.storm.intensity_multiplier,
                )
            )
            dispatched_event_ids.append(event_id)
            self._next_event_index += 1

        storm_intensity = self._lifecycle.storm.intensity_multiplier
        effective_intensity = storm_intensity if self._lifecycle.active else 0.0
        self._delegate.storm = replace(
            self._delegate.storm,
            intensity_multiplier=effective_intensity,
        )
        storm_before = self._delegate.storm
        self._delegate.step(context)
        self._lifecycle.storm = replace(
            self._delegate.storm,
            intensity_multiplier=storm_intensity,
        )
        result = self._delegate.last_result
        if result is None:
            raise RuntimeError(
                "environment process did not publish its completed result"
            )
        diagnostics = {
            "water_balance_error_mm": result.water_balance_error_mm,
            "actual_evapotranspiration_mm": sum(
                value
                for row in result.evapotranspiration_mm
                for value in row
                if value is not None
            ),
            "deep_percolation_mm": sum(
                value
                for row in result.deep_percolation_mm
                for value in row
                if value is not None
            ),
            "steps_completed": self._delegate.steps_completed,
            "runoff_cell_depth_sum_mm": self._delegate.runoff_cell_depth_sum_mm,
            "runoff_routing_enabled": self._delegate.config.route_runoff,
            "storm_active": self._lifecycle.active,
            "storm_intensity_multiplier": self._lifecycle.storm.intensity_multiplier,
            "lifecycle_event_ids": dispatched_event_ids,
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
            "lifecycle_state": {
                "active": self._lifecycle.active,
                "next_event_index": self._next_event_index,
                "intensity_multiplier": self._lifecycle.storm.intensity_multiplier,
                "event_trace": [list(item) for item in self._lifecycle.event_trace],
            },
        }

    def import_state(self, state: object) -> None:
        if not isinstance(state, dict) or set(state) != {
            "schema_version",
            "delegate_state",
            "observation_history_json",
            "lifecycle_state",
        }:
            raise ValueError("observation recording process state fields are invalid")
        if state["schema_version"] != self.state_schema_version:
            raise ValueError("unsupported observation recording process state schema")
        history = ObservationHistory.from_json(state["observation_history_json"])
        if history.run_id != self._run_id:
            raise ValueError("checkpoint observation history belongs to another run")
        if not isinstance(state["delegate_state"], dict):
            raise ValueError("delegate process state must be an object")
        lifecycle_state = state["lifecycle_state"]
        if not isinstance(lifecycle_state, dict) or set(lifecycle_state) != {
            "active",
            "next_event_index",
            "intensity_multiplier",
            "event_trace",
        }:
            raise ValueError("storm lifecycle checkpoint fields are invalid")
        active = lifecycle_state["active"]
        next_index = lifecycle_state["next_event_index"]
        multiplier = lifecycle_state["intensity_multiplier"]
        raw_trace = lifecycle_state["event_trace"]
        if type(active) is not bool:
            raise ValueError("storm lifecycle active state must be boolean")
        if type(next_index) is not int or not 0 <= next_index <= len(
            self._lifecycle.event_plan
        ):
            raise ValueError("storm lifecycle event index is invalid")
        if (
            isinstance(multiplier, bool)
            or not isinstance(multiplier, (int, float))
            or not math.isfinite(multiplier)
            or multiplier < 0
        ):
            raise ValueError(
                "storm lifecycle intensity must be finite and non-negative"
            )
        expected_active = False
        expected_multiplier = self._initial_intensity_multiplier
        expected_trace = []
        for event in self._lifecycle.event_plan[:next_index]:
            if event.action == "start":
                if expected_active:
                    raise ValueError("storm lifecycle plan has duplicate start")
                expected_active = True
            elif event.action == "intensity_change":
                if not expected_active:
                    raise ValueError("storm lifecycle plan changes inactive intensity")
                expected_multiplier = float(event.intensity_multiplier)
            else:
                if not expected_active:
                    raise ValueError("storm lifecycle plan ends an inactive storm")
                expected_active = False
            expected_trace.append([event.tick, event.action, expected_multiplier])
        if active != expected_active or multiplier != expected_multiplier:
            raise ValueError(
                "storm lifecycle checkpoint state disagrees with event plan"
            )
        if raw_trace != expected_trace:
            raise ValueError("storm lifecycle event trace disagrees with event plan")
        self._delegate.import_state(state["delegate_state"])
        effective_multiplier = multiplier if active else 0.0
        if self._delegate.storm.intensity_multiplier != effective_multiplier:
            raise ValueError("storm process state disagrees with lifecycle activity")
        self._lifecycle.storm = replace(
            self._delegate.storm, intensity_multiplier=float(multiplier)
        )
        self._lifecycle.active = active
        self._lifecycle.event_trace = [
            (item[0], item[1], item[2]) for item in expected_trace
        ]
        self._next_event_index = next_index
        self._recorder.replace(history)


class _RiverFloodplainObservationRecordingProcess:
    """Record the stage-30 river/floodplain result in the shared run history."""

    name = "rainfall_river_floodplain_coupling"
    stage = 30
    state_schema_version = "river-floodplain-observation-wrapper-v1"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self, delegate, run_id: str, recorder: ObservationHistoryRecorder
    ) -> None:
        self._delegate = delegate
        self._run_id = run_id
        self._recorder = recorder

    def step(self, context: StepContext) -> None:
        self._delegate.step(context)
        accounting = self._delegate.last_accounting_result
        floodplain = self._delegate.last_floodplain_result
        if accounting is None or floodplain is None:
            raise RuntimeError("river/floodplain process did not publish its result")
        diagnostics = {
            "assigned_runoff_volume_m3": accounting.assigned_runoff_volume_m3,
            "unassigned_runoff_volume_m3": accounting.unassigned_runoff_volume_m3,
            "river_balance_error_m3": accounting.whole_network_balance_error_m3,
            "overbank_volume_m3": self._delegate.last_overbank_volume_m3,
            "channel_storage_m3": sum(
                item.stored_volume_m3
                for item in self._delegate.continuation.reach_states
            ),
            "channel_outflow_volume_m3": sum(
                result.outflow_volume_m3 for _, result in accounting.reach_results
            ),
            "floodplain_drainage_volume_m3": (
                self._delegate.floodplain_drainage_schedule_m3[context.tick]
            ),
            "floodplain_storage_m3": floodplain.final_storage_m3,
            "floodplain_balance_error_m3": floodplain.balance_error_m3,
            "inundated_cell_count": len(floodplain.inundated_cells),
            "inundated_cells": [list(cell) for cell in floodplain.inundated_cells],
            "maximum_floodplain_depth_m": max(
                (
                    value
                    for row in floodplain.state.values
                    for value in row
                    if value is not None
                ),
                default=0.0,
            ),
        }
        observation = ProcessObservation(
            schema_version="sds-process-observation-v1",
            run_id=self._run_id,
            tick=context.tick,
            process_id="rainfall-river-floodplain",
            process_name=self.name,
            protocol_version=self._delegate.process_protocol_version,
            label=(
                "River/floodplain updated: "
                f"{len(floodplain.inundated_cells)} inundated cells"
            ),
            diagnostics_json=json.dumps(
                diagnostics, sort_keys=True, separators=(",", ":"), allow_nan=False
            ),
        )
        self._recorder.append(
            f"process:rainfall-river-floodplain:{context.tick}", observation
        )

    def export_state(self) -> dict[str, object]:
        return {
            "schema_version": self.state_schema_version,
            "delegate_state": dict(self._delegate.export_state()),
        }

    def import_state(self, state: object) -> None:
        if not isinstance(state, dict) or set(state) != {
            "schema_version",
            "delegate_state",
        }:
            raise ValueError("river/floodplain observation wrapper state is invalid")
        if state["schema_version"] != self.state_schema_version:
            raise ValueError("unsupported river/floodplain wrapper state schema")
        if not isinstance(state["delegate_state"], dict):
            raise ValueError("river/floodplain delegate state must be an object")
        self._delegate.import_state(state["delegate_state"])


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
            "scenario_id": {
                "valley_storm": "deterministic-valley-storm-lifecycle-v1",
                "river_floodplain": "deterministic-river-floodplain-storm-v1",
                "spatial_soil": "deterministic-spatial-soil-valley-storm-v1",
            }[state.scenario_id],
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
        scenario_id = payload["scenario_id"]
        if not isinstance(scenario_id, str) or scenario_id not in {
            "deterministic-valley-storm-lifecycle-v1",
            "deterministic-river-floodplain-storm-v1",
            "deterministic-spatial-soil-valley-storm-v1",
        }:
            raise ValueError("unsupported terrain environment scenario")
        if (
            type(payload["route_runoff"]) is not bool
            or type(payload["boundary_cells_are_outlets"]) is not bool
        ):
            raise ValueError("terrain environment routing options must be booleans")
        if (
            payload["boundary_cells_are_outlets"]
            and not payload["route_runoff"]
            and scenario_id != "deterministic-river-floodplain-storm-v1"
        ):
            raise ValueError("boundary outlets require runoff routing")
        decoded = dict(payload)
        decoded["scenario_id"] = {
            "deterministic-river-floodplain-storm-v1": "river_floodplain",
            "deterministic-spatial-soil-valley-storm-v1": "spatial_soil",
            "deterministic-valley-storm-lifecycle-v1": "valley_storm",
        }[scenario_id]
        return decoded


_TERRAIN_ENVIRONMENT_CODECS = StateCodecRegistry([_TerrainEnvironmentStateCodec()])


class TerrainEnvironmentSimulation:
    """Small runtime facade for deterministic terrain/environment experiments."""

    def __init__(self) -> None:
        self._states: dict[str, TerrainEnvironmentRunState] = {}
        self._lock = RLock()
        registry = SchedulerRegistry(default_scheduler_id="fixed_step")
        registry.register(build_fixed_step_registration(self._provide_processes))
        self._runtime = SchedulerRuntime(registry)

    def _provide_processes(self, context: RunContext) -> tuple[object, ...]:
        state = context.simulation_state
        if not isinstance(state, TerrainEnvironmentRunState):
            raise TypeError("run initial_state must be a TerrainEnvironmentRunState")
        if context.run_id is None:
            raise ValueError("runtime did not supply a run ID")
        recorder = ObservationHistoryRecorder(context.run_id)
        state.observations = recorder
        processes: list[object] = [
            _ObservationRecordingProcess(
                state.process, context.run_id, recorder, state.storm_lifecycle
            )
        ]
        if state.river_floodplain_process is not None:
            processes.append(
                _RiverFloodplainObservationRecordingProcess(
                    state.river_floodplain_process, context.run_id, recorder
                )
            )
        return tuple(processes)

    @staticmethod
    def _demo_state(
        *,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        scenario_id: str = "valley_storm",
    ) -> TerrainEnvironmentRunState:
        if not isinstance(scenario_id, str) or scenario_id not in {
            "valley_storm",
            "river_floodplain",
            "spatial_soil",
        }:
            raise ValueError(
                "scenario_id must be valley_storm, river_floodplain or spatial_soil"
            )
        if scenario_id == "river_floodplain" and route_runoff:
            raise ValueError(
                "river_floodplain scenario owns D8 runoff routing; route_runoff must be false"
            )
        world = (
            build_demo_river_floodplain_world()
            if scenario_id == "river_floodplain"
            else build_demo_world()
        )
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
        infiltration_capacity_by_cell = None
        soil_capacity_by_cell = None
        if scenario_id == "spatial_soil":
            infiltration_capacity_by_cell = RasterLayer(
                "infiltration_capacity",
                "infiltration_capacity",
                "mm",
                tuple(
                    tuple(
                        0.5 if column < columns // 2 else 4.0
                        for column in range(columns)
                    )
                    for _ in range(rows)
                ),
            )
            soil_capacity_by_cell = RasterLayer(
                "soil_water_capacity",
                "soil_water_capacity",
                "mm",
                tuple(
                    tuple(
                        3.0 if column < columns // 2 else 12.0
                        for column in range(columns)
                    )
                    for _ in range(rows)
                ),
            )
        config = EnvironmentalProcessConfig(
            infiltration_capacity_mm=2.0,
            soil_capacity_mm=5.0,
            surface_water_capacity_mm=3.0,
            route_runoff=route_runoff,
            boundary_cells_are_outlets=boundary_cells_are_outlets,
            infiltration_capacity_by_cell_mm=infiltration_capacity_by_cell,
            soil_capacity_by_cell_mm=soil_capacity_by_cell,
        )
        event_plan = (
            StormLifecycleEvent(0, "start"),
            StormLifecycleEvent(3, "intensity_change", 1.5),
            StormLifecycleEvent(7, "end"),
        )
        lifecycle = StormScenarioState(storm, event_plan)
        environmental_process = EnvironmentalStepProcess(
            world, environmental, storm, config
        )
        river_floodplain_process = None
        if scenario_id == "river_floodplain":
            floodplain_cells = ((3, 4), (4, 4), (5, 4), (3, 7), (4, 7), (5, 7))
            selected = set(floodplain_cells)
            floodplain_state = RasterLayer(
                "floodplain_water_depth",
                "floodplain_water_depth",
                "m",
                tuple(
                    tuple(
                        0.0 if (row, column) in selected else None
                        for column in range(columns)
                    )
                    for row in range(rows)
                ),
            )
            river_floodplain_process = RainfallRiverFloodplainStepProcess(
                environmental_process,
                world.elevation,
                cell_size_m=world.grid.cell_size_m,
                reach_cells=(
                    ("north", ((2, 5),)),
                    ("south", ((6, 5),)),
                    ("main", ((4, 5),)),
                ),
                reaches=(
                    RiverReachLink("north", "main"),
                    RiverReachLink("south", "main"),
                    RiverReachLink("main"),
                ),
                geometries=(
                    RiverReachGeometry("north", 200.0, 2.0, 1.0, 0.75),
                    RiverReachGeometry("south", 200.0, 2.0, 1.0, 0.75),
                    RiverReachGeometry("main", 200.0, 2.0, 1.0, 0.75),
                ),
                initial_reach_states=(
                    RiverReachState("north", 0.0),
                    RiverReachState("south", 0.0),
                    RiverReachState("main", 0.0),
                ),
                floodplain_state=floodplain_state,
                floodplain_cells=floodplain_cells,
                reach_outflow_schedule_m3=tuple(
                    (("north", 0.001), ("south", 0.001), ("main", 0.002))
                    if 8 <= tick < 12
                    else (("north", 0.0), ("south", 0.0), ("main", 0.0))
                    for tick in range(500)
                ),
                floodplain_drainage_schedule_m3=tuple(
                    0.001 if 8 <= tick < 12 else 0.0 for tick in range(500)
                ),
                boundary_cells_are_outlets=boundary_cells_are_outlets,
            )
        return TerrainEnvironmentRunState(
            world,
            environmental_process,
            lifecycle,
            scenario_id,
            river_floodplain_process,
        )

    def create_world_run(
        self,
        world: World,
        environmental_state: EnvironmentalState,
        storm: StormState,
        config: EnvironmentalProcessConfig,
        event_plan: tuple[StormLifecycleEvent, ...],
        *,
        rng_seed: int = 42,
        river_floodplain: RiverFloodplainConfiguration | None = None,
    ) -> RunSnapshot:
        """Create a run from an explicit world and forcing configuration.

        The optional river_floodplain configuration attaches caller-supplied
        channel and floodplain topology. No demo topology is substituted.
        """
        if not isinstance(world, World):
            raise TypeError("world must be a World")
        if not isinstance(environmental_state, EnvironmentalState):
            raise TypeError("environmental_state must be an EnvironmentalState")
        if not isinstance(storm, StormState):
            raise TypeError("storm must be a StormState")
        if not isinstance(config, EnvironmentalProcessConfig):
            raise TypeError("config must be an EnvironmentalProcessConfig")
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        if environmental_state.temperature_c.shape != (
            world.grid.rows,
            world.grid.columns,
        ):
            raise ValueError("environmental state shape must match world grid")
        for state_layer in (
            environmental_state.temperature_c,
            environmental_state.soil_moisture_mm,
            environmental_state.surface_water_mm,
        ):
            if state_layer.shape != (world.grid.rows, world.grid.columns):
                raise ValueError("environmental raster shape must match world grid")
            for row in range(world.grid.rows):
                for column in range(world.grid.columns):
                    if (world.elevation.values[row][column] is None) != (
                        state_layer.values[row][column] is None
                    ):
                        raise ValueError(
                            "environmental rasters must preserve the world's no-data mask"
                        )
        lifecycle = StormScenarioState(storm, event_plan)
        process = EnvironmentalStepProcess(world, environmental_state, storm, config)
        if river_floodplain is not None and not isinstance(
            river_floodplain, RiverFloodplainConfiguration
        ):
            raise TypeError(
                "river_floodplain must be a RiverFloodplainConfiguration or None"
            )
        river_floodplain_process = (
            river_floodplain.build_process(process)
            if river_floodplain is not None
            else None
        )
        state = TerrainEnvironmentRunState(
            world=world,
            process=process,
            storm_lifecycle=lifecycle,
            scenario_id="custom_world",
            river_floodplain_process=river_floodplain_process,
        )
        with self._lock:
            created = self._runtime.create_run(
                RunConfig(scheduler_id="fixed_step", rng_seed=rng_seed),
                initial_state=state,
            )
            self._states[created.run_id] = state
            return created

    def create_demo_run(
        self,
        *,
        rng_seed: int = 42,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        scenario_id: str = "valley_storm",
    ) -> RunSnapshot:
        """Create a fresh deterministic valley/storm run in the fixed-step runtime."""
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        state = self._demo_state(
            route_runoff=route_runoff,
            boundary_cells_are_outlets=boundary_cells_are_outlets,
            scenario_id=scenario_id,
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
        additional_layers = (
            (
                state.river_floodplain_process.floodplain_state,
                state.river_floodplain_process.floodplain_extent_state,
            )
            if state.river_floodplain_process is not None
            else ()
        ) + tuple(
            layer
            for layer in (
                state.process.config.infiltration_capacity_by_cell_mm,
                state.process.config.soil_capacity_by_cell_mm,
            )
            if layer is not None
        )
        environment = build_environment_snapshot(
            run_id,
            run.tick,
            state.world,
            state.process.environmental_state,
            additional_layers=additional_layers,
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
            if state.scenario_id == "custom_world":
                raise ValueError(
                    "checkpointing explicit-world runs is not yet supported; "
                    "portable world and process-configuration encoding is required"
                )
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
                    int(rng["root_seed"]) if rng["seed_origin"] == "caller" else None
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
                scenario_id=component["scenario_id"],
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
