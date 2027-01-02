"""ERA5 hourly total-precipitation reader and interval-aware raster adapter.

ERA5 HRES atmospheric forecasts (stream=oper) use one-hour forecast steps.
For accumulated total precipitation (tp), each forecast value is the amount
accumulated since the preceding step and is valid at the interval end. This
module preserves that convention explicitly: a value at valid_time T forces
the model interval [T-1h, T), and metres are converted to millimetres.
"""

from __future__ import annotations

import datetime
import hashlib
import math
import pathlib
from dataclasses import dataclass
from datetime import timedelta

import social_dynamics_simulation.environment.observations.era5 as era5
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer


def _sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _metadata_value(nc, variable, *names):
    for owner in (variable, nc):
        for name in names:
            if hasattr(owner, name):
                return getattr(owner, name)
    return None


@dataclass(frozen=True, slots=True)
class ERA5PrecipitationHourlyDiagnostic:
    """Area-aware source-grid diagnostics for one hourly precipitation amount."""

    interval_start_utc: datetime.datetime
    interval_end_utc: datetime.datetime
    valid_cell_count: int
    valid_area_m2: float
    area_mean_precipitation_mm: float | None
    precipitation_volume_m3: float | None
    maximum_cell_precipitation_mm: float | None
    maximum_cell_latitude: float | None
    maximum_cell_longitude: float | None
    wet_area_fraction: float | None
    precipitation_centroid_latitude: float | None
    precipitation_centroid_longitude: float | None
    centroid_displacement_km: float | None


