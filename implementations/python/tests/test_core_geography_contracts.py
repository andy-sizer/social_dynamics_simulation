"""Canonical geography owners and legacy facade identity tests."""

# ruff: noqa: I001

import geographic_data_provenance as legacy_provenance
import geographic_layer_import as legacy_import
import geography_world as legacy_world
import social_dynamics_simulation.geography.provenance as canonical_provenance
import social_dynamics_simulation.geography.importers.raster as canonical_import
import social_dynamics_simulation.geography.world as canonical_world
import surface_runoff_routing as legacy_surface_runoff
from social_dynamics_simulation.geography.hydrology import (
    d8_validation as canonical_d8_validation,
    surface_runoff as canonical_surface_runoff,
)
import hydrorivers_d8_validation as legacy_d8_validation
import geographic_geotiff_reader as legacy_geotiff
import coastal_outlet_mask as legacy_coastal_outlets
import d8_hydrological_conditioning as legacy_priority_flood
import d8_network_comparison as legacy_d8_comparison
from social_dynamics_simulation.geography.importers import geotiff as canonical_geotiff
from social_dynamics_simulation.geography.hydrology import (
    coastal_outlets as canonical_coastal_outlets,
    priority_flood as canonical_priority_flood,
    d8_comparison as canonical_d8_comparison,
)


def test_legacy_geography_facades_reexport_canonical_objects():
    for name in ("GeographicSourceMetadata", "GeographicTransformation"):
        assert getattr(legacy_provenance, name) is getattr(canonical_provenance, name)

    for name in (
        "GeographicSourceMetadata",
        "GridSpec",
        "RasterLayer",
        "RasterValues",
        "build_imported_raster_layer",
    ):
        assert getattr(legacy_import, name) is getattr(canonical_import, name)

    for name in (
        "Cell",
        "GeographicFeature",
        "GridSpec",
        "RasterLayer",
        "RasterValues",
        "World",
        "build_demo_river_floodplain_world",
        "build_demo_world",
    ):
        assert getattr(legacy_world, name) is getattr(canonical_world, name)

    assert (
        legacy_world.GeographicSourceMetadata
        is canonical_provenance.GeographicSourceMetadata
    )
    assert (
        legacy_world.GeographicTransformation
        is canonical_provenance.GeographicTransformation
    )

    for name in (
        "Cell",
        "RasterLayer",
        "SurfaceRunoffRoutingResult",
        "route_surface_runoff",
    ):
        assert getattr(legacy_surface_runoff, name) is getattr(
            canonical_surface_runoff, name
        )

    for name in (
        "Cell",
        "D8ContributingAreaResult",
        "GridSpec",
        "RasterLayer",
        "derive_d8_channel_candidates",
        "derive_d8_downstream_cells",
    ):
        assert getattr(legacy_d8_validation, name) is getattr(
            canonical_d8_validation, name
        )


def test_legacy_geotiff_facade_reexports_canonical_objects():
    for name in ("calculate_file_sha256", "read_geotiff_raster_layer"):
        assert getattr(legacy_geotiff, name) is getattr(canonical_geotiff, name)


def test_legacy_coastal_outlet_facade_reexports_canonical_objects():
    assert (
        legacy_coastal_outlets.derive_ocean_adjacent_outlet_cells
        is canonical_coastal_outlets.derive_ocean_adjacent_outlet_cells
    )


def test_legacy_priority_flood_facade_reexports_canonical_objects():
    for name in ("PriorityFloodConditioningResult", "priority_flood_condition_d8"):
        assert getattr(legacy_priority_flood, name) is getattr(
            canonical_priority_flood, name
        )


def test_legacy_d8_comparison_facade_reexports_canonical_objects():
    for name in ("D8NetworkComparison", "compare_d8_downstream_graphs"):
        assert getattr(legacy_d8_comparison, name) is getattr(
            canonical_d8_comparison, name
        )
