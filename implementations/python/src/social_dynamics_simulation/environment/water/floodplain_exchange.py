"""Conservative channel-to-floodplain exchange for the V3 terrain scenario.

This is a transparent bathtub-style floodplain storage approximation, not a
hydraulic inundation solver. It equalises water level across an explicitly
mapped, connected floodplain cell set for one interval. Cell elevations and
water volumes are in metres and cubic metres; floodplain depths are metres.
"""

# ruff: noqa: I001

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.geography.world import RasterLayer
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)


def _nonnegative(value: float, name: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{name} must be a finite non-negative number")
    return float(value)


def bankfull_storage_volume_m3(geometry: RiverReachGeometry) -> float:
    """Return channel storage at bankfull depth for the declared cross-section."""
    depth = geometry.bankfull_depth_m
    area = geometry.bottom_width_m * depth + geometry.side_slope_hv * depth * depth
    return area * geometry.length_m


@dataclass(frozen=True, slots=True)
class ChannelFloodplainPartition:
    """Partition reach storage into in-channel and overbank volumes."""

    channel_state: RiverReachState
    overbank_volume_m3: float
    bankfull_storage_m3: float


def partition_channel_overbank(
    geometry: RiverReachGeometry, state: RiverReachState
) -> ChannelFloodplainPartition:
    """Cap channel storage at bankfull and expose excess as floodplain inflow.

    This operation is a volume partition only. It does not infer when or how
    water crosses a bank, nor does it model channel conveyance or travel time.
    """
    if state.reach_id != geometry.reach_id:
        raise ValueError("state and geometry reach_id must match")
    bankfull = bankfull_storage_volume_m3(geometry)
    channel_volume = min(state.stored_volume_m3, bankfull)
    overbank = max(0.0, state.stored_volume_m3 - bankfull)
    return ChannelFloodplainPartition(
        channel_state=RiverReachState(geometry.reach_id, channel_volume),
        overbank_volume_m3=overbank,
        bankfull_storage_m3=bankfull,
    )


@dataclass(frozen=True, slots=True)
class FloodplainStepResult:
    """Updated floodplain water depths and auditable volume diagnostics."""

    state: RasterLayer
    water_surface_elevation_m: float | None
    inundated_cells: tuple[tuple[int, int], ...]
    initial_storage_m3: float
    incoming_volume_m3: float
    drainage_volume_m3: float
    final_storage_m3: float
    balance_error_m3: float


def advance_floodplain_storage(
    elevation: RasterLayer,
    state: RasterLayer,
    floodplain_cells: tuple[tuple[int, int], ...],
    *,
    cell_size_m: float,
    incoming_volume_m3: float,
    drainage_volume_m3: float = 0.0,
    minimum_inundation_depth_m: float = 0.0,
) -> FloodplainStepResult:
    """Advance explicit floodplain storage by equalising water level.

    The mapped cells are treated as one hydraulically connected storage area.
    The water surface is horizontal across those cells, with depth
    max(0, surface elevation - ground elevation). Incoming and drainage
    volumes are explicit inputs; no travel time, barriers, infiltration,
    return flow or overland momentum is inferred.

    A piecewise hypsometric solution conserves volume to floating-point
    precision. Cells outside the declared floodplain must be no-data in the
    state raster. Every declared floodplain cell must be valid in both rasters.
    """
    if elevation.semantic != "elevation" or elevation.unit != "m":
        raise ValueError("elevation must use semantic='elevation' and unit='m'")
    if state.semantic != "floodplain_water_depth" or state.unit != "m":
        raise ValueError(
            "state must use semantic='floodplain_water_depth' and unit='m'"
        )
    if elevation.shape != state.shape:
        raise ValueError("elevation and floodplain state shapes must match")
    cell_size = _nonnegative(cell_size_m, "cell_size_m")
    if cell_size <= 0:
        raise ValueError("cell_size_m must be positive")
    incoming = _nonnegative(incoming_volume_m3, "incoming_volume_m3")
    drainage = _nonnegative(drainage_volume_m3, "drainage_volume_m3")
    threshold = _nonnegative(minimum_inundation_depth_m, "minimum_inundation_depth_m")
    if not isinstance(floodplain_cells, tuple) or not floodplain_cells:
        raise ValueError("floodplain_cells must be a non-empty tuple")
    if len(set(floodplain_cells)) != len(floodplain_cells):
        raise ValueError("floodplain_cells must be unique")

    elevations: list[float] = []
    initial_depths: list[float] = []
    selected = set(floodplain_cells)
    rows, columns = elevation.shape
    for cell in floodplain_cells:
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            or not (0 <= cell[0] < rows and 0 <= cell[1] < columns)
        ):
            raise ValueError("floodplain cells must be in-bounds integer pairs")
        ground = elevation.values[cell[0]][cell[1]]
        depth = state.values[cell[0]][cell[1]]
        if ground is None or depth is None:
            raise ValueError("floodplain cells must be valid in elevation and state")
        if depth < 0:
            raise ValueError("floodplain depths must be non-negative")
        elevations.append(float(ground))
        initial_depths.append(float(depth))

    for row in range(rows):
        for column in range(columns):
            if (row, column) not in selected and state.values[row][column] is not None:
                raise ValueError("state outside floodplain cells must be no-data")

    area = cell_size * cell_size
    initial_storage = sum(initial_depths) * area
    available = initial_storage + incoming
    tolerance = max(1e-12, available * 1e-12)
    if drainage > available + tolerance:
        raise ValueError("drainage_volume_m3 cannot exceed available floodplain water")
    remaining = max(0.0, available - drainage)
    if remaining == 0.0:
        surface = None
        depths_by_cell = [0.0] * len(floodplain_cells)
    else:
        # Solve sum(max(0, level - ground_i)) * cell_area = remaining.
        ordered = sorted(elevations)
        target_depth_sum = remaining / area
        active = 0
        depth_sum_at_level = 0.0
        level = ordered[0]
        for index, ground in enumerate(ordered):
            if index == 0:
                active = 1
                level = ground
                continue
            next_level = ground
            required = (next_level - level) * active
            if depth_sum_at_level + required >= target_depth_sum:
                level += (target_depth_sum - depth_sum_at_level) / active
                break
            depth_sum_at_level += required
            level = next_level
            active += 1
        else:
            level += (target_depth_sum - depth_sum_at_level) / active
        surface = level
        depths_by_cell = [max(0.0, surface - ground) for ground in elevations]

    output_rows: list[tuple[float | None, ...]] = [
        tuple(None for _ in range(columns)) for _ in range(rows)
    ]
    mutable = [list(row) for row in output_rows]
    inundated: list[tuple[int, int]] = []
    for cell, depth in zip(floodplain_cells, depths_by_cell, strict=True):
        mutable[cell[0]][cell[1]] = depth
        if depth > threshold:
            inundated.append(cell)
    output = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(tuple(row) for row in mutable),
    )
    final_storage = sum(depths_by_cell) * area
    balance_error = available - drainage - final_storage
    return FloodplainStepResult(
        state=output,
        water_surface_elevation_m=surface,
        inundated_cells=tuple(sorted(inundated)),
        initial_storage_m3=initial_storage,
        incoming_volume_m3=incoming,
        drainage_volume_m3=drainage,
        final_storage_m3=final_storage,
        balance_error_m3=balance_error,
    )
