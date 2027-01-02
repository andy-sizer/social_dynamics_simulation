"""Explicit geographic-to-model-grid transformation for cyclone tracks.

This adapter converts agency-attributed geographic observations into the
fractional cell coordinates consumed by the deterministic storm forcing model.
It does not estimate a wind field, rainfall field, or cyclone dynamics.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone

from social_dynamics_simulation.environment.storms.collection import (
    StormInstancePlan,
    StormLifecycleTransition,
    StormTrackFix,
)
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.track import (
    TropicalCycloneTrack,
    interpolate_track_observation,
)
from social_dynamics_simulation.geography.world import GridSpec


@dataclass(frozen=True, slots=True)
class GeoreferencedStormTrack:
    """Projected track fixes with explicit source and target coordinate systems."""

    storm_id: str
    source_dataset: str
    source_version: str
    source_series: str
    track_type: str
    source_agency: str
    source_crs: str
    target_crs: str
    projection_software: str
    projection_software_version: str
    transformation_method: str
    grid_cell_size_m: float
    tick_times_utc: tuple[datetime, ...]
    fixes: tuple[StormTrackFix, ...]

    def __post_init__(self) -> None:
        for name in (
            "storm_id",
            "source_dataset",
            "source_version",
            "source_series",
            "track_type",
            "source_agency",
            "source_crs",
            "target_crs",
            "projection_software",
            "projection_software_version",
            "transformation_method",
        ):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if (
            isinstance(self.grid_cell_size_m, bool)
            or not isinstance(self.grid_cell_size_m, (int, float))
            or not math.isfinite(self.grid_cell_size_m)
            or self.grid_cell_size_m <= 0
        ):
            raise ValueError("grid_cell_size_m must be finite and positive")
        if not isinstance(self.tick_times_utc, tuple) or len(self.tick_times_utc) < 2:
            raise ValueError("tick_times_utc must contain at least two times")
        if not isinstance(self.fixes, tuple) or len(self.fixes) != len(
            self.tick_times_utc
        ):
            raise ValueError("fixes must match the tick_times_utc length")

    def to_storm_instance_plan(
        self,
        initial_state: StormState,
        lifecycle: tuple[StormLifecycleTransition, ...],
    ) -> StormInstancePlan:
        """Combine projected fixes with explicit initial conditions/lifecycle."""
        if not isinstance(initial_state, StormState):
            raise TypeError("initial_state must be a StormState")
        if initial_state.storm_id != self.storm_id:
            raise ValueError("initial_state storm ID must match the projected track")
        return StormInstancePlan(
            storm_id=self.storm_id,
            initial_state=initial_state,
            lifecycle=lifecycle,
            track_fixes=self.fixes,
        )


def project_track_to_grid(
    track: TropicalCycloneTrack,
    grid: GridSpec,
    *,
    model_crs: str,
    tick_times_utc: tuple[datetime, ...],
    tick_indices: tuple[int, ...],
) -> GeoreferencedStormTrack:
    """Project a geographic track to fractional model-grid cell coordinates.

    Each requested time is interpolated along the supplied agency-specific
    track (without extrapolation), transformed from EPSG:4326 to the explicit
    projected model CRS, then expressed relative to GridSpec cell centres.
    Grid rows increase northward and columns eastward. Velocities are derived
    from consecutive projected fixes and expressed in cells per model tick.

    The caller supplies the exact model tick/time correspondence. This avoids
    guessing a simulation epoch, tick duration, or calendar alignment.
    """
    if not isinstance(track, TropicalCycloneTrack):
        raise TypeError("track must be a TropicalCycloneTrack")
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(model_crs, str) or not model_crs.strip():
        raise ValueError("model_crs must be a non-empty projected CRS")
    if not isinstance(tick_times_utc, tuple) or len(tick_times_utc) < 2:
        raise ValueError("tick_times_utc must contain at least two datetimes")
    if not isinstance(tick_indices, tuple) or len(tick_indices) != len(tick_times_utc):
        raise ValueError("tick_indices must match tick_times_utc")
    if any(type(tick) is not int or tick < 0 for tick in tick_indices):
        raise ValueError("tick_indices must contain non-negative integers")
    if any(later <= earlier for earlier, later in zip(tick_indices, tick_indices[1:])):
        raise ValueError("tick_indices must be strictly increasing")
    if any(
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
        for value in tick_times_utc
    ):
        raise ValueError("tick_times_utc must contain timezone-aware datetimes")
    times = tuple(value.astimezone(timezone.utc) for value in tick_times_utc)
    if any(later <= earlier for earlier, later in zip(times, times[1:])):
        raise ValueError("tick_times_utc must be strictly increasing")

    try:
        import pyproj
        from pyproj import CRS, Transformer
    except ImportError as error:
        raise RuntimeError(
            "geographic storm-track projection requires the optional 'geospatial' dependencies"
        ) from error
    try:
        target = CRS.from_user_input(model_crs)
    except Exception as error:
        raise ValueError("model_crs is not a valid coordinate reference") from error
    if not target.is_projected or len(target.axis_info) < 2:
        raise ValueError("model_crs must be a projected CRS")
    if any(
        not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
        for axis in target.axis_info[:2]
    ):
        raise ValueError("model_crs must use metres on both horizontal axes")
    if grid.crs is not None and CRS.from_user_input(grid.crs) != target:
        raise ValueError("model_crs must match the GridSpec CRS")
    transformer = Transformer.from_crs("EPSG:4326", target, always_xy=True)

    positions: list[tuple[float, float]] = []
    for valid_time in times:
        observation = interpolate_track_observation(track, valid_time)
        try:
            x, y = transformer.transform(
                observation.longitude_degrees,
                observation.latitude_degrees,
                errcheck=True,
            )
        except Exception as error:
            raise ValueError(
                "track position could not be transformed to the model CRS"
            ) from error
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("projected track position must be finite")
        if not (
            grid.origin_x_m <= x <= grid.origin_x_m + grid.columns * grid.cell_size_m
            and grid.origin_y_m <= y <= grid.origin_y_m + grid.rows * grid.cell_size_m
        ):
            raise ValueError("projected track position lies outside the model grid")
        column = (x - grid.origin_x_m) / grid.cell_size_m - 0.5
        row = (y - grid.origin_y_m) / grid.cell_size_m - 0.5
        positions.append((row, column))

    fixes: list[StormTrackFix] = []
    for index, ((row, column), tick) in enumerate(zip(positions, tick_indices)):
        velocity_index = min(index, len(positions) - 2)
        next_row, next_column = positions[velocity_index + 1]
        current_row, current_column = positions[velocity_index]
        tick_delta = tick_indices[velocity_index + 1] - tick_indices[velocity_index]
        velocity_rows = (next_row - current_row) / tick_delta
        velocity_columns = (next_column - current_column) / tick_delta
        fixes.append(
            StormTrackFix(
                tick=tick,
                centre_row=row,
                centre_column=column,
                velocity_rows_per_tick=velocity_rows,
                velocity_columns_per_tick=velocity_columns,
            )
        )

    return GeoreferencedStormTrack(
        storm_id=track.storm_id,
        source_dataset=track.source_dataset,
        source_version=track.source_version,
        source_series=track.source_series,
        track_type=track.track_type,
        source_agency=track.observations[0].source_agency,
        source_crs="EPSG:4326",
        target_crs=target.to_string(),
        projection_software="pyproj",
        projection_software_version=pyproj.__version__,
        transformation_method=(
            "EPSG:4326 to target projected CRS; always_xy axis order; "
            "great-circle temporal interpolation; fractional cell-centre indexing"
        ),
        grid_cell_size_m=grid.cell_size_m,
        tick_times_utc=times,
        fixes=tuple(fixes),
    )
