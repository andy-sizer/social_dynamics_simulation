"""Environmental vertical-wind-shear estimates and storm rainfall asymmetry.

ERA5 pressure-level winds are treated as environmental context, not as a
storm-resolving wind field. The initial estimator computes an area-weighted
mean 200--850 hPa shear vector in a configurable annulus around the cyclone.
The downshear-left rainfall maximum is an explicit, configurable hypothesis;
it is not asserted to be universal.
"""

from __future__ import annotations

# ruff: noqa: I001

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from social_dynamics_simulation.geography.world import RasterLayer, World
from social_dynamics_simulation.environment.storms.model import StormState


Grid = tuple[tuple[float | None, ...], ...]


@dataclass(frozen=True, slots=True)
class ERA5WindField:
    """One-time ERA5 200/850 hPa eastward/northward wind snapshot.

    Wind components are metres per second. Latitude and longitude coordinates
    are cell centres in degrees; each wind grid is latitude-row by
    longitude-column. Missing values are represented by None.
    """

    valid_time: datetime
    latitudes_degrees: tuple[float, ...]
    longitudes_degrees: tuple[float, ...]
    u_200_m_s: Grid
    v_200_m_s: Grid
    u_850_m_s: Grid
    v_850_m_s: Grid

    def __post_init__(self) -> None:
        if (
            not isinstance(self.valid_time, datetime)
            or self.valid_time.tzinfo is None
            or self.valid_time.utcoffset() is None
        ):
            raise ValueError("valid_time must be a timezone-aware datetime")
        object.__setattr__(self, "valid_time", self.valid_time.astimezone(timezone.utc))
        if not self.latitudes_degrees or not self.longitudes_degrees:
            raise ValueError("ERA5 latitude and longitude coordinates cannot be empty")
        if any(
            not math.isfinite(value) or not -90 <= value <= 90
            for value in self.latitudes_degrees
        ):
            raise ValueError("ERA5 latitudes must be finite and in [-90, 90]")
        if any(
            not math.isfinite(value) or not -180 <= value <= 360
            for value in self.longitudes_degrees
        ):
            raise ValueError("ERA5 longitudes must be finite and in [-180, 360]")
        shape = (len(self.latitudes_degrees), len(self.longitudes_degrees))
        for name in ("u_200_m_s", "v_200_m_s", "u_850_m_s", "v_850_m_s"):
            grid = getattr(self, name)
            if len(grid) != shape[0] or any(len(row) != shape[1] for row in grid):
                raise ValueError(f"{name} must match the latitude/longitude grid")
            for row in grid:
                for value in row:
                    if value is not None and (
                        isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value)
                    ):
                        raise ValueError(
                            f"{name} values must be finite numbers or None"
                        )


@dataclass(frozen=True, slots=True)
class VerticalWindShear:
    """Environmental 200--850 hPa vector, in m/s, with bearing clockwise north."""

    u_east_m_s: float
    v_north_m_s: float
    sample_count: int
    inner_radius_km: float
    outer_radius_km: float

    def __post_init__(self) -> None:
        for name, value in (
            ("u_east_m_s", self.u_east_m_s),
            ("v_north_m_s", self.v_north_m_s),
        ):
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        if type(self.sample_count) is not int or self.sample_count <= 0:
            raise ValueError("sample_count must be a positive integer")
        if not 0 <= self.inner_radius_km < self.outer_radius_km:
            raise ValueError("shear radii must satisfy 0 <= inner < outer")

    @property
    def magnitude_m_s(self) -> float:
        """Magnitude of the vector shear."""
        return math.hypot(self.u_east_m_s, self.v_north_m_s)

    @property
    def bearing_degrees(self) -> float:
        """Direction toward which the shear vector points, clockwise from north."""
        return math.degrees(math.atan2(self.u_east_m_s, self.v_north_m_s)) % 360.0

    @property
    def downshear_left_bearing_degrees(self) -> float:
        """Northern Hemisphere bearing 90 degrees left of the shear vector."""
        return (self.bearing_degrees - 90.0) % 360.0

    @property
    def downshear_right_bearing_degrees(self) -> float:
        """Bearing 90 degrees right of the shear vector."""
        return (self.bearing_degrees + 90.0) % 360.0

    def downshear_peak_bearing_degrees(
        self, hemisphere: Literal["north", "south"]
    ) -> float:
        """Return the hemisphere-relative inner-core peak hypothesis."""
        if hemisphere == "north":
            return self.downshear_left_bearing_degrees
        if hemisphere == "south":
            return self.downshear_right_bearing_degrees
        raise ValueError("hemisphere must be 'north' or 'south'")


