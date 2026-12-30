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
        """Initial Northern Hemisphere hypothesis: 90 degrees left of downshear."""
        return (self.bearing_degrees - 90.0) % 360.0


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
    """Controls the initial downshear-left rainfall-asymmetry hypothesis."""

    strength: float = 0.35
    angular_power: float = 1.0
    reference_shear_m_s: float = 7.5

    def __post_init__(self) -> None:
        if (
            isinstance(self.strength, bool)
            or not math.isfinite(self.strength)
            or not 0.0 <= self.strength <= 1.0
        ):
            raise ValueError("strength must be finite and in [0, 1]")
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


def shear_asymmetric_rainfall_field(
    world: World,
    storm: StormState,
    shear: VerticalWindShear,
    config: ShearRainfallConfig = ShearRainfallConfig(),
) -> RasterLayer:
    """Apply a smooth shear-relative angular modulation to the radial field.

    The modulation has unit angular mean and a maximum downshear-left. A zero
    strength exactly recovers the symmetric radial field. Grid rows increase
    northward and columns eastward, matching the storm model's coordinate
    convention.
    """
    if not isinstance(config, ShearRainfallConfig):
        raise TypeError("config must be a ShearRainfallConfig")
    shear_magnitude = shear.magnitude_m_s
    has_directional_shear = shear_magnitude > 1e-12
    effective_strength = config.strength * min(
        1.0, shear_magnitude / config.reference_shear_m_s
    )
    peak_bearing = math.radians(shear.downshear_left_bearing_degrees)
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
            if not has_directional_shear or distance == 0.0 or radial == 0.0:
                angular = 1.0
            else:
                bearing = math.atan2(east, north)
                cosine = math.cos(bearing - peak_bearing)
                angular = 1.0 + effective_strength * math.copysign(
                    abs(cosine) ** config.angular_power, cosine
                )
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
        levels = selected.sel({level_name: [200, 850]})
        latitudes = tuple(float(value) for value in levels[latitude_name].values)
        longitudes = tuple(float(value) for value in levels[longitude_name].values)

        def grid(variable: str, level: int) -> Grid:
            values = levels[variable].sel({level_name: level}).values.tolist()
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
