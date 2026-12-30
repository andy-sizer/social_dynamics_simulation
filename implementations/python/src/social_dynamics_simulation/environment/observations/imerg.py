"""Provider-specific adapter for decoded GPM IMERG V07 half-hourly data.

This module accepts arrays decoded from an IMERG granule and already remapped
onto the canonical model grid. It does not download files or perform spatial
interpolation. The original rate and uncertainty remain available alongside
the interval-depth layer used for hydrological comparison.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Literal

from social_dynamics_simulation.geography.importers.raster import (
    build_imported_raster_layer,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
)
from social_dynamics_simulation.geography.world import (
    GridSpec,
    RasterLayer,
    RasterValues,
)

IMERG_RUN = Literal["Early", "Late", "Final"]
IMERG_V07_PRECIPITATION_PATH = "Grid/precipitation"
_HALF_HOUR = timedelta(minutes=30)


def _normalise_timestamp(value: datetime, name: str) -> datetime:
    if not isinstance(value, datetime):
        raise ValueError(f"{name} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _validate_raster(
    values: RasterValues,
    *,
    name: str,
    non_negative: bool,
) -> tuple[int, int]:
    if not isinstance(values, tuple) or not values:
        raise ValueError(f"{name} must be a non-empty tuple of rows")
    width = None
    for row in values:
        if not isinstance(row, tuple) or not row:
            raise ValueError(f"{name} rows must be non-empty tuples")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f"{name} rows must have equal lengths")
        for value in row:
            if value is None:
                continue
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or (non_negative and value < 0)
            ):
                qualifier = "finite and non-negative" if non_negative else "finite"
                raise ValueError(f"{name} values must be {qualifier} or None")
    return len(values), width


@dataclass(frozen=True, slots=True)
class IMERGPrecipitationObservation:
    """One decoded, grid-aligned IMERG V07 half-hour precipitation record.

    Precipitation and random error are rates in mm/hr. The interval-depth
    property converts each rate to the corresponding 30-minute depth
    (rate multiplied by 0.5 hours). None is no-data and remains no-data.
    """

    granule_id: str
    run: Literal["Early", "Late", "Final"]
    interval_start: datetime
    interval_end: datetime
    precipitation_rate_mm_per_hour: RasterValues
    random_error_mm_per_hour: RasterValues | None = None
    precipitation_quality_index: RasterValues | None = None
    variable_path: str = IMERG_V07_PRECIPITATION_PATH
    units: str = "mm/hr"
    product_version: str = "V07"

    def __post_init__(self) -> None:
        if not isinstance(self.granule_id, str) or not self.granule_id.strip():
            raise ValueError("granule_id must be a non-empty string")
        if self.run not in ("Early", "Late", "Final"):
            raise ValueError("run must be Early, Late or Final")
        if self.product_version != "V07":
            raise ValueError("this adapter supports IMERG product version V07 only")
        if self.variable_path != IMERG_V07_PRECIPITATION_PATH:
            raise ValueError(
                "IMERG V07 precipitation variable must be Grid/precipitation"
            )
        if self.units != "mm/hr":
            raise ValueError("IMERG V07 precipitation rate units must be mm/hr")

        start = _normalise_timestamp(self.interval_start, "interval_start")
        end = _normalise_timestamp(self.interval_end, "interval_end")
        if start.minute not in (0, 30) or start.second or start.microsecond:
            raise ValueError(
                "IMERG V07 intervals must begin on a UTC half-hour boundary"
            )
        if end - start != _HALF_HOUR:
            raise ValueError(
                "IMERG V07 observation interval must be exactly 30 minutes"
            )
        object.__setattr__(self, "interval_start", start)
        object.__setattr__(self, "interval_end", end)

        shape = _validate_raster(
            self.precipitation_rate_mm_per_hour,
            name="precipitation_rate_mm_per_hour",
            non_negative=True,
        )
        for values, name, non_negative in (
            (self.random_error_mm_per_hour, "random_error_mm_per_hour", True),
            (self.precipitation_quality_index, "precipitation_quality_index", False),
        ):
            if values is None:
                continue
            if _validate_raster(values, name=name, non_negative=non_negative) != shape:
                raise ValueError(f"{name} shape must match precipitation raster")

    @property
    def interval_depth_mm(self) -> RasterValues:
        """Return half-hour accumulation depth; preserve no-data cells."""
        return tuple(
            tuple(None if rate is None else rate * 0.5 for rate in row)
            for row in self.precipitation_rate_mm_per_hour
        )

    @property
    def random_error_depth_mm(self) -> RasterValues | None:
        """Return the half-hour random-error depth equivalent, if supplied."""
        if self.random_error_mm_per_hour is None:
            return None
        return tuple(
            tuple(None if rate is None else rate * 0.5 for rate in row)
            for row in self.random_error_mm_per_hour
        )

    def to_rainfall_layer(
        self,
        grid: GridSpec,
        provenance: GeographicSourceMetadata,
        *,
        layer_id: str | None = None,
    ) -> RasterLayer:
        """Build a provenance-bearing rainfall-depth layer on the model grid.

        The supplied arrays must already have been spatially remapped to grid.
        The remapping method and source grid must be recorded in provenance.
        """
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if _validate_raster(
            self.interval_depth_mm,
            name="interval_depth_mm",
            non_negative=True,
        ) != (grid.rows, grid.columns):
            raise ValueError("remapped IMERG raster shape must match model grid")
        return build_imported_raster_layer(
            grid,
            layer_id=layer_id or f"imerg:{self.granule_id}",
            semantic="rainfall",
            unit="mm",
            values=self.interval_depth_mm,
            provenance=provenance,
        )
