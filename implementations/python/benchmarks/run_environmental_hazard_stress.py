"""Descriptive scale benchmark for integrated seven-family hazard event runs.

Run from the repository root:
    python implementations/python/benchmarks/run_environmental_hazard_stress.py

The workload exercises the real terrain event backend and all seven event
families. It is not a physical hazard model or an empirical validation test.
"""

# ruff: noqa: E402,I001
from __future__ import annotations

import argparse
import gc
import json
import os
import platform
import statistics
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path

try:
    import resource
except ImportError:  # pragma: no cover - Windows has no resource module
    resource = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from social_dynamics_simulation.experiments.mixed_hazard_stress_scenario import (
    build_mixed_hazard_plan,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    TerrainEnvironmentEventBackend,
)
from social_dynamics_simulation.geography.world import GridSpec, RasterLayer, World


def parse_int_list(value: str) -> tuple[int, ...]:
    try:
        values = tuple(int(item.strip()) for item in value.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected comma-separated integers") from exc
    if not values or any(item <= 0 for item in values):
        raise argparse.ArgumentTypeError("all values must be positive integers")
    return values


def make_world(rows: int, columns: int) -> World:
    return World(
        f"hazard-stress-{rows}x{columns}",
        GridSpec(
            rows=rows,
            columns=columns,
            cell_size_m=100.0,
            origin_x_m=0.0,
            origin_y_m=0.0,
            crs="EPSG:3857",
        ),
        RasterLayer(
            "elevation",
            "elevation",
            "m",
            tuple(tuple(10.0 for _ in range(columns)) for _ in range(rows)),
        ),
        (),
    )


def peak_rss_bytes() -> int | None:
    if resource is None:
        return None
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Linux reports KiB; macOS reports bytes.
    return int(value if sys.platform == "darwin" else value * 1024)


def run_case(
    *,
    horizon: int,
    events_per_family: int,
    rows: int,
    columns: int,
    repeats: int,
) -> dict:
    samples = []
    allocation_peaks = []
    schedule_samples = []
    backend_start_samples = []
    advance_samples = []
    observe_samples = []
    final_history_count = 0
    expected_events = 7 * events_per_family

    for _ in range(repeats):
        gc.collect()
        tracemalloc.start()
        plan = build_mixed_hazard_plan(
            horizon_exclusive=horizon,
            events_per_family=events_per_family,
            rows=rows,
            columns=columns,
        )
        backend = TerrainEnvironmentEventBackend(
            horizon_exclusive=horizon,
            world=make_world(rows, columns),
        )

        started = time.perf_counter()
        phase_started = time.perf_counter()
        for event in plan.events:
            backend.schedule(event)
        schedule_elapsed = time.perf_counter() - phase_started
        phase_started = time.perf_counter()
        backend.start()
        backend_start_elapsed = time.perf_counter() - phase_started
        schedule_samples.append(schedule_elapsed + backend_start_elapsed)
        backend_start_samples.append(backend_start_elapsed)

        phase_started = time.perf_counter()
        backend.advance_to(horizon)
        advance_samples.append(time.perf_counter() - phase_started)

        phase_started = time.perf_counter()
        observation = backend.observe()
        observe_samples.append(time.perf_counter() - phase_started)
        samples.append(time.perf_counter() - started)

        _, peak = tracemalloc.get_traced_memory()
        allocation_peaks.append(peak)
        tracemalloc.stop()

        final_history_count = len(observation.history.records)
        if final_history_count < expected_events:
            raise AssertionError(
                f"history contains {final_history_count} records; "
                f"expected at least {expected_events} event records"
            )

    median_seconds = statistics.median(samples)
    return {
        "world_rows": rows,
        "world_columns": columns,
        "horizon_ticks": horizon,
        "events_per_family": events_per_family,
        "planned_event_count": expected_events,
        "wall_seconds_samples": samples,
        "median_wall_seconds": median_seconds,
        "median_schedule_and_start_seconds": statistics.median(schedule_samples),
        "median_backend_start_seconds": statistics.median(backend_start_samples),
        "median_event_schedule_seconds": statistics.median(
            schedule - start for schedule, start in zip(schedule_samples, backend_start_samples)
        ),
        "median_advance_seconds": statistics.median(advance_samples),
        "median_complete_history_observe_seconds": statistics.median(observe_samples),
        "ticks_per_second": horizon / median_seconds if median_seconds else None,
        "tracemalloc_peak_bytes_median": statistics.median(allocation_peaks),
        "process_peak_rss_bytes_after_case": peak_rss_bytes(),
        "final_history_record_count": final_history_count,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizons", type=parse_int_list, default=(1_000, 5_000))
    parser.add_argument(
        "--events-per-family", type=parse_int_list, default=(10, 25)
    )
    parser.add_argument("--grid-sizes", type=parse_int_list, default=(16, 32))
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    if any(horizon < 10 or horizon > 10_000 for horizon in args.horizons):
        parser.error("horizons must be between 10 and 10000")
    if any(count < 2 for count in args.events_per_family):
        parser.error("events-per-family values must be at least 2")
    if any(size < 4 for size in args.grid_sizes):
        parser.error("grid sizes must be at least 4")

    results = []
    for size in args.grid_sizes:
        for horizon in args.horizons:
            for event_count in args.events_per_family:
                results.append(
                    run_case(
                        horizon=horizon,
                        events_per_family=event_count,
                        rows=size,
                        columns=size,
                        repeats=args.repeats,
                    )
                )

    report = {
        "schema_version": "sds-mixed-hazard-stress-benchmark-v1",
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "rss_measurement_note": (
            "ru_maxrss is a process-wide high-water mark, not an isolated "
            "per-case RSS measurement; compare tracemalloc peaks per case."
        ),
        "representation_note": (
            "The cyclone uses the existing storm lifecycle. The other six "
            "hazard families are prescribed/observed event records. This "
            "benchmark measures software execution and history overhead, not "
            "physical hazard propagation or cross-hazard coupling."
        ),
        "results": results,
    }
    encoded = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded + "\n", encoding="utf-8")
    else:
        print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
