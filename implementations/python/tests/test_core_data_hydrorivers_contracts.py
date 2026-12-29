"""Canonical HydroRIVERS adapter owner and legacy facade identity tests."""

# ruff: noqa: I001

import hydrorivers_reference as legacy
import social_dynamics_simulation.data.hydrorivers.reference as canonical


def test_legacy_hydrorivers_facade_reexports_canonical_objects():
    for name in (
        "Cell",
        "GeographicFeature",
        "GeographicSourceMetadata",
        "GridSpec",
        "HydroRiversD8Comparison",
        "HydroRiversGridImport",
        "HydroRiversReach",
        "MappedHydroRiversReach",
        "compare_hydrorivers_with_d8_candidates",
        "map_hydrorivers_reaches_to_grid",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)
