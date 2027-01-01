"""Direct reader for CF-compliant ERA5 NetCDF instantaneous fields."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path

from social_dynamics_simulation.environment.observations.era5 import (
    ERA5Dataset,
    _FIELD_CONTRACT,
    _numpy,
    _validate_axis,
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_era5_netcdf(path: str | Path) -> ERA5Dataset:
    """Read seven hourly ERA5 instantaneous fields directly from NetCDF.

    Supports CF time coordinates and an optional singleton expver dimension.
    Field arrays are normalised to (time, latitude, longitude); masked/fill
    values are retained as NaN (notably SST over land). The original NetCDF
    checksum is attached to the returned dataset.
    """
    np = _numpy()
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    try:
        from netCDF4 import Dataset, num2date
    except ImportError as error:
        raise RuntimeError(
            "ERA5 NetCDF import requires the optional 'era5' dependencies"
        ) from error

    digest = _sha256(source)
    try:
        with Dataset(source, mode="r") as nc:
            variables = nc.variables
            time_name = next(
                (name for name in ("time", "valid_time") if name in variables), None
            )
            latitude_name = next(
                (name for name in ("latitude", "lat") if name in variables), None
            )
            longitude_name = next(
                (name for name in ("longitude", "lon") if name in variables), None
            )
            if not all((time_name, latitude_name, longitude_name)):
                raise ValueError(
                    "ERA5 NetCDF must provide time, latitude and longitude coordinates"
                )

            time_variable = variables[time_name]
            if len(time_variable.dimensions) != 1 or not hasattr(
                time_variable, "units"
            ):
                raise ValueError("ERA5 time coordinate must be one-dimensional CF time")
            calendar = getattr(time_variable, "calendar", "standard")
            if calendar not in {"standard", "gregorian", "proleptic_gregorian"}:
                raise ValueError(f"unsupported ERA5 time calendar: {calendar}")
            decoded_times = num2date(
                time_variable[:],
                units=time_variable.units,
                calendar=calendar,
                only_use_cftime_datetimes=False,
                only_use_python_datetimes=True,
            )
            timestamps = tuple(
                datetime(
                    value.year,
                    value.month,
                    value.day,
                    value.hour,
                    value.minute,
                    value.second,
                    value.microsecond,
                    tzinfo=timezone.utc,
                )
                for value in decoded_times
            )
            if not timestamps:
                raise ValueError("ERA5 NetCDF contains no time records")

            latitude_variable = variables[latitude_name]
            longitude_variable = variables[longitude_name]
            if (
                len(latitude_variable.dimensions) != 1
                or len(longitude_variable.dimensions) != 1
            ):
                raise ValueError("ERA5 latitude and longitude must be one-dimensional")
            latitude_dimension = latitude_variable.dimensions[0]
            longitude_dimension = longitude_variable.dimensions[0]
            time_dimension = time_variable.dimensions[0]
            latitudes = _validate_axis(
                latitude_variable[:],
                name="latitude_degrees_north",
                lower=-90.0,
                upper=90.0,
            )
            longitudes = _validate_axis(
                longitude_variable[:],
                name="longitude_degrees_east",
                lower=-180.0,
                upper=180.0,
            )

            fields = {}
            for name in _FIELD_CONTRACT:
                if name not in variables:
                    raise ValueError(f"ERA5 NetCDF is missing required field {name}")
                variable = variables[name]
                dimensions = list(variable.dimensions)
                values = np.ma.asarray(variable[:])
                if "expver" in dimensions:
                    axis = dimensions.index("expver")
                    if values.shape[axis] != 1:
                        raise ValueError(
                            "ERA5 NetCDF expver dimension must contain one member"
                        )
                    values = np.take(values, 0, axis=axis)
                    dimensions.pop(axis)
                expected_dimensions = {
                    time_dimension,
                    latitude_dimension,
                    longitude_dimension,
                }
                if len(dimensions) != 3 or set(dimensions) != expected_dimensions:
                    raise ValueError(
                        f"ERA5 field {name} dimensions must be time, latitude, longitude"
                    )
                order = (
                    dimensions.index(time_dimension),
                    dimensions.index(latitude_dimension),
                    dimensions.index(longitude_dimension),
                )
                values = np.ma.filled(values, np.nan).astype(np.float32)
                values = np.transpose(values, order).copy()
                if values.shape != (
                    len(timestamps),
                    len(latitudes),
                    len(longitudes),
                ):
                    raise ValueError(
                        f"ERA5 field {name} shape does not match coordinate axes"
                    )
                values.setflags(write=False)
                fields[name] = values
    except (OSError, RuntimeError) as error:
        if isinstance(error, RuntimeError) and "optional 'era5'" in str(error):
            raise
        raise ValueError("file is not a readable ERA5 NetCDF dataset") from error

    return ERA5Dataset(
        timestamps_utc=timestamps,
        latitude_degrees_north=latitudes,
        longitude_degrees_east=longitudes,
        fields=fields,
        source_sha256=digest,
    )
