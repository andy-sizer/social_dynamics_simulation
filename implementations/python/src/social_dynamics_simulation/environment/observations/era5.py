"""ERA5 instantaneous meteorological observation adapter.

The reader consumes a validated, decoded NPZ export of a regional ERA5
single-level subset. It does not infer precipitation from instantaneous fields
or silently interpolate missing values.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Final

from social_dynamics_simulation.geography.importers.raster import (
    build_imported_raster_layer,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer

_FIELD_CONTRACT: Final = {
    "u10": ("eastward_wind_10m", "m/s", "m s-1", False),
    "v10": ("northward_wind_10m", "m/s", "m s-1", False),
    "msl": ("mean_sea_level_pressure", "Pa", "Pa", False),
    "sp": ("surface_pressure", "Pa", "Pa", False),
    "t2m": ("temperature", "degC", "K", True),
    "d2m": ("dewpoint_temperature", "degC", "K", True),
    "sst": ("sea_surface_temperature", "degC", "K", True),
}
_REQUIRED_KEYS: Final = frozenset(
    {
        *_FIELD_CONTRACT,
        "time_unix_seconds",
        "latitude_degrees_north",
        "longitude_degrees_east",
    }
)
_EPOCH: Final = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _numpy():
    """Import NumPy only when the optional ERA5 adapter is used."""
    try:
        import numpy as np
    except ImportError as error:
        raise RuntimeError(
            "ERA5 NPZ import requires the optional 'era5' dependencies"
        ) from error
    return np


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_axis(values, *, name: str, lower: float, upper: float):
    np = _numpy()
    axis = np.asarray(values, dtype=np.float64)
    if axis.ndim != 1 or axis.size < 2 or not np.isfinite(axis).all():
        raise ValueError(f"{name} must be a finite one-dimensional coordinate axis")
    if np.any(axis < lower) or np.any(axis > upper):
        raise ValueError(f"{name} contains coordinates outside its valid range")
    differences = np.diff(axis)
    if not (np.all(differences > 0) or np.all(differences < 0)):
        raise ValueError(f"{name} must be strictly monotonic")
    if not np.allclose(differences, differences[0], rtol=0.0, atol=1e-8):
        raise ValueError(f"{name} must be regularly spaced")
    return tuple(float(value) for value in axis)


@dataclass(frozen=True, slots=True)
class ERA5Observation:
    """One hourly ERA5 instantaneous field set on the source geographic grid."""

    timestamp_utc: datetime
    latitude_degrees_north: tuple[float, ...]
    longitude_degrees_east: tuple[float, ...]
    fields: object
    source_sha256: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.timestamp_utc, datetime)
            or self.timestamp_utc.tzinfo is None
            or self.timestamp_utc.utcoffset() is None
        ):
            raise ValueError("timestamp_utc must be timezone-aware")
        object.__setattr__(
            self, "timestamp_utc", self.timestamp_utc.astimezone(timezone.utc)
        )
        if (
            not isinstance(self.source_sha256, str)
            or len(self.source_sha256) != 64
            or any(
                character not in "0123456789abcdefABCDEF"
                for character in self.source_sha256
            )
        ):
            raise ValueError("source_sha256 must be a SHA-256 hex digest")
        np = _numpy()
        shape = (len(self.latitude_degrees_north), len(self.longitude_degrees_east))
        if set(self.fields) != set(_FIELD_CONTRACT):
            raise ValueError("fields must contain exactly the seven ERA5 variables")
        for name, values in self.fields.items():
            array = np.asarray(values)
            if array.shape != shape:
                raise ValueError(f"{name} shape must match source coordinate axes")
            if np.isinf(array).any():
                raise ValueError(f"{name} contains infinite values")
            if name != "sst" and not np.isfinite(array).all():
                raise ValueError(f"{name} contains missing or non-finite values")
        if np.any(self.fields["d2m"] - self.fields["t2m"] > 0.01):
            raise ValueError("dewpoint exceeds 2 m temperature by more than 0.01 K")

    @property
    def wind_speed_10m_ms(self):
        """Return instantaneous 10 m wind speed in metres per second."""
        np = _numpy()
        return np.hypot(self.fields["u10"], self.fields["v10"])

    def source_cell_index_map(
        self, grid: GridSpec, *, model_crs: str
    ) -> tuple[tuple[tuple[int, int] | None, ...], ...]:
        """Map model cell centres to nearest ERA5 cells using an explicit CRS."""
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if not isinstance(model_crs, str) or not model_crs.strip():
            raise ValueError("model_crs must be a non-empty projected CRS")
        try:
            from pyproj import CRS, Transformer
        except ImportError as error:
            raise RuntimeError(
                "ERA5 geographic remapping requires the optional 'era5' dependencies"
            ) from error
        try:
            crs = CRS.from_user_input(model_crs)
        except Exception as error:
            raise ValueError("model_crs is not a valid coordinate reference") from error
        if not crs.is_projected or len(crs.axis_info) < 2:
            raise ValueError("model_crs must be a projected CRS")
        if any(
            not math.isclose(axis.unit_conversion_factor, 1.0, abs_tol=1e-12)
            for axis in crs.axis_info[:2]
        ):
            raise ValueError("model_crs must use metres on both horizontal axes")
        transformer = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)

        def nearest(axis: tuple[float, ...], value: float) -> int | None:
            ascending = axis[0] < axis[-1]
            ordered = axis if ascending else tuple(reversed(axis))
            step = abs(ordered[1] - ordered[0])
            if value < ordered[0] - step / 2 or value > ordered[-1] + step / 2:
                return None
            position = min(
                range(len(ordered)), key=lambda index: abs(ordered[index] - value)
            )
            return position if ascending else len(axis) - 1 - position

        rows = []
        for row in range(grid.rows):
            mapped = []
            for column in range(grid.columns):
                x, y = grid.cell_centre((row, column))
                try:
                    longitude, latitude = transformer.transform(x, y, errcheck=True)
                except Exception as error:
                    raise ValueError(
                        "model-grid cell centre could not be transformed to EPSG:4326"
                    ) from error
                if (
                    not math.isfinite(longitude)
                    or not math.isfinite(latitude)
                    or not -180 <= longitude <= 180
                    or not -90 <= latitude <= 90
                ):
                    mapped.append(None)
                    continue
                source_row = nearest(self.latitude_degrees_north, latitude)
                source_column = nearest(self.longitude_degrees_east, longitude)
                mapped.append(
                    None
                    if source_row is None or source_column is None
                    else (source_row, source_column)
                )
            rows.append(tuple(mapped))
        return tuple(rows)

    def to_raster_layer(
        self,
        field: str,
        grid: GridSpec,
        provenance: GeographicSourceMetadata,
        *,
        source_cell_indices: tuple[tuple[tuple[int, int] | None, ...], ...],
    ) -> RasterLayer:
        """Create one explicitly remapped typed layer; missing values stay None."""
        if field not in _FIELD_CONTRACT:
            raise ValueError(f"unsupported ERA5 field: {field}")
        if not isinstance(grid, GridSpec):
            raise TypeError("grid must be a GridSpec")
        if not isinstance(provenance, GeographicSourceMetadata):
            raise TypeError("provenance must be GeographicSourceMetadata")
        semantic, unit, _, kelvin = _FIELD_CONTRACT[field]
        if provenance.source_semantic != semantic:
            raise ValueError("provenance source_semantic must match ERA5 field")
        if (
            not isinstance(source_cell_indices, tuple)
            or len(source_cell_indices) != grid.rows
            or any(
                not isinstance(row, tuple) or len(row) != grid.columns
                for row in source_cell_indices
            )
        ):
            raise ValueError("source_cell_indices shape must match model grid")

        values = []
        for row in source_cell_indices:
            mapped_row = []
            for cell in row:
                if cell is None:
                    mapped_row.append(None)
                    continue
                if (
                    not isinstance(cell, tuple)
                    or len(cell) != 2
                    or any(type(index) is not int for index in cell)
                ):
                    raise ValueError(
                        "source cell indices must be integer pairs or None"
                    )
                source_row, source_column = cell
                if not (
                    0 <= source_row < len(self.latitude_degrees_north)
                    and 0 <= source_column < len(self.longitude_degrees_east)
                ):
                    raise ValueError("source cell index lies outside ERA5 grid")
                value = float(self.fields[field][source_row, source_column])
                if math.isnan(value):
                    mapped_row.append(None)
                else:
                    mapped_row.append(value - 273.15 if kelvin else value)
            values.append(tuple(mapped_row))
        return build_imported_raster_layer(
            grid,
            layer_id=f"era5-{field}-{self.timestamp_utc:%Y%m%dT%H%M%SZ}",
            semantic=semantic,
            unit=unit,
            values=tuple(values),
            provenance=provenance,
        )

    def to_environmental_state(
        self,
        grid: GridSpec,
        provenance: GeographicSourceMetadata,
        *,
        source_cell_indices: tuple[tuple[tuple[int, int] | None, ...], ...],
        soil_moisture_mm: RasterLayer,
        surface_water_mm: RasterLayer,
    ):
        """Use ERA5 2 m temperature to initialise the canonical V3 state.

        Wind and pressure remain separate meteorological layers; they are not
        discarded or misrepresented as rainfall or water-store variables.
        """
        from social_dynamics_simulation.environment.state import EnvironmentalState

        temperature = self.to_raster_layer(
            "t2m",
            grid,
            provenance,
            source_cell_indices=source_cell_indices,
        )
        return EnvironmentalState(
            temperature_c=temperature,
            soil_moisture_mm=soil_moisture_mm,
            surface_water_mm=surface_water_mm,
        )


@dataclass(frozen=True, slots=True)
class ERA5Dataset:
    """Validated regular hourly ERA5 dataset loaded from a decoded NPZ archive."""

    timestamps_utc: tuple[datetime, ...]
    latitude_degrees_north: tuple[float, ...]
    longitude_degrees_east: tuple[float, ...]
    fields: object
    source_sha256: str

    def __post_init__(self) -> None:
        if not self.timestamps_utc:
            raise ValueError("ERA5 dataset must contain at least one timestamp")
        if any(
            later - earlier != timedelta(hours=1)
            for earlier, later in zip(
                self.timestamps_utc, self.timestamps_utc[1:], strict=False
            )
        ):
            raise ValueError(
                    "ERA5 timestamps must be strictly hourly and continuous"
                )
        np = _numpy()
        expected_shape = (
            len(self.timestamps_utc),
            len(self.latitude_degrees_north),
            len(self.longitude_degrees_east),
        )
        if set(self.fields) != set(_FIELD_CONTRACT):
            raise ValueError("fields must contain exactly the seven ERA5 variables")
        for name, values in self.fields.items():
            array = np.asarray(values)
            if array.shape != expected_shape:
                raise ValueError(f"{name} dimensions do not match time and grid axes")
            if np.isinf(array).any():
                raise ValueError(f"{name} contains infinite values")
            if name != "sst" and not np.isfinite(array).all():
                raise ValueError(f"{name} contains missing or non-finite values")
        if (
            not isinstance(self.source_sha256, str)
            or len(self.source_sha256) != 64
            or any(
                character not in "0123456789abcdefABCDEF"
                for character in self.source_sha256
            )
        ):
            raise ValueError("source_sha256 must be a SHA-256 hex digest")
        if np.any(self.fields["d2m"] - self.fields["t2m"] > 0.01):
            raise ValueError("dewpoint exceeds 2 m temperature by more than 0.01 K")

    def observation_at(self, index: int) -> ERA5Observation:
        """Return one hourly observation without changing source grid orientation."""
        if type(index) is not int or not 0 <= index < len(self.timestamps_utc):
            raise IndexError("ERA5 observation index lies outside the dataset")
        return ERA5Observation(
            timestamp_utc=self.timestamps_utc[index],
            latitude_degrees_north=self.latitude_degrees_north,
            longitude_degrees_east=self.longitude_degrees_east,
            fields={name: values[index] for name, values in self.fields.items()},
            source_sha256=self.source_sha256,
        )


def read_era5_npz(
    path: str | Path, *, manifest_path: str | Path | None = None
) -> ERA5Dataset:
    """Read and validate the decoded NPZ representation of ERA5 single levels.

    The archive must contain the seven instantaneous fields and explicit
    Unix-second timestamps and geographic coordinate arrays. No precipitation
    or forecast accumulation is inferred from this product.
    """
    np = _numpy()
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    digest = _sha256(source)
    source_digest = digest
    if manifest_path is not None:
        manifest_file = Path(manifest_path)
        if not manifest_file.is_file():
            raise FileNotFoundError(manifest_file)
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        if manifest.get("derived_sha256") != digest:
            raise ValueError(
                "ERA5 manifest derived checksum does not match NPZ archive"
            )
        if (
            manifest.get("provider") != "ECMWF ERA5"
            or manifest.get("stream") != "oper"
            or manifest.get("step_type") != "instant"
        ):
            raise ValueError(
                "ERA5 manifest does not describe instantaneous ERA5 fields"
            )
        source_digest = manifest.get("source_sha256", "")
        if (
            not isinstance(source_digest, str)
            or len(source_digest) != 64
            or any(
                character not in "0123456789abcdefABCDEF" for character in source_digest
            )
        ):
            raise ValueError("ERA5 manifest has no valid original source SHA-256")
    try:
        with np.load(source, allow_pickle=False) as archive:
            if set(archive.files) != _REQUIRED_KEYS:
                missing = sorted(_REQUIRED_KEYS - set(archive.files))
                extra = sorted(set(archive.files) - _REQUIRED_KEYS)
                raise ValueError(
                    f"ERA5 NPZ keys do not match contract; missing={missing}, extra={extra}"
                )
            times = np.asarray(archive["time_unix_seconds"], dtype=np.int64)
            if times.ndim != 1 or times.size < 1:
                raise ValueError("time_unix_seconds must be a non-empty vector")
            timestamps = tuple(
                _EPOCH + timedelta(seconds=int(value)) for value in times
            )
            if any(
                later - earlier != timedelta(hours=1)
                for earlier, later in zip(timestamps, timestamps[1:], strict=False)
            ):
                raise ValueError("ERA5 timestamps must be strictly hourly and continuous")
            latitudes = _validate_axis(
                archive["latitude_degrees_north"],
                name="latitude_degrees_north",
                lower=-90.0,
                upper=90.0,
            )
            longitudes = _validate_axis(
                archive["longitude_degrees_east"],
                name="longitude_degrees_east",
                lower=-180.0,
                upper=180.0,
            )
            fields = {
                name: np.asarray(archive[name], dtype=np.float32).copy()
                for name in _FIELD_CONTRACT
            }
            for values in fields.values():
                values.setflags(write=False)
    except (OSError, KeyError) as error:
        raise ValueError("file is not a readable ERA5 NPZ archive") from error
    return ERA5Dataset(
        timestamps_utc=timestamps,
        latitude_degrees_north=latitudes,
        longitude_degrees_east=longitudes,
        fields=fields,
        source_sha256=source_digest,
    )
