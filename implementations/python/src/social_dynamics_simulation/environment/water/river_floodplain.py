"""Fixed-step process coupling river bankfull response to floodplain storage."""

# ruff: noqa: I001

from __future__ import annotations

import math
from collections.abc import Mapping

from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext as StepContext,
)
from social_dynamics_simulation.geography.world import RasterLayer
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
    advance_river_reach,
)
from .floodplain_exchange import (
    FloodplainStepResult,
    advance_floodplain_storage,
    partition_channel_overbank,
)


def _schedule(values: tuple[float, ...], name: str) -> tuple[float, ...]:
    if not isinstance(values, tuple) or not values:
        raise ValueError(f"{name} must be a non-empty tuple")
    result = []
    for value in values:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            raise ValueError(f"{name} values must be finite and non-negative")
        result.append(float(value))
    return tuple(result)


class RiverFloodplainStepProcess:
    """Advance channel storage and floodplain exchange once per integer tick.

    The forcing schedules are explicit interval volumes, not inferred
    discharge. One schedule entry is consumed for each tick starting at zero.
    """

    name = "river_floodplain_storage"
    stage = 30
    state_schema_version = "river-floodplain-process-state-v1"
    process_protocol_version = "sds-recurring-process-v1"

    def __init__(
        self,
        elevation: RasterLayer,
        channel_geometry: RiverReachGeometry,
        channel_state: RiverReachState,
        floodplain_state: RasterLayer,
        floodplain_cells: tuple[tuple[int, int], ...],
        *,
        cell_size_m: float,
        channel_inflow_schedule_m3: tuple[float, ...],
        channel_outflow_schedule_m3: tuple[float, ...],
        floodplain_drainage_schedule_m3: tuple[float, ...],
        minimum_inundation_depth_m: float = 0.0,
    ) -> None:
        if channel_state.reach_id != channel_geometry.reach_id:
            raise ValueError("channel state and geometry reach IDs must match")
        if elevation.shape != floodplain_state.shape:
            raise ValueError("elevation and floodplain state shapes must match")
        self.inflow_schedule = _schedule(
            channel_inflow_schedule_m3, "channel_inflow_schedule_m3"
        )
        self.outflow_schedule = _schedule(
            channel_outflow_schedule_m3, "channel_outflow_schedule_m3"
        )
        self.drainage_schedule = _schedule(
            floodplain_drainage_schedule_m3, "floodplain_drainage_schedule_m3"
        )
        if not (
            len(self.inflow_schedule)
            == len(self.outflow_schedule)
            == len(self.drainage_schedule)
        ):
            raise ValueError("all forcing schedules must have equal lengths")
        if (
            isinstance(cell_size_m, bool)
            or not isinstance(cell_size_m, (int, float))
            or not math.isfinite(cell_size_m)
            or cell_size_m <= 0
        ):
            raise ValueError("cell_size_m must be finite and positive")
        if (
            isinstance(minimum_inundation_depth_m, bool)
            or not isinstance(minimum_inundation_depth_m, (int, float))
            or not math.isfinite(minimum_inundation_depth_m)
            or minimum_inundation_depth_m < 0
        ):
            raise ValueError("minimum inundation depth must be finite and non-negative")
        self.elevation = elevation
        self.channel_geometry = channel_geometry
        self.channel_state = channel_state
        self.floodplain_state = floodplain_state
        self.floodplain_cells = floodplain_cells
        self.cell_size_m = float(cell_size_m)
        self.minimum_inundation_depth_m = float(minimum_inundation_depth_m)
        self.last_tick: int | None = None
        self.steps_completed = 0
        self.last_channel_result = None
        self.last_floodplain_result: FloodplainStepResult | None = None
        self.last_overbank_volume_m3 = 0.0

    def step(self, context: StepContext) -> None:
        if type(context.tick) is not int or context.tick < 0:
            raise ValueError("process tick must be a non-negative integer")
        if (self.last_tick is None and context.tick != 0) or (
            self.last_tick is not None and context.tick != self.last_tick + 1
        ):
            raise ValueError("river-floodplain process ticks must be consecutive")
        if context.tick >= len(self.inflow_schedule):
            raise ValueError("no river-floodplain forcing is configured for this tick")
        channel_result = advance_river_reach(
            self.channel_geometry,
            self.channel_state,
            inflow_volume_m3=self.inflow_schedule[context.tick],
            outflow_volume_m3=self.outflow_schedule[context.tick],
        )
        partition = partition_channel_overbank(
            self.channel_geometry, channel_result.state
        )
        floodplain_result = advance_floodplain_storage(
            self.elevation,
            self.floodplain_state,
            self.floodplain_cells,
            cell_size_m=self.cell_size_m,
            incoming_volume_m3=partition.overbank_volume_m3,
            drainage_volume_m3=self.drainage_schedule[context.tick],
            minimum_inundation_depth_m=self.minimum_inundation_depth_m,
        )
        self.channel_state = partition.channel_state
        self.floodplain_state = floodplain_result.state
        self.last_channel_result = channel_result
        self.last_floodplain_result = floodplain_result
        self.last_overbank_volume_m3 = partition.overbank_volume_m3
        self.last_tick = context.tick
        self.steps_completed += 1

    def export_state(self) -> Mapping[str, object]:
        return {
            "last_tick": self.last_tick,
            "steps_completed": self.steps_completed,
            "channel_reach_id": self.channel_state.reach_id,
            "channel_stored_volume_m3": self.channel_state.stored_volume_m3,
            "floodplain_water_depth_m": self.floodplain_state.values,
            "last_overbank_volume_m3": self.last_overbank_volume_m3,
        }

    def import_state(self, state: Mapping[str, object]) -> None:
        expected = {
            "last_tick",
            "steps_completed",
            "channel_reach_id",
            "channel_stored_volume_m3",
            "floodplain_water_depth_m",
            "last_overbank_volume_m3",
        }
        if not isinstance(state, Mapping) or set(state) != expected:
            raise ValueError("river-floodplain process state fields are invalid")
        last_tick = state["last_tick"]
        steps = state["steps_completed"]
        if last_tick is not None and (type(last_tick) is not int or last_tick < 0):
            raise ValueError("last_tick must be a non-negative integer or None")
        if type(steps) is not int or steps < 0:
            raise ValueError("steps_completed must be a non-negative integer")
        if (steps == 0 and last_tick is not None) or (
            steps > 0 and last_tick != steps - 1
        ):
            raise ValueError("last_tick and steps_completed are inconsistent")
        if state["channel_reach_id"] != self.channel_geometry.reach_id:
            raise ValueError("checkpoint channel reach ID does not match process")
        channel_volume = state["channel_stored_volume_m3"]
        overbank = state["last_overbank_volume_m3"]
        for value, label in (
            (channel_volume, "channel_stored_volume_m3"),
            (overbank, "last_overbank_volume_m3"),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError(f"{label} must be finite and non-negative")
        depths = state["floodplain_water_depth_m"]
        if not isinstance(depths, (tuple, list)):
            raise ValueError("floodplain depth state must be a sequence of rows")
        restored = RasterLayer(
            "floodplain_water_depth",
            "floodplain_water_depth",
            "m",
            tuple(tuple(row) for row in depths),
        )
        if restored.shape != self.elevation.shape:
            raise ValueError("checkpoint floodplain state shape does not match")
        advance_floodplain_storage(
            self.elevation,
            restored,
            self.floodplain_cells,
            cell_size_m=self.cell_size_m,
            incoming_volume_m3=0.0,
        )
        self.channel_state = RiverReachState(
            self.channel_geometry.reach_id, float(channel_volume)
        )
        self.floodplain_state = restored
        self.last_tick = last_tick
        self.steps_completed = steps
        self.last_channel_result = None
        self.last_floodplain_result = None
        self.last_overbank_volume_m3 = float(overbank)
