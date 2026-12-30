"""Smoke test for the matched Haiyan storm-model/IMERG comparison."""

import datetime
import json
import pathlib
import runpy
import sys

import h5py
import pytest


def _write_granule(path: pathlib.Path) -> None:
    epoch = datetime.datetime(1980, 1, 6, tzinfo=datetime.timezone.utc)
    start = datetime.datetime(2013, 11, 7, 0, 0, tzinfo=datetime.timezone.utc)
    start_seconds = (start - epoch).total_seconds()
    with h5py.File(path, "w") as granule:
        group = granule.create_group("Grid")
        group.create_dataset("lat", data=[8.6, 8.7, 8.8])
        group.create_dataset("lon", data=[132.6, 132.7, 132.8])
        bounds = group.create_dataset(
            "time_bnds", data=[[start_seconds, start_seconds + 1800.0]]
        )
        bounds.attrs["units"] = "seconds since 1980-01-06 00:00:00 UTC"
        for name, values, fill in (
            (
                "precipitation",
                [[[10.0, 20.0, 30.0], [40.0, 50.0, 60.0], [70.0, 80.0, 90.0]]],
                -9999.9,
            ),
            (
                "randomError",
                [[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]],
                -9999.9,
            ),
            (
                "precipitationQualityIndex",
                [[[0.8, 0.7, 0.6], [0.6, 0.5, 0.4], [0.3, 0.2, 0.1]]],
                -9999.0,
            ),
        ):
            dataset = group.create_dataset(name, data=values)
            dataset.attrs["DimensionNames"] = "time,lon,lat"
            dataset.attrs["_FillValue"] = fill


def test_haiyan_model_imerg_comparison_writes_calibration_report(
    tmp_path, monkeypatch
):
    source = tmp_path / "3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5"
    output = tmp_path / "comparison.json"
    track_source = (
        pathlib.Path(__file__).parent
        / "fixtures"
        / "ibtracs_v04r01_haiyan_excerpt.csv"
    )
    _write_granule(source)
    script = (
        pathlib.Path(__file__).parents[1]
        / "scripts"
        / "compare_haiyan_model_to_imerg.py"
    )
    namespace = runpy.run_path(str(script))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(script),
            "--source",
            str(source),
            "--track-source",
            str(track_source),
            "--output",
            str(output),
            "--latitude-bounds",
            "8.55",
            "8.85",
            "--longitude-bounds",
            "132.55",
            "132.85",
            "--model-crs",
            "EPSG:32653",
            "--cell-size-m",
            "10000",
            "--radius-max-cells",
            "5",
            "--radius-step-cells",
            "0.5",
        ],
    )
    namespace["main"]()
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["status"] == "completed"
    assert report["comparison_type"].startswith("in-sample calibration")
    assert report["track"]["source_agency"] == "jtwc_wp"
    assert report["track"]["translation_bearing_degrees"] == 290.0
    assert report["track"]["velocity_rows_per_tick"] == pytest.approx(0.5384081096)
    assert report["track"]["velocity_columns_per_tick"] == pytest.approx(-1.4792641236)
    assert report["symmetric_model_fit"]["fit_cells"] > 0
    assert report["symmetric_model_fit"]["weighted_rmse_mm"] >= 0
