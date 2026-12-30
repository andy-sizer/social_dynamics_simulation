"""Deterministic moving-storm footprint and rainfall field for V3 experiments.

This is a deliberately simple spatial forcing model, not meteorology. Storm
position is expressed in grid-cell coordinates and rainfall in millimetres per
model tick. The scenario runner owns the tick and decides when to update it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from social_dynamics_simulation.geography.world import RasterLayer, World


@dataclass(frozen=True, slots=True)
class StormState:
    """Portable deterministic storm state at one model tick."""

    storm_id: str
    centre_row: float
    centre_column: float
    radius_cells: float
    peak_rainfall_mm_per_tick: float
    velocity_rows_per_tick: float = 0.0
    velocity_columns_per_tick: float = 0.0
    intensity_multiplier: float = 1.0

    def __post_init__(self) -> None:
        if not isinstance(self.storm_id, str) or not self.storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        numeric = (
            ("centre_row", self.centre_row),
            ("centre_column", self.centre_column),
            ("radius_cells", self.radius_cells),
            ("peak_rainfall_mm_per_tick", self.peak_rainfall_mm_per_tick),
            ("velocity_rows_per_tick", self.velocity_rows_per_tick),
            ("velocity_columns_per_tick", self.velocity_columns_per_tick),
            ("intensity_multiplier", self.intensity_multiplier),
        )
        for name, value in numeric:
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be a finite number")
        if self.radius_cells <= 0:
            raise ValueError("radius_cells must be positive")
        if self.peak_rainfall_mm_per_tick < 0:
            raise ValueError("peak rainfall must be non-negative")
        if self.intensity_multiplier < 0:
            raise ValueError("intensity multiplier must be non-negative")


def translation_velocity_cells_per_tick(
    translation_speed_m_s: float,
    translation_bearing_degrees: float,
    *,
    grid_cell_size_m: float,
    tick_duration_seconds: float,
) -> tuple[float, float]:
    """Convert a track-motion vector to grid row/column cells per tick.

    Bearing is degrees clockwise from true north. Grid rows increase northward
    from the lower-left origin and columns increase eastward.
    """
    numeric = (
        ("translation_speed_m_s", translation_speed_m_s),
        ("translation_bearing_degrees", translation_bearing_degrees),
        ("grid_cell_size_m", grid_cell_size_m),
        ("tick_duration_seconds", tick_duration_seconds),
    )
    for name, value in numeric:
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"{name} must be a finite number")
    if translation_speed_m_s < 0:
        raise ValueError("translation_speed_m_s must be non-negative")
    if not 0 <= translation_bearing_degrees < 360:
        raise ValueError("translation_bearing_degrees must be in [0, 360)")
    if grid_cell_size_m <= 0:
        raise ValueError("grid_cell_size_m must be positive")
    if tick_duration_seconds <= 0:
        raise ValueError("tick_duration_seconds must be positive")

    bearing_radians = math.radians(translation_bearing_degrees)
    distance_m = translation_speed_m_s * tick_duration_seconds
    north_displacement_m = distance_m * math.cos(bearing_radians)
    east_displacement_m = distance_m * math.sin(bearing_radians)
    return (
        north_displacement_m / grid_cell_size_m,
        east_displacement_m / grid_cell_size_m,
    )


def advance_storm(storm: StormState, *, ticks: int = 1) -> StormState:
    """Return storm position after a non-negative integer number of ticks."""
    if type(ticks) is not int or ticks < 0:
        raise ValueError("ticks must be a non-negative integer")
    return StormState(
        storm_id=storm.storm_id,
        centre_row=storm.centre_row + storm.velocity_rows_per_tick * ticks,
        centre_column=storm.centre_column + storm.velocity_columns_per_tick * ticks,
        radius_cells=storm.radius_cells,
        peak_rainfall_mm_per_tick=storm.peak_rainfall_mm_per_tick,
        velocity_rows_per_tick=storm.velocity_rows_per_tick,
        velocity_columns_per_tick=storm.velocity_columns_per_tick,
        intensity_multiplier=storm.intensity_multiplier,
    )


def rainfall_field(world: World, storm: StormState) -> RasterLayer:
    """Create a radial, linearly attenuated rainfall field for the current storm.

    Cells at the storm centre receive peak intensity; cells at the radius
    receive zero; cells outside the radius receive zero. Elevation no-data
    remains no-data so forcing cannot silently fill unknown geography.
    """
    rows: list[tuple[float | None, ...]] = []
    for row_index in range(world.grid.rows):
        values: list[float | None] = []
        for column_index in range(world.grid.columns):
            if world.elevation.sample((row_index, column_index)) is None:
                values.append(None)
                continue
            distance = math.hypot(
                row_index - storm.centre_row,
                column_index - storm.centre_column,
            )
            attenuation = max(0.0, 1.0 - distance / storm.radius_cells)
            values.append(
                storm.peak_rainfall_mm_per_tick
                * storm.intensity_multiplier
                * attenuation
            )
        rows.append(tuple(values))
    return RasterLayer(
        layer_id=f"rainfall:{storm.storm_id}",
        semantic="rainfall",
        unit="mm",
        values=tuple(rows),
    )
