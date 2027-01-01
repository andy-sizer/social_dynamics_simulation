"""Validated, provenance-preserving tropical-cyclone track observations.

This module defines an input contract only. It does not interpolate tracks,
estimate wind fields, or simulate cyclone dynamics. Physical quantities use
SI units while retaining source agency and wind averaging-period metadata.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone


def _require_non_empty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


def _require_optional_positive(value: float | None, field_name: str) -> None:
    if value is None:
        return
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(f"{field_name} must be a finite positive number")


@dataclass(frozen=True, slots=True)
class TropicalCycloneObservation:
    """One agency-attributed best-track observation.

    Coordinates are geographic degrees. Wind is maximum sustained speed in
    metres per second, with its averaging period retained separately.
    Pressure is in pascals and radius of maximum winds is in metres.
    Translation speed is in metres per second and its bearing is degrees
    clockwise from true north. These are common track-motion fields, not
    agency-specific wind estimates. Missing measurements remain None.
    """

    observed_at: datetime
    latitude_degrees: float
    longitude_degrees: float
    source_agency: str
    maximum_sustained_wind_m_s: float | None = None
    wind_averaging_period_seconds: int | None = None
    central_pressure_pa: float | None = None
    radius_maximum_winds_m: float | None = None
    translation_speed_m_s: float | None = None
    translation_bearing_degrees: float | None = None
    source_record_id: str | None = None
    coordinate_source: str = "unspecified"

    def __post_init__(self) -> None:
        if not isinstance(self.observed_at, datetime):
            raise ValueError("observed_at must be a datetime")
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        object.__setattr__(
            self, "observed_at", self.observed_at.astimezone(timezone.utc)
        )
        _require_non_empty(self.source_agency, "source_agency")
        for field_name, value, lower, upper in (
            ("latitude_degrees", self.latitude_degrees, -90.0, 90.0),
            ("longitude_degrees", self.longitude_degrees, -180.0, 180.0),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not lower <= value <= upper
            ):
                raise ValueError(f"{field_name} is outside its valid range")
        if self.maximum_sustained_wind_m_s is not None and (
            isinstance(self.maximum_sustained_wind_m_s, bool)
            or not isinstance(self.maximum_sustained_wind_m_s, (int, float))
            or not math.isfinite(self.maximum_sustained_wind_m_s)
            or self.maximum_sustained_wind_m_s < 0
        ):
            raise ValueError(
                "maximum_sustained_wind_m_s must be finite and non-negative"
            )
        if self.wind_averaging_period_seconds is not None and (
            type(self.wind_averaging_period_seconds) is not int
            or self.wind_averaging_period_seconds <= 0
        ):
            raise ValueError("wind_averaging_period_seconds must be a positive integer")
        _require_optional_positive(self.central_pressure_pa, "central_pressure_pa")
        _require_optional_positive(
            self.radius_maximum_winds_m, "radius_maximum_winds_m"
        )
        if self.translation_speed_m_s is not None and (
            isinstance(self.translation_speed_m_s, bool)
            or not isinstance(self.translation_speed_m_s, (int, float))
            or not math.isfinite(self.translation_speed_m_s)
            or self.translation_speed_m_s < 0
        ):
            raise ValueError("translation_speed_m_s must be finite and non-negative")
        if self.translation_bearing_degrees is not None and (
            isinstance(self.translation_bearing_degrees, bool)
            or not isinstance(self.translation_bearing_degrees, (int, float))
            or not math.isfinite(self.translation_bearing_degrees)
            or not 0 <= self.translation_bearing_degrees < 360
        ):
            raise ValueError(
                "translation_bearing_degrees must be in the range [0, 360)"
            )
        if self.source_record_id is not None:
            _require_non_empty(self.source_record_id, "source_record_id")
        _require_non_empty(self.coordinate_source, "coordinate_source")


@dataclass(frozen=True, slots=True)
class TropicalCycloneTrack:
    """Ordered observations for one storm and one reporting agency."""

    storm_id: str
    source_dataset: str
    source_version: str
    observations: tuple[TropicalCycloneObservation, ...]
    storm_name: str | None = None
    basin: str | None = None
    source_series: str = "unspecified"
    track_type: str = "unspecified"

    def __post_init__(self) -> None:
        _require_non_empty(self.storm_id, "storm_id")
        _require_non_empty(self.source_dataset, "source_dataset")
        _require_non_empty(self.source_version, "source_version")
        if self.storm_name is not None:
            _require_non_empty(self.storm_name, "storm_name")
        if self.basin is not None:
            _require_non_empty(self.basin, "basin")
        _require_non_empty(self.source_series, "source_series")
        _require_non_empty(self.track_type, "track_type")
        if not isinstance(self.observations, tuple) or not self.observations:
            raise ValueError("observations must be a non-empty tuple")
        if any(
            not isinstance(item, TropicalCycloneObservation)
            for item in self.observations
        ):
            raise ValueError(
                "observations must contain TropicalCycloneObservation values"
            )
        agencies = {item.source_agency for item in self.observations}
        if len(agencies) != 1:
            raise ValueError("all observations in a track must use one source agency")
        times = tuple(item.observed_at for item in self.observations)
        if any(later <= earlier for earlier, later in zip(times, times[1:])):
            raise ValueError("observations must be strictly time-ordered")

def _great_circle_distance_and_bearing(
    latitude_a: float,
    longitude_a: float,
    latitude_b: float,
    longitude_b: float,
) -> tuple[float, float]:
    """Return spherical great-circle distance in metres and initial bearing."""
    radius_m = 6_371_008.8
    phi_a = math.radians(latitude_a)
    phi_b = math.radians(latitude_b)
    delta_phi = phi_b - phi_a
    delta_lambda = math.radians(
        (longitude_b - longitude_a + 180.0) % 360.0 - 180.0
    )
    haversine = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi_a)
        * math.cos(phi_b)
        * math.sin(delta_lambda / 2.0) ** 2
    )
    distance = 2.0 * radius_m * math.asin(min(1.0, math.sqrt(haversine)))
    y = math.sin(delta_lambda) * math.cos(phi_b)
    x = (
        math.cos(phi_a) * math.sin(phi_b)
        - math.sin(phi_a) * math.cos(phi_b) * math.cos(delta_lambda)
    )
    bearing = math.degrees(math.atan2(y, x)) % 360.0
    return distance, bearing


def _interpolate_optional(
    first: float | None, second: float | None, fraction: float
) -> float | None:
    if first is None or second is None:
        return None
    return first + (second - first) * fraction


def interpolate_track_observation(
    track: TropicalCycloneTrack, valid_time: datetime
) -> TropicalCycloneObservation:
    """Return an exact or great-circle-interpolated track fix.

    The requested time must lie within the supplied agency track. Interpolation
    is between adjacent observations only; extrapolation is deliberately
    rejected. Position follows a spherical great-circle arc, while available
    scalar intensity measurements are linearly interpolated. Translation speed
    and bearing are derived from the bracketing positions, not copied from
    agency fields.
    """
    if not isinstance(track, TropicalCycloneTrack):
        raise TypeError("track must be a TropicalCycloneTrack")
    if (
        not isinstance(valid_time, datetime)
        or valid_time.tzinfo is None
        or valid_time.utcoffset() is None
    ):
        raise ValueError("valid_time must be timezone-aware")
    target = valid_time.astimezone(timezone.utc)
    observations = track.observations
    if target < observations[0].observed_at or target > observations[-1].observed_at:
        raise ValueError(
            "valid_time lies outside the supplied track; extrapolation is not allowed"
        )

    for observation in observations:
        if observation.observed_at == target:
            return observation

    for first, second in zip(observations, observations[1:]):
        if first.observed_at < target < second.observed_at:
            duration = (second.observed_at - first.observed_at).total_seconds()
            elapsed = (target - first.observed_at).total_seconds()
            fraction = elapsed / duration
            phi_a = math.radians(first.latitude_degrees)
            lambda_a = math.radians(first.longitude_degrees)
            phi_b = math.radians(second.latitude_degrees)
            lambda_b = math.radians(second.longitude_degrees)
            vector_a = (
                math.cos(phi_a) * math.cos(lambda_a),
                math.cos(phi_a) * math.sin(lambda_a),
                math.sin(phi_a),
            )
            vector_b = (
                math.cos(phi_b) * math.cos(lambda_b),
                math.cos(phi_b) * math.sin(lambda_b),
                math.sin(phi_b),
            )
            dot = max(
                -1.0,
                min(1.0, sum(a * b for a, b in zip(vector_a, vector_b))),
            )
            omega = math.acos(dot)
            if omega < 1e-12:
                latitude = first.latitude_degrees + (
                    second.latitude_degrees - first.latitude_degrees
                ) * fraction
                longitude_delta = (
                    second.longitude_degrees - first.longitude_degrees + 180.0
                ) % 360.0 - 180.0
                longitude = (
                    first.longitude_degrees + longitude_delta * fraction + 180.0
                ) % 360.0 - 180.0
            else:
                denominator = math.sin(omega)
                weight_a = math.sin((1.0 - fraction) * omega) / denominator
                weight_b = math.sin(fraction * omega) / denominator
                vector = tuple(
                    weight_a * a + weight_b * b
                    for a, b in zip(vector_a, vector_b)
                )
                latitude = math.degrees(
                    math.atan2(vector[2], math.hypot(vector[0], vector[1]))
                )
                longitude = math.degrees(math.atan2(vector[1], vector[0]))
            distance_m, bearing = _great_circle_distance_and_bearing(
                first.latitude_degrees,
                first.longitude_degrees,
                second.latitude_degrees,
                second.longitude_degrees,
            )
            return TropicalCycloneObservation(
                observed_at=target,
                latitude_degrees=latitude,
                longitude_degrees=longitude,
                source_agency=first.source_agency,
                maximum_sustained_wind_m_s=_interpolate_optional(
                    first.maximum_sustained_wind_m_s,
                    second.maximum_sustained_wind_m_s,
                    fraction,
                ),
                wind_averaging_period_seconds=(
                    first.wind_averaging_period_seconds
                    if first.wind_averaging_period_seconds
                    == second.wind_averaging_period_seconds
                    else None
                ),
                central_pressure_pa=_interpolate_optional(
                    first.central_pressure_pa, second.central_pressure_pa, fraction
                ),
                radius_maximum_winds_m=_interpolate_optional(
                    first.radius_maximum_winds_m,
                    second.radius_maximum_winds_m,
                    fraction,
                ),
                translation_speed_m_s=distance_m / duration,
                translation_bearing_degrees=bearing,
                source_record_id=None,
                coordinate_source="great_circle_interpolation",
            )

    raise ValueError("valid_time could not be bracketed by track observations")