@dataclass(frozen=True, slots=True)
class ERA5PrecipitationDataset:
    """Validated hourly tp accumulations, indexed by interval-end valid time."""

    timestamps_utc: tuple[datetime.datetime, ...]
    latitude_degrees_north: tuple[float, ...]
    longitude_degrees_east: tuple[float, ...]
    precipitation_m: object
    source_sha256: str
    source_stream: str
    step_type: str = "accum"
    step_units: int = 1
    data_type: str = "fc"

    def __post_init__(self) -> None:
        np = era5._numpy()
        if not self.timestamps_utc:
            raise ValueError("precipitation dataset must contain timestamps")
        if any(
            timestamp.tzinfo is None or timestamp.utcoffset() is None
            for timestamp in self.timestamps_utc
        ):
            raise ValueError("precipitation timestamps must be timezone-aware")
        timestamps = tuple(
            timestamp.astimezone(datetime.timezone.utc)
            for timestamp in self.timestamps_utc
        )
        if any(
            later - earlier != timedelta(hours=1)
            for earlier, later in zip(timestamps, timestamps[1:])
        ):
            raise ValueError(
                "precipitation valid times must be consecutive hourly records"
            )
        object.__setattr__(self, "timestamps_utc", timestamps)
        if self.source_stream != "oper":
            raise ValueError(
                "ERA5 precipitation requires HRES atmospheric stream 'oper'"
            )
        if self.step_type != "accum" or self.step_units != 1 or self.data_type != "fc":
            raise ValueError("tp metadata must identify hourly forecast accumulations")
        if (
            not isinstance(self.source_sha256, str)
            or len(self.source_sha256) != 64
            or any(c not in "0123456789abcdefABCDEF" for c in self.source_sha256)
        ):
            raise ValueError("source_sha256 must be a SHA-256 hex digest")
        latitudes = era5._validate_axis(
            self.latitude_degrees_north,
            name="latitude_degrees_north",
            lower=-90.0,
            upper=90.0,
        )
        longitudes = era5._validate_axis(
            self.longitude_degrees_east,
            name="longitude_degrees_east",
            lower=-180.0,
            upper=180.0,
        )
        object.__setattr__(self, "latitude_degrees_north", latitudes)
        object.__setattr__(self, "longitude_degrees_east", longitudes)
        values = np.asarray(self.precipitation_m, dtype=np.float32)
        expected = (len(timestamps), len(latitudes), len(longitudes))
        if values.shape != expected:
            raise ValueError(f"tp shape must be {expected}")
        if np.isinf(values).any() or np.any(values[np.isfinite(values)] < 0):
            raise ValueError("tp values must be non-negative finite amounts or missing")
        values = values.copy()
        values.setflags(write=False)
        object.__setattr__(self, "precipitation_m", values)

    def hourly_spatial_diagnostics(
        self, *, wet_threshold_mm: float = 0.1
    ) -> tuple["ERA5PrecipitationHourlyDiagnostic", ...]:
        """Summarise source-grid rainfall amount, area and movement per hour.

        Cell areas use spherical latitude/longitude bounds inferred from the
        regular coordinate centres. These diagnostics describe the source grid;
        they do not imply conservative remapping to a model grid.
        """
        np = era5._numpy()
        if not math.isfinite(wet_threshold_mm) or wet_threshold_mm < 0:
            raise ValueError("wet_threshold_mm must be finite and non-negative")

        latitudes = np.asarray(self.latitude_degrees_north, dtype=np.float64)
        longitudes = np.asarray(self.longitude_degrees_east, dtype=np.float64)
        latitude_edges = np.empty(len(latitudes) + 1, dtype=np.float64)
        latitude_edges[1:-1] = (latitudes[:-1] + latitudes[1:]) / 2.0
        latitude_edges[0] = latitudes[0] + (latitudes[0] - latitudes[1]) / 2.0
        latitude_edges[-1] = latitudes[-1] + (latitudes[-1] - latitudes[-2]) / 2.0
        latitude_edges = np.clip(latitude_edges, -90.0, 90.0)
        latitude_band_area = np.abs(np.diff(np.sin(np.deg2rad(latitude_edges))))
        longitude_width = abs(longitudes[1] - longitudes[0])
        earth_radius_m = 6_371_000.0
        cell_areas_m2 = (
            earth_radius_m**2
            * math.radians(longitude_width)
            * latitude_band_area[:, np.newaxis]
        )
        cell_areas_m2 = np.broadcast_to(
            cell_areas_m2, (len(latitudes), len(longitudes))
        )

        diagnostics = []
        previous_centroid = None
        for index, precipitation_m in enumerate(self.precipitation_m):
            valid = np.isfinite(precipitation_m)
            valid_count = int(np.count_nonzero(valid))
            valid_area_m2 = float(np.sum(cell_areas_m2[valid]))
            if valid_count == 0:
                diagnostics.append(
                    ERA5PrecipitationHourlyDiagnostic(
                        interval_start_utc=self.timestamps_utc[index]
                        - timedelta(hours=1),
                        interval_end_utc=self.timestamps_utc[index],
                        valid_cell_count=0,
                        valid_area_m2=0.0,
                        area_mean_precipitation_mm=None,
                        precipitation_volume_m3=None,
                        maximum_cell_precipitation_mm=None,
                        maximum_cell_latitude=None,
                        maximum_cell_longitude=None,
                        wet_area_fraction=None,
                        precipitation_centroid_latitude=None,
                        precipitation_centroid_longitude=None,
                        centroid_displacement_km=None,
                    )
                )
                previous_centroid = None
                continue

            depth_mm = precipitation_m.astype(np.float64) * 1000.0
            valid_depth = depth_mm[valid]
            valid_areas = cell_areas_m2[valid]
            volume_m3 = float(np.sum(valid_depth * valid_areas) / 1000.0)
            mean_depth_mm = volume_m3 * 1000.0 / valid_area_m2
            wet = valid & (depth_mm >= wet_threshold_mm)
            wet_area_fraction = float(np.sum(cell_areas_m2[wet]) / valid_area_m2)

            valid_positions = np.argwhere(valid)
            maximum_position = valid_positions[int(np.argmax(valid_depth))]
            maximum_row, maximum_column = (
                int(maximum_position[0]),
                int(maximum_position[1]),
            )
            maximum_depth_mm = float(depth_mm[maximum_row, maximum_column])

            positive_weights = np.where(valid, depth_mm * cell_areas_m2, 0.0)
            total_weight = float(np.sum(positive_weights))
            centroid_latitude = None
            centroid_longitude = None
            displacement_km = None
            if total_weight > 0.0:
                latitude_radians = np.deg2rad(latitudes)[:, np.newaxis]
                longitude_radians = np.deg2rad(longitudes)[np.newaxis, :]
                x = float(
                    np.sum(
                        positive_weights
                        * np.cos(latitude_radians)
                        * np.cos(longitude_radians)
                    )
                )
                y = float(
                    np.sum(
                        positive_weights
                        * np.cos(latitude_radians)
                        * np.sin(longitude_radians)
                    )
                )
                z = float(np.sum(positive_weights * np.sin(latitude_radians)))
                centroid_longitude = math.degrees(math.atan2(y, x))
                if min(self.longitude_degrees_east) >= 0.0:
                    centroid_longitude %= 360.0
                centroid_latitude = math.degrees(math.atan2(z, math.hypot(x, y)))
                current_centroid = (centroid_latitude, centroid_longitude)
                if previous_centroid is not None:
                    lat1, lon1 = map(math.radians, previous_centroid)
                    lat2, lon2 = map(math.radians, current_centroid)
                    delta_latitude = lat2 - lat1
                    delta_longitude = lon2 - lon1
                    haversine = (
                        math.sin(delta_latitude / 2.0) ** 2
                        + math.cos(lat1)
                        * math.cos(lat2)
                        * math.sin(delta_longitude / 2.0) ** 2
                    )
                    displacement_km = (
                        2.0
                        * earth_radius_m
                        * math.asin(math.sqrt(min(1.0, haversine)))
                        / 1000.0
                    )
                previous_centroid = current_centroid
            else:
                previous_centroid = None

            diagnostics.append(
                ERA5PrecipitationHourlyDiagnostic(
                    interval_start_utc=self.timestamps_utc[index] - timedelta(hours=1),
                    interval_end_utc=self.timestamps_utc[index],
                    valid_cell_count=valid_count,
                    valid_area_m2=valid_area_m2,
                    area_mean_precipitation_mm=mean_depth_mm,
                    precipitation_volume_m3=volume_m3,
                    maximum_cell_precipitation_mm=maximum_depth_mm,
                    maximum_cell_latitude=float(latitudes[maximum_row]),
                    maximum_cell_longitude=float(longitudes[maximum_column]),
                    wet_area_fraction=wet_area_fraction,
                    precipitation_centroid_latitude=centroid_latitude,
                    precipitation_centroid_longitude=centroid_longitude,
                    centroid_displacement_km=displacement_km,
                )
            )
        return tuple(diagnostics)

    def source_cell_index_map(
        self, grid: GridSpec, *, model_crs: str
    ) -> tuple[tuple[tuple[int, int] | None, ...], ...]:
        """Map model cell centres to nearest source cells, preserving outside extent."""
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        try:
            from pyproj import CRS, Transformer
        except ImportError as error:
            raise RuntimeError(
                "ERA5 precipitation remapping requires pyproj"
            ) from error
        crs = CRS.from_user_input(model_crs)
        if not crs.is_projected or len(crs.axis_info) < 2:
            raise ValueError("model_crs must be a projected CRS")
        if any(
            not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
            for axis in crs.axis_info[:2]
        ):
            raise ValueError("model_crs must use metres on both horizontal axes")
        transformer = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)

        def nearest(axis, value):
            ascending = axis[0] < axis[-1]
            ordered = axis if ascending else tuple(reversed(axis))
            spacing = abs(ordered[1] - ordered[0])
            if value < ordered[0] - spacing / 2 or value > ordered[-1] + spacing / 2:
                return None
            index = min(range(len(ordered)), key=lambda i: abs(ordered[i] - value))
            return index if ascending else len(axis) - 1 - index

        rows = []
        for row in range(grid.rows):
            mapped = []
            for column in range(grid.columns):
                x, y = grid.cell_centre((row, column))
                longitude, latitude = transformer.transform(x, y, errcheck=True)
                source_row = nearest(self.latitude_degrees_north, latitude)
                source_column = nearest(self.longitude_degrees_east, longitude)
                mapped.append(
                    None
                    if source_row is None or source_column is None
                    else (source_row, source_column)
                )
            rows.append(tuple(mapped))
        return tuple(rows)

    def rainfall_schedule(
        self,
        interval_start_utc: datetime.datetime,
        duration_hours: int,
        grid: GridSpec,
        *,
        model_crs: str,
    ) -> tuple[RasterLayer, ...]:
        """Return mm rainfall layers for [start,start+duration), using end-time tp."""
        if interval_start_utc.tzinfo is None or interval_start_utc.utcoffset() is None:
            raise ValueError("interval_start_utc must be timezone-aware")
        start = interval_start_utc.astimezone(datetime.timezone.utc)
        if type(duration_hours) is not int or duration_hours < 1:
            raise ValueError("duration_hours must be a positive integer")
        indices = {
            timestamp: index for index, timestamp in enumerate(self.timestamps_utc)
        }
        source_cells = self.source_cell_index_map(grid, model_crs=model_crs)
        if any(cell is None for row in source_cells for cell in row):
            raise ValueError(
                "model grid extends beyond the precipitation source extent"
            )
        provenance = GeographicSourceMetadata(
            source_id="era5-haiyan-total-precipitation",
            provider="ECMWF / Copernicus Climate Change Service",
            dataset="ERA5 hourly total precipitation, HRES atmospheric forecast",
            product_version="ERA5",
            source_reference="https://doi.org/10.24381/cds.adbb2d47",
            licence_id="Copernicus Climate Change Service licence (CC-BY-4.0)",
            attribution="Contains modified Copernicus Climate Change Service information",
            source_checksum_sha256=self.source_sha256,
            source_crs="EPSG:4326",
            source_extent=(
                min(self.longitude_degrees_east),
                min(self.latitude_degrees_north),
                max(self.longitude_degrees_east),
                max(self.latitude_degrees_north),
            ),
            source_resolution=(
                abs(self.longitude_degrees_east[1] - self.longitude_degrees_east[0]),
                abs(self.latitude_degrees_north[1] - self.latitude_degrees_north[0]),
            ),
            source_nodata_encoding="NetCDF masked/fill values",
            source_semantic="rainfall",
            representation_kind="regular_latitude_longitude_hourly_accumulation",
            acquired_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            vertical_reference_status="not_applicable",
            transformations=(
                GeographicTransformation(
                    operation="select interval-end valid_time; convert metres to millimetres; nearest-neighbour remap",
                    software="Social Dynamics Simulation ERA5 precipitation adapter",
                    software_version="3.0.8",
                    parameters=(
                        ("source_stream", self.source_stream),
                        ("step_type", self.step_type),
                        ("step_units", str(self.step_units)),
                        ("data_type", self.data_type),
                        (
                            "source_acquisition_timestamp",
                            "not present in compact NetCDF metadata",
                        ),
                        ("interval_convention", "(valid_time - 1 hour, valid_time]"),
                        (
                            "model_interval_convention",
                            "[tick_start, tick_start + 1 hour)",
                        ),
                    ),
                ),
            ),
        )
        schedule = []
        for tick in range(duration_hours):
            interval_start = start + timedelta(hours=tick)
            interval_end = interval_start + timedelta(hours=1)
            source_index = indices.get(interval_end)
            if source_index is None:
                raise ValueError(
                    f"precipitation source lacks interval ending {interval_end.isoformat()}"
                )
            values = []
            for row in source_cells:
                mapped_row = []
                for cell in row:
                    source_row, source_column = cell
                    value = float(
                        self.precipitation_m[source_index, source_row, source_column]
                    )
                    mapped_row.append(None if math.isnan(value) else value * 1000.0)
                values.append(tuple(mapped_row))
            schedule.append(
                RasterLayer(
                    layer_id=f"era5-tp-{interval_start:%Y%m%dT%H%M%SZ}",
                    semantic="rainfall",
                    unit="mm",
                    values=tuple(values),
                    provenance=provenance,
                )
            )
        return tuple(schedule)


