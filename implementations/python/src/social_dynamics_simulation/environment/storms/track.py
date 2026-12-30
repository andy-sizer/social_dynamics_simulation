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
            raise ValueError(
                "translation_speed_m_s must be finite and non-negative"
            )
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
