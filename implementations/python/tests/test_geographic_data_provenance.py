"""Contract tests for provider-neutral geographic source provenance."""

from dataclasses import replace

import pytest

from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)


def _metadata(**overrides):
    values = {
        "source_id": "copernicus-glo30-tile-001",
        "provider": "Copernicus",
        "dataset": "Copernicus DEM GLO-30",
        "product_version": "2025_1",
        "source_reference": "https://example.invalid/catalogue/item-001",
        "licence_id": "copernicus-dem-licence",
        "attribution": "Contains modified Copernicus DEM data",
        "source_checksum_sha256": "a" * 64,
        "source_crs": "EPSG:4326",
        "source_extent": (100.0, 10.0, 101.0, 11.0),
        "source_resolution": (0.0002777778, 0.0002777778),
        "source_nodata_encoding": "-32767",
        "source_semantic": "elevation",
        "representation_kind": "dsm",
        "acquired_at": "2026-12-29T08:00:00+07:00",
        "vertical_reference_status": "unknown",
    }
    values.update(overrides)
    return GeographicSourceMetadata(**values)


def test_source_metadata_preserves_identity_rights_and_spatial_reference():
    record = _metadata()

    assert record.provider == "Copernicus"
    assert record.dataset == "Copernicus DEM GLO-30"
    assert record.licence_id == "copernicus-dem-licence"
    assert record.source_crs == "EPSG:4326"
    assert record.representation_kind == "dsm"
    assert record.vertical_reference_status == "unknown"
    assert record.vertical_datum is None


def test_known_vertical_datum_is_explicit_and_not_inferred_from_horizontal_crs():
    record = _metadata(
        vertical_reference_status="known",
        vertical_datum="EGM2008",
    )

    assert record.source_crs == "EPSG:4326"
    assert record.vertical_datum == "EGM2008"


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("provider", "", "provider must be a non-empty string"),
        ("licence_id", " ", "licence_id must be a non-empty string"),
        ("source_crs", "", "source_crs must be a non-empty string"),
        (
            "source_nodata_encoding",
            "",
            "source_nodata_encoding must be a non-empty string",
        ),
        ("source_semantic", "", "source_semantic must be a non-empty string"),
        ("representation_kind", "", "representation_kind must be a non-empty string"),
    ],
)
def test_required_metadata_fields_reject_blank_values(field, value, message):
    with pytest.raises(ValueError, match=message):
        _metadata(**{field: value})


@pytest.mark.parametrize(
    "checksum",
    ["", "a" * 63, "g" * 64, "a" * 65],
)
def test_source_checksum_requires_exactly_64_hexadecimal_characters(checksum):
    with pytest.raises(ValueError, match="64 hexadecimal"):
        _metadata(source_checksum_sha256=checksum)


@pytest.mark.parametrize(
    "extent",
    [
        (0.0, 0.0, 0.0, 1.0),
        (0.0, 1.0, 1.0, 1.0),
        (0.0, 0.0, float("inf"), 1.0),
        (0.0, 0.0, True, 1.0),
        (0.0, 0.0, 1.0),
    ],
)
def test_extent_requires_four_finite_coordinates_with_positive_area(extent):
    with pytest.raises(ValueError, match="source_extent"):
        _metadata(source_extent=extent)


@pytest.mark.parametrize(
    "resolution",
    [(0.0, 1.0), (-1.0, 1.0), (1.0, float("nan")), (True, 1.0), (1.0,)],
)
def test_resolution_requires_two_finite_positive_values(resolution):
    with pytest.raises(ValueError, match="source_resolution"):
        _metadata(source_resolution=resolution)


@pytest.mark.parametrize(
    "acquired_at",
    ["not-a-date", "2026-12-29T08:00:00", ""],
)
def test_acquisition_time_requires_iso_datetime_with_timezone(acquired_at):
    with pytest.raises(ValueError, match="acquired_at"):
        _metadata(acquired_at=acquired_at)


@pytest.mark.parametrize(
    "status",
    ["missing", "unknown-ish", ""],
)
def test_vertical_reference_status_must_be_explicitly_classified(status):
    with pytest.raises(ValueError, match="vertical_reference_status"):
        _metadata(vertical_reference_status=status)


def test_known_vertical_reference_requires_datum():
    with pytest.raises(ValueError, match="requires a vertical_datum"):
        _metadata(vertical_reference_status="known")


@pytest.mark.parametrize("status", ["unknown", "not_applicable"])
def test_unavailable_vertical_datum_must_not_be_filled_in(status):
    with pytest.raises(ValueError, match="must be None"):
        _metadata(vertical_reference_status=status, vertical_datum="unspecified")


def test_transformation_records_preserve_parameters_and_reject_duplicate_keys():
    operation = GeographicTransformation(
        "reproject",
        "GDAL",
        "3.12.2",
        (("target_crs", "EPSG:32648"), ("resampling", "bilinear")),
    )
    record = _metadata(transformations=(operation,))

    assert record.transformations == (operation,)

    with pytest.raises(ValueError, match="keys must be unique"):
        GeographicTransformation(
            "reproject",
            "GDAL",
            "3.12.2",
            (("target_crs", "EPSG:32648"), ("target_crs", "EPSG:32649")),
        )


def test_transformation_rejects_invalid_operation_and_parameter_shapes():
    with pytest.raises(ValueError, match="operation must be a non-empty string"):
        GeographicTransformation("", "GDAL", "3.12.2")
    with pytest.raises(ValueError, match="parameters must be a tuple"):
        GeographicTransformation("clip", "GDAL", "3.12.2", [])  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="non-empty string pairs"):
        GeographicTransformation("clip", "GDAL", "3.12.2", (("bounds", ""),))


def test_source_metadata_rejects_non_transformation_values():
    with pytest.raises(ValueError, match="tuple of GeographicTransformation"):
        _metadata(transformations=("clip",))


def test_metadata_records_are_immutable():
    record = _metadata()

    with pytest.raises(AttributeError):
        record.provider = "changed"

    assert replace(record, provider="Alternative provider").provider == (
        "Alternative provider"
    )
