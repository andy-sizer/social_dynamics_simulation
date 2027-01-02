"""Run a 97-hour ERA5 precipitation-forcing integration smoke test.

The test deliberately uses a flat synthetic world and zero water-storage
capacities. It proves that observed hourly precipitation enters the V3
environmental process without synthetic storm rainfall being added. It does
not validate runoff routing, river discharge, floodplain exchange or inundation.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pyproj import Transformer

from social_dynamics_simulation.application.terrain_environment_simulation import (
    TerrainEnvironmentSimulation,
)
from social_dynamics_simulation.environment.observations.era5_precipitation import (
    read_era5_total_precipitation_netcdf,
)
from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
)
from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.environment.storms.scheduler_events import (
    StormLifecycleEvent,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World


def _grid_for_bounds(
    bounds: tuple[float, float, float, float],
    *,
    model_crs: str,
    cell_size_m: float,
) -> GridSpec:
    min_lon, min_lat, max_lon, max_lat = bounds
    if not math.isfinite(cell_size_m) or cell_size_m <= 0:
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
        crs=model_crs,
    )


def _maximum_hourly_cell_depth(schedule: tuple[RasterLayer, ...]) -> float:
    return max(
        (
            value
            for layer in schedule
            for row in layer.values
            for value in row
            if value is not None
        ),
        default=0.0,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--netcdf", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start-utc", default="2013-11-06T00:00:00Z")
    parser.add_argument("--duration-hours", type=int, default=97)
    parser.add_argument("--diagnostics-output", type=Path)
    parser.add_argument("--model-crs", default="EPSG:32652")
    parser.add_argument("--cell-size-m", type=float, default=25_000.0)
    args = parser.parse_args()

    try:
        start = datetime.fromisoformat(args.start_utc.replace("Z", "+00:00"))
    except ValueError as error:
        parser.error(f"invalid --start-utc: {error}")
    if start.tzinfo is None or start.utcoffset() is None:
        parser.error("--start-utc must include a UTC offset")
    start = start.astimezone(timezone.utc)
    if type(args.duration_hours) is not int or args.duration_hours < 1:
        parser.error("--duration-hours must be a positive integer")

    dataset = read_era5_total_precipitation_netcdf(
        args.netcdf,
        source_stream="oper",
    )
    grid = _grid_for_bounds(
        (122.0, 6.0, 134.0, 18.0),
        model_crs=args.model_crs,
        cell_size_m=args.cell_size_m,
    )
    schedule = dataset.rainfall_schedule(
        start,
        args.duration_hours,
        grid,
        model_crs=args.model_crs,
    )

    interval_end = start + timedelta(hours=args.duration_hours)
    source_diagnostics = tuple(
        item
        for item in dataset.hourly_spatial_diagnostics()
        if start <= item.interval_start_utc < interval_end
    )
    if len(source_diagnostics) != args.duration_hours:
        raise RuntimeError(
            "source-grid diagnostics do not cover every requested model interval"
        )
    if args.diagnostics_output is not None:
        args.diagnostics_output.parent.mkdir(parents=True, exist_ok=True)
        diagnostic_fields = (
            "interval_start_utc",
            "interval_end_utc",
            "valid_cell_count",
            "valid_area_m2",
            "area_mean_precipitation_mm",
            "precipitation_volume_m3",
            "maximum_cell_precipitation_mm",
            "maximum_cell_latitude",
            "maximum_cell_longitude",
            "wet_area_fraction",
            "precipitation_centroid_latitude",
            "precipitation_centroid_longitude",
            "centroid_displacement_km",
        )
        with args.diagnostics_output.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=diagnostic_fields)
            writer.writeheader()
            for item in source_diagnostics:
                writer.writerow(
                    {
                        "interval_start_utc": item.interval_start_utc.isoformat(),
                        "interval_end_utc": item.interval_end_utc.isoformat(),
                        "valid_cell_count": item.valid_cell_count,
                        "valid_area_m2": item.valid_area_m2,
                        "area_mean_precipitation_mm": item.area_mean_precipitation_mm,
                        "precipitation_volume_m3": item.precipitation_volume_m3,
                        "maximum_cell_precipitation_mm": item.maximum_cell_precipitation_mm,
                        "maximum_cell_latitude": item.maximum_cell_latitude,
                        "maximum_cell_longitude": item.maximum_cell_longitude,
                        "wet_area_fraction": item.wet_area_fraction,
                        "precipitation_centroid_latitude": item.precipitation_centroid_latitude,
                        "precipitation_centroid_longitude": item.precipitation_centroid_longitude,
                        "centroid_displacement_km": item.centroid_displacement_km,
                    }
                )

    total_source_volume_m3 = sum(
        item.precipitation_volume_m3 or 0.0 for item in source_diagnostics
    )
    total_source_area_hours_m2 = sum(
        item.valid_area_m2 for item in source_diagnostics
    )
    peak_source_hour = max(
        source_diagnostics,
        key=lambda item: (
            item.maximum_cell_precipitation_mm
            if item.maximum_cell_precipitation_mm is not None
            else -1.0
        ),
    )
    maximum_centroid_displacement_km = max(
        (
            item.centroid_displacement_km
            for item in source_diagnostics
            if item.centroid_displacement_km is not None
        ),
        default=0.0,
    )
    centroid_path_length_km = sum(
        item.centroid_displacement_km or 0.0 for item in source_diagnostics
    )

    elevation = RasterLayer(
        "synthetic-flat-elevation",
        "elevation",
        "m",
        tuple(tuple(0.0 for _ in range(grid.columns)) for _ in range(grid.rows)),
    )
    world = World("haiyan-precipitation-forcing-smoke-test", grid, elevation, ())
    environmental = EnvironmentalState(
        temperature_c=RasterLayer(
            "synthetic-temperature",
            "temperature",
            "degC",
            tuple(tuple(25.0 for _ in range(grid.columns)) for _ in range(grid.rows)),
        ),
        soil_moisture_mm=RasterLayer(
            "initial-soil-moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(0.0 for _ in range(grid.columns)) for _ in range(grid.rows)),
        ),
        surface_water_mm=RasterLayer(
            "initial-surface-water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(grid.columns)) for _ in range(grid.rows)),
        ),
    )
    storm = StormState(
        storm_id="haiyan-observed-precipitation",
        centre_row=grid.rows / 2,
        centre_column=grid.columns / 2,
        radius_cells=1.0,
        peak_rainfall_mm_per_tick=0.0,
    )
    event_plan = (
        StormLifecycleEvent(0, "start"),
        StormLifecycleEvent(args.duration_hours - 1, "end"),
    )
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_world_run(
        world,
        environmental,
        storm,
        EnvironmentalProcessConfig(0.0, 0.0, 0.0),
        event_plan,
        rainfall_schedule_mm=schedule,
        rng_seed=42,
    )
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, args.duration_hours)
    observation = simulation.observe(created.run_id, history_limit=100)
    process_records = [
        record.observation
        for record in observation.history.records
        if record.kind == "process"
    ]
    if len(process_records) != args.duration_hours:
        raise RuntimeError("runtime did not publish one process observation per hour")
    diagnostics = [json.loads(record.diagnostics_json) for record in process_records]
    if any(item["rainfall_forcing"] != "external_schedule" for item in diagnostics):
        raise RuntimeError("runtime did not consume the explicit rainfall schedule")

    rainfall_total = sum(item["rainfall_input_mm"] for item in diagnostics)
    runoff_total = sum(item["runoff_mm"] for item in diagnostics)
    balance_error = max(
        (abs(item["water_balance_error_mm"]) for item in diagnostics),
        default=0.0,
    )
    if not math.isclose(rainfall_total, runoff_total, rel_tol=0.0, abs_tol=1e-7):
        raise RuntimeError(
            "zero-capacity forcing smoke test failed rainfall/runoff balance"
        )
    if balance_error > 1e-7:
        raise RuntimeError("environmental water-balance error exceeded tolerance")

    source_valid_start = start + timedelta(hours=1)
    cell_count = grid.rows * grid.columns
    summary = {
        "status": "passed",
        "run_id": created.run_id,
        "source_file": args.netcdf.name,
        "source_sha256": dataset.source_sha256,
        "source_stream": dataset.source_stream,
        "source_data_type": dataset.data_type,
        "source_step_type": dataset.step_type,
        "source_step_units": dataset.step_units,
        "source_record_count": len(dataset.timestamps_utc),
        "source_valid_time_start_utc": dataset.timestamps_utc[0].isoformat(),
        "source_valid_time_end_utc": dataset.timestamps_utc[-1].isoformat(),
        "model_interval_start_utc": start.isoformat(),
        "model_interval_end_exclusive_utc": interval_end.isoformat(),
        "source_valid_time_window_start_utc": source_valid_start.isoformat(),
        "source_valid_time_window_end_utc": interval_end.isoformat(),
        "duration_hours": len(schedule),
        "grid_rows": grid.rows,
        "grid_columns": grid.columns,
        "cell_size_m": grid.cell_size_m,
        "mean_hourly_rainfall_mm_per_cell": rainfall_total
        / (cell_count * len(schedule)),
        "maximum_hourly_cell_rainfall_mm": _maximum_hourly_cell_depth(schedule),
        "rainfall_cell_depth_sum_mm": rainfall_total,
        "runoff_cell_depth_sum_mm": runoff_total,
        "rainfall_runoff_difference_mm": abs(rainfall_total - runoff_total),
        "maximum_absolute_water_balance_error_mm": balance_error,
        "source_grid_diagnostics": {
            "records": len(source_diagnostics),
            "area_weighted_mean_rainfall_mm_per_hour": (
                total_source_volume_m3 * 1000.0 / total_source_area_hours_m2
                if total_source_area_hours_m2 > 0.0
                else None
            ),
            "total_precipitation_volume_m3": total_source_volume_m3,
            "peak_hourly_cell_rainfall_mm": peak_source_hour.maximum_cell_precipitation_mm,
            "peak_hourly_cell_interval_end_utc": peak_source_hour.interval_end_utc.isoformat(),
            "peak_hourly_cell_latitude": peak_source_hour.maximum_cell_latitude,
            "peak_hourly_cell_longitude": peak_source_hour.maximum_cell_longitude,
            "maximum_hourly_centroid_displacement_km": maximum_centroid_displacement_km,
            "centroid_path_length_km": centroid_path_length_km,
            "area_method": (
                "spherical Earth radius 6371000 m; cell boundaries inferred from "
                "regular latitude/longitude coordinate centres"
            ),
            "interpretation": (
                "Source-grid area-weighted diagnostics only; nearest-neighbour "
                "model-grid remapping is not area-conservative."
            ),
        },
        "interval_convention": (
            "ERA5 tp at valid_time T represents the preceding one-hour period "
            "(T-1h, T], applied to model tick [tick_start, tick_start+1h)."
        ),
        "scope_note": (
            "Software forcing-integration smoke test only. Flat synthetic terrain "
            "and zero storage capacities deliberately send all rainfall to local "
            "runoff; no D8 routing, river discharge, floodplain exchange or "
            "hydraulic inundation is simulated or validated."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
