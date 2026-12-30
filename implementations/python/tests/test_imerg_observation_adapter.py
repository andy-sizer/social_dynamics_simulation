"""Tests for the GPM IMERG V07 decoded precipitation adapter."""

from datetime import datetime, timedelta, timezone

import h5py
import pytest
from pyproj import Transformer

from social_dynamics_simulation.environment.observations import (
    IMERGAreaWeightedRemapping,
)
from social_dynamics_simulation.environment.observations.imerg import (
    IMERGPrecipitationObservation,
    read_imerg_v07_hdf5,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import GridSpec


def _provenance(**overrides):
    values = {
        "source_id": "imerg-granule-20131107-sample",
        "provider": "NASA GPM",
        "dataset": "GPM IMERG Final Run",
        "product_version": "V07",
        "source_reference": "https://doi.org/10.5067/GPM/IMERG/3B-HH/07",
        "licence_id": "NASA Earthdata data policy",
        "attribution": "NASA GPM IMERG",
        "source_checksum_sha256": "a" * 64,
        "source_crs": "EPSG:4326",
        "source_extent": (120.0, 5.0, 135.0, 15.0),
        "source_resolution": (0.1, 0.1),
        "source_nodata_encoding": "-9999.9",
        "source_semantic": "rainfall",
        "representation_kind": "precipitation_rate",
        "acquired_at": "2026-12-30T08:00:00+00:00",
        "vertical_reference_status": "not_applicable",
        "transformations": (
            GeographicTransformation(
                operation="spatial remapping",
                software="SDS adapter test",
                software_version="0.1",
                parameters=(("method", "nearest-cell"),),
            ),
        ),
    }
    values.update(overrides)
    return GeographicSourceMetadata(**values)


def _observation(**overrides):
    values = {
        "granule_id": "3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5",
        "run": "Final",
        "interval_start": datetime(2013, 11, 7, 0, 0, tzinfo=timezone.utc),
        "interval_end": datetime(2013, 11, 7, 0, 30, tzinfo=timezone.utc),
        "precipitation_rate_mm_per_hour": ((4.0, 2.0), (0.0, None)),
        "random_error_mm_per_hour": ((1.0, 0.5), (0.0, None)),
        "precipitation_quality_index": ((0.8, 0.6), (0.4, None)),
    }
    values.update(overrides)
    return IMERGPrecipitationObservation(**values)


def test_converts_half_hour_rate_to_interval_depth_and_preserves_nodata():
    observation = _observation()
    assert observation.interval_depth_mm == ((2.0, 1.0), (0.0, None))
    assert observation.random_error_depth_mm == ((0.5, 0.25), (0.0, None))
    assert observation.precipitation_quality_index == ((0.8, 0.6), (0.4, None))


def test_normalises_interval_bounds_to_utc():
    observation = _observation(
        interval_start=datetime(2013, 11, 7, 7, tzinfo=timezone(timedelta(hours=7))),
        interval_end=datetime(2013, 11, 7, 7, 30, tzinfo=timezone(timedelta(hours=7))),
    )
    assert observation.interval_start == datetime(
        2013, 11, 7, 0, 0, tzinfo=timezone.utc
    )
    assert observation.interval_end == datetime(2013, 11, 7, 0, 30, tzinfo=timezone.utc)


def test_builds_provenance_bearing_rainfall_depth_layer_on_model_grid():
    observation = _observation()
    layer = observation.to_rainfall_layer(
        GridSpec(rows=2, columns=2, cell_size_m=1000.0),
        _provenance(),
    )
    assert layer.semantic == "rainfall"
    assert layer.unit == "mm"
    assert layer.values == ((2.0, 1.0), (0.0, None))
    assert layer.provenance == _provenance()


def test_rejects_non_half_hour_interval():
    with pytest.raises(ValueError, match="exactly 30 minutes"):
        _observation(interval_end=datetime(2013, 11, 7, 1, 0, tzinfo=timezone.utc))


def test_rejects_naive_interval_timestamp():
    with pytest.raises(ValueError, match="timezone-aware"):
        _observation(interval_start=datetime(2013, 11, 7, 0, 0))


@pytest.mark.parametrize("run", ["early", "late", "Finale", ""])
def test_rejects_unknown_run_label(run):
    with pytest.raises(ValueError, match="run"):
        _observation(run=run)


@pytest.mark.parametrize("product_version", ["V06", "v07", ""])
def test_rejects_non_v07_product_version(product_version):
    with pytest.raises(ValueError, match="V07 only"):
        _observation(product_version=product_version)


@pytest.mark.parametrize(
    ("variable_path", "units", "message"),
    [
        ("Grid/precipitationCal", "mm/hr", "Grid/precipitation"),
        ("Grid/precipitation", "mm", "units must be mm/hr"),
    ],
)
def test_rejects_wrong_v07_field_contract(variable_path, units, message):
    with pytest.raises(ValueError, match=message):
        _observation(variable_path=variable_path, units=units)


@pytest.mark.parametrize(
    "rates",
    [
        ((-1.0,),),
        ((float("nan"),),),
        ((True,),),
        ((1.0,), (2.0, 3.0)),
    ],
)
def test_rejects_invalid_rate_values_or_raster_shape(rates):
    with pytest.raises(ValueError):
        _observation(
            precipitation_rate_mm_per_hour=rates,
            random_error_mm_per_hour=None,
            precipitation_quality_index=None,
        )


def test_rejects_quality_or_error_shape_mismatch():
    with pytest.raises(ValueError, match="shape must match"):
        _observation(random_error_mm_per_hour=((1.0,),))


def test_rejects_model_grid_shape_mismatch():
    with pytest.raises(ValueError, match="shape must match model grid"):
        _observation().to_rainfall_layer(
            GridSpec(rows=1, columns=2, cell_size_m=1000.0),
            _provenance(),
        )


def test_rejects_non_rainfall_provenance():
    with pytest.raises(ValueError, match="semantic must match"):
        _observation().to_rainfall_layer(
            GridSpec(rows=2, columns=2, cell_size_m=1000.0),
            _provenance(source_semantic="elevation"),
        )


def test_rejects_interval_not_aligned_to_utc_half_hour_boundary():
    with pytest.raises(ValueError, match="half-hour boundary"):
        _observation(
            interval_start=datetime(2013, 11, 7, 0, 15, tzinfo=timezone.utc),
            interval_end=datetime(2013, 11, 7, 0, 45, tzinfo=timezone.utc),
        )


def test_reads_v07_hdf5_subset_and_maps_source_cells_to_model_grid(tmp_path):
    granule_path = tmp_path / "3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.V07B.HDF5"
    epoch = datetime(1980, 1, 6, tzinfo=timezone.utc)
    start = datetime(2013, 11, 7, 0, 0, tzinfo=timezone.utc)
    end = start + timedelta(minutes=30)
    bounds = [
        (start - epoch).total_seconds(),
        (end - epoch).total_seconds(),
    ]

    with h5py.File(granule_path, "w") as granule:
        group = granule.create_group("Grid")
        group.create_dataset("lat", data=[0.0, 1.0, 2.0])
        group.create_dataset("lon", data=[100.0, 101.0, 102.0])
        time_bounds = group.create_dataset("time_bnds", data=[bounds])
        time_bounds.attrs["units"] = "seconds since 1980-01-06 00:00:00 UTC"

        precipitation = group.create_dataset(
            "precipitation",
            data=[[[10.0, 20.0, -9999.9], [40.0, 50.0, 60.0], [70.0, 80.0, 90.0]]],
        )
        precipitation.attrs["DimensionNames"] = "time,lon,lat"
        precipitation.attrs["_FillValue"] = -9999.9

        random_error = group.create_dataset(
            "randomError",
            data=[[[1.0, 2.0, -9999.9], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]],
        )
        random_error.attrs["DimensionNames"] = "time,lon,lat"
        random_error.attrs["_FillValue"] = -9999.9

        quality = group.create_dataset(
            "precipitationQualityIndex",
            data=[[[0.8, 0.7, -9999.0], [0.6, 0.5, 0.4], [0.3, 0.2, 0.1]]],
        )
        quality.attrs["DimensionNames"] = "time,lon,lat"
        quality.attrs["_FillValue"] = -9999.0

    observation = read_imerg_v07_hdf5(
        granule_path,
        run="Final",
        latitude_bounds=(0.0, 2.0),
        longitude_bounds=(100.0, 102.0),
    )

    assert observation.interval_start == start
    assert observation.interval_end == end
    assert observation.latitude_centres_degrees == (0.0, 1.0, 2.0)
    assert observation.longitude_centres_degrees == (100.0, 101.0, 102.0)
    assert observation.precipitation_rate_mm_per_hour == (
        (10.0, 40.0, 70.0),
        (20.0, 50.0, 80.0),
        (None, 60.0, 90.0),
    )
    assert observation.interval_depth_mm == (
        (5.0, 20.0, 35.0),
        (10.0, 25.0, 40.0),
        (None, 30.0, 45.0),
    )
    assert observation.random_error_mm_per_hour[2][0] is None
    assert observation.precipitation_quality_index[2][0] is None

    layer = observation.to_rainfall_layer(
        GridSpec(rows=2, columns=2, cell_size_m=1000.0),
        _provenance(),
        source_cell_indices=(((0, 0), (1, 1)), ((2, 2), None)),
    )
    assert layer.values == ((5.0, 25.0), (45.0, None))


def test_rejects_invalid_imerg_hdf5_window_before_file_access(tmp_path):
    with pytest.raises(ValueError, match="latitude_bounds"):
        read_imerg_v07_hdf5(
            tmp_path / "missing.h5",
            run="Final",
            latitude_bounds=(1.0, 1.0),
            longitude_bounds=(100.0, 101.0),
        )


def test_builds_nearest_source_map_from_projected_model_grid():
    observation = _observation(
        precipitation_rate_mm_per_hour=((1.0, 2.0), (3.0, 4.0)),
        latitude_centres_degrees=(9.75, 9.85),
        longitude_centres_degrees=(125.55, 125.65),
    )
    to_model = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True)
    x, y = to_model.transform(125.65, 9.85)
    grid = GridSpec(
        rows=1,
        columns=2,
        cell_size_m=100_000.0,
        origin_x_m=x - 50_000.0,
        origin_y_m=y - 50_000.0,
    )

    source_cells = observation.nearest_source_cell_index_map(
        grid,
        model_crs="EPSG:32651",
    )

    assert source_cells == (((1, 1), None),)
    layer = observation.to_rainfall_layer(
        grid,
        _provenance(),
        source_cell_indices=source_cells,
    )
    assert layer.values == ((2.0, None),)