def _distance_km(
    latitude_a: float, longitude_a: float, latitude_b: float, longitude_b: float
) -> float:
    """Great-circle distance using a spherical Earth approximation."""
    radius_km = 6371.0088
    phi_a, phi_b = math.radians(latitude_a), math.radians(latitude_b)
    delta_phi = phi_b - phi_a
    delta_lambda = math.radians(longitude_b - longitude_a)
    haversine = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi_a) * math.cos(phi_b) * math.sin(delta_lambda / 2.0) ** 2
    )
    return 2.0 * radius_km * math.asin(min(1.0, math.sqrt(haversine)))


def estimate_environmental_vertical_wind_shear(
    field: ERA5WindField,
    *,
    cyclone_latitude_degrees: float,
    cyclone_longitude_degrees: float,
    inner_radius_km: float = 200.0,
    outer_radius_km: float = 800.0,
) -> VerticalWindShear:
    """Estimate area-weighted mean 200--850 hPa shear in a storm-centred annulus.

    The same valid grid cells are used for all four wind components. A
    cos(latitude) weight approximates the varying area of regular lat/lon cells.
    """
    numeric = (
        ("cyclone_latitude_degrees", cyclone_latitude_degrees, -90.0, 90.0),
        ("cyclone_longitude_degrees", cyclone_longitude_degrees, -180.0, 360.0),
    )
    for name, value, lower, upper in numeric:
        if not math.isfinite(value) or not lower <= value <= upper:
            raise ValueError(f"{name} is outside its valid range")
    if (
        not math.isfinite(inner_radius_km)
        or not math.isfinite(outer_radius_km)
        or inner_radius_km < 0
        or outer_radius_km <= inner_radius_km
    ):
        raise ValueError("shear radii must satisfy 0 <= inner < outer")

    weighted_u = weighted_v = total_weight = 0.0
    sample_count = 0
    for row_index, latitude in enumerate(field.latitudes_degrees):
        for column_index, longitude in enumerate(field.longitudes_degrees):
            distance = _distance_km(
                cyclone_latitude_degrees,
                cyclone_longitude_degrees,
                latitude,
                longitude,
            )
            if not inner_radius_km <= distance <= outer_radius_km:
                continue
            values = (
                field.u_200_m_s[row_index][column_index],
                field.v_200_m_s[row_index][column_index],
                field.u_850_m_s[row_index][column_index],
                field.v_850_m_s[row_index][column_index],
            )
            if any(value is None for value in values):
                continue
            u200, v200, u850, v850 = values
            weight = max(0.0, math.cos(math.radians(latitude)))
            if weight == 0.0:
                continue
            weighted_u += (u200 - u850) * weight
            weighted_v += (v200 - v850) * weight
            total_weight += weight
            sample_count += 1

    if sample_count == 0 or total_weight == 0.0:
        raise ValueError("no complete ERA5 wind cells fall inside the shear annulus")
    return VerticalWindShear(
        u_east_m_s=weighted_u / total_weight,
        v_north_m_s=weighted_v / total_weight,
        sample_count=sample_count,
        inner_radius_km=inner_radius_km,
        outer_radius_km=outer_radius_km,
    )


