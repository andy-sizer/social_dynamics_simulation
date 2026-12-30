"""Provider-specific adapter for decoded GPM IMERG V07 half-hourly data.

This module decodes IMERG granules, converts half-hourly rates to interval
depths, and supports explicit nearest-cell and polygon-overlap area-weighted
mapping to projected model grids. It does not download files or perform
implicit resampling. Original rates and uncertainty remain available
alongside the interval-depth layer used for hydrological comparison.
"""

from __future__ import annotations

import importlib
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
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


@dataclass(frozen=True, slots=True)
class IMERGAreaWeightedRemapping:
    """Area-weighted rainfall layer plus valid source-coverage fractions."""

    rainfall_layer: RasterLayer
    coverage_fraction: RasterValues

    def __post_init__(self) -> None:
        if not isinstance(self.rainfall_layer, RasterLayer):
            raise TypeError("rainfall_layer must be a RasterLayer")
        if not isinstance(self.coverage_fraction, tuple):
            raise ValueError("coverage_fraction must be a tuple of rows")
        if len(self.coverage_fraction) != self.rainfall_layer.shape[0]:
            raise ValueError("coverage_fraction rows must match rainfall layer")
        for row in self.coverage_fraction:
            if not isinstance(row, tuple) or len(row) != self.rainfall_layer.shape[1]:
                raise ValueError("coverage_fraction columns must match rainfall layer")
            for value in row:
                if (
                    isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                    or not 0.0 <= value <= 1.0 + 1e-9
                ):
                    raise ValueError(
                        "coverage fractions must be finite numbers between 0 and 1"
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
    run: IMERG_RUN
    interval_start: datetime
    interval_end: datetime
    precipitation_rate_mm_per_hour: RasterValues
    random_error_mm_per_hour: RasterValues | None = None
    precipitation_quality_index: RasterValues | None = None
    variable_path: str = IMERG_V07_PRECIPITATION_PATH
    units: str = "mm/hr"
    product_version: str = "V07"
    latitude_centres_degrees: tuple[float, ...] | None = None
    longitude_centres_degrees: tuple[float, ...] | None = None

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

        if (self.latitude_centres_degrees is None) != (
            self.longitude_centres_degrees is None
        ):
            raise ValueError(
                "source latitude and longitude coordinates must be supplied together"
            )
        if self.latitude_centres_degrees is not None:
            if (
                len(self.latitude_centres_degrees) != shape[0]
                or len(self.longitude_centres_degrees) != shape[1]
            ):
                raise ValueError(
                    "source coordinate lengths must match precipitation raster"
                )
            for coordinate in self.latitude_centres_degrees:
                if not math.isfinite(coordinate) or not -90 <= coordinate <= 90:
                    raise ValueError(
                        "source latitudes must be finite geographic degrees"
                    )
            for coordinate in self.longitude_centres_degrees:
                if not math.isfinite(coordinate) or not -180 <= coordinate <= 180:
                    raise ValueError(
                        "source longitudes must be finite degrees in [-180, 180]"
                    )
            if any(
                later <= earlier
                for earlier, later in zip(
                    self.latitude_centres_degrees,
                    self.latitude_centres_degrees[1:],
                    strict=False,
                )
            ):
                raise ValueError("source latitude centres must be strictly ascending")
            if any(
                later <= earlier
                for earlier, later in zip(
                    self.longitude_centres_degrees,
                    self.longitude_centres_degrees[1:],
                    strict=False,
                )
            ):
                raise ValueError("source longitude centres must be strictly ascending")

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

    def nearest_source_cell_index_map(
        self,
        grid: GridSpec,
        *,
        model_crs: str,
    ) -> tuple[tuple[tuple[int, int] | None, ...], ...]:
        """Map model-grid cell centres to nearest IMERG source cells.

        The model grid is expressed in metres in an explicitly supplied
        projected CRS. Cell centres are transformed to EPSG:4326, then sampled
        at the nearest source-cell centre. Cells outside the source grid's
        inferred outer cell bounds map to None. This is nearest-neighbour
        sampling, not area-conservative remapping or bilinear interpolation.
        """
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if not isinstance(model_crs, str) or not model_crs.strip():
            raise ValueError("model_crs must be a non-empty projected CRS")
        if (
            self.latitude_centres_degrees is None
            or self.longitude_centres_degrees is None
        ):
            raise ValueError("source latitude and longitude coordinates are required")

        latitudes = self.latitude_centres_degrees
        longitudes = self.longitude_centres_degrees
        if len(latitudes) < 2 or len(longitudes) < 2:
            raise ValueError(
                "at least two source centres are required on each coordinate axis"
            )

        try:
            from pyproj import CRS, Transformer
        except ImportError as error:
            raise RuntimeError(
                "Projected IMERG remapping requires the optional pyproj dependency"
            ) from error

        try:
            source_crs = CRS.from_user_input(model_crs)
        except Exception as error:
            raise ValueError("model_crs is not a valid coordinate reference") from error
        if not source_crs.is_projected or len(source_crs.axis_info) < 2:
            raise ValueError("model_crs must be a projected CRS with metre units")
        if any(
            not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
            for axis in source_crs.axis_info[:2]
        ):
            raise ValueError("model_crs must use metres on both horizontal axes")
        try:
            transformer = Transformer.from_crs(source_crs, "EPSG:4326", always_xy=True)
        except Exception as error:
            raise ValueError("model_crs cannot be transformed to EPSG:4326") from error

        def nearest_index(coordinates: tuple[float, ...], value: float) -> int | None:
            lower_edge = coordinates[0] - (coordinates[1] - coordinates[0]) / 2.0
            upper_edge = coordinates[-1] + (coordinates[-1] - coordinates[-2]) / 2.0
            if value < lower_edge or value > upper_edge:
                return None
            lower = 0
            upper = len(coordinates)
            while lower < upper:
                middle = (lower + upper) // 2
                if coordinates[middle] < value:
                    lower = middle + 1
                else:
                    upper = middle
            insertion = lower
            if insertion == 0:
                return 0
            if insertion == len(coordinates):
                return len(coordinates) - 1
            before = insertion - 1
            if value - coordinates[before] <= coordinates[insertion] - value:
                return before
            return insertion

        mapped_rows = []
        for row_index in range(grid.rows):
            mapped_row = []
            for column_index in range(grid.columns):
                x, y = grid.cell_centre((row_index, column_index))
                try:
                    longitude, latitude = transformer.transform(x, y, errcheck=True)
                except Exception as error:
                    raise ValueError(
                        "model-grid cell centre could not be transformed to EPSG:4326"
                    ) from error
                if (
                    not math.isfinite(longitude)
                    or not math.isfinite(latitude)
                    or not -180.0 <= longitude <= 180.0
                    or not -90.0 <= latitude <= 90.0
                ):
                    mapped_row.append(None)
                    continue
                source_row = nearest_index(latitudes, latitude)
                source_column = nearest_index(longitudes, longitude)
                if source_row is None or source_column is None:
                    mapped_row.append(None)
                else:
                    mapped_row.append((source_row, source_column))
            mapped_rows.append(tuple(mapped_row))
        return tuple(mapped_rows)

    def area_weighted_rainfall_layer(
        self,
        grid: GridSpec,
        provenance: GeographicSourceMetadata,
        *,
        model_crs: str,
        layer_id: str | None = None,
    ) -> IMERGAreaWeightedRemapping:
        """Remap interval depth by projected source/target polygon overlap.

        Target-cell values are the overlap-area weighted mean of valid source
        interval depths. Coverage reports valid source overlap as a fraction
        of target-cell area; partial coverage is not treated as zero rainfall.
        This is not a strict volume-conserving remapper.
        """
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if not isinstance(provenance, GeographicSourceMetadata):
            raise TypeError("provenance must be GeographicSourceMetadata")
        if not isinstance(model_crs, str) or not model_crs.strip():
            raise ValueError("model_crs must be a non-empty projected CRS")
        if (
            self.latitude_centres_degrees is None
            or self.longitude_centres_degrees is None
        ):
            raise ValueError("source latitude and longitude coordinates are required")

        latitudes = self.latitude_centres_degrees
        longitudes = self.longitude_centres_degrees
        if len(latitudes) < 2 or len(longitudes) < 2:
            raise ValueError(
                "at least two source centres are required on each coordinate axis"
            )

        def regular_step(coordinates: tuple[float, ...], name: str) -> float:
            differences = tuple(
                later - earlier
                for earlier, later in zip(
                    coordinates, coordinates[1:], strict=False
                )
            )
            step = differences[0]
            if any(
                not math.isclose(difference, step, rel_tol=1e-6, abs_tol=1e-9)
                for difference in differences[1:]
            ):
                raise ValueError(f"source {name} centres must be regularly spaced")
            return step

        latitude_step = regular_step(latitudes, "latitude")
        longitude_step = regular_step(longitudes, "longitude")

        try:
            pyproj = importlib.import_module("pyproj")
        except ImportError as error:
            raise RuntimeError(
                "Area-weighted IMERG remapping requires the optional pyproj dependency"
            ) from error
        try:
            shapely_geometry = importlib.import_module("shapely.geometry")
            shapely_ops = importlib.import_module("shapely.ops")
            shapely_strtree = importlib.import_module("shapely.strtree")
        except ImportError as error:
            raise RuntimeError(
                "Area-weighted IMERG remapping requires the optional shapely dependency"
            ) from error

        Polygon = shapely_geometry.Polygon
        box = shapely_geometry.box
        transform_geometry = shapely_ops.transform
        STRtree = shapely_strtree.STRtree
        try:
            target_crs = pyproj.CRS.from_user_input(model_crs)
        except Exception as error:
            raise ValueError("model_crs is not a valid coordinate reference") from error
        if not target_crs.is_projected or len(target_crs.axis_info) < 2:
            raise ValueError("model_crs must be a projected CRS with metre units")
        if any(
            not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
            for axis in target_crs.axis_info[:2]
        ):
            raise ValueError("model_crs must use metres on both horizontal axes")
        transformer = pyproj.Transformer.from_crs(
            "EPSG:4326", target_crs, always_xy=True
        )

        source_depths = self.interval_depth_mm
        source_geometries = []
        source_values = []
        edge_segments = 4
        for row_index, latitude in enumerate(latitudes):
            south = latitude - latitude_step / 2.0
            north = latitude + latitude_step / 2.0
            for column_index, longitude in enumerate(longitudes):
                depth = source_depths[row_index][column_index]
                if depth is None:
                    continue
                west = longitude - longitude_step / 2.0
                east = longitude + longitude_step / 2.0
                coordinates = []
                for index in range(edge_segments + 1):
                    fraction = index / edge_segments
                    coordinates.append((west + fraction * longitude_step, south))
                for index in range(edge_segments + 1):
                    fraction = index / edge_segments
                    coordinates.append((east, south + fraction * latitude_step))
                for index in range(edge_segments + 1):
                    fraction = index / edge_segments
                    coordinates.append((east - fraction * longitude_step, north))
                for index in range(edge_segments + 1):
                    fraction = index / edge_segments
                    coordinates.append((west, north - fraction * latitude_step))
                coordinates.append(coordinates[0])
                source_polygon = transform_geometry(
                    transformer.transform, Polygon(coordinates)
                )
                if source_polygon.is_empty or not source_polygon.is_valid:
                    raise ValueError("an IMERG source cell produced invalid geometry")
                source_geometries.append(source_polygon)
                source_values.append(float(depth))
        spatial_index = STRtree(source_geometries) if source_geometries else None

        rainfall_rows = []
        coverage_rows = []
        target_cell_area = grid.cell_size_m**2
        for row_index in range(grid.rows):
            rainfall_row = []
            coverage_row = []
            south = grid.origin_y_m + row_index * grid.cell_size_m
            north = south + grid.cell_size_m
            for column_index in range(grid.columns):
                west = grid.origin_x_m + column_index * grid.cell_size_m
                east = west + grid.cell_size_m
                target_cell = box(west, south, east, north)
                weighted_depth = 0.0
                valid_area = 0.0
                if spatial_index is not None:
                    for source_index in spatial_index.query(target_cell):
                        source_index = int(source_index)
                        source_polygon = source_geometries[source_index]
                        overlap_area = source_polygon.intersection(target_cell).area
                        if overlap_area > 0.0:
                            weighted_depth += (
                                source_values[source_index] * overlap_area
                            )
                            valid_area += overlap_area
                coverage_row.append(
                    min(1.0, max(0.0, valid_area / target_cell_area))
                )
                rainfall_row.append(
                    weighted_depth / valid_area if valid_area > 0.0 else None
                )
            rainfall_rows.append(tuple(rainfall_row))
            coverage_rows.append(tuple(coverage_row))

        rainfall_layer = build_imported_raster_layer(
            grid,
            layer_id=layer_id or f"imerg-area-weighted:{self.granule_id}",
            semantic="rainfall",
            unit="mm",
            values=tuple(rainfall_rows),
            provenance=provenance,
        )
        return IMERGAreaWeightedRemapping(
            rainfall_layer=rainfall_layer,
            coverage_fraction=tuple(coverage_rows),
        )

    def to_rainfall_layer(
        self,
        grid: GridSpec,
        provenance: GeographicSourceMetadata,
        *,
        source_cell_indices: tuple[tuple[tuple[int, int] | None, ...], ...]
        | None = None,
        layer_id: str | None = None,
    ) -> RasterLayer:
        """Build a provenance-bearing rainfall-depth layer on the model grid.

        Supply arrays already remapped to the model grid, or provide an
        explicit target-cell to source-cell index map. The latter performs
        nearest-cell selection only; it does not infer a CRS transformation.
        Record the source grid and remapping method in provenance.
        """
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        source_depth = self.interval_depth_mm
        if source_cell_indices is None:
            if _validate_raster(
                source_depth,
                name="interval_depth_mm",
                non_negative=True,
            ) != (grid.rows, grid.columns):
                raise ValueError("remapped IMERG raster shape must match model grid")
            values = source_depth
        else:
            if (
                not isinstance(source_cell_indices, tuple)
                or len(source_cell_indices) != grid.rows
            ):
                raise ValueError("source_cell_indices must match model grid rows")
            remapped_rows = []
            for row in source_cell_indices:
                if not isinstance(row, tuple) or len(row) != grid.columns:
                    raise ValueError(
                        "source_cell_indices must match model grid columns"
                    )
                remapped_row = []
                for source_cell in row:
                    if source_cell is None:
                        remapped_row.append(None)
                        continue
                    if (
                        not isinstance(source_cell, tuple)
                        or len(source_cell) != 2
                        or any(type(index) is not int for index in source_cell)
                    ):
                        raise ValueError(
                            "source cell indices must be integer row/column pairs"
                        )
                    source_row, source_column = source_cell
                    if not (
                        0 <= source_row < len(source_depth)
                        and 0 <= source_column < len(source_depth[0])
                    ):
                        raise ValueError("source cell index lies outside IMERG raster")
                    remapped_row.append(source_depth[source_row][source_column])
                remapped_rows.append(tuple(remapped_row))
            values = tuple(remapped_rows)
        return build_imported_raster_layer(
            grid,
            layer_id=layer_id or f"imerg:{self.granule_id}",
            semantic="rainfall",
            unit="mm",
            values=values,
            provenance=provenance,
        )


def read_imerg_v07_hdf5(
    source: str | Path,
    *,
    run: IMERG_RUN,
    latitude_bounds: tuple[float, float],
    longitude_bounds: tuple[float, float],
) -> IMERGPrecipitationObservation:
    """Decode one IMERG V07 HDF5 granule over an explicit geographic window.

    HDF5 support is optional and requires the h5py extra. IMERG V07 stores
    half-hourly fields as time × longitude × latitude; this reader returns
    latitude-row × longitude-column arrays with coordinates in ascending order.
    Longitude bounds use the -180 to 180 convention. The reader does not reproject
    or resample the source grid; use an explicit source-cell map for model-grid
    nearest-cell selection and record that transformation in source provenance.
    """
    try:
        import h5py
    except ImportError as error:
        raise RuntimeError(
            "Reading IMERG HDF5 requires the optional h5py dependency"
        ) from error

    if (
        not isinstance(latitude_bounds, tuple)
        or len(latitude_bounds) != 2
        or not -90 <= latitude_bounds[0] < latitude_bounds[1] <= 90
    ):
        raise ValueError("latitude_bounds must be an increasing geographic range")
    if (
        not isinstance(longitude_bounds, tuple)
        or len(longitude_bounds) != 2
        or not -180 <= longitude_bounds[0] < longitude_bounds[1] <= 180
    ):
        raise ValueError("longitude_bounds must be an increasing range in [-180, 180]")

    epoch = datetime(1980, 1, 6, tzinfo=timezone.utc)
    with h5py.File(source, "r") as granule:
        grid = granule["Grid"]
        latitudes = tuple(float(value) for value in grid["lat"][:])
        raw_longitudes = tuple(float(value) for value in grid["lon"][:])
        longitudes = tuple((value + 180.0) % 360.0 - 180.0 for value in raw_longitudes)
        lat_indices = sorted(
            (
                index
                for index, value in enumerate(latitudes)
                if latitude_bounds[0] <= value <= latitude_bounds[1]
            ),
            key=lambda index: latitudes[index],
        )
        lon_indices = sorted(
            (
                index
                for index, value in enumerate(longitudes)
                if longitude_bounds[0] <= value <= longitude_bounds[1]
            ),
            key=lambda index: longitudes[index],
        )
        if not lat_indices or not lon_indices:
            raise ValueError(
                "requested geographic window does not intersect IMERG grid"
            )

        bounds = grid["time_bnds"][:]
        if bounds.shape != (1, 2):
            raise ValueError("IMERG granule must contain one pair of time bounds")
        time_units = grid["time_bnds"].attrs.get("units", "")
        if isinstance(time_units, bytes):
            time_units = time_units.decode("ascii")
        if not str(time_units).lower().startswith("seconds since 1980-01-06"):
            raise ValueError("unsupported IMERG time_bnds units")
        start = epoch + timedelta(seconds=float(bounds[0][0]))
        end = epoch + timedelta(seconds=float(bounds[0][1]))

        def read_field(name: str, *, non_negative: bool) -> RasterValues:
            dataset = grid[name]
            dimensions = dataset.attrs.get("DimensionNames", "")
            if isinstance(dimensions, bytes):
                dimensions = dimensions.decode("ascii")
            if str(dimensions).replace(" ", "").lower() != "time,lon,lat":
                raise ValueError(f"IMERG {name} must use time,lon,lat dimensions")
            fill_value = dataset.attrs.get(
                "_FillValue", dataset.attrs.get("CodeMissingValue")
            )
            raw = dataset[0, lon_indices, :][:, lat_indices].T.tolist()
            rows = []
            for row in raw:
                values = []
                for raw_value in row:
                    value = float(raw_value)
                    if (
                        not math.isfinite(value)
                        or (fill_value is not None and value == float(fill_value))
                        or (non_negative and value < 0)
                    ):
                        values.append(None)
                    else:
                        values.append(value)
                rows.append(tuple(values))
            return tuple(rows)

        precipitation = read_field("precipitation", non_negative=True)
        random_error = read_field("randomError", non_negative=True)
        quality_index = read_field("precipitationQualityIndex", non_negative=False)
        selected_latitudes = tuple(latitudes[index] for index in lat_indices)
        selected_longitudes = tuple(longitudes[index] for index in lon_indices)

    return IMERGPrecipitationObservation(
        granule_id=Path(source).name,
        run=run,
        interval_start=start,
        interval_end=end,
        precipitation_rate_mm_per_hour=precipitation,
        random_error_mm_per_hour=random_error,
        precipitation_quality_index=quality_index,
        latitude_centres_degrees=selected_latitudes,
        longitude_centres_degrees=selected_longitudes,
    )