def test_projected_source_map_rejects_geographic_model_crs():
    observation = _observation(
        latitude_centres_degrees=(9.75, 9.85),
        longitude_centres_degrees=(125.55, 125.65),
    )
    with pytest.raises(ValueError, match="projected CRS"):
        observation.nearest_source_cell_index_map(
            GridSpec(rows=1, columns=1, cell_size_m=1000.0),
            model_crs="EPSG:4326",
        )


def test_projected_source_map_requires_source_coordinates():
    observation = _observation(
        latitude_centres_degrees=None,
        longitude_centres_degrees=None,
    )
    with pytest.raises(ValueError, match="coordinates are required"):
        observation.nearest_source_cell_index_map(
            GridSpec(rows=1, columns=1, cell_size_m=1000.0),
            model_crs="EPSG:32651",
        )


def test_source_coordinates_must_be_strictly_ascending():
    with pytest.raises(
        ValueError, match="latitude centres must be strictly ascending"
    ):
        _observation(
            latitude_centres_degrees=(9.85, 9.75),
            longitude_centres_degrees=(125.55, 125.65),
        )
    with pytest.raises(
        ValueError, match="longitude centres must be strictly ascending"
    ):
        _observation(
            latitude_centres_degrees=(9.75, 9.85),
            longitude_centres_degrees=(125.65, 125.55),
        )


