from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pytest
from pyproj import Transformer

from social_dynamics_simulation.environment.observations.era5 import read_era5_npz
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer


def _write_archive(path, *, times=None, latitudes=None, longitudes=None, **overrides):
    times = np.asarray(
        times if times is not None else [1383609600, 1383613200],
        dtype=np.int64,
    )
    latitudes = np.asarray(
        latitudes if latitudes is not None else [10.25, 10.0],
        dtype=np.float64,
    )
    longitudes = np.asarray(
        longitudes if longitudes is not None else [128.75, 129.0],
        dtype=np.float64,
    )
    shape = (len(times), len(latitudes), len(longitudes))
    fields = {
        "u10": np.full(shape, 4.0, dtype=np.float32),
        "v10": np.full(shape, -3.0, dtype=np.float32),
        "msl": np.full(shape, 98000.0, dtype=np.float32),
        "sp": np.full(shape, 100000.0, dtype=np.float32),
        "t2m": np.full(shape, 300.0, dtype=np.float32),
        "d2m": np.full(shape, 295.0, dtype=np.float32),
        "sst": np.full(shape, np.nan, dtype=np.float32),
    }
    fields.update(overrides)
    np.savez_compressed(
        path,
        time_unix_seconds=times,
        latitude_degrees_north=latitudes,
        longitude_degrees_east=longitudes,
        **fields,
    )
    return path


def _provenance(semantic):
    return GeographicSourceMetadata(
        source_id="era5-haiyan-test",
        provider="ECMWF",
        dataset="ERA5 hourly single levels",
        product_version="ERA5",
        source_reference="https://doi.org/10.24381/cds.adbb2d47",
        licence_id="Copernicus licence",
        attribution="Contains modified Copernicus Climate Change Service information",
        source_checksum_sha256="a" * 64,
        source_crs="EPSG:4326",
        source_extent=(128.625, 9.875, 129.125, 10.375),
        source_resolution=(0.25, 0.25),
        source_nodata_encoding="NaN",
        source_semantic=semantic,
        representation_kind="regular_latitude_longitude_grid",
        acquired_at="2026-12-31T00:00:00Z",
        vertical_reference_status="not_applicable",
        transformations=(),
    )


def test_reads_and_validates_hourly_npz_and_manifest(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "derived_sha256": digest,
                "source_sha256": "b" * 64,
                "provider": "ECMWF ERA5",
                "stream": "oper",
                "step_type": "instant",
            }
        ),
        encoding="utf-8",
    )

    dataset = read_era5_npz(path, manifest_path=manifest)

    assert dataset.timestamps_utc == (
        datetime(2013, 11, 5, tzinfo=timezone.utc),
        datetime(2013, 11, 5, 1, tzinfo=timezone.utc),
    )
    assert dataset.latitude_degrees_north == (10.25, 10.0)
    assert dataset.longitude_degrees_east == (128.75, 129.0)
    assert dataset.source_sha256 == "b" * 64
    assert dataset.observation_at(0).fields["u10"][0, 0] == 4.0


def test_rejects_manifest_checksum_mismatch(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "derived_sha256": "0" * 64,
                "source_sha256": "b" * 64,
                "provider": "ECMWF ERA5",
                "stream": "oper",
                "step_type": "instant",
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="checksum"):
        read_era5_npz(path, manifest_path=manifest)


@pytest.mark.parametrize(
    ("field", "values"),
    [
        ("u10", np.full((2, 2, 2), np.nan)),
        ("v10", np.full((2, 2, 2), np.inf)),
        ("msl", np.full((2, 2, 2), np.nan)),
        ("t2m", np.full((2, 2, 2), np.nan)),
        ("d2m", np.full((2, 2, 2), np.nan)),
    ],
)
def test_rejects_missing_or_infinite_non_sst_fields(tmp_path, field, values):
    path = _write_archive(tmp_path / "bad.npz", **{field: values})
    with pytest.raises(ValueError, match="non-finite|infinite"):
        read_era5_npz(path)


