"""Tests for the GPM IMERG V07 decoded precipitation adapter."""

from datetime import datetime, timedelta, timezone

import pytest

from social_dynamics_simulation.environment.observations.imerg import (
    IMERGPrecipitationObservation,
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
    assert observation.interval_end == datetime(
        2013, 11, 7, 0, 30, tzinfo=timezone.utc
    )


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
