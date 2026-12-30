"""Remap one IMERG V07 granule to an explicit projected model grid.

This validation utility does not download source data. Supply a previously
retrieved NASA GPM IMERG HDF5 granule and retain its checksum with the report.
Install the optional imerg and geospatial-validation extras before running.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import importlib
import json
import math
import pathlib
import statistics

from social_dynamics_simulation.environment.observations.imerg import (
    read_imerg_v07_hdf5,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import GridSpec


DOI = "https://doi.org/10.5067/GPM/IMERG/3B-HH/07"


def _sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _valid_values(values) -> list[float]:
    return [
        float(value)
        for row in values
        for value in row
        if value is not None
    ]


def _percentile(values: list[float], percentile: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * percentile / 100.0
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def _summary(values) -> dict[str, float | int | None]:
    valid = _valid_values(values)
    if not valid:
        return {
            "valid_cells": 0,
            "minimum": None,
            "mean": None,
            "median": None,
            "p90": None,
            "p95": None,
            "maximum": None,
        }
    return {
        "valid_cells": len(valid),
        "minimum": min(valid),
        "mean": statistics.mean(valid),
        "median": statistics.median(valid),
        "p90": _percentile(valid, 90.0),
        "p95": _percentile(valid, 95.0),
        "maximum": max(valid),
    }


def _target_grid(
    latitude_bounds: tuple[float, float],
    longitude_bounds: tuple[float, float],
    *,
    model_crs: str,
    cell_size_m: float,
) -> GridSpec:
    if not math.isfinite(cell_size_m) or cell_size_m <= 0:
        raise ValueError("cell_size_m must be finite and positive")
    pyproj = importlib.import_module("pyproj")

    transformer = pyproj.Transformer.from_crs(
        "EPSG:4326", model_crs, always_xy=True
    )
    corners = [
        transformer.transform(longitude, latitude, errcheck=True)
        for longitude in longitude_bounds
        for latitude in latitude_bounds
    ]
    min_x = min(point[0] for point in corners)
    max_x = max(point[0] for point in corners)
    min_y = min(point[1] for point in corners)
    max_y = max(point[1] for point in corners)
    columns = math.ceil((max_x - min_x) / cell_size_m)
    rows = math.ceil((max_y - min_y) / cell_size_m)
    return GridSpec(
        rows=rows,
        columns=columns,
        cell_size_m=cell_size_m,
        origin_x_m=min_x,
        origin_y_m=min_y,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--run", choices=("Early", "Late", "Final"), default="Final")
    parser.add_argument(
        "--latitude-bounds",
        nargs=2,
        type=float,
        default=(7.7, 9.7),
        metavar=("SOUTH", "NORTH"),
    )
    parser.add_argument(
        "--longitude-bounds",
        nargs=2,
        type=float,
        default=(131.7, 133.7),
        metavar=("WEST", "EAST"),
    )
    parser.add_argument("--model-crs", default="EPSG:32653")
    parser.add_argument("--cell-size-m", type=float, default=10_000.0)
    args = parser.parse_args()

    pyproj = importlib.import_module("pyproj")
    shapely = importlib.import_module("shapely")

    pyproj_version = pyproj.__version__
    shapely_version = shapely.__version__

    latitude_bounds = tuple(args.latitude_bounds)
    longitude_bounds = tuple(args.longitude_bounds)
    observation = read_imerg_v07_hdf5(
        args.source,
        run=args.run,
        latitude_bounds=latitude_bounds,
        longitude_bounds=longitude_bounds,
    )
    grid = _target_grid(
        latitude_bounds,
        longitude_bounds,
        model_crs=args.model_crs,
        cell_size_m=args.cell_size_m,
    )
    source_map = observation.nearest_source_cell_index_map(
        grid,
        model_crs=args.model_crs,
    )
    rate_to_depth = GeographicTransformation(
        operation="half-hour rate-to-depth conversion",
        software="SDS IMERG adapter",
        software_version="V3.0.8",
        parameters=(
            ("source_units", "mm/hr"),
            ("target_units", "mm"),
            ("interval_hours", "0.5"),
        ),
    )
    nearest_transformation = GeographicTransformation(
        operation="projected-grid nearest-source-cell remapping",
        software="pyproj",
        software_version=pyproj_version,
        parameters=(
            ("model_crs", args.model_crs),
            ("method", "nearest-neighbour"),
            ("target_cell_size_m", str(args.cell_size_m)),
            ("outside_source_coverage", "no-data"),
        ),
    )
    area_weighted_transformation = GeographicTransformation(
        operation="projected polygon-overlap area-weighted remapping",
        software="Shapely/pyproj",
        software_version=f"{shapely_version}/{pyproj_version}",
        parameters=(
            ("model_crs", args.model_crs),
            ("method", "polygon intersection area-weighted mean"),
            ("target_cell_size_m", str(args.cell_size_m)),
            ("partial_coverage", "reported separately; not treated as zero"),
            ("source_cell_edge_segments", "4"),
        ),
    )
    checksum = _sha256(args.source)
    latitudes = observation.latitude_centres_degrees
    longitudes = observation.longitude_centres_degrees
    base_provenance = GeographicSourceMetadata(
        source_id=observation.granule_id,
        provider="NASA GPM",
        dataset=f"IMERG {args.run} Run half-hourly precipitation",
        product_version="V07",
        source_reference=DOI,
        licence_id="NASA Earthdata data policy",
        attribution="NASA GPM IMERG",
        source_checksum_sha256=checksum,
        source_crs="EPSG:4326",
        source_extent=(
            longitude_bounds[0],
            latitude_bounds[0],
            longitude_bounds[1],
            latitude_bounds[1],
        ),
        source_resolution=(
            statistics.median(
                later - earlier
                for earlier, later in zip(longitudes, longitudes[1:], strict=False)
            ),
            statistics.median(
                later - earlier
                for earlier, later in zip(latitudes, latitudes[1:], strict=False)
            ),
        ),
        source_nodata_encoding="-9999.9",
        source_semantic="rainfall",
        representation_kind="precipitation_rate",
        acquired_at=observation.interval_start.isoformat(),
        vertical_reference_status="not_applicable",
    )
    nearest_provenance = dataclasses.replace(
        base_provenance,
        transformations=(rate_to_depth, nearest_transformation),
    )
    area_weighted_provenance = dataclasses.replace(
        base_provenance,
        transformations=(rate_to_depth, area_weighted_transformation),
    )
    nearest_layer = observation.to_rainfall_layer(
        grid,
        nearest_provenance,
        source_cell_indices=source_map,
        layer_id=f"imerg-nearest-depth:{observation.granule_id}",
    )
    area_result = observation.area_weighted_rainfall_layer(
        grid,
        area_weighted_provenance,
        model_crs=args.model_crs,
        layer_id=f"imerg-area-weighted-depth:{observation.granule_id}",
    )
    nearest_values = _valid_values(nearest_layer.values)
    area_weighted_values = _valid_values(area_result.rainfall_layer.values)
    total_cells = grid.rows * grid.columns
    differences = tuple(
        tuple(
            abs(nearest_value - area_value)
            if nearest_value is not None and area_value is not None
            else None
            for nearest_value, area_value in zip(
                nearest_row, area_row, strict=True
            )
        )
        for nearest_row, area_row in zip(
            nearest_layer.values, area_result.rainfall_layer.values, strict=True
        )
    )

    def maximum_location(layer):
        values = _valid_values(layer.values)
        if not values:
            return None
        maximum = max(values)
        pyproj = importlib.import_module("pyproj")

        inverse = pyproj.Transformer.from_crs(
            args.model_crs, "EPSG:4326", always_xy=True
        )
        for row_index, row in enumerate(layer.values):
            for column_index, value in enumerate(row):
                if value == maximum:
                    x, y = grid.cell_centre((row_index, column_index))
                    longitude, latitude = inverse.transform(x, y)
                    return {
                        "latitude_degrees": latitude,
                        "longitude_degrees": longitude,
                        "row": row_index,
                        "column": column_index,
                    }
        return None

    coverage_values = _valid_values(area_result.coverage_fraction)
    full_coverage_cells = sum(
        value >= 0.999999 for row in area_result.coverage_fraction for value in row
    )
    partial_coverage_cells = sum(
        0.0 < value < 0.999999
        for row in area_result.coverage_fraction
        for value in row
    )
    no_coverage_cells = sum(
        value == 0.0 for row in area_result.coverage_fraction for value in row
    )

    report = {
        "status": "completed",
        "source": {
            "filename": args.source.name,
            "size_bytes": args.source.stat().st_size,
            "sha256": checksum,
            "doi": DOI,
            "variable": "Grid/precipitation",
            "units": "mm/hr",
            "interval_start_utc": observation.interval_start.isoformat(),
            "interval_end_utc": observation.interval_end.isoformat(),
            "product_version": "V07B file / V07 product family",
            "latitude_bounds_degrees": latitude_bounds,
            "longitude_bounds_degrees": longitude_bounds,
            "source_grid_shape": [
                len(observation.latitude_centres_degrees),
                len(observation.longitude_centres_degrees),
            ],
        },
        "target_grid": {
            "crs": args.model_crs,
            "rows": grid.rows,
            "columns": grid.columns,
            "cell_size_m": grid.cell_size_m,
            "origin_x_m": grid.origin_x_m,
            "origin_y_m": grid.origin_y_m,
            "total_cells": total_cells,
            "nearest_source_cell": {
                "valid_cells": len(nearest_values),
                "coverage_fraction": len(nearest_values) / total_cells,
                "maximum_depth_cell": maximum_location(nearest_layer),
            },
            "area_weighted": {
                "valid_cells": len(area_weighted_values),
                "coverage_fraction_mean": statistics.mean(coverage_values),
                "coverage_fraction_summary": _summary(
                    area_result.coverage_fraction
                ),
                "full_coverage_cells": full_coverage_cells,
                "partial_coverage_cells": partial_coverage_cells,
                "no_coverage_cells": no_coverage_cells,
                "maximum_depth_cell": maximum_location(area_result.rainfall_layer),
            },
        },
        "source_precipitation_rate_mm_per_hour": _summary(
            observation.precipitation_rate_mm_per_hour
        ),
        "source_interval_depth_mm": _summary(observation.interval_depth_mm),
        "source_random_error_rate_mm_per_hour": _summary(
            observation.random_error_mm_per_hour
        ),
        "source_quality_index": _summary(
            observation.precipitation_quality_index
        ),
        "nearest_remapped_interval_depth_mm": _summary(nearest_layer.values),
        "area_weighted_remapped_interval_depth_mm": _summary(
            area_result.rainfall_layer.values
        ),
        "nearest_vs_area_weighted_absolute_difference_mm": _summary(differences),
        "interpretation": [
            "IMERG V07 precipitation is read from Grid/precipitation in mm/hr.",
            "Rates are multiplied by 0.5 hours to produce half-hour interval depth.",
            "Target cell centres are transformed from the declared projected metre CRS to EPSG:4326.",
            "Nearest-source-cell sampling is not area-conservative and does not preserve rainfall volume.",
            "Nearest-source-cell and polygon-overlap area-weighted remaps are reported separately.",
            "Area-weighted values average valid source depth over overlapping polygon area; target-cell coverage fractions identify partial coverage.",
            "Neither method is asserted to conserve rainfall volume; the comparison is a preliminary resampling assessment.",
            "No terrain DEM is implied by this target GridSpec; terrain coupling requires an independently sourced and validated elevation grid.",
            "One granule is an observation slice, not a complete Haiyan rainfall validation.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