@dataclass(frozen=True, slots=True)
class ShearRainfallConfig:
    """Controls the experimental shear and motion rainfall-asymmetry terms.

    The inner-core peak follows the downshear-left/right hemisphere hypothesis.
    The outer-rainband peak is placed on the opposite side. These are distinct
    configurable modes, not universal storm-structure rules.
    """

    strength: float = 0.35
    angular_power: float = 1.0
    reference_shear_m_s: float = 7.5
    hemisphere: Literal["north", "south"] = "north"
    outer_rainband_strength: float | None = None
    inner_core_radius_fraction: float = 0.5
    transition_fraction: float = 0.1
    motion_strength: float = 0.0
    reference_motion_m_s: float = 10.0

    def __post_init__(self) -> None:
        if (
            isinstance(self.strength, bool)
            or not math.isfinite(self.strength)
            or not 0.0 <= self.strength <= 1.0
        ):
            raise ValueError("strength must be finite and in [0, 1]")
        if self.outer_rainband_strength is not None and (
            isinstance(self.outer_rainband_strength, bool)
            or not math.isfinite(self.outer_rainband_strength)
            or not 0.0 <= self.outer_rainband_strength <= 1.0
        ):
            raise ValueError("outer_rainband_strength must be finite and in [0, 1]")
        if (
            isinstance(self.angular_power, bool)
            or not math.isfinite(self.angular_power)
            or self.angular_power <= 0
        ):
            raise ValueError("angular_power must be finite and positive")
        if (
            isinstance(self.reference_shear_m_s, bool)
            or not math.isfinite(self.reference_shear_m_s)
            or self.reference_shear_m_s <= 0
        ):
            raise ValueError("reference_shear_m_s must be finite and positive")
        if self.hemisphere not in ("north", "south"):
            raise ValueError("hemisphere must be 'north' or 'south'")
        if (
            not math.isfinite(self.inner_core_radius_fraction)
            or not 0.0 < self.inner_core_radius_fraction < 1.0
        ):
            raise ValueError("inner_core_radius_fraction must be in (0, 1)")
        if (
            not math.isfinite(self.transition_fraction)
            or not 0.0 < self.transition_fraction < 1.0
        ):
            raise ValueError("transition_fraction must be in (0, 1)")
        if self.inner_core_radius_fraction + self.transition_fraction / 2.0 >= 1.0:
            raise ValueError(
                "inner-core transition must remain inside the storm radius"
            )
        if (
            isinstance(self.motion_strength, bool)
            or not math.isfinite(self.motion_strength)
            or not 0.0 <= self.motion_strength <= 1.0
        ):
            raise ValueError("motion_strength must be finite and in [0, 1]")
        if (
            isinstance(self.reference_motion_m_s, bool)
            or not math.isfinite(self.reference_motion_m_s)
            or self.reference_motion_m_s <= 0
        ):
            raise ValueError("reference_motion_m_s must be finite and positive")
        outer_strength = (
            self.strength
            if self.outer_rainband_strength is None
            else self.outer_rainband_strength
        )
        if max(self.strength, outer_strength) + self.motion_strength > 1.0:
            raise ValueError("combined shear and motion strengths must not exceed 1")


def _signed_angular_modulation(
    bearing: float, peak_bearing: float, angular_power: float
) -> float:
    cosine = math.cos(bearing - peak_bearing)
    return math.copysign(abs(cosine) ** angular_power, cosine)