def test_area_weighted_remapping_reports_coverage_and_preserves_no_data():
    observation = _observation(
        precipitation_rate_mm_per_hour=((1.0, 2.0), (3.0, 4.0)),
        latitude_centres_degrees=(9.75, 9.85),
        longitude_centres_degrees=(125.55, 125.65),
    )
    to_model = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True)
    x, y = to_model.transform(125.65, 9.85)
    grid = GridSpec(
        rows=1,
        columns=2,
        cell_size_m=100_000.0,
        origin_x_m=x - 50_000.0,
        origin_y_m=y - 50_000.0,
    )

    result = observation.area_weighted_rainfall_layer(
        grid,
        _provenance(),
        model_crs="EPSG:32651",
    )

    assert isinstance(result, IMERGAreaWeightedRemapping)
    assert result.rainfall_layer.values[0][0] == pytest.approx(1.25, rel=0.02)
    assert 0.0 < result.coverage_fraction[0][0] < 1.0
    assert result.rainfall_layer.values[0][1] is None
    assert result.coverage_fraction[0][1] == 0.0


def test_area_weighted_remapping_rejects_irregular_source_coordinates():
    observation = _observation(
        precipitation_rate_mm_per_hour=((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)),
        random_error_mm_per_hour=None,
        precipitation_quality_index=None,
        latitude_centres_degrees=(9.75, 9.85),
        longitude_centres_degrees=(125.55, 125.65, 125.80),
    )
    with pytest.raises(ValueError, match="longitude centres must be regularly spaced"):
        observation.area_weighted_rainfall_layer(
            GridSpec(rows=1, columns=1, cell_size_m=1000.0),
            _provenance(),
            model_crs="EPSG:32651",
        )
