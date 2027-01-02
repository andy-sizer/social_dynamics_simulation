from __future__ import annotations

import hashlib
from datetime import datetime, timezone

import numpy as np
import pytest


from social_dynamics_simulation.environment.observations.era5_netcdf import (
    read_era5_netcdf,
)

netCDF4 = pytest.importorskip("netCDF4")
Dataset = netCDF4.Dataset


pytestmark = [pytest.mark.fast, pytest.mark.optional_dependency]


def _write_netcdf(path, *, expver_count: int = 1):
    with Dataset(path, "w", format="NETCDF4") as nc:
        nc.createDimension("time", 3)
        nc.createDimension("latitude", 2)
        nc.createDimension("longitude", 2)
        if expver_count:
            nc.createDimension("expver", expver_count)

        time = nc.createVariable("time", "f8", ("time",))
        time.units = "hours since 2013-11-05 00:00:00"
        time.calendar = "standard"
        time[:] = [0.0, 1.0, 2.0]
        latitude = nc.createVariable("latitude", "f4", ("latitude",))
        latitude[:] = [10.25, 10.0]
        longitude = nc.createVariable("longitude", "f4", ("longitude",))
        longitude[:] = [128.75, 129.0]

        shape = (3, 2, 2)
        values = {
            "u10": np.full(shape, 3.0, dtype=np.float32),
            "v10": np.full(shape, 4.0, dtype=np.float32),
            "msl": np.full(shape, 98000.0, dtype=np.float32),
            "sp": np.full(shape, 100000.0, dtype=np.float32),
            "t2m": np.full(shape, 300.0, dtype=np.float32),
            "d2m": np.full(shape, 295.0, dtype=np.float32),
            "sst": np.full(shape, 302.0, dtype=np.float32),
        }
        for name, data in values.items():
            if expver_count:
                variable = nc.createVariable(
                    name,
                    "f4",
                    ("time", "expver", "latitude", "longitude"),
                    fill_value=-9999.0,
                )
                variable[:, 0, :, :] = data
                if expver_count > 1:
                    variable[:, 1, :, :] = data
            else:
                variable = nc.createVariable(
                    name,
                    "f4",
                    ("time", "latitude", "longitude"),
                    fill_value=-9999.0,
                )
                variable[:] = data
            variable.units = (
                "m s-1"
                if name in {"u10", "v10"}
                else "Pa"
                if name in {"msl", "sp"}
                else "K"
            )
        nc.variables["sst"][0, 0, 0, 0] = -9999.0
    return path


def test_reads_original_netcdf_and_normalises_fields(tmp_path):
    path = _write_netcdf(tmp_path / "era5.nc")
    dataset = read_era5_netcdf(path)

    assert dataset.timestamps_utc == (
        datetime(2013, 11, 5, 0, tzinfo=timezone.utc),
        datetime(2013, 11, 5, 1, tzinfo=timezone.utc),
        datetime(2013, 11, 5, 2, tzinfo=timezone.utc),
    )
    assert dataset.latitude_degrees_north == (10.25, 10.0)
    assert dataset.longitude_degrees_east == (128.75, 129.0)
    assert dataset.fields["u10"].shape == (3, 2, 2)
    assert dataset.fields["u10"][0, 0, 0] == 3.0
    assert dataset.fields["v10"][0, 0, 0] == 4.0
    assert dataset.fields["t2m"][0, 0, 0] == 300.0
    assert np.isnan(dataset.fields["sst"][0, 0, 0])
    assert dataset.source_sha256 == hashlib.sha256(path.read_bytes()).hexdigest()


def test_rejects_ambiguous_multiple_expver_members(tmp_path):
    path = _write_netcdf(tmp_path / "era5.nc", expver_count=2)
    with pytest.raises(ValueError, match="expver dimension"):
        read_era5_netcdf(path)


def test_rejects_missing_required_field(tmp_path):
    path = tmp_path / "missing.nc"
    _write_netcdf(path)
    with Dataset(path, "a") as nc:
        nc.renameVariable("sst", "sst_missing")
    with pytest.raises(ValueError, match="missing required field sst"):
        read_era5_netcdf(path)


def test_rejects_unsupported_calendar(tmp_path):
    path = _write_netcdf(tmp_path / "calendar.nc")
    with Dataset(path, "a") as nc:
        nc.variables["time"].calendar = "360_day"
    with pytest.raises(ValueError, match="unsupported ERA5 time calendar"):
        read_era5_netcdf(path)