def shear_asymmetric_rainfall_field(
    world: World,
    storm: StormState,
    shear: VerticalWindShear,
    config: ShearRainfallConfig = ShearRainfallConfig(),
    *,
    storm_motion_bearing_degrees: float | None = None,
    storm_motion_speed_m_s: float | None = None,
) -> RasterLayer:
    """Apply distinct inner-core/outer-rainband shear and optional motion terms.

    The shear-driven inner-core maximum is downshear-left in the Northern
    Hemisphere and downshear-right in the Southern Hemisphere. The outer
    rainband maximum is on the opposite side. A smooth radial transition avoids
    a discontinuity between those modes. Storm motion is a separately weighted
    secondary term and is disabled by default. Zero strengths recover the
    symmetric radial baseline exactly.
    """
    if not isinstance(config, ShearRainfallConfig):
        raise TypeError("config must be a ShearRainfallConfig")
    motion_enabled = config.motion_strength > 0.0
    if motion_enabled:
        if storm_motion_bearing_degrees is None or storm_motion_speed_m_s is None:
            raise ValueError(
                "storm motion bearing and speed are required when motion_strength is positive"
            )
        if (
            isinstance(storm_motion_bearing_degrees, bool)
            or not math.isfinite(storm_motion_bearing_degrees)
            or not 0.0 <= storm_motion_bearing_degrees < 360.0
        ):
            raise ValueError("storm_motion_bearing_degrees must be in [0, 360)")
        if (
            isinstance(storm_motion_speed_m_s, bool)
            or not math.isfinite(storm_motion_speed_m_s)
            or storm_motion_speed_m_s < 0.0
        ):
            raise ValueError("storm_motion_speed_m_s must be finite and non-negative")
    elif storm_motion_bearing_degrees is not None or storm_motion_speed_m_s is not None:
        if storm_motion_bearing_degrees is None or storm_motion_speed_m_s is None:
            raise ValueError("storm motion bearing and speed must be supplied together")
        if (
            isinstance(storm_motion_bearing_degrees, bool)
            or not math.isfinite(storm_motion_bearing_degrees)
            or not 0.0 <= storm_motion_bearing_degrees < 360.0
            or isinstance(storm_motion_speed_m_s, bool)
            or not math.isfinite(storm_motion_speed_m_s)
            or storm_motion_speed_m_s < 0.0
        ):
            raise ValueError("storm motion inputs are outside their valid ranges")

    shear_magnitude = shear.magnitude_m_s
    effective_inner_strength = config.strength * min(
        1.0, shear_magnitude / config.reference_shear_m_s
    )
    outer_strength = (
        config.strength
        if config.outer_rainband_strength is None
        else config.outer_rainband_strength
    )
    effective_outer_strength = outer_strength * min(
        1.0, shear_magnitude / config.reference_shear_m_s
    )
    effective_motion_strength = (
        config.motion_strength
        * min(1.0, float(storm_motion_speed_m_s) / config.reference_motion_m_s)
        if motion_enabled
        else 0.0
    )
    inner_peak = math.radians(shear.downshear_peak_bearing_degrees(config.hemisphere))
    outer_peak = (inner_peak + math.pi) % (2.0 * math.pi)
    motion_peak = None
    if motion_enabled:
        # Right-of-motion in the Northern Hemisphere; mirrored in the south.
        motion_offset = 90.0 if config.hemisphere == "north" else -90.0
        motion_peak = math.radians(
            (float(storm_motion_bearing_degrees) + motion_offset) % 360.0
        )

    half_transition = config.transition_fraction / 2.0
    transition_start = config.inner_core_radius_fraction - half_transition
    transition_end = config.inner_core_radius_fraction + half_transition
    rows: list[tuple[float | None, ...]] = []
    for row_index in range(world.grid.rows):
        values: list[float | None] = []
        for column_index in range(world.grid.columns):
            if world.elevation.sample((row_index, column_index)) is None:
                values.append(None)
                continue
            north = row_index - storm.centre_row
            east = column_index - storm.centre_column
            distance = math.hypot(north, east)
            radial = max(0.0, 1.0 - distance / storm.radius_cells)
            if radial == 0.0 or distance == 0.0:
                angular = 1.0
            else:
                bearing = math.atan2(east, north)
                radial_fraction = distance / storm.radius_cells
                if radial_fraction <= transition_start:
                    blend = 0.0
                elif radial_fraction >= transition_end:
                    blend = 1.0
                else:
                    progress = (radial_fraction - transition_start) / (
                        transition_end - transition_start
                    )
                    blend = progress * progress * (3.0 - 2.0 * progress)
                inner_pattern = _signed_angular_modulation(
                    bearing, inner_peak, config.angular_power
                )
                outer_pattern = _signed_angular_modulation(
                    bearing, outer_peak, config.angular_power
                )
                angular = (
                    1.0
                    + effective_inner_strength * (1.0 - blend) * inner_pattern
                    + effective_outer_strength * blend * outer_pattern
                )
                if motion_peak is not None:
                    angular += effective_motion_strength * _signed_angular_modulation(
                        bearing, motion_peak, config.angular_power
                    )
                angular = max(0.0, angular)
            values.append(
                storm.peak_rainfall_mm_per_tick
                * storm.intensity_multiplier
                * radial
                * angular
            )
        rows.append(tuple(values))
    return RasterLayer(
        layer_id=f"rainfall:{storm.storm_id}:shear",
        semantic="rainfall",
        unit="mm",
        values=tuple(rows),
    )


