"""In-sample comparison of the symmetric storm model with Haiyan IMERG."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import math
import pathlib
import statistics

from social_dynamics_simulation.environment.observations.imerg import (
    read_imerg_v07_hdf5,
)
from social_dynamics_simulation.environment.storms.ibtracs import read_ibtracs_tracks
from social_dynamics_simulation.environment.storms.model import (
    StormState,
    rainfall_field,
    translation_velocity_cells_per_tick,
)
from social_dynamics_simulation.environment.storms.shear import (
    ShearRainfallConfig,
    estimate_environmental_vertical_wind_shear,
    read_era5_pressure_level_winds,
    shear_asymmetric_rainfall_field,
)
from social_dynamics_simulation.environment.storms.track import (
    interpolate_track_observation,
)
from social_dynamics_simulation.geography.provenance import (
    GeographicSourceMetadata,
    GeographicTransformation,
)
from social_dynamics_simulation.geography.world import (
    GridSpec,
    RasterLayer,
    World,
)

DOI = "10.5067/GPM/IMERG/3B-HH/07"
KNOTS_TO_M_S = 0.5144444444444445


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def target_grid(lat_bounds, lon_bounds, crs: str, cell_size_m: float) -> GridSpec:
    pyproj = importlib.import_module("pyproj")
    transformer = pyproj.Transformer.from_crs("EPSG:4326", crs, always_xy=True)
    points = [
        transformer.transform(lon, lat, errcheck=True)
        for lon in lon_bounds
        for lat in lat_bounds
    ]
    min_x, max_x = min(p[0] for p in points), max(p[0] for p in points)
    min_y, max_y = min(p[1] for p in points), max(p[1] for p in points)
    return GridSpec(
        rows=math.ceil((max_y - min_y) / cell_size_m),
        columns=math.ceil((max_x - min_x) / cell_size_m),
        cell_size_m=cell_size_m,
        origin_x_m=min_x,
        origin_y_m=min_y,
    )


def select_track(tracks, args, target_time):
    candidates = [
        track
        for track in tracks
        if track.storm_id == args.storm_id
        and track.source_series.upper() == args.agency_series
        and track.track_type.upper() == args.track_type
        and track.observations[0].source_agency.lower() == args.source_agency.lower()
    ]
    if len(candidates) != 1:
        raise ValueError(f"expected one matching track; found {len(candidates)}")
    track = candidates[0]
    nearest_observation = min(
        track.observations,
        key=lambda item: abs((item.observed_at - target_time).total_seconds()),
    )
    offset = abs((nearest_observation.observed_at - target_time).total_seconds())
    if offset > args.maximum_track_offset_hours * 3600:
        raise ValueError("nearest track fix is too far from the IMERG interval start")
    observation = interpolate_track_observation(track, target_time)
    if (
        observation.translation_speed_m_s is None
        or observation.translation_bearing_degrees is None
    ):
        raise ValueError("selected track fix has no complete translation vector")
    return track, observation, offset


def fit_symmetric_baseline(
    world, observed_layer, coverage, storm, centre_row, centre_column, args
):
    samples = [
        (r, c, value, coverage[r][c])
        for r, row in enumerate(observed_layer.values)
        for c, value in enumerate(row)
        if value is not None and coverage[r][c] > 0
    ]
    if not samples:
        raise ValueError("no valid IMERG target cells")
    best = None
    radius = args.radius_min_cells
    while radius <= args.radius_max_cells + 1e-9:
        unit_state = StormState(
            storm_id=storm,
            centre_row=centre_row,
            centre_column=centre_column,
            radius_cells=radius,
            peak_rainfall_mm_per_tick=1.0,
            velocity_rows_per_tick=args.velocity_rows,
            velocity_columns_per_tick=args.velocity_columns,
        )
        unit = rainfall_field(world, unit_state).values
        numerator = sum(w * unit[r][c] * value for r, c, value, w in samples)
        denominator = sum(w * unit[r][c] ** 2 for r, c, _, w in samples)
        if denominator > 0:
            peak = max(0.0, numerator / denominator)
            predicted = tuple(peak * unit[r][c] for r, c, _, _ in samples)
            actual = tuple(value for _, _, value, _ in samples)
            weights = tuple(weight for _, _, _, weight in samples)
            weight_sum = sum(weights)
            residuals = tuple(
                estimate - value
                for estimate, value in zip(predicted, actual, strict=True)
            )
            sse = sum(
                weight * residual**2
                for weight, residual in zip(weights, residuals, strict=True)
            )
            if best is None or sse < best["sse"]:
                best = {
                    "radius_cells": radius,
                    "peak_mm_per_tick": peak,
                    "sse": sse,
                    "samples": samples,
                    "predicted": predicted,
                    "actual": actual,
                    "weights": weights,
                    "weight_sum": weight_sum,
                }
        radius += args.radius_step_cells
    if best is None:
        raise ValueError("symmetric model has no valid fit")
    best["weighted_mae_mm"] = (
        sum(
            w * abs(p - a)
            for p, a, w in zip(
                best["predicted"], best["actual"], best["weights"], strict=True
            )
        )
        / best["weight_sum"]
    )
    best["weighted_rmse_mm"] = math.sqrt(best["sse"] / best["weight_sum"])
    best["weighted_bias_model_minus_observed_mm"] = (
        sum(
            w * (p - a)
            for p, a, w in zip(
                best["predicted"], best["actual"], best["weights"], strict=True
            )
        )
        / best["weight_sum"]
    )
    quadrant_values = {name: [] for name in ("NE", "NW", "SE", "SW")}
    for index, (r, c, actual, weight) in enumerate(best["samples"]):
        quadrant = ("N" if r >= centre_row else "S") + (
            "E" if c >= centre_column else "W"
        )
        quadrant_values[quadrant].append((actual - best["predicted"][index], weight))
    best["quadrant_residuals"] = {
        name: (
            sum(residual * weight for residual, weight in values)
            / sum(weight for _, weight in values)
            if values
            else None
        )
        for name, values in quadrant_values.items()
    }
    return best


def score_layer(layer, observed_layer, coverage):
    """Return coverage-weighted error metrics on common valid cells."""
    samples = [
        (predicted, observed_layer.values[row][column], coverage[row][column])
        for row, values in enumerate(layer.values)
        for column, predicted in enumerate(values)
        if predicted is not None
        and observed_layer.values[row][column] is not None
        and coverage[row][column] > 0
    ]
    if not samples:
        raise ValueError("model and IMERG have no common valid covered cells")
    weight_sum = sum(weight for _, _, weight in samples)
    errors = tuple(predicted - observed for predicted, observed, _ in samples)
    weights = tuple(weight for _, _, weight in samples)
    return {
        "comparison_cells": len(samples),
        "weighted_mae_mm": sum(
            weight * abs(error)
            for weight, error in zip(weights, errors, strict=True)
        )
        / weight_sum,
        "weighted_rmse_mm": math.sqrt(
            sum(
                weight * error**2
                for weight, error in zip(weights, errors, strict=True)
            )
            / weight_sum
        ),
        "weighted_bias_model_minus_observed_mm": sum(
            weight * error
            for weight, error in zip(weights, errors, strict=True)
        )
        / weight_sum,
    }


def maximum_location(values, grid, inverse):
    candidates = [
        (value, r, c)
        for r, row in enumerate(values)
        for c, value in enumerate(row)
        if value is not None
    ]
    if not candidates:
        return None
    value, row, column = max(candidates)
    x, y = grid.cell_centre((row, column))
    lon, lat = inverse.transform(x, y)
    return {
        "value_mm": value,
        "row": row,
        "column": column,
        "latitude_degrees": lat,
        "longitude_degrees": lon,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=pathlib.Path, required=True)
    parser.add_argument("--track-source", type=pathlib.Path, required=True)
    parser.add_argument(
        "--pressure-level-source",
        type=pathlib.Path,
        help="Optional ERA5 200/850 hPa wind NetCDF for shear-aware comparison.",
    )
    parser.add_argument("--shear-strength", type=float, default=0.35)
    parser.add_argument("--outer-rainband-strength", type=float, default=0.35)
    parser.add_argument("--hemisphere", choices=("north", "south"), default="north")
    parser.add_argument("--motion-strength", type=float, default=0.0)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--run", choices=("Early", "Late", "Final"), default="Final")
    parser.add_argument("--storm-id", default="2013306N07162")
    parser.add_argument("--agency-series", choices=("USA", "WMO"), default="USA")
    parser.add_argument("--source-agency", default="jtwc_wp")
    parser.add_argument("--track-type", default="MAIN")
    parser.add_argument("--latitude-bounds", nargs=2, type=float, default=(7.7, 9.7))
    parser.add_argument(
        "--longitude-bounds", nargs=2, type=float, default=(131.7, 133.7)
    )
    parser.add_argument("--model-crs", default="EPSG:32653")
    parser.add_argument("--cell-size-m", type=float, default=10_000.0)
    parser.add_argument("--tick-duration-seconds", type=float, default=1_800.0)
    parser.add_argument("--maximum-track-offset-hours", type=float, default=3.0)
    parser.add_argument("--radius-min-cells", type=float, default=1.0)
    parser.add_argument("--radius-max-cells", type=float, default=20.0)
    parser.add_argument("--radius-step-cells", type=float, default=0.25)
    args = parser.parse_args()

    pyproj = importlib.import_module("pyproj")
    shapely = importlib.import_module("shapely")
    lat_bounds = tuple(args.latitude_bounds)
    lon_bounds = tuple(args.longitude_bounds)
    imerg = read_imerg_v07_hdf5(
        args.source,
        run=args.run,
        latitude_bounds=lat_bounds,
        longitude_bounds=lon_bounds,
    )
    tracks = read_ibtracs_tracks(args.track_source, agency_series=args.agency_series)
    track, track_obs, track_offset = select_track(tracks, args, imerg.interval_start)
    grid = target_grid(lat_bounds, lon_bounds, args.model_crs, args.cell_size_m)
    forward = pyproj.Transformer.from_crs("EPSG:4326", args.model_crs, always_xy=True)
    inverse = pyproj.Transformer.from_crs(args.model_crs, "EPSG:4326", always_xy=True)
    centre_x, centre_y = forward.transform(
        track_obs.longitude_degrees, track_obs.latitude_degrees, errcheck=True
    )
    centre_column = (centre_x - grid.origin_x_m) / grid.cell_size_m - 0.5
    centre_row = (centre_y - grid.origin_y_m) / grid.cell_size_m - 0.5
    velocity_rows, velocity_columns = translation_velocity_cells_per_tick(
        track_obs.translation_speed_m_s,
        track_obs.translation_bearing_degrees,
        grid_cell_size_m=args.cell_size_m,
        tick_duration_seconds=args.tick_duration_seconds,
    )
    args.velocity_rows = velocity_rows
    args.velocity_columns = velocity_columns

    rate_to_depth = GeographicTransformation(
        operation="half-hour rate-to-depth conversion",
        software="SDS IMERG adapter",
        software_version="V3.0.8",
        parameters=(("source_units", "mm/hr"), ("target_units", "mm")),
    )
    area_transform = GeographicTransformation(
        operation="projected polygon-overlap area-weighted remapping",
        software="Shapely/pyproj",
        software_version=f"{shapely.__version__}/{pyproj.__version__}",
        parameters=(
            ("model_crs", args.model_crs),
            ("cell_size_m", str(args.cell_size_m)),
            ("coverage", "reported separately"),
        ),
    )
    provenance = GeographicSourceMetadata(
        source_id=imerg.granule_id,
        provider="NASA GPM",
        dataset=f"IMERG {args.run} Run half-hourly precipitation",
        product_version="V07",
        source_reference=DOI,
        licence_id="NASA Earthdata data policy",
        attribution="NASA GPM IMERG",
        source_checksum_sha256=sha256(args.source),
        source_crs="EPSG:4326",
        source_extent=(lon_bounds[0], lat_bounds[0], lon_bounds[1], lat_bounds[1]),
        source_resolution=(0.1, 0.1),
        source_nodata_encoding="-9999.9",
        source_semantic="rainfall",
        representation_kind="precipitation_rate",
        acquired_at=imerg.interval_start.isoformat(),
        vertical_reference_status="not_applicable",
        transformations=(rate_to_depth, area_transform),
    )
    remapped = imerg.area_weighted_rainfall_layer(
        grid,
        provenance,
        model_crs=args.model_crs,
        layer_id=f"imerg-area-weighted:{imerg.granule_id}",
    )
    elevation = RasterLayer(
        layer_id="flat-comparison-mask",
        semantic="elevation",
        unit="m",
        values=tuple(tuple(0.0 for _ in range(grid.columns)) for _ in range(grid.rows)),
    )
    world = World(
        world_id="haiyan-comparison-world",
        grid=grid,
        elevation=elevation,
        features=(),
    )
    fit = fit_symmetric_baseline(
        world,
        remapped.rainfall_layer,
        remapped.coverage_fraction,
        args.storm_id,
        centre_row,
        centre_column,
        args,
    )
    fitted_state = StormState(
        storm_id=args.storm_id,
        centre_row=centre_row,
        centre_column=centre_column,
        radius_cells=fit["radius_cells"],
        peak_rainfall_mm_per_tick=fit["peak_mm_per_tick"],
        velocity_rows_per_tick=velocity_rows,
        velocity_columns_per_tick=velocity_columns,
    )
    model_layer = rainfall_field(world, fitted_state)
    asymmetric_comparison = None
    shear_source = None
    if args.pressure_level_source is not None:
        shear_time = imerg.interval_start
        shear_observation = track_obs
        shear_field = read_era5_pressure_level_winds(
            args.pressure_level_source,
            valid_time=shear_time,
        )
        shear = estimate_environmental_vertical_wind_shear(
            shear_field,
            cyclone_latitude_degrees=shear_observation.latitude_degrees,
            cyclone_longitude_degrees=shear_observation.longitude_degrees,
        )
        shear_x, shear_y = forward.transform(
            shear_observation.longitude_degrees,
            shear_observation.latitude_degrees,
            errcheck=True,
        )
        shear_state = StormState(
            storm_id=args.storm_id,
            centre_row=(shear_y - grid.origin_y_m) / grid.cell_size_m - 0.5,
            centre_column=(shear_x - grid.origin_x_m) / grid.cell_size_m - 0.5,
            radius_cells=fit["radius_cells"],
            peak_rainfall_mm_per_tick=fit["peak_mm_per_tick"],
        )
        shear_config = ShearRainfallConfig(
            strength=args.shear_strength,
            outer_rainband_strength=args.outer_rainband_strength,
            hemisphere=args.hemisphere,
            motion_strength=args.motion_strength,
        )
        motion_arguments = {}
        if args.motion_strength > 0.0:
            if (
                shear_observation.translation_speed_m_s is None
                or shear_observation.translation_bearing_degrees is None
            ):
                raise ValueError(
                    "interpolated track fix lacks motion data required by "
                    "the configured motion asymmetry"
                )
            motion_arguments = {
                "storm_motion_bearing_degrees": (
                    shear_observation.translation_bearing_degrees
                ),
                "storm_motion_speed_m_s": shear_observation.translation_speed_m_s,
            }
        asymmetric_layer = shear_asymmetric_rainfall_field(
            world,
            shear_state,
            shear,
            shear_config,
            **motion_arguments,
        )
        asymmetric_comparison = {
            "fit_parameters": {
                "radius_cells": fit["radius_cells"],
                "peak_rainfall_mm_per_tick": fit["peak_mm_per_tick"],
                "inherited_from": "symmetric baseline fit to this same IMERG granule",
            },
            "shear": {
                "valid_time_utc": shear_field.valid_time.isoformat(),
                "u_east_m_s": shear.u_east_m_s,
                "v_north_m_s": shear.v_north_m_s,
                "magnitude_m_s": shear.magnitude_m_s,
                "bearing_degrees": shear.bearing_degrees,
                "sample_count": shear.sample_count,
                "inner_radius_km": shear.inner_radius_km,
                "outer_radius_km": shear.outer_radius_km,
            },
            "configuration": {
                "hemisphere": args.hemisphere,
                "inner_core_strength": args.shear_strength,
                "outer_rainband_strength": args.outer_rainband_strength,
                "motion_strength": args.motion_strength,
            },
            "metrics": score_layer(
                asymmetric_layer, remapped.rainfall_layer, remapped.coverage_fraction
            ),
            "maximum": maximum_location(asymmetric_layer.values, grid, inverse),
        }
        shear_source = {
            "filename": args.pressure_level_source.name,
            "sha256": sha256(args.pressure_level_source),
            "valid_time_utc": shear_time.isoformat(),
        }
    observed_values = [
        value
        for row in remapped.rainfall_layer.values
        for value in row
        if value is not None
    ]
    coverage_values = [value for row in remapped.coverage_fraction for value in row]
    valid_coverage = [value for value in coverage_values if value > 0]
    displacement_m = track_obs.translation_speed_m_s * args.tick_duration_seconds
    bearing = math.radians(track_obs.translation_bearing_degrees)
    report = {
        "status": "completed",
        "comparison_type": "in-sample calibration of symmetric radial rainfall",
        "source": {
            "imerg_filename": args.source.name,
            "imerg_sha256": sha256(args.source),
            "track_filename": args.track_source.name,
            "track_sha256": sha256(args.track_source),
            "interval_start_utc": imerg.interval_start.isoformat(),
            "interval_end_utc": imerg.interval_end.isoformat(),
        },
        "grid": {
            "crs": args.model_crs,
            "rows": grid.rows,
            "columns": grid.columns,
            "cell_size_m": grid.cell_size_m,
            "terrain_used": False,
        },
        "track": {
            "storm_id": track.storm_id,
            "agency_series": track.source_series,
            "source_agency": track_obs.source_agency,
            "track_type": track.track_type,
            "observation_time_utc": track_obs.observed_at.isoformat(),
            "nearest_source_fix_offset_seconds": track_offset,
            "coordinate_source": track_obs.coordinate_source,
            "latitude_degrees": track_obs.latitude_degrees,
            "longitude_degrees": track_obs.longitude_degrees,
            "translation_speed_m_s": track_obs.translation_speed_m_s,
            "translation_bearing_degrees": track_obs.translation_bearing_degrees,
            "velocity_rows_per_tick": velocity_rows,
            "velocity_columns_per_tick": velocity_columns,
            "displacement_north_m": displacement_m * math.cos(bearing),
            "displacement_east_m": displacement_m * math.sin(bearing),
        },
        "observation": {
            "valid_cells": len(observed_values),
            "mean_depth_mm": statistics.mean(observed_values),
            "median_depth_mm": statistics.median(observed_values),
            "maximum": maximum_location(remapped.rainfall_layer.values, grid, inverse),
            "mean_valid_coverage_fraction": statistics.mean(valid_coverage),
            "full_coverage_cells": sum(value >= 0.999999 for value in coverage_values),
            "partial_coverage_cells": sum(
                0 < value < 0.999999 for value in coverage_values
            ),
            "no_coverage_cells": sum(value == 0 for value in coverage_values),
        },
        "shear_source": shear_source,
        "asymmetric_model_comparison": asymmetric_comparison,
        "symmetric_model_fit": {
            "fit_type": "coverage-weighted least squares; in-sample",
            "fit_cells": len(fit["samples"]),
            "radius_cells": fit["radius_cells"],
            "peak_rainfall_mm_per_tick": fit["peak_mm_per_tick"],
            "weighted_mae_mm": fit["weighted_mae_mm"],
            "weighted_rmse_mm": fit["weighted_rmse_mm"],
            "weighted_bias_model_minus_observed_mm": fit[
                "weighted_bias_model_minus_observed_mm"
            ],
            "residual_quadrant_mean_observed_minus_model_mm": fit["quadrant_residuals"],
            "maximum": maximum_location(model_layer.values, grid, inverse),
        },
        "interpretation": [
            "Peak and radius are fitted to this same granule; this is calibration, not independent validation.",
            "The symmetric radial model is azimuthally symmetric and cannot reproduce quadrant structure.",
            "The optional shear-aware result uses the same in-sample fitted radius and peak; it is a diagnostic comparison, not independent validation.",
            "The symmetric baseline and optional shear-aware field use the same exact-time track position; the reported source-fix offset describes the nearest underlying agency observation.",
            "A flat all-valid elevation layer is used only as a comparison mask; no DEM or hydrological response is included.",
            "Area-weighted values are means over valid overlap area; coverage is reported separately and strict rainfall-volume conservation is not claimed.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
