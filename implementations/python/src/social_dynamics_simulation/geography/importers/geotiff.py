"""Rasterio-backed GeoTIFF reader for canonical SDS raster layers.

The reader performs an explicit horizontal CRS reprojection and resampling onto
a caller-defined metric GridSpec. Vertical datum conversion is deliberately not
performed; it remains recorded in source provenance.
"""

from __future__ import annotations

import dataclasses
import hashlib
import math
import os

import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT

from social_dynamics_simulation.geography.importers.raster import (
    build_imported_raster_layer,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer


def calculate_file_sha256(path: str | os.PathLike[str]) -> str:
    """Return the SHA-256 digest of a file without loading it all into memory."""
    digest = hashlib.sha256()
    with open(path, "rb") as source_file:
        for chunk in iter(lambda: source_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


_RESAMPLING_METHODS = {
    "nearest": Resampling.nearest,
    "bilinear": Resampling.bilinear,
    "cubic": Resampling.cubic,
}


def read_geotiff_raster_layer(
    path: str | os.PathLike[str],
    grid: GridSpec,
    *,
    target_crs: str,
    layer_id: str,
    semantic: str,
    unit: str,
    provenance: GeographicSourceMetadata,
    band: int = 1,
    resampling: str = "bilinear",
    source_nodata_value: float | None = None,
) -> RasterLayer:
    """Read, reproject and resample one GeoTIFF band onto a canonical grid.

    GridSpec coordinates are local metric coordinates. Row zero in the
    returned RasterLayer is the southernmost row, matching GridSpec's
    increasing-y row convention. The source vertical datum is preserved.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(provenance, GeographicSourceMetadata):
        raise TypeError("provenance must be GeographicSourceMetadata")
    if semantic != provenance.source_semantic:
        raise ValueError("canonical semantic must match provenance source_semantic")
    if not isinstance(target_crs, str) or not target_crs.strip():
        raise ValueError("target_crs must be a non-empty CRS identifier")
    if type(band) is not int or band < 1:
        raise ValueError("band must be a positive integer")
    if resampling not in _RESAMPLING_METHODS:
        raise ValueError("resampling must be nearest, bilinear or cubic")
    if source_nodata_value is not None and (
        isinstance(source_nodata_value, bool)
        or not isinstance(source_nodata_value, (int, float))
        or not math.isfinite(source_nodata_value)
    ):
        raise ValueError("source_nodata_value must be finite or None")

    observed_checksum = calculate_file_sha256(path)
    if observed_checksum.lower() != provenance.source_checksum_sha256.lower():
        raise ValueError(
            "source file SHA-256 does not match provenance source_checksum_sha256"
        )

    destination_crs = CRS.from_user_input(target_crs)
    if not destination_crs.is_projected or destination_crs.linear_units.lower() not in {
        "metre",
        "meter",
    }:
        raise ValueError("target_crs must be a projected CRS with metre units")

    destination_transform = from_origin(
        grid.origin_x_m,
        grid.origin_y_m + grid.rows * grid.cell_size_m,
        grid.cell_size_m,
        grid.cell_size_m,
    )

    with rasterio.open(path) as source:
        if source.crs is None:
            raise ValueError("source GeoTIFF must declare a CRS")
        if source.count < band:
            raise ValueError("requested band does not exist in source GeoTIFF")
        if CRS.from_user_input(provenance.source_crs) != source.crs:
            raise ValueError("provenance source_crs does not match GeoTIFF CRS")

        source_bounds = source.bounds
        observed_extent = (
            source_bounds.left,
            source_bounds.bottom,
            source_bounds.right,
            source_bounds.top,
        )
        if any(
            not math.isclose(observed, declared, rel_tol=1e-6, abs_tol=1e-9)
            for observed, declared in zip(
                observed_extent, provenance.source_extent, strict=True
            )
        ):
            raise ValueError("provenance source_extent does not match GeoTIFF bounds")
        if any(
            not math.isclose(observed, declared, rel_tol=1e-6, abs_tol=1e-12)
            for observed, declared in zip(
                source.res, provenance.source_resolution, strict=True
            )
        ):
            raise ValueError("provenance source_resolution does not match GeoTIFF")

        dataset_nodata = source.nodata
        if (
            source_nodata_value is not None
            and dataset_nodata is not None
            and not math.isclose(
                float(source_nodata_value), float(dataset_nodata), abs_tol=0.0
            )
        ):
            raise ValueError(
                "source_nodata_value conflicts with GeoTIFF nodata metadata"
            )
        source_nodata = (
            float(source_nodata_value)
            if source_nodata_value is not None
            else dataset_nodata
        )
        if (
            source_nodata is None
            and provenance.source_nodata_encoding.strip().lower()
            not in {"none", "no nodata", "not_applicable", "not applicable"}
        ):
            raise ValueError(
                "source no-data encoding requires dataset metadata or an explicit value"
            )

        with WarpedVRT(
            source,
            crs=destination_crs,
            transform=destination_transform,
            width=grid.columns,
            height=grid.rows,
            resampling=_RESAMPLING_METHODS[resampling],
            src_nodata=source_nodata,
            nodata=float("nan"),
        ) as warped:
            values = warped.read(band, masked=True)

    masked_values = np.ma.masked_invalid(values)
    data = np.asarray(masked_values.data)
    mask = np.ma.getmaskarray(masked_values)
    canonical_rows = tuple(
        tuple(
            None if mask[row, column] else float(data[row, column])
            for column in range(grid.columns)
        )
        for row in range(grid.rows - 1, -1, -1)
    )

    transformation = GeographicTransformation(
        operation="reproject_and_resample",
        software="Rasterio/GDAL",
        software_version=f"{rasterio.__version__}/{rasterio.__gdal_version__}",
        parameters=(
            ("target_crs", destination_crs.to_string()),
            ("resampling", resampling),
            ("target_cell_size_m", f"{grid.cell_size_m:.12g}"),
            ("target_grid_shape", f"{grid.rows}x{grid.columns}"),
            ("row_order", "south_to_north"),
            ("vertical_datum_conversion", "none"),
        ),
    )
    imported_provenance = dataclasses.replace(
        provenance,
        transformations=provenance.transformations + (transformation,),
    )
    return build_imported_raster_layer(
        grid,
        layer_id=layer_id,
        semantic=semantic,
        unit=unit,
        values=canonical_rows,
        provenance=imported_provenance,
    )