def _wind_field_from_dataset_selection(
    selected,
    *,
    valid_time: datetime,
    level_name: str,
    latitude_name: str,
    longitude_name: str,
    u_name: str,
    v_name: str,
) -> ERA5WindField:
    """Build a validated snapshot from one exact xarray time selection."""
    levels = selected.sel({level_name: [200, 850]})
    latitudes = tuple(float(value) for value in levels[latitude_name].values)
    longitudes = tuple(float(value) for value in levels[longitude_name].values)

    def grid(variable: str, level: int) -> Grid:
        values = (
            levels[variable]
            .sel({level_name: level})
            .transpose(latitude_name, longitude_name)
            .values.tolist()
        )
        return tuple(
            tuple(
                None if not math.isfinite(float(value)) else float(value)
                for value in row
            )
            for row in values
        )

    return ERA5WindField(
        valid_time=valid_time,
        latitudes_degrees=latitudes,
        longitudes_degrees=longitudes,
        u_200_m_s=grid(u_name, 200),
        v_200_m_s=grid(v_name, 200),
        u_850_m_s=grid(u_name, 850),
        v_850_m_s=grid(v_name, 850),
    )


def read_era5_pressure_level_winds(
    path: str | Path,
    *,
    valid_time: datetime,
    time_name: str = "valid_time",
    level_name: str = "pressure_level",
    latitude_name: str = "latitude",
    longitude_name: str = "longitude",
    u_name: str = "u",
    v_name: str = "v",
) -> ERA5WindField:
    """Read a single ERA5 NetCDF snapshot; requires the optional 'era5' extra.

    The dataset must contain 200 and 850 hPa levels and the named coordinates.
    No temporal or spatial interpolation is performed.
    """
    if not isinstance(valid_time, datetime) or valid_time.tzinfo is None:
        raise ValueError("valid_time must be a timezone-aware datetime")
    try:
        import xarray as xr
    except ImportError as exc:  # pragma: no cover - exercised without the extra
        raise ImportError(
            "ERA5 NetCDF reading requires the optional 'era5' dependencies"
        ) from exc

    with xr.open_dataset(path) as dataset:
        utc_valid_time = valid_time.astimezone(timezone.utc).replace(tzinfo=None)
        selected = dataset.sel({time_name: utc_valid_time})
        return _wind_field_from_dataset_selection(
            selected,
            valid_time=valid_time,
            level_name=level_name,
            latitude_name=latitude_name,
            longitude_name=longitude_name,
            u_name=u_name,
            v_name=v_name,
        )


def read_era5_pressure_level_wind_series(
    path: str | Path,
    *,
    valid_times: tuple[datetime, ...],
    time_name: str = "valid_time",
    level_name: str = "pressure_level",
    latitude_name: str = "latitude",
    longitude_name: str = "longitude",
    u_name: str = "u",
    v_name: str = "v",
) -> tuple[ERA5WindField, ...]:
    """Read an ordered series of exact ERA5 200/850 hPa wind snapshots.

    The file is opened once. Requested times must be timezone-aware, unique
    and strictly increasing; every timestamp must exist exactly in the source.
    No temporal interpolation, extrapolation or missing-time substitution is
    performed.
    """
    if not isinstance(valid_times, tuple) or not valid_times:
        raise ValueError("valid_times must be a non-empty tuple")
    normalised_times = []
    for value in valid_times:
        if (
            not isinstance(value, datetime)
            or value.tzinfo is None
            or value.utcoffset() is None
        ):
            raise ValueError("every requested valid time must be timezone-aware")
        normalised_times.append(value.astimezone(timezone.utc))
    if any(
        later <= earlier
        for earlier, later in zip(normalised_times, normalised_times[1:])
    ):
        raise ValueError("requested ERA5 valid times must be strictly increasing")

    try:
        import xarray as xr
    except ImportError as exc:  # pragma: no cover - exercised without the extra
        raise ImportError(
            "ERA5 NetCDF reading requires the optional 'era5' dependencies"
        ) from exc

    snapshots = []
    with xr.open_dataset(path) as dataset:
        for valid_time in normalised_times:
            source_time = valid_time.replace(tzinfo=None)
            selected = dataset.sel({time_name: source_time})
            snapshots.append(
                _wind_field_from_dataset_selection(
                    selected,
                    valid_time=valid_time,
                    level_name=level_name,
                    latitude_name=latitude_name,
                    longitude_name=longitude_name,
                    u_name=u_name,
                    v_name=v_name,
                )
            )
    return tuple(snapshots)


