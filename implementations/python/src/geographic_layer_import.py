"""Canonical boundary for decoded imported raster layers.

Format-specific readers and coordinate transformations stay outside this
module. Inputs must already be decoded and aligned to the supplied SDS grid.
"""

from __future__ import annotations

from geographic_data_provenance import GeographicSourceMetadata
from geography_world import GridSpec, RasterLayer, RasterValues


def build_imported_raster_layer(
    grid: GridSpec,
    *,
    layer_id: str,
    semantic: str,
    unit: str,
    values: RasterValues,
    provenance: GeographicSourceMetadata,
) -> RasterLayer:
    """Build a canonical raster after explicit decoding and grid alignment."""
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(provenance, GeographicSourceMetadata):
        raise TypeError("provenance must be GeographicSourceMetadata")
    if semantic != provenance.source_semantic:
        raise ValueError("canonical semantic must match provenance source_semantic")

    layer = RasterLayer(
        layer_id=layer_id,
        semantic=semantic,
        unit=unit,
        values=values,
        provenance=provenance,
    )
    if layer.shape != (grid.rows, grid.columns):
        raise ValueError("imported raster shape must match the canonical grid")
    return layer
