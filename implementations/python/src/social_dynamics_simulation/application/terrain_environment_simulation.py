"""Runtime-owned terrain/environment scenario with UI observation history.

The facade serializes run mutations, records process observations at scheduler
activations, and publishes immutable environment snapshots at completed
advancement boundaries. It does not add a second simulation clock.
"""

# ruff: noqa: I001

from __future__ import annotations

import json
from collections.abc import Mapping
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
    GeographicFeature,
    GridSpec,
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
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.core.history import HistoryPage, ObservationHistory
from social_dynamics_simulation.core.persistence import (
    CheckpointEnvelope,
    StateCodecRegistry,
)
from social_dynamics_simulation.scheduling.runtime import (
    AdvanceResult,
    RunConfig,
    RunContext,
    RunManifest,
    RunSnapshot,
    SchedulerRegistry,
    SchedulerRuntime,
)
from social_dynamics_simulation.core.process_composition import (
    ProcessComponentSpec,
    ProcessCompositionPlan,
    ProcessFactoryRegistration,
    WindowedRecurringProcess,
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
    process_composition_plan: ProcessCompositionPlan | None = None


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
    state_schema_version = "terrain-observation-wrapper-v4"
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
            event_id = event.event_id or (
                f"storm-lifecycle:{self._lifecycle.storm.storm_id}:"
                f"{event.tick}:{event.action}"
            )
            event_data = {
                "storm_id": self._lifecycle.storm.storm_id,
                "active": self._lifecycle.active,
                "intensity_multiplier": self._lifecycle.storm.intensity_multiplier,
            }
            if self._lifecycle.record_history:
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
        evapotranspiration_demand = (
            self._delegate.evapotranspiration_schedule_mm[context.tick]
            if self._delegate.evapotranspiration_schedule_mm
            else None
        )
        evapotranspiration_demand_mm = (
            sum(
                value
                for row in evapotranspiration_demand.values
                for value in row
                if value is not None
            )
            if evapotranspiration_demand is not None
            else None
        )
        diagnostics = {
            "water_balance_error_mm": result.water_balance_error_mm,
            "rainfall_input_mm": sum(
                value
                for row in result.rainfall_input_mm
                for value in row
                if value is not None
            ),
            "infiltration_mm": sum(
                value
                for row in result.infiltration_mm
                for value in row
                if value is not None
            ),
            "runoff_mm": sum(
                value for row in result.runoff_mm for value in row if value is not None
            ),
            "rainfall_forcing": (
                "external_schedule"
                if self._delegate.rainfall_schedule_mm
                else "synthetic_storm"
            ),
            "actual_evapotranspiration_mm": sum(
                value
                for row in result.evapotranspiration_mm
                for value in row
                if value is not None
            ),
            "evapotranspiration_demand_mm": evapotranspiration_demand_mm,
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
                "record_history": self._lifecycle.record_history,
                "initial_intensity_multiplier": self._initial_intensity_multiplier,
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
            "record_history",
            "initial_intensity_multiplier",
            "next_event_index",
            "intensity_multiplier",
            "event_trace",
        }:
            raise ValueError("storm lifecycle checkpoint fields are invalid")
        active = lifecycle_state["active"]
        record_history = lifecycle_state["record_history"]
        initial_multiplier = lifecycle_state["initial_intensity_multiplier"]
        next_index = lifecycle_state["next_event_index"]
        multiplier = lifecycle_state["intensity_multiplier"]
        raw_trace = lifecycle_state["event_trace"]
        if type(active) is not bool:
            raise ValueError("storm lifecycle active state must be boolean")
        if type(record_history) is not bool:
            raise ValueError("storm lifecycle record_history state must be boolean")
        if (
            isinstance(initial_multiplier, bool)
            or not isinstance(initial_multiplier, (int, float))
            or not math.isfinite(initial_multiplier)
            or initial_multiplier < 0
        ):
            raise ValueError("storm initial intensity must be finite and non-negative")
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
        expected_multiplier = float(initial_multiplier)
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
        self._lifecycle.record_history = record_history
        self._initial_intensity_multiplier = float(initial_multiplier)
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
            "event_plan": [
                [
                    event.tick,
                    event.action,
                    event.intensity_multiplier,
                    event.event_id,
                    event.storm_id,
                    (
                        {
                            "storm_id": event.initial_state.storm_id,
                            "centre_row": event.initial_state.centre_row,
                            "centre_column": event.initial_state.centre_column,
                            "radius_cells": event.initial_state.radius_cells,
                            "peak_rainfall_mm_per_tick": (
                                event.initial_state.peak_rainfall_mm_per_tick
                            ),
                            "velocity_rows_per_tick": (
                                event.initial_state.velocity_rows_per_tick
                            ),
                            "velocity_columns_per_tick": (
                                event.initial_state.velocity_columns_per_tick
                            ),
                            "intensity_multiplier": (
                                event.initial_state.intensity_multiplier
                            ),
                        }
                        if event.initial_state is not None
                        else None
                    ),
                ]
                for event in state.storm_lifecycle.event_plan
            ],
        }

    def decode(self, payload: object) -> dict[str, object]:
        legacy_fields = {
            "scenario_id",
            "route_runoff",
            "boundary_cells_are_outlets",
        }
        if not isinstance(payload, dict) or frozenset(payload) not in {
            frozenset(legacy_fields),
            frozenset(legacy_fields | {"event_plan"}),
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
        if "event_plan" in payload:
            raw_plan = payload["event_plan"]
            if not isinstance(raw_plan, list):
                raise ValueError("checkpoint storm event plan must be a list")
            try:
                decoded["event_plan"] = tuple(
                    StormLifecycleEvent(
                        item[0],
                        item[1],
                        item[2],
                        item[3] if len(item) >= 4 else None,
                        item[4] if len(item) >= 5 else "demo-storm",
                        StormState(**item[5])
                        if len(item) == 6 and item[5] is not None
                        else None,
                    )
                    for item in raw_plan
                    if isinstance(item, list) and len(item) in {3, 4, 5, 6}
                )
            except (TypeError, ValueError, IndexError) as exc:
                raise ValueError("checkpoint storm event plan is invalid") from exc
            if len(decoded["event_plan"]) != len(raw_plan):
                raise ValueError("checkpoint storm event plan is invalid")
        return decoded


class _CustomWorldTerrainEnvironmentStateCodec:
    """Portable, versioned codec for explicit-world construction inputs."""

    component_id = "terrain_environment"
    schema_version = "terrain-environment-custom-world-v1"

    @staticmethod
    def _raster_payload(layer: RasterLayer) -> dict[str, object]:
        provenance = None
        if layer.provenance is not None:
            source = layer.provenance
            provenance = {
                "source_id": source.source_id,
                "provider": source.provider,
                "dataset": source.dataset,
                "product_version": source.product_version,
                "source_reference": source.source_reference,
                "licence_id": source.licence_id,
                "attribution": source.attribution,
                "source_checksum_sha256": source.source_checksum_sha256,
                "source_crs": source.source_crs,
                "source_extent": list(source.source_extent),
                "source_resolution": list(source.source_resolution),
                "source_nodata_encoding": source.source_nodata_encoding,
                "source_semantic": source.source_semantic,
                "representation_kind": source.representation_kind,
                "acquired_at": source.acquired_at,
                "vertical_reference_status": source.vertical_reference_status,
                "vertical_datum": source.vertical_datum,
                "transformations": [
                    {
                        "operation": item.operation,
                        "software": item.software,
                        "software_version": item.software_version,
                        "parameters": [list(pair) for pair in item.parameters],
                    }
                    for item in source.transformations
                ],
            }
        return {
            "layer_id": layer.layer_id,
            "semantic": layer.semantic,
            "unit": layer.unit,
            "values": [list(row) for row in layer.values],
            "provenance": provenance,
        }

    @staticmethod
    def _raster_from_payload(payload: object) -> RasterLayer:
        if not isinstance(payload, dict) or set(payload) != {
            "layer_id",
            "semantic",
            "unit",
            "values",
            "provenance",
        }:
            raise ValueError("checkpoint raster fields are invalid")
        raw_values = payload["values"]
        if not isinstance(raw_values, list):
            raise ValueError("checkpoint raster values must be rows")
        provenance = None
        raw_source = payload["provenance"]
        if raw_source is not None:
            source_fields = {
                "source_id",
                "provider",
                "dataset",
                "product_version",
                "source_reference",
                "licence_id",
                "attribution",
                "source_checksum_sha256",
                "source_crs",
                "source_extent",
                "source_resolution",
                "source_nodata_encoding",
                "source_semantic",
                "representation_kind",
                "acquired_at",
                "vertical_reference_status",
                "vertical_datum",
                "transformations",
            }
            if not isinstance(raw_source, dict) or set(raw_source) != source_fields:
                raise ValueError("checkpoint geographic provenance fields are invalid")
            transformations = []
            for item in raw_source["transformations"]:
                if not isinstance(item, dict) or set(item) != {
                    "operation",
                    "software",
                    "software_version",
                    "parameters",
                }:
                    raise ValueError("checkpoint transformation fields are invalid")
                transformations.append(
                    GeographicTransformation(
                        item["operation"],
                        item["software"],
                        item["software_version"],
                        tuple(tuple(pair) for pair in item["parameters"]),
                    )
                )
            provenance = GeographicSourceMetadata(
                source_id=raw_source["source_id"],
                provider=raw_source["provider"],
                dataset=raw_source["dataset"],
                product_version=raw_source["product_version"],
                source_reference=raw_source["source_reference"],
                licence_id=raw_source["licence_id"],
                attribution=raw_source["attribution"],
                source_checksum_sha256=raw_source["source_checksum_sha256"],
                source_crs=raw_source["source_crs"],
                source_extent=tuple(raw_source["source_extent"]),
                source_resolution=tuple(raw_source["source_resolution"]),
                source_nodata_encoding=raw_source["source_nodata_encoding"],
                source_semantic=raw_source["source_semantic"],
                representation_kind=raw_source["representation_kind"],
                acquired_at=raw_source["acquired_at"],
                vertical_reference_status=raw_source["vertical_reference_status"],
                vertical_datum=raw_source["vertical_datum"],
                transformations=tuple(transformations),
            )
        return RasterLayer(
            payload["layer_id"],
            payload["semantic"],
            payload["unit"],
            tuple(tuple(row) for row in raw_values),
            provenance,
        )

    @classmethod
    def _world_payload(cls, world: World) -> dict[str, object]:
        return {
            "world_id": world.world_id,
            "grid": {
                "rows": world.grid.rows,
                "columns": world.grid.columns,
                "cell_size_m": world.grid.cell_size_m,
                "origin_x_m": world.grid.origin_x_m,
                "origin_y_m": world.grid.origin_y_m,
                "crs": world.grid.crs,
            },
            "elevation": cls._raster_payload(world.elevation),
            "features": [
                {
                    "feature_id": item.feature_id,
                    "feature_type": item.feature_type,
                    "cells": [list(cell) for cell in item.cells],
                }
                for item in world.features
            ],
        }

    @classmethod
    def _world_from_payload(cls, payload: object) -> World:
        if not isinstance(payload, dict) or set(payload) != {
            "world_id",
            "grid",
            "elevation",
            "features",
        }:
            raise ValueError("checkpoint world fields are invalid")
        grid_data = payload["grid"]
        if not isinstance(grid_data, dict) or set(grid_data) != {
            "rows",
            "columns",
            "cell_size_m",
            "origin_x_m",
            "origin_y_m",
            "crs",
        }:
            raise ValueError("checkpoint grid fields are invalid")
        grid = GridSpec(**grid_data)
        features = tuple(
            GeographicFeature(
                item["feature_id"],
                item["feature_type"],
                tuple(tuple(cell) for cell in item["cells"]),
            )
            for item in payload["features"]
        )
        return World(
            payload["world_id"],
            grid,
            cls._raster_from_payload(payload["elevation"]),
            features,
        )

    def encode(self, state: object) -> dict[str, object]:
        if not isinstance(state, TerrainEnvironmentRunState):
            raise TypeError(
                "custom-world checkpoint requires terrain environment state"
            )
        if state.scenario_id != "custom_world":
            raise ValueError("custom-world codec cannot encode a demo scenario")
        process = state.process
        config = process.config
        river = state.river_floodplain_process
        topology = None
        if river is not None:
            topology = {
                "reach_cells": [
                    [reach_id, [list(cell) for cell in cells]]
                    for reach_id, cells in river.reach_cells
                ],
                "reaches": [
                    [item.reach_id, item.downstream_reach_id] for item in river.reaches
                ],
                "geometries": [
                    [
                        item.reach_id,
                        item.length_m,
                        item.bottom_width_m,
                        item.side_slope_hv,
                        item.bankfull_depth_m,
                    ]
                    for item in river.geometries
                ],
                "initial_reach_states": [
                    [item.reach_id, item.stored_volume_m3]
                    for item in river.continuation.reach_states
                ],
                "floodplain_state": self._raster_payload(river.floodplain_state),
                "floodplain_cells": [list(cell) for cell in river.floodplain_cells],
                "reach_outflow_schedule_m3": [
                    [list(item) for item in schedule]
                    for schedule in river.reach_outflow_schedule_m3
                ],
                "floodplain_drainage_schedule_m3": list(
                    river.floodplain_drainage_schedule_m3
                ),
                "minimum_inundation_depth_m": river.minimum_inundation_depth_m,
                "boundary_cells_are_outlets": river.boundary_cells_are_outlets,
            }
        return {
            "world": self._world_payload(state.world),
            "temperature": self._raster_payload(
                process.environmental_state.temperature_c
            ),
            "soil_moisture": self._raster_payload(
                process.environmental_state.soil_moisture_mm
            ),
            "surface_water": self._raster_payload(
                process.environmental_state.surface_water_mm
            ),
            "rainfall_schedule_mm": [
                self._raster_payload(layer) for layer in process.rainfall_schedule_mm
            ],
            "evapotranspiration_schedule_mm": [
                self._raster_payload(layer)
                for layer in process.evapotranspiration_schedule_mm
            ],
            "process_config": {
                "infiltration_capacity_mm": config.infiltration_capacity_mm,
                "soil_capacity_mm": config.soil_capacity_mm,
                "surface_water_capacity_mm": config.surface_water_capacity_mm,
                "route_runoff": config.route_runoff,
                "boundary_cells_are_outlets": config.boundary_cells_are_outlets,
                "infiltration_capacity_by_cell_mm": (
                    None
                    if config.infiltration_capacity_by_cell_mm is None
                    else self._raster_payload(config.infiltration_capacity_by_cell_mm)
                ),
                "soil_capacity_by_cell_mm": (
                    None
                    if config.soil_capacity_by_cell_mm is None
                    else self._raster_payload(config.soil_capacity_by_cell_mm)
                ),
            },
            "storm": {
                "storm_id": state.storm_lifecycle.storm.storm_id,
                "centre_row": state.storm_lifecycle.storm.centre_row,
                "centre_column": state.storm_lifecycle.storm.centre_column,
                "radius_cells": state.storm_lifecycle.storm.radius_cells,
                "peak_rainfall_mm_per_tick": state.storm_lifecycle.storm.peak_rainfall_mm_per_tick,
                "velocity_rows_per_tick": state.storm_lifecycle.storm.velocity_rows_per_tick,
                "velocity_columns_per_tick": state.storm_lifecycle.storm.velocity_columns_per_tick,
                "intensity_multiplier": state.storm_lifecycle.storm.intensity_multiplier,
            },
            "event_plan": [
                [
                    event.tick,
                    event.action,
                    event.intensity_multiplier,
                    event.event_id,
                    event.storm_id,
                    (
                        {
                            "storm_id": event.initial_state.storm_id,
                            "centre_row": event.initial_state.centre_row,
                            "centre_column": event.initial_state.centre_column,
                            "radius_cells": event.initial_state.radius_cells,
                            "peak_rainfall_mm_per_tick": (
                                event.initial_state.peak_rainfall_mm_per_tick
                            ),
                            "velocity_rows_per_tick": (
                                event.initial_state.velocity_rows_per_tick
                            ),
                            "velocity_columns_per_tick": (
                                event.initial_state.velocity_columns_per_tick
                            ),
                            "intensity_multiplier": (
                                event.initial_state.intensity_multiplier
                            ),
                        }
                        if event.initial_state is not None
                        else None
                    ),
                ]
                for event in state.storm_lifecycle.event_plan
            ],
            "river_floodplain": topology,
        }

    def decode(self, payload: object) -> dict[str, object]:
        legacy_fields = {
            "world",
            "temperature",
            "soil_moisture",
            "surface_water",
            "process_config",
            "storm",
            "event_plan",
            "river_floodplain",
        }
        rainfall_fields = legacy_fields | {"rainfall_schedule_mm"}
        expected_fields = rainfall_fields | {"evapotranspiration_schedule_mm"}
        if not isinstance(payload, dict) or frozenset(payload) not in {
            frozenset(legacy_fields),
            frozenset(rainfall_fields),
            frozenset(expected_fields),
        }:
            raise ValueError("custom-world checkpoint fields are invalid")
        world = self._world_from_payload(payload["world"])
        temperature = self._raster_from_payload(payload["temperature"])
        soil_moisture = self._raster_from_payload(payload["soil_moisture"])
        surface_water = self._raster_from_payload(payload["surface_water"])
        rainfall_schedule = tuple(
            self._raster_from_payload(item)
            for item in payload.get("rainfall_schedule_mm", [])
        )
        evapotranspiration_schedule = tuple(
            self._raster_from_payload(item)
            for item in payload.get("evapotranspiration_schedule_mm", [])
        )
        expected_shape = (world.grid.rows, world.grid.columns)
        environmental_layers = (temperature, soil_moisture, surface_water)
        if any(layer.shape != expected_shape for layer in environmental_layers):
            raise ValueError("checkpoint environmental raster grids do not match world")
        for layer in environmental_layers:
            for row in range(world.grid.rows):
                for column in range(world.grid.columns):
                    if (world.elevation.values[row][column] is None) != (
                        layer.values[row][column] is None
                    ):
                        raise ValueError(
                            "checkpoint environmental rasters must preserve the world's no-data mask"
                        )
        if any(layer.shape != expected_shape for layer in rainfall_schedule):
            raise ValueError("checkpoint rainfall rasters do not match world grid")
        if any(layer.shape != expected_shape for layer in evapotranspiration_schedule):
            raise ValueError(
                "checkpoint evapotranspiration rasters do not match world grid"
            )
        for layer in rainfall_schedule + evapotranspiration_schedule:
            for row in range(world.grid.rows):
                for column in range(world.grid.columns):
                    if (world.elevation.values[row][column] is None) != (
                        layer.values[row][column] is None
                    ):
                        raise ValueError(
                            "checkpoint forcing rasters must preserve the world's no-data mask"
                        )
        raw_config = payload["process_config"]
        expected_config = {
            "infiltration_capacity_mm",
            "soil_capacity_mm",
            "surface_water_capacity_mm",
            "route_runoff",
            "boundary_cells_are_outlets",
            "infiltration_capacity_by_cell_mm",
            "soil_capacity_by_cell_mm",
        }
        if not isinstance(raw_config, dict) or set(raw_config) != expected_config:
            raise ValueError(
                "checkpoint environmental process configuration is invalid"
            )
        config = EnvironmentalProcessConfig(
            raw_config["infiltration_capacity_mm"],
            raw_config["soil_capacity_mm"],
            raw_config["surface_water_capacity_mm"],
            raw_config["route_runoff"],
            raw_config["boundary_cells_are_outlets"],
            None
            if raw_config["infiltration_capacity_by_cell_mm"] is None
            else self._raster_from_payload(
                raw_config["infiltration_capacity_by_cell_mm"]
            ),
            None
            if raw_config["soil_capacity_by_cell_mm"] is None
            else self._raster_from_payload(raw_config["soil_capacity_by_cell_mm"]),
        )
        storm = StormState(**payload["storm"])
        event_plan = tuple(
            StormLifecycleEvent(
                item[0],
                item[1],
                item[2],
                item[3] if len(item) >= 4 else None,
                item[4] if len(item) >= 5 else storm.storm_id,
                StormState(**item[5])
                if len(item) == 6 and item[5] is not None
                else None,
            )
            for item in payload["event_plan"]
            if isinstance(item, list) and len(item) in {3, 4, 5, 6}
        )
        if len(event_plan) != len(payload["event_plan"]):
            raise ValueError("checkpoint storm event plan is invalid")
        topology_payload = payload["river_floodplain"]
        topology = None
        if topology_payload is not None:
            topology = RiverFloodplainConfiguration(
                reach_cells=tuple(
                    (item[0], tuple(tuple(cell) for cell in item[1]))
                    for item in topology_payload["reach_cells"]
                ),
                reaches=tuple(
                    RiverReachLink(*item) for item in topology_payload["reaches"]
                ),
                geometries=tuple(
                    RiverReachGeometry(*item) for item in topology_payload["geometries"]
                ),
                initial_reach_states=tuple(
                    RiverReachState(*item)
                    for item in topology_payload["initial_reach_states"]
                ),
                floodplain_state=self._raster_from_payload(
                    topology_payload["floodplain_state"]
                ),
                floodplain_cells=tuple(
                    tuple(cell) for cell in topology_payload["floodplain_cells"]
                ),
                reach_outflow_schedule_m3=tuple(
                    tuple(tuple(item) for item in schedule)
                    for schedule in topology_payload["reach_outflow_schedule_m3"]
                ),
                floodplain_drainage_schedule_m3=tuple(
                    topology_payload["floodplain_drainage_schedule_m3"]
                ),
                minimum_inundation_depth_m=topology_payload[
                    "minimum_inundation_depth_m"
                ],
                boundary_cells_are_outlets=topology_payload[
                    "boundary_cells_are_outlets"
                ],
            )
            topology.validate_for_world(world)
        return {
            "world": world,
            "temperature": temperature,
            "soil_moisture": soil_moisture,
            "surface_water": surface_water,
            "rainfall_schedule_mm": rainfall_schedule,
            "evapotranspiration_schedule_mm": evapotranspiration_schedule,
            "config": config,
            "storm": storm,
            "event_plan": event_plan,
            "river_floodplain": topology,
        }


_CUSTOM_WORLD_CODECS = StateCodecRegistry([_CustomWorldTerrainEnvironmentStateCodec()])


_TERRAIN_ENVIRONMENT_CODECS = StateCodecRegistry([_TerrainEnvironmentStateCodec()])


class TerrainEnvironmentSimulation:
    """Small runtime facade for deterministic terrain/environment experiments."""

    def __init__(
        self,
        process_registrations: tuple[ProcessFactoryRegistration, ...] = (),
    ) -> None:
        if not isinstance(process_registrations, tuple) or not all(
            isinstance(item, ProcessFactoryRegistration)
            for item in process_registrations
        ):
            raise TypeError(
                "process_registrations must be a tuple of ProcessFactoryRegistration values"
            )
        self._states: dict[str, TerrainEnvironmentRunState] = {}
        self._lock = RLock()
        self._process_registrations: dict[str, ProcessFactoryRegistration] = {}
        for registration in process_registrations:
            self._add_process_registration(registration)
        registry = SchedulerRegistry(default_scheduler_id="fixed_step")
        registry.register(build_fixed_step_registration(self._provide_processes))
        self._runtime = SchedulerRuntime(registry)

    def _add_process_registration(
        self, registration: ProcessFactoryRegistration
    ) -> None:
        component_id = registration.spec.component_id
        if component_id in {
            "environmental-water-step",
            "river-floodplain-coupling",
        }:
            raise ValueError(
                f"process component ID {component_id!r} is reserved by the runtime"
            )
        if component_id in self._process_registrations:
            raise ValueError(f"process component {component_id!r} is already registered")
        self._process_registrations[component_id] = registration

    def register_process(self, registration: ProcessFactoryRegistration) -> None:
        """Register a user process for runs created after this call.

        Existing runs retain their original immutable process composition. Live
        mutation of a running scheduler's process graph is intentionally not
        supported by this API.
        """
        if not isinstance(registration, ProcessFactoryRegistration):
            raise TypeError("registration must be a ProcessFactoryRegistration")
        with self._lock:
            self._add_process_registration(registration)

    @staticmethod
    def process_composition_plan_for_scenario(
        scenario_id: str, *, has_river_floodplain: bool | None = None
    ) -> ProcessCompositionPlan:
        """Return the versioned process DAG selected by a scenario."""
        if has_river_floodplain is None:
            has_river_floodplain = scenario_id == "river_floodplain"
        specs = [
            ProcessComponentSpec(
                "environmental-water-step",
                "terrain-observation-wrapper-v4",
                20,
            )
        ]
        if has_river_floodplain:
            specs.append(
                ProcessComponentSpec(
                    "river-floodplain-coupling",
                    "river-floodplain-observation-wrapper-v1",
                    30,
                    dependencies=("environmental-water-step",),
                )
            )
        return ProcessCompositionPlan(tuple(specs))

    def _process_composition_plan_for_run(
        self, scenario_id: str, *, has_river_floodplain: bool = False
    ) -> tuple[ProcessCompositionPlan, tuple[ProcessFactoryRegistration, ...]]:
        """Snapshot registered factories and build the immutable run process DAG."""
        with self._lock:
            registrations = tuple(self._process_registrations.values())
        plan = self.process_composition_plan_for_scenario(
            scenario_id, has_river_floodplain=has_river_floodplain
        )
        if registrations:
            plan = ProcessCompositionPlan(
                plan.components + tuple(item.spec for item in registrations)
            )
        return plan, registrations

    @staticmethod
    def _source_fingerprint_for_run(
        plan: ProcessCompositionPlan,
        registrations: tuple[ProcessFactoryRegistration, ...],
        supplied_fingerprint: str | None = None,
    ) -> str:
        """Bind user registrations to an explicitly supplied source identity."""
        if supplied_fingerprint is None or not registrations:
            return supplied_fingerprint or plan.fingerprint
        payload = json.dumps(
            {
                "source_config_fingerprint": supplied_fingerprint,
                "process_composition_fingerprint": plan.fingerprint,
            },
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        import hashlib

        return hashlib.sha256(payload).hexdigest()

    def _provide_processes(self, context: RunContext) -> tuple[object, ...]:
        state = context.simulation_state
        if not isinstance(state, TerrainEnvironmentRunState):
            raise TypeError("run initial_state must be a TerrainEnvironmentRunState")
        if context.run_id is None:
            raise ValueError("runtime did not supply a run ID")
        recorder = ObservationHistoryRecorder(context.run_id)
        state.observations = recorder

        process_by_id: dict[str, object] = {}
        water_process = _ObservationRecordingProcess(
            state.process, context.run_id, recorder, state.storm_lifecycle
        )
        process_by_id["environmental-water-step"] = water_process
        plan, registrations = self._process_composition_plan_for_run(
            state.scenario_id,
            has_river_floodplain=state.river_floodplain_process is not None,
        )
        for registration in registrations:
            process_by_id[registration.spec.component_id] = registration.create(
                context
            )
        if state.river_floodplain_process is not None:
            process_by_id["river-floodplain-coupling"] = (
                _RiverFloodplainObservationRecordingProcess(
                    state.river_floodplain_process, context.run_id, recorder
                )
            )
        state.process_composition_plan = plan
        specs_by_id = {spec.component_id: spec for spec in plan.ordered_components()}
        return tuple(
            WindowedRecurringProcess(
                process_by_id[spec.component_id],
                spec,
                dependency_specs=tuple(specs_by_id[item] for item in spec.dependencies),
                plan_fingerprint=plan.fingerprint,
            )
            for spec in plan.ordered_components()
        )

    @staticmethod
    def _demo_state(
        *,
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        scenario_id: str = "valley_storm",
        rainfall_schedule_mm: tuple[RasterLayer, ...] = (),
        evapotranspiration_schedule_mm: tuple[RasterLayer, ...] = (),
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
            world,
            environmental,
            storm,
            config,
            rainfall_schedule_mm=rainfall_schedule_mm,
            evapotranspiration_schedule_mm=evapotranspiration_schedule_mm,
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
        rainfall_schedule_mm: tuple[RasterLayer, ...] = (),
        evapotranspiration_schedule_mm: tuple[RasterLayer, ...] = (),
        river_floodplain: RiverFloodplainConfiguration | None = None,
        source_config_fingerprint: str | None = None,
        handler_versions_used: Mapping[str, str] | None = None,
        record_storm_events: bool = True,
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
        if not event_plan:
            raise ValueError("event_plan must contain a storm start and end")
        storm_ids = {event.storm_id for event in event_plan}
        if len(storm_ids) != 1:
            raise ValueError("create_world_run accepts one primary storm lifecycle")
        primary_start = next(event for event in event_plan if event.action == "start")
        if primary_start.initial_state is not None:
            storm = primary_start.initial_state
        elif primary_start.storm_id != "demo-storm":
            storm = replace(storm, storm_id=primary_start.storm_id)
        lifecycle = StormScenarioState(
            storm, event_plan, record_history=record_storm_events
        )
        process = EnvironmentalStepProcess(
            world,
            environmental_state,
            storm,
            config,
            rainfall_schedule_mm=rainfall_schedule_mm,
            evapotranspiration_schedule_mm=evapotranspiration_schedule_mm,
        )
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
            composition_plan, registrations = self._process_composition_plan_for_run(
                state.scenario_id,
                has_river_floodplain=state.river_floodplain_process is not None,
            )
            state.process_composition_plan = composition_plan
            created = self._runtime.create_run(
                RunConfig(
                    scheduler_id="fixed_step",
                    rng_seed=rng_seed,
                    source_config_fingerprint=self._source_fingerprint_for_run(
                        composition_plan, registrations, source_config_fingerprint
                    ),
                    handler_versions_used=handler_versions_used or {},
                ),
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
            composition_plan, registrations = self._process_composition_plan_for_run(
                scenario_id,
                has_river_floodplain=state.river_floodplain_process is not None,
            )
            state.process_composition_plan = composition_plan
            created = self._runtime.create_run(
                RunConfig(
                    scheduler_id="fixed_step",
                    rng_seed=rng_seed,
                    source_config_fingerprint=self._source_fingerprint_for_run(
                        composition_plan, registrations
                    ),
                ),
                initial_state=state,
            )
            self._states[created.run_id] = state
            return created

    def create_event_run(
        self,
        event_plan: tuple[StormLifecycleEvent, ...],
        *,
        rng_seed: int = 42,
        scenario_id: str = "valley_storm",
        route_runoff: bool = False,
        boundary_cells_are_outlets: bool = False,
        rainfall_schedule_mm: tuple[RasterLayer, ...] = (),
        evapotranspiration_schedule_mm: tuple[RasterLayer, ...] = (),
        source_config_fingerprint: str | None = None,
        handler_versions_used: Mapping[str, str] | None = None,
        record_storm_events: bool = True,
    ) -> RunSnapshot:
        """Create a demo-world run with caller-defined environmental forcing.

        The event runner supplies validated storm lifecycle events and an
        optional per-tick rainfall raster schedule. All process execution and
        time advancement remain owned by SchedulerRuntime.
        """
        if not isinstance(event_plan, tuple) or not all(
            isinstance(event, StormLifecycleEvent) for event in event_plan
        ):
            raise TypeError("event_plan must be a tuple of StormLifecycleEvent values")
        if not event_plan:
            raise ValueError("event_plan must not be empty")
        if type(rng_seed) is not int or not 0 <= rng_seed < (1 << 128):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        state = self._demo_state(
            route_runoff=route_runoff,
            boundary_cells_are_outlets=boundary_cells_are_outlets,
            scenario_id=scenario_id,
            rainfall_schedule_mm=rainfall_schedule_mm,
            evapotranspiration_schedule_mm=evapotranspiration_schedule_mm,
        )
        if not event_plan:
            raise ValueError("event_plan must contain a storm start and end")
        storm_ids = {event.storm_id for event in event_plan}
        if len(storm_ids) != 1:
            raise ValueError("create_event_run accepts one primary storm lifecycle")
        primary_start = next(event for event in event_plan if event.action == "start")
        if primary_start.initial_state is not None:
            state.process.storm = primary_start.initial_state
        elif primary_start.storm_id != "demo-storm":
            state.process.storm = replace(
                state.process.storm, storm_id=primary_start.storm_id
            )
        state.storm_lifecycle = StormScenarioState(
            state.process.storm, event_plan, record_history=record_storm_events
        )
        with self._lock:
            composition_plan, registrations = self._process_composition_plan_for_run(
                scenario_id,
                has_river_floodplain=state.river_floodplain_process is not None,
            )
            state.process_composition_plan = composition_plan
            created = self._runtime.create_run(
                RunConfig(
                    scheduler_id="fixed_step",
                    rng_seed=rng_seed,
                    source_config_fingerprint=self._source_fingerprint_for_run(
                        composition_plan, registrations, source_config_fingerprint
                    ),
                    handler_versions_used=handler_versions_used or {},
                ),
                initial_state=state,
            )
            self._states[created.run_id] = state
            return created

    def run_manifest(self, run_id: str) -> RunManifest:
        """Return the immutable reproducibility manifest for a terrain run."""
        with self._lock:
            return self._runtime.run_manifest(run_id)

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
        """Capture a demo or explicit-world run at a runtime-owned safe point."""
        with self._lock:
            state = self._states.get(run_id)
            if state is None:
                raise KeyError(f"unknown terrain/environment run: {run_id}")
            codecs = (
                _CUSTOM_WORLD_CODECS
                if state.scenario_id == "custom_world"
                else _TERRAIN_ENVIRONMENT_CODECS
            )
            return self._runtime.checkpoint_run(
                run_id,
                state_codecs=codecs,
                model_components={"terrain_environment": state},
            )

    def restore_checkpoint(self, checkpoint: CheckpointEnvelope) -> RunSnapshot:
        """Restore a demo or explicit-world checkpoint as a paused run.

        The versioned model codec reconstructs the selected scenario without
        substituting demo defaults. The caller must explicitly resume it.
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
                handler_versions_used=manifest.get("handler_versions_used", {}),
            )
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ValueError("checkpoint run manifest is invalid") from exc

        component_record = checkpoint.model_state.get("terrain_environment")
        if not isinstance(component_record, dict):
            raise ValueError("checkpoint terrain environment component is missing")
        codec_version = component_record.get("schema_version")
        if codec_version == _CustomWorldTerrainEnvironmentStateCodec.schema_version:
            codecs = _CUSTOM_WORLD_CODECS
            custom_world = True
        elif codec_version == _TerrainEnvironmentStateCodec.schema_version:
            codecs = _TERRAIN_ENVIRONMENT_CODECS
            custom_world = False
        else:
            raise ValueError("unsupported terrain environment checkpoint codec")

        restored_state: TerrainEnvironmentRunState | None = None

        def build_state(decoded: dict[str, object]) -> TerrainEnvironmentRunState:
            nonlocal restored_state
            component = decoded["terrain_environment"]
            if not isinstance(component, dict):
                raise ValueError("decoded terrain environment state is invalid")
            if not custom_world:
                restored_state = self._demo_state(
                    route_runoff=component["route_runoff"],
                    boundary_cells_are_outlets=component["boundary_cells_are_outlets"],
                    scenario_id=component["scenario_id"],
                )
                event_plan = component.get("event_plan")
                if event_plan is not None:
                    if not event_plan:
                        raise ValueError("checkpoint storm event plan is empty")
                    storm_ids = {event.storm_id for event in event_plan}
                    if len(storm_ids) != 1:
                        raise ValueError(
                            "checkpoint contains more than one primary storm lifecycle"
                        )
                    primary_start = next(
                        event for event in event_plan if event.action == "start"
                    )
                    restored_state.process.storm = (
                        primary_start.initial_state
                        or replace(
                            restored_state.process.storm,
                            storm_id=primary_start.storm_id,
                        )
                    )
                    restored_state.storm_lifecycle = StormScenarioState(
                        restored_state.process.storm, event_plan
                    )
                return restored_state

            world = component["world"]
            temperature = component["temperature"]
            storm = component["storm"]
            process_config = component["config"]
            rainfall_schedule = component["rainfall_schedule_mm"]
            event_plan = component["event_plan"]
            if not isinstance(world, World) or not isinstance(temperature, RasterLayer):
                raise ValueError(
                    "decoded custom-world geography or temperature is invalid"
                )
            environmental = EnvironmentalState(
                temperature, component["soil_moisture"], component["surface_water"]
            )
            process = EnvironmentalStepProcess(
                world,
                environmental,
                storm,
                process_config,
                rainfall_schedule_mm=rainfall_schedule,
                evapotranspiration_schedule_mm=component.get(
                    "evapotranspiration_schedule_mm", ()
                ),
            )
            topology = component["river_floodplain"]
            river_process = (
                topology.build_process(process) if topology is not None else None
            )
            restored_state = TerrainEnvironmentRunState(
                world,
                process,
                StormScenarioState(storm, event_plan),
                "custom_world",
                river_process,
            )
            return restored_state

        with self._lock:
            snapshot = self._runtime.restore_checkpoint(
                checkpoint,
                config=config,
                state_codecs=codecs,
                model_state_factory=build_state,
            )
            if restored_state is None:
                raise RuntimeError("checkpoint restore did not construct model state")
            self._states[snapshot.run_id] = restored_state
            return snapshot

    def stop_run(self, run_id: str) -> RunSnapshot:
        with self._lock:
            return self._runtime.stop_run(run_id)