def build_track_aligned_shear_rainfall_schedule(
    world: World,
    storm: StormState,
    wind_series: tuple[ERA5WindField, ...],
    track,
    *,
    model_crs: str,
    config: ShearRainfallConfig = ShearRainfallConfig(),
    inner_radius_km: float = 200.0,
    outer_radius_km: float = 800.0,
) -> tuple[RasterLayer, ...]:
    """Build one shear-aware rainfall layer per exact ERA5 valid time.

    Cyclone positions are interpolated only between bracketing agency fixes.
    Each ERA5 snapshot is paired with the track at its exact valid time, the
    environmental shear is estimated around that position, and the resulting
    rainfall layer is mapped to the same projected World grid. The returned
    tuple can be supplied directly as an explicit runtime rainfall schedule.
    """
    from social_dynamics_simulation.environment.storms.track import (
        TropicalCycloneTrack,
        interpolate_track_observation,
    )

    if not isinstance(world, World):
        raise TypeError("world must be a World")
    if not isinstance(storm, StormState):
        raise TypeError("storm must be a StormState")
    if not isinstance(track, TropicalCycloneTrack):
        raise TypeError("track must be a TropicalCycloneTrack")
    if not isinstance(wind_series, tuple) or not wind_series:
        raise ValueError("wind_series must be a non-empty tuple")
    if any(not isinstance(item, ERA5WindField) for item in wind_series):
        raise TypeError("wind_series must contain ERA5WindField values")
    times = tuple(item.valid_time for item in wind_series)
    if any(later <= earlier for earlier, later in zip(times, times[1:])):
        raise ValueError("ERA5 wind series must be strictly time-ordered")
    if not isinstance(model_crs, str) or not model_crs.strip():
        raise ValueError("model_crs must be a non-empty projected CRS")
    if world.grid.crs is not None and world.grid.crs != model_crs:
        raise ValueError("model_crs must match the World grid CRS")

    try:
        from pyproj import CRS, Transformer
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise RuntimeError(
            "Track-aligned storm forcing requires the optional pyproj dependency"
        ) from exc
    crs = CRS.from_user_input(model_crs)
    if (
        not crs.is_projected
        or len(crs.axis_info) < 2
        or any(
            not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
            for axis in crs.axis_info[:2]
        )
    ):
        raise ValueError("model_crs must be projected with metre horizontal units")
    transformer = Transformer.from_crs("EPSG:4326", crs, always_xy=True)

    schedule = []
    for wind_field in wind_series:
        observation = interpolate_track_observation(track, wind_field.valid_time)
        centre_x, centre_y = transformer.transform(
            observation.longitude_degrees,
            observation.latitude_degrees,
            errcheck=True,
        )
        centre_column = (
            centre_x - world.grid.origin_x_m
        ) / world.grid.cell_size_m - 0.5
        centre_row = (centre_y - world.grid.origin_y_m) / world.grid.cell_size_m - 0.5
        positioned_storm = StormState(
            storm_id=storm.storm_id,
            centre_row=centre_row,
            centre_column=centre_column,
            radius_cells=storm.radius_cells,
            peak_rainfall_mm_per_tick=storm.peak_rainfall_mm_per_tick,
            intensity_multiplier=storm.intensity_multiplier,
        )
        shear = estimate_environmental_vertical_wind_shear(
            wind_field,
            cyclone_latitude_degrees=observation.latitude_degrees,
            cyclone_longitude_degrees=observation.longitude_degrees,
            inner_radius_km=inner_radius_km,
            outer_radius_km=outer_radius_km,
        )
        motion_arguments = {}
        if config.motion_strength > 0.0:
            if (
                observation.translation_speed_m_s is None
                or observation.translation_bearing_degrees is None
            ):
                raise ValueError(
                    "track observation lacks translation speed or bearing "
                    "required by storm-motion asymmetry"
                )
            motion_arguments = {
                "storm_motion_bearing_degrees": (
                    observation.translation_bearing_degrees
                ),
                "storm_motion_speed_m_s": observation.translation_speed_m_s,
            }
        schedule.append(
            shear_asymmetric_rainfall_field(
                world,
                positioned_storm,
                shear,
                config,
                **motion_arguments,
            )
        )
    return tuple(schedule)
