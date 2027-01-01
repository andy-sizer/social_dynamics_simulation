"""Tests for interval-aware ERA5 total precipitation import."""

from datetime import datetime, timezone

import numpy as np
import pytest

from social_dynamics_simulation.environment.observations.era5_precipitation import (
    ERA5PrecipitationDataset,
    read_era5_total_precipitation_netcdf,
)
from social_dynamics_simulation.geography.world import GridSpec


def _write_tp(path, *, step_type="accum", step_units=1, data_type="fc"):
    netCDF4 = pytest.importorskip("netCDF4")
    with netCDF4.Dataset(path, "w") as dataset:
        dataset.createDimension("valid_time", 2)
        dataset.createDimension("latitude", 3)
        dataset.createDimension("longitude", 3)
        time = dataset.createVariable("valid_time", "i8", ("valid_time",))
        time.units = "seconds since 1970-01-01 00:00:00"
        time.calendar = "standard"
        time[:] = [
            int(datetime(2013, 11, 6, 1, tzinfo=timezone.utc).timestamp()),
            int(datetime(2013, 11, 6, 2, tzinfo=timezone.utc).timestamp()),
        ]
        latitude = dataset.createVariable("latitude", "f4", ("latitude",))
        latitude[:] = [5.0, 7.0, 9.0]
        longitude = dataset.createVariable("longitude", "f4", ("longitude",))
        longitude[:] = [121.0, 123.0, 125.0]
        tp = dataset.createVariable(
            "tp", "f4", ("valid_time", "latitude", "longitude"), fill_value=-9999.0
        )
        tp.units = "m"
        tp.GRIB_stepType = step_type
        tp.GRIB_stepUnits = step_units
        tp.GRIB_dataType = data_type
        tp.GRIB_paramId = 228
        tp[:] = np.asarray(
            [
                [[0.001, 0.002, 0.003], [0.004, 0.005, 0.006], [0.007, 0.008, 0.009]],
                [[0.002, 0.003, 0.004], [0.005, 0.006, 0.007], [0.008, 0.009, 0.010]],
            ],
            dtype=np.float32,
        )


def test_reader_preserves_hourly_forecast_accumulation_metadata_and_values(tmp_path):
    path = tmp_path / "tp.nc"
    _write_tp(path)

    dataset = read_era5_total_precipitation_netcdf(path, source_stream="oper")

    assert dataset.timestamps_utc == (
        datetime(2013, 11, 6, 1, tzinfo=timezone.utc),
        datetime(2013, 11, 6, 2, tzinfo=timezone.utc),
    )
    assert dataset.source_stream == "oper"
    assert dataset.step_type == "accum"
    assert dataset.step_units == 1
    assert dataset.data_type == "fc"
    assert dataset.precipitation_m.shape == (2, 3, 3)
    assert dataset.precipitation_m[0, 1, 1] == pytest.approx(0.005)


@pytest.mark.parametrize(
    ("metadata", "message"),
    [
        ({"step_type": "instant"}, "stepType"),
        ({"step_units": 60}, "stepUnits"),
        ({"data_type": "an"}, "dataType"),
    ],
)
def test_reader_rejects_incompatible_grib_temporal_metadata(
    tmp_path, metadata, message
):
    path = tmp_path / "tp.nc"
    _write_tp(path, **metadata)

    with pytest.raises(ValueError, match=message):
        read_era5_total_precipitation_netcdf(path, source_stream="oper")


def test_dataset_rejects_non_hourly_valid_time_sequence():
    values = np.zeros((2, 3, 3), dtype=np.float32)
    with pytest.raises(ValueError, match="consecutive hourly"):
        ERA5PrecipitationDataset(
            timestamps_utc=(
                datetime(2013, 11, 6, 1, tzinfo=timezone.utc),
                datetime(2013, 11, 6, 3, tzinfo=timezone.utc),
            ),
            latitude_degrees_north=(5.0, 7.0, 9.0),
            longitude_degrees_east=(121.0, 123.0, 125.0),
            precipitation_m=values,
            source_sha256="a" * 64,
            source_stream="oper",
        )


def test_rainfall_schedule_uses_interval_end_and_converts_metres_to_mm():
    values = np.asarray(
        [
            [[0.001, 0.002, 0.003], [0.004, 0.005, 0.006], [0.007, 0.008, 0.009]],
            [[0.002, 0.003, 0.004], [0.005, 0.006, 0.007], [0.008, 0.009, 0.010]],
        ],
        dtype=np.float32,
    )
    dataset = ERA5PrecipitationDataset(
        timestamps_utc=(
            datetime(2013, 11, 6, 1, tzinfo=timezone.utc),
            datetime(2013, 11, 6, 2, tzinfo=timezone.utc),
        ),
        latitude_degrees_north=(5.0, 7.0, 9.0),
        longitude_degrees_east=(121.0, 123.0, 125.0),
        precipitation_m=values,
        source_sha256="b" * 64,
        source_stream="oper",
    )
    from pyproj import Transformer

    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True)
    x, y = transformer.transform(123.0, 7.0)
    grid = GridSpec(2, 2, 1000.0, x - 1000.0, y - 1000.0)
    schedule = dataset.rainfall_schedule(
        datetime(2013, 11, 6, 0, tzinfo=timezone.utc),
        2,
        grid,
        model_crs="EPSG:32651",
    )

    assert len(schedule) == 2
    assert schedule[0].semantic == schedule[1].semantic == "rainfall"
    assert schedule[0].unit == schedule[1].unit == "mm"
    assert schedule[0].provenance.source_checksum_sha256 == "b" * 64
    assert schedule[0].values[0][0] == pytest.approx(5.0)
    assert schedule[1].values[0][0] == pytest.approx(6.0)


def test_rainfall_schedule_requires_exact_interval_end_timestamps():
    dataset = ERA5PrecipitationDataset(
        timestamps_utc=(
            datetime(2013, 11, 6, 2, tzinfo=timezone.utc),
            datetime(2013, 11, 6, 3, tzinfo=timezone.utc),
        ),
        latitude_degrees_north=(5.0, 7.0, 9.0),
        longitude_degrees_east=(121.0, 123.0, 125.0),
        precipitation_m=np.zeros((2, 3, 3), dtype=np.float32),
        source_sha256="c" * 64,
        source_stream="oper",
    )
    from pyproj import Transformer

    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True)
    x, y = transformer.transform(123.0, 7.0)
    grid = GridSpec(2, 2, 1000.0, x - 1000.0, y - 1000.0)
    with pytest.raises(ValueError, match="lacks interval ending"):
        dataset.rainfall_schedule(
            datetime(2013, 11, 6, 0, tzinfo=timezone.utc),
            1,
            grid,
            model_crs="EPSG:32651",
        )
