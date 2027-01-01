"""Caller-supplied river and floodplain topology for arbitrary worlds.

The configuration is independent of a particular World instance. It is
validated against a world's canonical grid only when attached to a run.
All hydraulic forcing remains explicit; this object does not infer flow laws.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalStepProcess,
)
from social_dynamics_simulation.environment.water.rainfall_river_floodplain import (
    RainfallRiverFloodplainStepProcess,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.reach_network import (
    RiverReachLink,
    route_river_network,
)
from social_dynamics_simulation.geography.world import Cell, RasterLayer, World


def _finite_nonnegative(value: object, label: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{label} must be finite and non-negative")
    return float(value)


@dataclass(frozen=True, slots=True)
class RiverFloodplainConfiguration:
    """Explicit topology, initial storage and per-tick hydraulic forcing.

    Reach and floodplain cells use row/column indices in the target world's
    canonical regular grid. The configuration itself is world-independent;
    :meth:`validate_for_world` checks indices, elevation validity and masks
    when a run is created.
    """

    reach_cells: tuple[tuple[str, tuple[Cell, ...]], ...]
    reaches: tuple[RiverReachLink, ...]
    geometries: tuple[RiverReachGeometry, ...]
    initial_reach_states: tuple[RiverReachState, ...]
    floodplain_state: RasterLayer
    floodplain_cells: tuple[Cell, ...]
    reach_outflow_schedule_m3: tuple[tuple[tuple[str, float], ...], ...]
    floodplain_drainage_schedule_m3: tuple[float, ...]
    minimum_inundation_depth_m: float = 0.0
    boundary_cells_are_outlets: bool = False

    def validate_for_world(self, world: World) -> None:
        """Reject topology that does not fit the supplied world and its mask."""
        if not isinstance(world, World):
            raise TypeError("world must be a World")
        if not isinstance(self.reach_cells, tuple) or not self.reach_cells:
            raise ValueError("reach_cells must be a non-empty tuple")
        if not isinstance(self.reaches, tuple) or not self.reaches:
            raise ValueError("reaches must be a non-empty tuple")
        if not isinstance(self.geometries, tuple) or not isinstance(
            self.initial_reach_states, tuple
        ):
            raise ValueError("geometries and initial_reach_states must be tuples")

        if any(not isinstance(reach, RiverReachLink) for reach in self.reaches):
            raise TypeError("reaches must contain RiverReachLink values")
        if any(not isinstance(item, RiverReachGeometry) for item in self.geometries):
            raise TypeError("geometries must contain RiverReachGeometry values")
        if any(
            not isinstance(item, RiverReachState) for item in self.initial_reach_states
        ):
            raise TypeError("initial_reach_states must contain RiverReachState values")
        reach_ids = [reach.reach_id for reach in self.reaches]
        if len(set(reach_ids)) != len(reach_ids):
            raise ValueError("reach IDs must be unique")
        # Reuse the production graph validator, including downstream identity
        # and cycle detection, without inventing catchment inputs.
        route_river_network(self.reaches, ())
        if {item.reach_id for item in self.geometries} != set(reach_ids) or len(
            self.geometries
        ) != len(reach_ids):
            raise ValueError("exactly one geometry is required for every reach")
        if {item.reach_id for item in self.initial_reach_states} != set(
            reach_ids
        ) or len(self.initial_reach_states) != len(reach_ids):
            raise ValueError("exactly one initial state is required for every reach")

        mapped_ids: set[str] = set()
        channel_cells: set[Cell] = set()
        rows, columns = world.grid.rows, world.grid.columns
        for entry in self.reach_cells:
            if not isinstance(entry, tuple) or len(entry) != 2:
                raise ValueError("reach_cells entries must be (reach_id, cells) pairs")
            reach_id, cells = entry
            if not isinstance(reach_id, str) or not reach_id.strip():
                raise ValueError("reach cell IDs must be non-empty strings")
            if reach_id in mapped_ids:
                raise ValueError("reach cell IDs must be unique")
            mapped_ids.add(reach_id)
            if not isinstance(cells, tuple) or not cells:
                raise ValueError("each reach must contain at least one cell")
            for cell in cells:
                if (
                    not isinstance(cell, tuple)
                    or len(cell) != 2
                    or any(type(index) is not int for index in cell)
                    or not (0 <= cell[0] < rows and 0 <= cell[1] < columns)
                ):
                    raise ValueError("reach cells must be in-bounds integer pairs")
                if world.elevation.values[cell[0]][cell[1]] is None:
                    raise ValueError("reach cells cannot occupy elevation no-data")
                if cell in channel_cells:
                    raise ValueError("river reach cell sets must not overlap")
                channel_cells.add(cell)
        if mapped_ids != set(reach_ids):
            raise ValueError("reach cell mappings must cover every declared reach")

        if not isinstance(self.floodplain_cells, tuple) or not self.floodplain_cells:
            raise ValueError("floodplain_cells must be a non-empty tuple")
        if not isinstance(self.floodplain_state, RasterLayer):
            raise TypeError("floodplain_state must be a RasterLayer")
        if (
            self.floodplain_state.semantic != "floodplain_water_depth"
            or self.floodplain_state.unit != "m"
            or self.floodplain_state.shape != (rows, columns)
        ):
            raise ValueError(
                "floodplain state must be a grid-aligned floodplain_water_depth raster in metres"
            )
        for cell in self.floodplain_cells:
            if (
                not isinstance(cell, tuple)
                or len(cell) != 2
                or any(type(index) is not int for index in cell)
                or not (0 <= cell[0] < rows and 0 <= cell[1] < columns)
            ):
                raise ValueError("floodplain cells must be in-bounds integer pairs")
        if len(set(self.floodplain_cells)) != len(self.floodplain_cells):
            raise ValueError("floodplain_cells must be unique")
        floodplain_set = set(self.floodplain_cells)
        if floodplain_set.intersection(channel_cells):
            raise ValueError("floodplain cells must not overlap river channel cells")
        for cell in self.floodplain_cells:
            if world.elevation.values[cell[0]][cell[1]] is None:
                raise ValueError("floodplain cells cannot occupy elevation no-data")
            depth = self.floodplain_state.values[cell[0]][cell[1]]
            if depth is None or depth < 0:
                raise ValueError("floodplain cells require non-negative initial depths")
        for row in range(rows):
            for column in range(columns):
                if (row, column) not in floodplain_set and (
                    self.floodplain_state.values[row][column] is not None
                ):
                    raise ValueError(
                        "floodplain state outside mapped cells must be no-data"
                    )

        if (
            not isinstance(self.reach_outflow_schedule_m3, tuple)
            or not self.reach_outflow_schedule_m3
        ):
            raise ValueError("reach outflow schedule must be a non-empty tuple")
        if (
            not isinstance(self.floodplain_drainage_schedule_m3, tuple)
            or not self.floodplain_drainage_schedule_m3
            or len(self.reach_outflow_schedule_m3)
            != len(self.floodplain_drainage_schedule_m3)
        ):
            raise ValueError(
                "river and floodplain schedules must be non-empty and equal length"
            )
        for index, schedule in enumerate(self.reach_outflow_schedule_m3):
            if not isinstance(schedule, tuple):
                raise ValueError(f"outflow schedule entry {index} must be a tuple")
            values: dict[str, float] = {}
            for reach_id, volume in schedule:
                if reach_id not in set(reach_ids) or reach_id in values:
                    raise ValueError(
                        f"outflow schedule entry {index} has invalid reach IDs"
                    )
                values[reach_id] = _finite_nonnegative(
                    volume, "reach outflow volume"
                )
            if set(values) != set(reach_ids):
                raise ValueError(
                    f"outflow schedule entry {index} must cover every reach"
                )
        for value in self.floodplain_drainage_schedule_m3:
            _finite_nonnegative(value, "floodplain drainage volume")
        _finite_nonnegative(
            self.minimum_inundation_depth_m, "minimum_inundation_depth_m"
        )
        if type(self.boundary_cells_are_outlets) is not bool:
            raise ValueError("boundary_cells_are_outlets must be a boolean")

    def build_process(
        self, environmental_process: EnvironmentalStepProcess
    ) -> RainfallRiverFloodplainStepProcess:
        """Bind this topology to the environment process for one world run."""
        if not isinstance(environmental_process, EnvironmentalStepProcess):
            raise TypeError("environmental_process must be an EnvironmentalStepProcess")
        world = environmental_process.world
        self.validate_for_world(world)
        return RainfallRiverFloodplainStepProcess(
            environmental_process,
            world.elevation,
            cell_size_m=world.grid.cell_size_m,
            reach_cells=self.reach_cells,
            reaches=self.reaches,
            geometries=self.geometries,
            initial_reach_states=self.initial_reach_states,
            floodplain_state=self.floodplain_state,
            floodplain_cells=self.floodplain_cells,
            reach_outflow_schedule_m3=self.reach_outflow_schedule_m3,
            floodplain_drainage_schedule_m3=self.floodplain_drainage_schedule_m3,
            minimum_inundation_depth_m=self.minimum_inundation_depth_m,
            boundary_cells_are_outlets=self.boundary_cells_are_outlets,
        )
