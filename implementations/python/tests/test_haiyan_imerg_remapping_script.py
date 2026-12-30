"""Smoke tests for the Haiyan IMERG remapping validation utility."""

import datetime
import json
import pathlib
import runpy
import sys

import h5py


def _write_granule(path: pathlib.Path) -> None:
    epoch = datetime.datetime(1980, 1, 6, tzinfo=datetime.timezone.utc)
    start = datetime.datetime(2013, 11, 7, 0, 0, tzinfo=datetime.timezone.utc)
    end_seconds = (start - epoch).total_seconds()
    bounds = [end_seconds, end_seconds + 1800.0]

    with h5py.File(path, "w") as granule:
        group = granule.create_group("Grid")
        group.create_dataset("lat", data=[9.7, 9.8, 9.9])
        group.create_dataset("lon", data=[125.5, 125.6, 125.7])
        time_bounds = group.create_dataset("time_bnds", data=[bounds])
        time_bounds.attrs["units"] = "seconds since 1980-01-06 00:00:00 UTC"

        precipitation = group.create_dataset(
            "precipitation",
            data=[[[10.0, 20.0, 30.0], [40.0, 50.0, 60.0], [70.0, 80.0, 90.0]]],
        )
        precipitation.attrs["DimensionNames"] = "time,lon,lat"
        precipitation.attrs["_FillValue"] = -9999.9

        random_error = group.create_dataset(
            "randomError",
            data=[[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]],
        )
        random_error.attrs["DimensionNames"] = "time,lon,lat"
        random_error.attrs["_FillValue"] = -9999.9

        quality = group.create_dataset(
            "precipitationQualityIndex",
            data=[[[0.8, 0.7, 0.6], [0.6, 0.5, 0.4], [0.3, 0.2, 0.1]]],
        )
        quality.attrs["DimensionNames"] = "time,lon,lat"
        quality.attrs["_FillValue"] = -9999.0


def test_haiyan_imerg_remapping_script_writes_comparison_report(
    tmp_path, monkeypatch
):
    source = tmp_path / (
        "3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5"
    )
    output = tmp_path / "remapping-report.json"
    _write_granule(source)
    script_path = (
        pathlib.Path(__file__).parents[1]
        / "scripts"
        / "validate_haiyan_imerg_remapping.py"
    )
    namespace = runpy.run_path(str(script_path))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(script_path),
            "--source",
            str(source),
            "--output",
            str(output),
            "--latitude-bounds",
            "9.65",
            "9.95",
            "--longitude-bounds",
            "125.45",
            "125.75",
            "--model-crs",
            "EPSG:32651",
            "--cell-size-m",
            "100000",
        ],
    )

    namespace["main"]()

    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["status"] == "completed"
    assert report["source"]["source_grid_shape"] == [3, 3]
    assert report["target_grid"]["nearest_source_cell"]["valid_cells"] == 1
    assert report["target_grid"]["area_weighted"]["valid_cells"] == 1
    assert report["nearest_vs_area_weighted_absolute_difference_mm"][
        "valid_cells"
    ] == 1
