"""Run a controlled runoff-to-floodplain experiment on an imported real DEM.

Rainfall is prescribed rather than inferred from meteorology. The selected
drainage feature and adjacent candidate storage patch are derived from the
supplied elevation raster. Channel geometry and forcing are experimental
parameters, not measurements or calibrated hydraulic properties.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.core.process_contracts import (
    SchedulerNeutralProcessContext as StepContext,
)
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
    EnvironmentalStepProcess,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.water.rainfall_river_floodplain import (
    RainfallRiverFloodplainStepProcess,
)
from social_dynamics_simulation.geography.hydrology.surface_runoff import (
    route_surface_runoff,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World


@dataclass(frozen=True, slots=True)
class RealTerrainHydrologyResult:
    """Measured outcomes from the controlled real-terrain hydrology exercise."""

    ticks: int
    valid_terrain_cells: int
    nodata_terrain_cells: int
    selected_channel_cell: tuple[int, int]
    channel_downstream_cell: tuple[int, int]
    channel_cell_elevation_m: float
    reference_contributing_cells: int
    candidate_storage_cells: tuple[tuple[int, int], ...]
    rainfall_peak_mm_per_tick: float
    total_runoff_volume_m3: float
    assigned_to_river_m3: float
    unassigned_runoff_m3: float
    overbank_to_floodplain_m3: float
    final_channel_storage_m3: float
    final_floodplain_storage_m3: float
    final_inundated_cells: tuple[tuple[int, int], ...]
    maximum_floodplain_depth_m: float
    environmental_balance_error_mm: float
    routing_balance_error_m3: float
    river_balance_error_m3: float
    floodplain_balance_error_m3: float
    whole_experiment_balance_error_m3: float


def _layer_values(
    elevation: RasterLayer, valid_value: float, semantic: str, unit: str
) -> RasterLayer:
    """Build a spatially aligned constant layer while preserving no-data."""
    return RasterLayer(
        semantic,
        semantic,
        unit,
        tuple(
            tuple(valid_value if value is not None else None for value in row)
            for row in elevation.values
        ),
    )


def _select_channel_and_storage_patch(
    elevation: RasterLayer, grid: GridSpec
) -> tuple[
    tuple[int, int],
    tuple[int, int],
    int,
    tuple[tuple[int, int], ...],
]:
    """Select the highest-accumulation interior D8 through-flow cell.

    The clipped raster boundary is treated as an outlet. Selecting a cell with
    a downstream D8 link avoids treating a closed local depression as a river
    channel. The adjacent 5-by-5 patch is only a candidate low-ground storage
    area; it is not asserted to be a mapped geomorphic floodplain.
    """
    reference_runoff = _layer_values(elevation, 1.0, "runoff", "mm")
    routing = route_surface_runoff(
        elevation,
        reference_runoff,
        cell_size_m=grid.cell_size_m,
        boundary_cells_are_outlets=True,
    )
    candidates = tuple(
        (row, column)
        for row in range(3, grid.rows - 3)
        for column in range(3, grid.columns - 3)
        if elevation.values[row][column] is not None
        and routing.downstream_cells[row][column] is not None
    )
    if not candidates:
        raise ValueError("real terrain has no interior D8 through-flow cell")
    channel_cell = min(
        candidates,
        key=lambda cell: (
            -routing.accumulated_volume_m3[cell[0]][cell[1]],
            cell[0],
            cell[1],
        ),
    )
    downstream_cell = routing.downstream_cells[channel_cell[0]][channel_cell[1]]
    if downstream_cell is None:
        raise RuntimeError("selected D8 channel cell must have a downstream cell")
    accumulated_volume = routing.accumulated_volume_m3[channel_cell[0]][channel_cell[1]]
    cell_area_m2 = grid.cell_size_m * grid.cell_size_m
    reference_cells = round(accumulated_volume / (cell_area_m2 / 1000.0))

    neighbours = [
        (row, column)
        for row in range(
            max(0, channel_cell[0] - 2), min(grid.rows, channel_cell[0] + 3)
        )
        for column in range(
            max(0, channel_cell[1] - 2), min(grid.columns, channel_cell[1] + 3)
        )
        if (row, column) != channel_cell and elevation.values[row][column] is not None
    ]
    storage_cells = tuple(
        sorted(
            neighbours,
            key=lambda cell: (
                elevation.values[cell[0]][cell[1]],
                cell[0],
                cell[1],
            ),
        )
    )
    if len(storage_cells) < 4:
        raise ValueError("selected drainage feature has too few valid storage cells")
    return channel_cell, downstream_cell, reference_cells, storage_cells


def run_real_terrain_hydrology_validation(
    elevation: RasterLayer,
    grid: GridSpec,
    *,
    ticks: int = 4,
    rainfall_peak_mm_per_tick: float = 1.0,
) -> RealTerrainHydrologyResult:
    """Run conservative rainfall, D8, river and floodplain processes on a DEM.

    A stationary radial storm is centred on an interior D8 drainage feature.
    Infiltration, soil storage and surface detention are set to zero to make
    the runoff forcing explicit and isolate terrain routing. The grid boundary
    is an outlet. A compact experimental channel and a 5-by-5 candidate
    low-ground storage patch exercise bankfull partition and floodplain
    storage. They are not measured channel dimensions or a surveyed floodplain.
    """
    if not isinstance(elevation, RasterLayer):
        raise TypeError("elevation must be a RasterLayer")
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if elevation.shape != (grid.rows, grid.columns):
        raise ValueError("elevation shape must match the supplied grid")
    if type(ticks) is not int or ticks < 1:
        raise ValueError("ticks must be a positive integer")
    if (
        isinstance(rainfall_peak_mm_per_tick, bool)
        or not isinstance(rainfall_peak_mm_per_tick, (int, float))
        or not math.isfinite(rainfall_peak_mm_per_tick)
        or rainfall_peak_mm_per_tick <= 0
    ):
        raise ValueError("rainfall_peak_mm_per_tick must be finite and positive")

    valid_cells = sum(value is not None for row in elevation.values for value in row)
    if valid_cells < 9:
        raise ValueError("at least nine valid terrain cells are required")
    (
        channel_cell,
        downstream_cell,
        reference_cells,
        storage_cells,
    ) = _select_channel_and_storage_patch(elevation, grid)
    world = World(
        world_id="copernicus-real-terrain-hydrology-validation",
        grid=grid,
        elevation=elevation,
        features=(),
    )
    temperature = _layer_values(elevation, 20.0, "temperature", "degC")
    soil = _layer_values(elevation, 0.0, "soil_moisture", "mm")
    surface = _layer_values(elevation, 0.0, "surface_water", "mm")
    environment = EnvironmentalStepProcess(
        world,
        EnvironmentalState(temperature, soil, surface),
        StormState(
            storm_id="controlled-real-dem-storm",
            centre_row=float(channel_cell[0]),
            centre_column=float(channel_cell[1]),
            radius_cells=max(2.0, min(grid.rows, grid.columns) / 3.0),
            peak_rainfall_mm_per_tick=float(rainfall_peak_mm_per_tick),
        ),
        EnvironmentalProcessConfig(
            infiltration_capacity_mm=0.0,
            soil_capacity_mm=0.0,
            surface_water_capacity_mm=0.0,
        ),
    )

    reach_id = "selected-real-dem-drainage-feature"
    reach_cells = ((reach_id, (channel_cell,)),)
    reaches = (RiverReachLink(reach_id),)
    geometries = (
        RiverReachGeometry(
            reach_id,
            length_m=grid.cell_size_m * 2.0,
            bottom_width_m=2.0,
            side_slope_hv=1.0,
            bankfull_depth_m=0.3,
        ),
    )
    initial_states = (RiverReachState(reach_id, 0.0),)
    storage_cell_set = set(storage_cells)
    floodplain_state = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(
            tuple(
                0.0 if (row, column) in storage_cell_set else None
                for column in range(grid.columns)
            )
            for row in range(grid.rows)
        ),
    )
    river = RainfallRiverFloodplainStepProcess(
        environment,
        elevation,
        cell_size_m=grid.cell_size_m,
        reach_cells=reach_cells,
        reaches=reaches,
        geometries=geometries,
        initial_reach_states=initial_states,
        floodplain_state=floodplain_state,
        floodplain_cells=storage_cells,
        reach_outflow_schedule_m3=tuple(((reach_id, 0.0),) for _ in range(ticks)),
        floodplain_drainage_schedule_m3=tuple(0.0 for _ in range(ticks)),
        minimum_inundation_depth_m=1e-9,
        boundary_cells_are_outlets=True,
    )

    total_runoff = 0.0
    assigned_runoff = 0.0
    unassigned_runoff = 0.0
    terminal_export = 0.0
    total_overbank = 0.0
    environmental_error = 0.0
    routing_error = 0.0
    river_error = 0.0
    floodplain_error = 0.0
    for tick in range(ticks):
        context = StepContext(tick=tick, step_index=tick)
        environment.step(context)
        river.step(context)
        accounting = river.last_accounting_result
        floodplain = river.last_floodplain_result
        if accounting is None or floodplain is None or environment.last_result is None:
            raise RuntimeError("coupled real-terrain processes did not publish results")
        total_runoff += accounting.surface_routing.input_volume_m3
        assigned_runoff += accounting.assigned_runoff_volume_m3
        unassigned_runoff += accounting.unassigned_runoff_volume_m3
        terminal_export += accounting.terminal_export_volume_m3
        total_overbank += river.last_overbank_volume_m3
        environmental_error = max(
            environmental_error, environment.last_result.water_balance_error_mm
        )
        routing_error = max(
            routing_error, abs(accounting.surface_routing.balance_error_m3)
        )
        river_error = max(river_error, abs(accounting.whole_network_balance_error_m3))
        floodplain_error = max(floodplain_error, abs(floodplain.balance_error_m3))

    final_floodplain = river.last_floodplain_result
    if final_floodplain is None:
        raise RuntimeError("floodplain process did not publish a final state")
    final_channel = sum(
        state.stored_volume_m3 for state in river.continuation.reach_states
    )
    final_floodplain_volume = final_floodplain.final_storage_m3
    final_depths = [
        value
        for row in river.floodplain_state.values
        for value in row
        if value is not None
    ]
    maximum_depth = max(final_depths, default=0.0)
    whole_balance = (
        total_runoff
        - unassigned_runoff
        - terminal_export
        - final_channel
        - final_floodplain_volume
    )
    result = RealTerrainHydrologyResult(
        ticks=ticks,
        valid_terrain_cells=valid_cells,
        nodata_terrain_cells=grid.rows * grid.columns - valid_cells,
        selected_channel_cell=channel_cell,
        channel_downstream_cell=downstream_cell,
        channel_cell_elevation_m=float(
            elevation.values[channel_cell[0]][channel_cell[1]]
        ),
        reference_contributing_cells=reference_cells,
        candidate_storage_cells=storage_cells,
        rainfall_peak_mm_per_tick=float(rainfall_peak_mm_per_tick),
        total_runoff_volume_m3=total_runoff,
        assigned_to_river_m3=assigned_runoff,
        unassigned_runoff_m3=unassigned_runoff,
        overbank_to_floodplain_m3=total_overbank,
        final_channel_storage_m3=final_channel,
        final_floodplain_storage_m3=final_floodplain_volume,
        final_inundated_cells=final_floodplain.inundated_cells,
        maximum_floodplain_depth_m=maximum_depth,
        environmental_balance_error_mm=environmental_error,
        routing_balance_error_m3=routing_error,
        river_balance_error_m3=river_error,
        floodplain_balance_error_m3=floodplain_error,
        whole_experiment_balance_error_m3=whole_balance,
    )
    tolerance = max(1e-9, total_runoff * 1e-9)
    if total_runoff <= 0.0 or assigned_runoff <= 0.0:
        raise RuntimeError("real terrain produced no runoff assigned to the river")
    if total_overbank <= 0.0 or final_floodplain_volume <= 0.0:
        raise RuntimeError("controlled storm did not produce floodplain storage")
    if abs(whole_balance) > tolerance:
        raise RuntimeError("whole-experiment water balance does not close")
    if max(routing_error, river_error, floodplain_error) > tolerance:
        raise RuntimeError("one or more hydrology subsystem balances do not close")
    return result
