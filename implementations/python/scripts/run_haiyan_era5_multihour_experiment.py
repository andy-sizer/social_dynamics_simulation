"""Run the bounded 97-hour ERA5 Haiyan forcing experiment and write hourly CSV."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

from pyproj import Transformer

from social_dynamics_simulation.environment.observations.era5 import read_era5_npz
from social_dynamics_simulation.environment.observations.era5_netcdf import (
    read_era5_netcdf,
)
from social_dynamics_simulation.experiments.era5_multihour_run import (
    ERA5MultiHourPlan,
    run_era5_multihour_experiment,
)
from social_dynamics_simulation.geography.world import GridSpec


def _grid_for_bounds(
    bounds: tuple[float, float, float, float],
    *,
    model_crs: str,
    cell_size_m: float,
) -> GridSpec:
    min_lon, min_lat, max_lon, max_lat = bounds
    if not 0 < cell_size_m or not math.isfinite(cell_size_m):
        raise ValueError("cell_size_m must be finite and positive")
    transformer = Transformer.from_crs("EPSG:4326", model_crs, always_xy=True)
    projected = tuple(
        transformer.transform(longitude, latitude)
        for longitude, latitude in (
            (min_lon, min_lat),
            (min_lon, max_lat),
            (max_lon, min_lat),
            (max_lon, max_lat),
        )
    )
    min_x = min(point[0] for point in projected)
    max_x = max(point[0] for point in projected)
    min_y = min(point[1] for point in projected)
    max_y = max(point[1] for point in projected)
    return GridSpec(
        rows=math.ceil((max_y - min_y) / cell_size_m),
        columns=math.ceil((max_x - min_x) / cell_size_m),
        cell_size_m=cell_size_m,
        origin_x_m=min_x,
        origin_y_m=min_y,
    )


def _finite_values(layer) -> list[float]:
    return [
        float(value)
        for row in layer.values
        for value in row
        if value is not None and math.isfinite(value)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--netcdf", type=Path)
    source.add_argument("--archive", type=Path)
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Required only with --archive; validates the prepared NPZ and source hash.",
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start-index", type=int, default=24)
    parser.add_argument("--duration-hours", type=int, default=97)
    parser.add_argument("--model-crs", default="EPSG:32652")
    parser.add_argument("--cell-size-m", type=float, default=25_000.0)
    args = parser.parse_args()

    if args.netcdf is not None:
        if args.manifest is not None:
            parser.error("--manifest can only be used with --archive")
        dataset = read_era5_netcdf(args.netcdf)
        source_format = "NetCDF"
    else:
        dataset = read_era5_npz(args.archive, manifest_path=args.manifest)
        source_format = "prepared NPZ"

    grid = _grid_for_bounds(
        (122.0, 6.0, 134.0, 18.0),
        model_crs=args.model_crs,
        cell_size_m=args.cell_size_m,
    )
    result = run_era5_multihour_experiment(
        dataset,
        grid,
        model_crs=args.model_crs,
        plan=ERA5MultiHourPlan(
            start_index=args.start_index,
            duration_hours=args.duration_hours,
        ),
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=(
                "tick",
                "timestamp_utc",
                "mean_temperature_c",
                "mean_wind_speed_10m_ms",
                "maximum_wind_speed_10m_ms",
                "minimum_msl_hpa",
                "mean_surface_pressure_pa",
            ),
        )
        writer.writeheader()
        for frame in result.frames:
            temperatures = _finite_values(frame.layer("temperature"))
            winds = _finite_values(frame.layer("wind_speed_10m"))
            pressures = _finite_values(frame.layer("mean_sea_level_pressure"))
            surface_pressures = _finite_values(frame.layer("surface_pressure"))
            writer.writerow(
                {
                    "tick": frame.tick,
                    "timestamp_utc": frame.timestamp_utc.isoformat(),
                    "mean_temperature_c": f"{sum(temperatures) / len(temperatures):.4f}",
                    "mean_wind_speed_10m_ms": f"{sum(winds) / len(winds):.4f}",
                    "maximum_wind_speed_10m_ms": f"{max(winds):.4f}",
                    "minimum_msl_hpa": f"{min(pressures) / 100:.4f}",
                    "mean_surface_pressure_pa": (
                        f"{sum(surface_pressures) / len(surface_pressures):.2f}"
                    ),
                }
            )

    summary = {
        "run_id": result.run_id,
        "source_format": source_format,
        "source_sha256": dataset.source_sha256,
        "hours": len(result.frames),
        "start_utc": result.frames[0].timestamp_utc.isoformat(),
        "end_utc": result.final_frame.timestamp_utc.isoformat(),
        "grid_rows": grid.rows,
        "grid_columns": grid.columns,
        "cell_size_m": grid.cell_size_m,
        "csv": str(args.output),
        "note": (
            "Dataset 1 contains no precipitation. Water stores are carried "
            "forward unchanged; no rainfall or flood response is inferred."
        ),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
