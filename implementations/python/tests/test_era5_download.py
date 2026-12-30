"""Tests for the ERA5 CDS request builder and guarded downloader."""

import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from social_dynamics_simulation.environment.storms.era5_download import (
    build_era5_pressure_level_request,
    download_era5_pressure_level_data,
    main,
)


def test_builds_minimal_haiyan_snapshot_request():
    request = build_era5_pressure_level_request(
        start_date=date(2013, 11, 7),
        end_date=date(2013, 11, 7),
    )

    assert request["product_type"] == ["reanalysis"]
    assert request["variable"] == ["u_component_of_wind", "v_component_of_wind"]
    assert request["pressure_level"] == ["200", "850"]
    assert request["year"] == ["2013"]
    assert request["month"] == ["11"]
    assert request["day"] == ["07"]
    assert request["time"] == ["00:00"]
    assert request["area"] == [30.0, 100.0, -5.0, 170.0]
    assert request["data_format"] == "netcdf"
    assert request["download_format"] == "unarchived"


def test_builds_full_haiyan_hourly_request_without_cross_month_expansion():
    request = build_era5_pressure_level_request(
        start_date=date(2013, 11, 2),
        end_date=date(2013, 11, 11),
        times=tuple(f"{hour:02d}:00" for hour in range(24)),
    )

    assert request["day"] == [f"{day:02d}" for day in range(2, 12)]
    assert request["time"] == [f"{hour:02d}:00" for hour in range(24)]


def test_rejects_date_ranges_crossing_a_month_boundary():
    with pytest.raises(ValueError, match="single calendar month"):
        build_era5_pressure_level_request(
            start_date=date(2013, 11, 30),
            end_date=date(2013, 12, 2),
        )


@pytest.mark.parametrize(
    "area",
    [
        (10.0, 100.0, 20.0, 110.0),
        (30.0, 170.0, -5.0, 100.0),
        (91.0, 100.0, -5.0, 170.0),
        (30.0, 100.0, -91.0, 170.0),
    ],
)
def test_rejects_invalid_areas(area):
    with pytest.raises(ValueError, match="bounding box"):
        build_era5_pressure_level_request(
            start_date=date(2013, 11, 7),
            end_date=date(2013, 11, 7),
            area=area,
        )


@pytest.mark.parametrize("times", [(), ("24:00",), ("00:30",), ("00:00", "00:00")])
def test_rejects_invalid_or_duplicate_times(times):
    with pytest.raises(ValueError, match="times"):
        build_era5_pressure_level_request(
            start_date=date(2013, 11, 7),
            end_date=date(2013, 11, 7),
            times=times,
        )


def test_cli_prints_request_without_submitting(capsys):
    result = main(["--start-date", "2013-11-07", "--end-date", "2013-11-07"])

    output = capsys.readouterr().out
    request_text = output.split("Request not submitted.")[0]
    request = json.loads(request_text)

    assert result == 0
    assert request["day"] == ["07"]
    assert request["time"] == ["00:00"]


def test_downloader_uses_local_cds_client_and_refuses_overwrite(tmp_path, monkeypatch):
    calls = []

    class FakeClient:
        def retrieve(self, dataset, request, target):
            calls.append((dataset, request, target))
            Path(target).touch()

    monkeypatch.setitem(sys.modules, "cdsapi", SimpleNamespace(Client=FakeClient))
    target = tmp_path / "era5" / "snapshot.nc"
    request = build_era5_pressure_level_request(
        start_date=date(2013, 11, 7),
        end_date=date(2013, 11, 7),
    )

    result = download_era5_pressure_level_data(request, target)

    assert result == target
    assert calls == [("reanalysis-era5-pressure-levels", request, str(target))]
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        download_era5_pressure_level_data(request, target)
