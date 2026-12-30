"""Compatibility facade for canonical GeoTIFF import."""

# ruff: noqa: I001

from social_dynamics_simulation.geography.importers.geotiff import (
    calculate_file_sha256,
    read_geotiff_raster_layer,
)

__all__ = ["calculate_file_sha256", "read_geotiff_raster_layer"]