def read_era5_total_precipitation_netcdf(
    path: str | pathlib.Path,
    *,
    source_stream: str,
) -> ERA5PrecipitationDataset:
    """Read a cfgrib-converted ERA5 tp NetCDF without losing interval meaning."""
    np = era5._numpy()
    source = pathlib.Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    try:
        from netCDF4 import Dataset, num2date
    except ImportError as error:
        raise RuntimeError(
            "ERA5 precipitation import requires the optional 'era5' dependencies"
        ) from error

    try:
        with Dataset(source, mode="r") as nc:
            if "tp" not in nc.variables:
                raise ValueError("ERA5 precipitation NetCDF must contain variable 'tp'")
            variable = nc.variables["tp"]
            units = str(getattr(variable, "units", "")).strip().lower()
            if units not in {"m", "metre", "metres", "meter", "meters"}:
                raise ValueError(f"tp units must be metres, found {units!r}")
            step_type = str(
                _metadata_value(nc, variable, "GRIB_stepType", "stepType") or ""
            )
            step_units = _metadata_value(nc, variable, "GRIB_stepUnits", "stepUnits")
            data_type = str(
                _metadata_value(nc, variable, "GRIB_dataType", "dataType") or ""
            )
            parameter_id = _metadata_value(nc, variable, "GRIB_paramId", "paramId")
            if step_type != "accum":
                raise ValueError("tp GRIB_stepType must be 'accum'")
            if step_units is None or int(step_units) != 1:
                raise ValueError("tp GRIB_stepUnits must identify hours (1)")
            if data_type != "fc":
                raise ValueError("tp GRIB dataType must identify forecast data ('fc')")
            if parameter_id is not None and int(parameter_id) != 228:
                raise ValueError("tp GRIB parameter ID must be 228")

            time_name = next(
                (name for name in ("valid_time", "time") if name in nc.variables), None
            )
            latitude_name = next(
                (name for name in ("latitude", "lat") if name in nc.variables), None
            )
            longitude_name = next(
                (name for name in ("longitude", "lon") if name in nc.variables), None
            )
            if not all((time_name, latitude_name, longitude_name)):
                raise ValueError("tp NetCDF must provide time, latitude and longitude")
            time_variable = nc.variables[time_name]
            if len(time_variable.dimensions) != 1 or not hasattr(
                time_variable, "units"
            ):
                raise ValueError(
                    "tp valid_time must be a one-dimensional CF time coordinate"
                )
            calendar = getattr(time_variable, "calendar", "standard")
            decoded = num2date(
                time_variable[:],
                units=time_variable.units,
                calendar=calendar,
                only_use_cftime_datetimes=False,
                only_use_python_datetimes=True,
            )
            timestamps = tuple(
                datetime.datetime(
                    value.year,
                    value.month,
                    value.day,
                    value.hour,
                    value.minute,
                    value.second,
                    value.microsecond,
                    tzinfo=datetime.timezone.utc,
                )
                for value in decoded
            )
            lat_var, lon_var = nc.variables[latitude_name], nc.variables[longitude_name]
            latitudes = era5._validate_axis(
                lat_var[:], name="latitude_degrees_north", lower=-90, upper=90
            )
            longitudes = era5._validate_axis(
                lon_var[:], name="longitude_degrees_east", lower=-180, upper=180
            )
            dimensions = list(variable.dimensions)
            values = np.ma.asarray(variable[:])
            for optional_dimension in ("expver", "number"):
                if optional_dimension in dimensions:
                    axis = dimensions.index(optional_dimension)
                    if values.shape[axis] != 1:
                        raise ValueError(
                            f"tp {optional_dimension} dimension must be singleton"
                        )
                    values = np.take(values, 0, axis=axis)
                    dimensions.pop(axis)
            time_dimension = time_variable.dimensions[0]
            lat_dimension = lat_var.dimensions[0]
            lon_dimension = lon_var.dimensions[0]
            expected = {time_dimension, lat_dimension, lon_dimension}
            if len(dimensions) != 3 or set(dimensions) != expected:
                raise ValueError("tp dimensions must be time, latitude and longitude")
            values = np.ma.filled(values, np.nan).astype(np.float32)
            values = np.transpose(
                values,
                (
                    dimensions.index(time_dimension),
                    dimensions.index(lat_dimension),
                    dimensions.index(lon_dimension),
                ),
            )
    except (OSError, RuntimeError) as error:
        if isinstance(error, RuntimeError) and "optional 'era5'" in str(error):
            raise
        raise ValueError("file is not a readable ERA5 precipitation NetCDF") from error

    return ERA5PrecipitationDataset(
        timestamps_utc=timestamps,
        latitude_degrees_north=latitudes,
        longitude_degrees_east=longitudes,
        precipitation_m=values,
        source_sha256=_sha256(source),
        source_stream=source_stream,
        step_type=step_type,
        step_units=int(step_units),
        data_type=data_type,
    )
