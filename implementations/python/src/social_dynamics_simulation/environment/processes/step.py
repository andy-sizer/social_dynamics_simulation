"""Scheduler-neutral recurring process for the first V3 water scenario.

The process is intended for the fixed-step adapter prototype. It owns its
continuation state and advances storm forcing and conservative cell-local
water accounting once for each integer interval [tick, tick + 1).
"""

# ruff: noqa: I001

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

from ..state import EnvironmentalState, WaterStepResult, advance_water_step
from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext as StepContext,
)
from ...geography.world import RasterLayer, World
from ..storms.model import StormState, advance_storm, rainfall_field
from ...geography.hydrology.surface_runoff import (
    SurfaceRunoffRoutingResult,
    route_surface_runoff,
)


@dataclass(frozen=True, slots=True)
class EnvironmentalProcessConfig:
    """Explicit capacities for one cell-local environmental update."""

    infiltration_capacity_mm: float
    soil_capacity_mm: float
    surface_water_capacity_mm: float
    route_runoff: bool = False
    boundary_cells_are_outlets: bool = False
    infiltration_capacity_by_cell_mm: RasterLayer | None = None
    soil_capacity_by_cell_mm: RasterLayer | None = None

    def __post_init__(self) -> None:
        for name, value in (
            ("infiltration_capacity_mm", self.infiltration_capacity_mm),
            ("soil_capacity_mm", self.soil_capacity_mm),
            ("surface_water_capacity_mm", self.surface_water_capacity_mm),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be a finite non-negative number")
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be a finite non-negative number")
        if type(self.route_runoff) is not bool:
            raise ValueError("route_runoff must be a boolean")
        if type(self.boundary_cells_are_outlets) is not bool:
            raise ValueError("boundary_cells_are_outlets must be a boolean")
        for layer, semantic, label in (
            (
                self.infiltration_capacity_by_cell_mm,
                "infiltration_capacity",
                "infiltration capacity",
            ),
            (
                self.soil_capacity_by_cell_mm,
                "soil_water_capacity",
                "soil-water capacity",
            ),
        ):
            if layer is None:
                continue
            if (
                not isinstance(layer, RasterLayer)
                or layer.semantic != semantic
                or layer.unit != "mm"
            ):
                raise ValueError(
                    f"{label} layer must use semantic={semantic!r} and unit='mm'"
                )
            for row in layer.values:
                for value in row:
                    if value is not None and (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                        or value < 0
                    ):
                        raise ValueError(
                            f"{label} values must be finite and non-negative"
                        )


class EnvironmentalStepProcess:
    """Advance storm forcing and water state once per fixed-step activation."""

    name = "environmental_water_step"
    stage = 20
    state_schema_version = "environmental-step-state-v2"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self,
        world: World,
        environmental_state: EnvironmentalState,
        storm: StormState,
        config: EnvironmentalProcessConfig,
        *,
        rainfall_schedule_mm: tuple[RasterLayer, ...] = (),
        evapotranspiration_schedule_mm: tuple[RasterLayer, ...] = (),
        deep_percolation_schedule_mm: tuple[RasterLayer, ...] = (),
    ) -> None:
        if environmental_state.temperature_c.shape != (
            world.grid.rows,
            world.grid.columns,
        ):
            raise ValueError("environmental state shape must match world grid")
        for layer, label in (
            (config.infiltration_capacity_by_cell_mm, "infiltration capacity"),
            (config.soil_capacity_by_cell_mm, "soil-water capacity"),
        ):
            if layer is not None and layer.shape != (
                world.grid.rows,
                world.grid.columns,
            ):
                raise ValueError(f"{label} raster shape must match world grid")
        self.world = world
        self.environmental_state = environmental_state
        self.storm = storm
        self.config = config
        self.rainfall_schedule_mm = self._validate_schedule(
            rainfall_schedule_mm,
            "rainfall",
            "rainfall",
            (world.grid.rows, world.grid.columns),
        )
        for layer in self.rainfall_schedule_mm:
            for row in range(world.grid.rows):
                for column in range(world.grid.columns):
                    if (world.elevation.values[row][column] is None) != (
                        layer.values[row][column] is None
                    ):
                        raise ValueError(
                            "rainfall schedule must preserve world no-data mask"
                        )
        self.evapotranspiration_schedule_mm = self._validate_schedule(
            evapotranspiration_schedule_mm,
            "evapotranspiration",
            "evapotranspiration_demand",
            (world.grid.rows, world.grid.columns),
        )
        self.deep_percolation_schedule_mm = self._validate_schedule(
            deep_percolation_schedule_mm,
            "deep percolation",
            "deep_percolation_demand",
            (world.grid.rows, world.grid.columns),
        )
        self.last_tick: int | None = None
        self.last_result: WaterStepResult | None = None
        self.last_routing_result: SurfaceRunoffRoutingResult | None = None
        if config.route_runoff:
            for row in range(world.grid.rows):
                for column in range(world.grid.columns):
                    if world.elevation.values[row][column] is None and any(
                        layer.values[row][column] is not None
                        for layer in (
                            environmental_state.temperature_c,
                            environmental_state.soil_moisture_mm,
                            environmental_state.surface_water_mm,
                        )
                    ):
                        raise ValueError(
                            "environmental state must preserve elevation no-data "
                            "where runoff routing is enabled"
                        )
        self.runoff_cell_depth_sum_mm = 0.0
        self.steps_completed = 0

    @staticmethod
    def _validate_schedule(
        schedule: tuple[RasterLayer, ...],
        label: str,
        semantic: str,
        shape: tuple[int, int],
    ) -> tuple[RasterLayer, ...]:
        if not isinstance(schedule, tuple):
            raise ValueError(f"{label} schedule must be a tuple")
        for layer in schedule:
            if not isinstance(layer, RasterLayer):
                raise ValueError(f"{label} schedule entries must be raster layers")
            if layer.semantic != semantic or layer.unit != "mm" or layer.shape != shape:
                raise ValueError(
                    f"{label} schedule layer metadata or shape is invalid: "
                    f"semantic={layer.semantic!r}, unit={layer.unit!r}, "
                    f"shape={layer.shape!r}, expected={shape!r}"
                )
            for row in layer.values:
                for value in row:
                    if value is not None and (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                        or value < 0
                    ):
                        raise ValueError(
                            f"{label} schedule values must be non-negative"
                        )
        return schedule

    @staticmethod
    def _restore_schedule(
        raw: object, label: str, semantic: str, shape: tuple[int, int]
    ) -> tuple[RasterLayer, ...]:
        if not isinstance(raw, (list, tuple)):
            raise ValueError(f"{label} schedule state must be a sequence")
        layers = []
        for index, rows in enumerate(raw):
            if not isinstance(rows, (list, tuple)):
                raise ValueError(f"{label} schedule entry must contain raster rows")
            layer = RasterLayer(
                f"{label}_{index}",
                semantic,
                "mm",
                tuple(tuple(row) for row in rows),
            )
            layers.append(layer)
        return EnvironmentalStepProcess._validate_schedule(
            tuple(layers), label, semantic, shape
        )

    def step(self, context: StepContext) -> None:
        """Apply one rainfall/water interval and then move the storm."""
        if self.last_tick is not None and context.tick != self.last_tick + 1:
            raise ValueError("environmental process ticks must be consecutive")
        if self.rainfall_schedule_mm and context.tick >= len(self.rainfall_schedule_mm):
            raise ValueError("no rainfall forcing is configured for this tick")
        if self.evapotranspiration_schedule_mm and context.tick >= len(
            self.evapotranspiration_schedule_mm
        ):
            raise ValueError(
                "no evapotranspiration forcing is configured for this tick"
            )
        if self.deep_percolation_schedule_mm and context.tick >= len(
            self.deep_percolation_schedule_mm
        ):
            raise ValueError("no deep percolation forcing is configured for this tick")
        evapotranspiration = (
            self.evapotranspiration_schedule_mm[context.tick]
            if self.evapotranspiration_schedule_mm
            else None
        )
        deep_percolation = (
            self.deep_percolation_schedule_mm[context.tick]
            if self.deep_percolation_schedule_mm
            else None
        )
        rainfall = (
            self.rainfall_schedule_mm[context.tick]
            if self.rainfall_schedule_mm
            else rainfall_field(self.world, self.storm)
        )
        result = advance_water_step(
            self.environmental_state,
            rainfall,
            infiltration_capacity_mm=self.config.infiltration_capacity_mm,
            soil_capacity_mm=self.config.soil_capacity_mm,
            surface_water_capacity_mm=self.config.surface_water_capacity_mm,
            evapotranspiration_demand_mm=evapotranspiration,
            deep_percolation_demand_mm=deep_percolation,
            infiltration_capacity_by_cell_mm=(
                self.config.infiltration_capacity_by_cell_mm
            ),
            soil_capacity_by_cell_mm=self.config.soil_capacity_by_cell_mm,
        )
        if self.config.route_runoff:
            routing_result = route_surface_runoff(
                self.world.elevation,
                RasterLayer("runoff", "runoff", "mm", result.runoff_mm),
                cell_size_m=self.world.grid.cell_size_m,
                boundary_cells_are_outlets=self.config.boundary_cells_are_outlets,
            )
            routed_surface = tuple(
                tuple(
                    None
                    if surface is None
                    else surface
                    if retained is None
                    else surface + retained
                    for surface, retained in zip(surface_row, retained_row, strict=True)
                )
                for surface_row, retained_row in zip(
                    result.state.surface_water_mm.values,
                    routing_result.retained_surface_water.values,
                    strict=True,
                )
            )
            routed_state = EnvironmentalState(
                temperature_c=result.state.temperature_c,
                soil_moisture_mm=result.state.soil_moisture_mm,
                surface_water_mm=RasterLayer(
                    "surface_water", "surface_water", "mm", routed_surface
                ),
            )
            result = WaterStepResult(
                state=routed_state,
                rainfall_input_mm=result.rainfall_input_mm,
                infiltration_mm=result.infiltration_mm,
                runoff_mm=result.runoff_mm,
                evapotranspiration_mm=result.evapotranspiration_mm,
                deep_percolation_mm=result.deep_percolation_mm,
                water_balance_error_mm=result.water_balance_error_mm,
            )
            self.last_routing_result = routing_result
        else:
            self.last_routing_result = None
        self.environmental_state = result.state
        self.last_result = result
        self.runoff_cell_depth_sum_mm += sum(
            value for row in result.runoff_mm for value in row if value is not None
        )
        self.storm = advance_storm(self.storm)
        self.last_tick = context.tick
        self.steps_completed += 1

    def export_state(self) -> Mapping[str, object]:
        """Return JSON-compatible continuation state for checkpointing."""
        return {
            "last_tick": self.last_tick,
            "steps_completed": self.steps_completed,
            "runoff_cell_depth_sum_mm": self.runoff_cell_depth_sum_mm,
            "storm": {
                "storm_id": self.storm.storm_id,
                "centre_row": self.storm.centre_row,
                "centre_column": self.storm.centre_column,
                "radius_cells": self.storm.radius_cells,
                "peak_rainfall_mm_per_tick": self.storm.peak_rainfall_mm_per_tick,
                "velocity_rows_per_tick": self.storm.velocity_rows_per_tick,
                "velocity_columns_per_tick": self.storm.velocity_columns_per_tick,
                "intensity_multiplier": self.storm.intensity_multiplier,
            },
            "soil_moisture_mm": self.environmental_state.soil_moisture_mm.values,
            "surface_water_mm": self.environmental_state.surface_water_mm.values,
            "rainfall_schedule_mm": [
                layer.values for layer in self.rainfall_schedule_mm
            ],
            "evapotranspiration_schedule_mm": [
                layer.values for layer in self.evapotranspiration_schedule_mm
            ],
            "deep_percolation_schedule_mm": [
                layer.values for layer in self.deep_percolation_schedule_mm
            ],
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore process-owned continuation state into this registered process."""
        expected = {
            "last_tick",
            "steps_completed",
            "runoff_cell_depth_sum_mm",
            "storm",
            "soil_moisture_mm",
            "surface_water_mm",
            "rainfall_schedule_mm",
            "evapotranspiration_schedule_mm",
            "deep_percolation_schedule_mm",
        }
        previous_expected = expected - {"rainfall_schedule_mm"}
        legacy_expected = previous_expected - {
            "evapotranspiration_schedule_mm",
            "deep_percolation_schedule_mm",
        }
        rainfall_only_expected = expected - {
            "evapotranspiration_schedule_mm",
            "deep_percolation_schedule_mm",
        }
        if not isinstance(state, Mapping) or frozenset(state) not in {
            frozenset(expected),
            frozenset(previous_expected),
            frozenset(legacy_expected),
            frozenset(rainfall_only_expected),
        }:
            raise ValueError("environmental process state fields are invalid")
        last_tick = state["last_tick"]
        steps = state["steps_completed"]
        runoff = state["runoff_cell_depth_sum_mm"]
        if last_tick is not None and (type(last_tick) is not int or last_tick < 0):
            raise ValueError("last_tick must be a non-negative integer or None")
        if type(steps) is not int or steps < 0:
            raise ValueError("steps_completed must be a non-negative integer")
        if (steps == 0 and last_tick is not None) or (
            steps > 0 and last_tick != steps - 1
        ):
            raise ValueError("last_tick and steps_completed are inconsistent")
        if (
            isinstance(runoff, bool)
            or not isinstance(runoff, (int, float))
            or not math.isfinite(runoff)
            or runoff < 0
        ):
            raise ValueError("runoff_cell_depth_sum_mm must be finite and non-negative")
        raw_storm = state["storm"]
        if not isinstance(raw_storm, Mapping):
            raise ValueError("storm state must be a mapping")
        self.storm = StormState(**raw_storm)
        soil = state["soil_moisture_mm"]
        surface = state["surface_water_mm"]
        if not isinstance(soil, (list, tuple)) or not isinstance(
            surface, (list, tuple)
        ):
            raise ValueError("environment raster state must be a sequence of rows")
        restored_rainfall = self._restore_schedule(
            state.get("rainfall_schedule_mm", ()),
            "rainfall",
            "rainfall",
            (self.world.grid.rows, self.world.grid.columns),
        )
        if self.rainfall_schedule_mm:
            if len(restored_rainfall) != len(self.rainfall_schedule_mm):
                raise ValueError("checkpoint rainfall schedule length changed")
            restored_rainfall = tuple(
                RasterLayer(
                    original.layer_id,
                    original.semantic,
                    original.unit,
                    restored.values,
                    original.provenance,
                )
                for restored, original in zip(
                    restored_rainfall, self.rainfall_schedule_mm, strict=True
                )
            )
        self.rainfall_schedule_mm = restored_rainfall
        for layer in self.rainfall_schedule_mm:
            for row in range(self.world.grid.rows):
                for column in range(self.world.grid.columns):
                    if (self.world.elevation.values[row][column] is None) != (
                        layer.values[row][column] is None
                    ):
                        raise ValueError(
                            "rainfall schedule must preserve world no-data mask"
                        )
        self.evapotranspiration_schedule_mm = self._restore_schedule(
            state.get("evapotranspiration_schedule_mm", ()),
            "evapotranspiration",
            "evapotranspiration_demand",
            (self.world.grid.rows, self.world.grid.columns),
        )
        self.deep_percolation_schedule_mm = self._restore_schedule(
            state.get("deep_percolation_schedule_mm", ()),
            "deep_percolation",
            "deep_percolation_demand",
            (self.world.grid.rows, self.world.grid.columns),
        )
        self.environmental_state = EnvironmentalState(
            temperature_c=self.environmental_state.temperature_c,
            soil_moisture_mm=RasterLayer(
                "soil_moisture",
                "soil_moisture",
                "mm",
                tuple(tuple(row) for row in soil),
                self.environmental_state.soil_moisture_mm.provenance,
            ),
            surface_water_mm=RasterLayer(
                "surface_water",
                "surface_water",
                "mm",
                tuple(tuple(row) for row in surface),
                self.environmental_state.surface_water_mm.provenance,
            ),
        )
        self.last_tick = last_tick
        self.steps_completed = steps
        self.last_result = None
        self.last_routing_result = None
        self.runoff_cell_depth_sum_mm = float(runoff)
