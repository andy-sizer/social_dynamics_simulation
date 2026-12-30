"""Scheduler-owned coupling from rainfall runoff through rivers to floodplains.

The environmental process owns rainfall, infiltration and local runoff at
stage 20. This process consumes that completed interval at stage 30, delineates
unique D8 catchments, updates a caller-defined reach network with explicit
outflow volumes, and transfers bankfull exceedance to mapped floodplain
storage. No discharge law, travel time or hydraulic inundation solver is
inferred.
"""

# ruff: noqa: I001

from __future__ import annotations

import math
from collections.abc import Mapping

from ..processes.step import EnvironmentalStepProcess
from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext as StepContext,
)
from social_dynamics_simulation.geography.world import RasterLayer
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from .floodplain_exchange import (
    FloodplainStepResult,
    advance_floodplain_storage,
    partition_channel_overbank,
)
from social_dynamics_simulation.geography.rivers.network_integration import (
    IntegratedRiverAccountingResult,
    RiverNetworkContinuationState,
    integrate_river_accounting,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink


def _extent_layer(
    depth_state: RasterLayer,
    floodplain_cells: tuple[tuple[int, int], ...],
    minimum_depth_m: float,
) -> RasterLayer:
    """Derive a 0/1 inundation mask while preserving no-data outside the bench."""
    selected = set(floodplain_cells)
    values = tuple(
        tuple(
            None
            if (row, column) not in selected
            else 1.0
            if depth_state.values[row][column] > minimum_depth_m
            else 0.0
            for column in range(depth_state.shape[1])
        )
        for row in range(depth_state.shape[0])
    )
    return RasterLayer(
        "floodplain_inundation_extent",
        "floodplain_inundation_extent",
        "1",
        values,
    )


def _finite_nonnegative(value: object, label: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{label} must be finite and non-negative")
    return float(value)


class RainfallRiverFloodplainStepProcess:
    """Consume stage-20 runoff and advance river/floodplain state at stage 30.

    Per-reach outflow and floodplain drainage are explicit scenario inputs.
    The rainfall-derived catchment inflow is calculated from local runoff
    depth, terrain D8 links, and disjoint source-cell membership.
    """

    name = "rainfall_river_floodplain_coupling"
    stage = 30
    state_schema_version = "rainfall-river-floodplain-state-v1"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self,
        environmental_process: EnvironmentalStepProcess,
        elevation: RasterLayer,
        *,
        cell_size_m: float,
        reach_cells: tuple[tuple[str, tuple[tuple[int, int], ...]], ...],
        reaches: tuple[RiverReachLink, ...],
        geometries: tuple[RiverReachGeometry, ...],
        initial_reach_states: tuple[RiverReachState, ...],
        floodplain_state: RasterLayer,
        floodplain_cells: tuple[tuple[int, int], ...],
        reach_outflow_schedule_m3: tuple[tuple[tuple[str, float], ...], ...],
        floodplain_drainage_schedule_m3: tuple[float, ...],
        minimum_inundation_depth_m: float = 0.0,
        boundary_cells_are_outlets: bool = False,
    ) -> None:
        if not isinstance(environmental_process, EnvironmentalStepProcess):
            raise TypeError("environmental_process must be an EnvironmentalStepProcess")
        if elevation.shape != environmental_process.world.elevation.shape:
            raise ValueError("elevation shape must match environmental world")
        if elevation.values != environmental_process.world.elevation.values:
            raise ValueError("elevation must match environmental world")
        if floodplain_state.shape != elevation.shape:
            raise ValueError("floodplain state shape must match elevation")
        if (
            floodplain_state.semantic != "floodplain_water_depth"
            or floodplain_state.unit != "m"
        ):
            raise ValueError(
                "floodplain state must use floodplain_water_depth in metres"
            )
        self.cell_size_m = _finite_nonnegative(cell_size_m, "cell_size_m")
        if self.cell_size_m <= 0:
            raise ValueError("cell_size_m must be positive")
        if self.cell_size_m != environmental_process.world.grid.cell_size_m:
            raise ValueError("cell_size_m must match environmental world grid")
        if type(boundary_cells_are_outlets) is not bool:
            raise ValueError("boundary_cells_are_outlets must be a boolean")
        self.boundary_cells_are_outlets = boundary_cells_are_outlets
        self.minimum_inundation_depth_m = _finite_nonnegative(
            minimum_inundation_depth_m, "minimum_inundation_depth_m"
        )
        if not isinstance(reach_cells, tuple) or not reach_cells:
            raise ValueError("reach_cells must be a non-empty tuple")
        if not isinstance(reaches, tuple) or not reaches:
            raise ValueError("reaches must be a non-empty tuple")
        if not isinstance(geometries, tuple) or not isinstance(
            initial_reach_states, tuple
        ):
            raise ValueError("geometries and initial_reach_states must be tuples")
        self.reach_cells = reach_cells
        self.reaches = reaches
        self.geometries = geometries
        self._geometry_by_id = {item.reach_id: item for item in geometries}
        reach_ids = {item.reach_id for item in reaches}
        if (
            len(self._geometry_by_id) != len(geometries)
            or set(self._geometry_by_id) != reach_ids
        ):
            raise ValueError("exactly one geometry is required for each reach")
        if {item.reach_id for item in initial_reach_states} != reach_ids or len(
            initial_reach_states
        ) != len(reach_ids):
            raise ValueError("exactly one initial state is required for each reach")
        if not isinstance(floodplain_cells, tuple) or not floodplain_cells:
            raise ValueError("floodplain_cells must be a non-empty tuple")
        self.floodplain_cells = floodplain_cells
        self.environmental_process = environmental_process
        self.elevation = elevation
        self.floodplain_state = floodplain_state
        self.floodplain_extent_state = _extent_layer(
            floodplain_state, floodplain_cells, self.minimum_inundation_depth_m
        )
        if (
            not isinstance(reach_outflow_schedule_m3, tuple)
            or not reach_outflow_schedule_m3
        ):
            raise ValueError("reach_outflow_schedule_m3 must be a non-empty tuple")
        if (
            not isinstance(floodplain_drainage_schedule_m3, tuple)
            or not floodplain_drainage_schedule_m3
        ):
            raise ValueError(
                "floodplain_drainage_schedule_m3 must be a non-empty tuple"
            )
        if len(reach_outflow_schedule_m3) != len(floodplain_drainage_schedule_m3):
            raise ValueError(
                "river outflow and floodplain drainage schedules must have "
                "equal lengths"
            )
        self.reach_outflow_schedule_m3 = tuple(
            self._validate_outflows(entry, reach_ids, index)
            for index, entry in enumerate(reach_outflow_schedule_m3)
        )
        self.floodplain_drainage_schedule_m3 = tuple(
            _finite_nonnegative(value, "floodplain drainage schedule")
            for value in floodplain_drainage_schedule_m3
        )
        self.continuation = RiverNetworkContinuationState.initial(
            tuple(sorted(initial_reach_states, key=lambda item: item.reach_id))
        )
        self.last_tick: int | None = None
        self.steps_completed = 0
        self.last_accounting_result: IntegratedRiverAccountingResult | None = None
        self.last_floodplain_result: FloodplainStepResult | None = None
        self.last_overbank_volume_m3 = 0.0

    @staticmethod
    def _validate_outflows(
        entries: tuple[tuple[str, float], ...], reach_ids: set[str], index: int
    ) -> tuple[tuple[str, float], ...]:
        if not isinstance(entries, tuple):
            raise ValueError(f"outflow schedule entry {index} must be a tuple")
        values: dict[str, float] = {}
        for reach_id, volume in entries:
            if not isinstance(reach_id, str) or reach_id not in reach_ids:
                raise ValueError(f"outflow schedule entry {index} has an unknown reach")
            if reach_id in values:
                raise ValueError(
                    f"outflow schedule entry {index} has duplicate reach IDs"
                )
            values[reach_id] = _finite_nonnegative(volume, "reach outflow volume")
        if set(values) != reach_ids:
            raise ValueError(f"outflow schedule entry {index} must cover every reach")
        return tuple(sorted(values.items()))

    def step(self, context: StepContext) -> None:
        """Advance exactly once after the environmental process at the same tick."""
        if type(context.tick) is not int or context.tick < 0:
            raise ValueError("process tick must be a non-negative integer")
        if (self.last_tick is None and context.tick != 0) or (
            self.last_tick is not None and context.tick != self.last_tick + 1
        ):
            raise ValueError("rainfall-river-floodplain ticks must be consecutive")
        if context.tick >= len(self.reach_outflow_schedule_m3):
            raise ValueError("no river/floodplain forcing is configured for this tick")
        if self.environmental_process.last_tick != context.tick:
            raise ValueError("environmental runoff must be complete at the same tick")
        result = self.environmental_process.last_result
        if result is None:
            raise ValueError("environmental process has not produced runoff")
        local_runoff = RasterLayer("local_runoff", "runoff", "mm", result.runoff_mm)
        accounting = integrate_river_accounting(
            self.elevation,
            local_runoff,
            cell_size_m=self.cell_size_m,
            reach_cells=self.reach_cells,
            reaches=self.reaches,
            geometries=self.geometries,
            states=self.continuation.reach_states,
            reach_outflow_volumes_m3=self.reach_outflow_schedule_m3[context.tick],
            boundary_cells_are_outlets=self.boundary_cells_are_outlets,
        )
        partitioned_states = []
        overbank_volume = 0.0
        for reach_id, reach_result in accounting.reach_results:
            partition = partition_channel_overbank(
                self._geometry_by_id[reach_id], reach_result.state
            )
            partitioned_states.append(partition.channel_state)
            overbank_volume += partition.overbank_volume_m3
        floodplain_result = advance_floodplain_storage(
            self.elevation,
            self.floodplain_state,
            self.floodplain_cells,
            cell_size_m=self.cell_size_m,
            incoming_volume_m3=overbank_volume,
            drainage_volume_m3=self.floodplain_drainage_schedule_m3[context.tick],
            minimum_inundation_depth_m=self.minimum_inundation_depth_m,
        )
        self.continuation = RiverNetworkContinuationState(
            schema_version="sds-river-network-continuation-v1",
            interval_index=self.continuation.interval_index + 1,
            reach_states=tuple(partitioned_states),
        )
        self.floodplain_state = floodplain_result.state
        self.floodplain_extent_state = _extent_layer(
            self.floodplain_state,
            self.floodplain_cells,
            self.minimum_inundation_depth_m,
        )
        self.last_accounting_result = accounting
        self.last_floodplain_result = floodplain_result
        self.last_overbank_volume_m3 = overbank_volume
        self.last_tick = context.tick
        self.steps_completed += 1

    def export_state(self) -> Mapping[str, object]:
        """Export deterministic river and floodplain continuation state."""
        return {
            "last_tick": self.last_tick,
            "steps_completed": self.steps_completed,
            "interval_index": self.continuation.interval_index,
            "reach_states": [
                {"reach_id": item.reach_id, "stored_volume_m3": item.stored_volume_m3}
                for item in self.continuation.reach_states
            ],
            "floodplain_water_depth_m": self.floodplain_state.values,
            "last_overbank_volume_m3": self.last_overbank_volume_m3,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore continuation state, validating tick and raster invariants."""
        expected = {
            "last_tick",
            "steps_completed",
            "interval_index",
            "reach_states",
            "floodplain_water_depth_m",
            "last_overbank_volume_m3",
        }
        if not isinstance(state, Mapping) or set(state) != expected:
            raise ValueError("rainfall river-floodplain state fields are invalid")
        last_tick = state["last_tick"]
        steps = state["steps_completed"]
        interval = state["interval_index"]
        if last_tick is not None and (type(last_tick) is not int or last_tick < 0):
            raise ValueError("last_tick must be a non-negative integer or None")
        if type(steps) is not int or steps < 0 or type(interval) is not int:
            raise ValueError("step and interval counts must be integers")
        if (
            interval != steps
            or (steps == 0 and last_tick is not None)
            or (steps > 0 and last_tick != steps - 1)
        ):
            raise ValueError(
                "river/floodplain tick and interval counts are inconsistent"
            )
        raw_states = state["reach_states"]
        if not isinstance(raw_states, list):
            raise ValueError("reach_states must be a list")
        reach_states = []
        for item in raw_states:
            if not isinstance(item, dict) or set(item) != {
                "reach_id",
                "stored_volume_m3",
            }:
                raise ValueError("reach state fields are invalid")
            reach_states.append(
                RiverReachState(
                    item["reach_id"],
                    _finite_nonnegative(
                        item["stored_volume_m3"], "stored channel volume"
                    ),
                )
            )
        if {item.reach_id for item in reach_states} != set(self._geometry_by_id) or len(
            reach_states
        ) != len(self._geometry_by_id):
            raise ValueError("checkpoint reach states do not match configured network")
        raw_depths = state["floodplain_water_depth_m"]
        if not isinstance(raw_depths, (list, tuple)):
            raise ValueError("floodplain depth raster must be a sequence")
        depths = tuple(tuple(row) for row in raw_depths)
        if len(depths) != self.elevation.shape[0] or any(
            len(row) != self.elevation.shape[1] for row in depths
        ):
            raise ValueError("floodplain depth raster shape is invalid")
        selected = set(self.floodplain_cells)
        for row in range(self.elevation.shape[0]):
            for column in range(self.elevation.shape[1]):
                value = depths[row][column]
                if (row, column) in selected:
                    _finite_nonnegative(value, "floodplain depth")
                elif value is not None:
                    raise ValueError(
                        "floodplain checkpoint has water outside mapped cells"
                    )
        overbank = _finite_nonnegative(
            state["last_overbank_volume_m3"], "last overbank volume"
        )
        self.continuation = RiverNetworkContinuationState(
            schema_version="sds-river-network-continuation-v1",
            interval_index=interval,
            reach_states=tuple(sorted(reach_states, key=lambda item: item.reach_id)),
        )
        self.floodplain_state = RasterLayer(
            "floodplain_water_depth",
            "floodplain_water_depth",
            "m",
            depths,
        )
        self.floodplain_extent_state = _extent_layer(
            self.floodplain_state,
            self.floodplain_cells,
            self.minimum_inundation_depth_m,
        )
        self.last_tick = last_tick
        self.steps_completed = steps
        self.last_overbank_volume_m3 = overbank
        self.last_accounting_result = None
        self.last_floodplain_result = None