def test_preserves_sst_land_mask_as_nan(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    assert np.isnan(observation.fields["sst"]).all()


@pytest.mark.parametrize(
    "latitudes",
    [[10.0, 10.0], [91.0, 90.75]],
)
def test_rejects_invalid_latitude_axes(tmp_path, latitudes):
    path = _write_archive(tmp_path / "bad.npz", latitudes=latitudes)
    with pytest.raises(ValueError, match="latitude_degrees_north"):
        read_era5_npz(path)


def test_rejects_irregular_longitude_axis(tmp_path):
    path = _write_archive(
        tmp_path / "bad.npz", longitudes=[128.5, 128.75, 129.1]
    )
    with pytest.raises(ValueError, match="regularly spaced"):
        read_era5_npz(path)


def test_rejects_non_hourly_timestamps(tmp_path):
    path = _write_archive(tmp_path / "bad.npz", times=[1383609600, 1383612600])
    with pytest.raises(ValueError, match="hourly and continuous"):
        read_era5_npz(path)


def test_maps_descending_latitude_grid_and_converts_temperature(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    to_projected = Transformer.from_crs("EPSG:4326", "EPSG:32652", always_xy=True)
    x, y = to_projected.transform(129.0, 10.0)
    grid = GridSpec(
        rows=1,
        columns=1,
        cell_size_m=1000.0,
        origin_x_m=x - 500.0,
        origin_y_m=y - 500.0,
    )

    source_indices = observation.source_cell_index_map(grid, model_crs="EPSG:32652")
    layer = observation.to_raster_layer(
        "t2m",
        grid,
        _provenance("temperature"),
        source_cell_indices=source_indices,
    )

    assert source_indices == (((1, 1),),)
    assert layer.semantic == "temperature"
    assert layer.unit == "degC"
    assert layer.values[0][0] == pytest.approx(26.85)


def test_wind_speed_is_derived_from_both_components(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    assert observation.wind_speed_10m_ms[0, 0] == pytest.approx(5.0)


def test_sst_no_data_remains_none_after_remapping(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    grid = GridSpec(rows=1, columns=1, cell_size_m=1000.0)
    layer = observation.to_raster_layer(
        "sst",
        grid,
        _provenance("sea_surface_temperature"),
        source_cell_indices=(((0, 0),),),
    )
    assert layer.values == ((None,),)


def test_rejects_wrong_field_provenance_and_out_of_range_source_index(tmp_path):
    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    grid = GridSpec(rows=1, columns=1, cell_size_m=1000.0)
    with pytest.raises(ValueError, match="source_semantic"):
        observation.to_raster_layer(
            "t2m",
            grid,
            _provenance("dewpoint_temperature"),
            source_cell_indices=(((0, 0),),),
        )
    with pytest.raises(ValueError, match="outside ERA5 grid"):
        observation.to_raster_layer(
            "t2m",
            grid,
            _provenance("temperature"),
            source_cell_indices=(((10, 10),),),
        )


def test_era5_temperature_can_initialise_canonical_environmental_state(tmp_path):
    from social_dynamics_simulation.environment.observations.era5 import read_era5_npz

    path = _write_archive(tmp_path / "era5.npz")
    observation = read_era5_npz(path).observation_at(0)
    grid = GridSpec(rows=1, columns=1, cell_size_m=1000.0)
    soil = RasterLayer("soil", "soil_moisture", "mm", ((12.0,),))
    surface = RasterLayer("surface", "surface_water", "mm", ((1.0,),))

    state = observation.to_environmental_state(
        grid,
        _provenance("temperature"),
        source_cell_indices=(((0, 0),),),
        soil_moisture_mm=soil,
        surface_water_mm=surface,
    )

    assert state.temperature_c.values[0][0] == pytest.approx(26.85)
    assert state.soil_moisture_mm is soil
    assert state.surface_water_mm is surface
