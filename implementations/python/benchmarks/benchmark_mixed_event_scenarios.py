"""Repeatable workload and measurement harness for mixed environmental events.

The benchmark compares event-composition workloads through the production event
runner and terrain runtime. Timing and memory are software-performance measures;
water diagnostics are model outputs, not empirical validation.
"""

from __future__ import annotations

import json
import platform
import sys
import time
import tracemalloc
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from statistics import median

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
    EnvironmentalEventRunner,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    TerrainEnvironmentEventBackend,
)


@dataclass(frozen=True, slots=True)
class MixedEventBenchmarkCase:
    """One reproducible mixed-event workload."""

    name: str
    plan: EnvironmentalEventPlan
    storm_composition_policy: str = "additive"


@dataclass(frozen=True, slots=True)
class MixedEventBenchmarkResult:
    """Measured runtime and diagnostic summary for one workload."""

    name: str
    storm_composition_policy: str
    horizon_exclusive: int
    event_plan_fingerprint: str
    runtime_configuration_fingerprint: str
    event_count: int
    event_observation_count: int
    process_observation_count: int
    repetitions: int
    wall_seconds: float
    peak_traced_memory_bytes: int
    total_rainfall_cell_depth_sum_mm: float
    total_actual_evapotranspiration_cell_depth_sum_mm: float
    maximum_absolute_water_balance_error_mm: float


def _storm(
    event_id: str, tick: int, action: str, storm_id: str, **values: object
) -> EnvironmentalEvent:
    return EnvironmentalEvent.create(
        event_id,
        "storm_lifecycle",
        tick,
        {"action": action, "storm_id": storm_id, **values},
    )


def build_mixed_event_benchmark_cases(
    horizon_exclusive: int = 28,
) -> tuple[MixedEventBenchmarkCase, ...]:
    """Build controlled single-storm, overlap and cross-process workloads."""
    if type(horizon_exclusive) is not int or horizon_exclusive < 28:
        raise ValueError("horizon_exclusive must be an integer of at least 28")
    storm_a = {
        "centre_row": 3.0,
        "centre_column": 3.0,
        "radius_cells": 2.5,
        "peak_rainfall_mm_per_tick": 6.0,
        "velocity_rows_per_tick": 0.0,
        "velocity_columns_per_tick": 0.25,
        "initial_intensity_multiplier": 1.0,
    }
    storm_b = {
        "centre_row": 4.0,
        "centre_column": 4.0,
        "radius_cells": 2.0,
        "peak_rainfall_mm_per_tick": 5.0,
        "velocity_rows_per_tick": -0.2,
        "velocity_columns_per_tick": -0.25,
        "initial_intensity_multiplier": 1.0,
    }
    single = EnvironmentalEventPlan(
        (
            _storm("a-start", 0, "start", "storm-a", **storm_a),
            EnvironmentalEvent.create(
                "b-track",
                "storm_track_update",
                10,
                {
                    "storm_id": "storm-b",
                    "centre_row": 5.0,
                    "centre_column": 6.0,
                    "velocity_rows_per_tick": -0.2,
                    "velocity_columns_per_tick": -0.25,
                },
            ),
            _storm("a-end", 20, "end", "storm-a"),
        ),
        horizon_exclusive,
        "sequential",
    )
    overlap = EnvironmentalEventPlan(
        (
            _storm("a-start", 0, "start", "storm-a", **storm_a),
            _storm("b-start", 4, "start", "storm-b", **storm_b),
            EnvironmentalEvent.create(
                "overlap-rain", "rainfall_pulse", 4, {"rainfall_mm": 3.5}
            ),
            _storm(
                "a-intensify",
                8,
                "intensity_change",
                "storm-a",
                intensity_multiplier=1.4,
            ),
            _storm("a-end", 20, "end", "storm-a"),
            _storm("b-end", 22, "end", "storm-b"),
        ),
        horizon_exclusive,
        "concurrent",
    )
    mixed = EnvironmentalEventPlan(
        (
            _storm("a-start", 0, "start", "storm-a", **storm_a),
            _storm("b-start", 4, "start", "storm-b", **storm_b),
            EnvironmentalEvent.create(
                "drought-start",
                "drought_lifecycle",
                3,
                {
                    "action": "start",
                    "precipitation_multiplier": 0.35,
                    "evapotranspiration_mm_per_tick": 1.5,
                },
            ),
            EnvironmentalEvent.create(
                "rain-pulse", "rainfall_pulse", 3, {"rainfall_mm": 3.5}
            ),
            _storm(
                "a-intensify",
                8,
                "intensity_change",
                "storm-a",
                intensity_multiplier=1.4,
            ),
            EnvironmentalEvent.create(
                "b-track",
                "storm_track_update",
                10,
                {
                    "storm_id": "storm-b",
                    "centre_row": 5.0,
                    "centre_column": 6.0,
                    "velocity_rows_per_tick": -0.2,
                    "velocity_columns_per_tick": -0.25,
                },
            ),
            EnvironmentalEvent.create(
                "drought-intensify",
                "drought_lifecycle",
                12,
                {
                    "action": "intensity_change",
                    "precipitation_multiplier": 0.2,
                    "evapotranspiration_mm_per_tick": 2.0,
                },
            ),
            _storm("a-end", 20, "end", "storm-a"),
            _storm("b-end", 22, "end", "storm-b"),
            EnvironmentalEvent.create(
                "drought-end", "drought_lifecycle", 24, {"action": "end"}
            ),
        ),
        horizon_exclusive,
        "concurrent",
    )
    return (
        MixedEventBenchmarkCase("single-storm-control", single, "additive"),
        MixedEventBenchmarkCase("two-storms-additive", overlap, "additive"),
        MixedEventBenchmarkCase("two-storms-maximum", overlap, "maximum"),
        MixedEventBenchmarkCase("storms-drought-rainfall-additive", mixed, "additive"),
        MixedEventBenchmarkCase("storms-drought-rainfall-maximum", mixed, "maximum"),
    )


def run_mixed_event_benchmark(
    cases: Iterable[MixedEventBenchmarkCase] | None = None,
    repetitions: int = 3,
) -> tuple[MixedEventBenchmarkResult, ...]:
    """Execute each workload repeatedly and return median runtime measurements."""
    if type(repetitions) is not int or repetitions < 1:
        raise ValueError("repetitions must be a positive integer")
    selected = (
        tuple(cases) if cases is not None else build_mixed_event_benchmark_cases()
    )
    results: list[MixedEventBenchmarkResult] = []
    for case in selected:
        if not isinstance(case, MixedEventBenchmarkCase):
            raise TypeError("cases must contain MixedEventBenchmarkCase values")
        wall_samples: list[float] = []
        peak_samples: list[int] = []
        stable_metrics: tuple[int, int, float, float, float] | None = None
        for _ in range(repetitions):
            backend = TerrainEnvironmentEventBackend(
                horizon_exclusive=case.plan.horizon_exclusive,
                scenario_id="river_floodplain",
                storm_composition_policy=case.storm_composition_policy,
            )
            tracemalloc.start()
            started = time.perf_counter()
            try:
                outcome = EnvironmentalEventRunner().run(case.plan, backend)
                wall_samples.append(time.perf_counter() - started)
                _, peak_memory = tracemalloc.get_traced_memory()
                peak_samples.append(peak_memory)
            finally:
                tracemalloc.stop()
            event_records = [
                record.observation
                for record in outcome.final_observation.history.records
                if record.kind == "event"
            ]
            process_records = [
                record.observation
                for record in outcome.final_observation.history.records
                if record.kind == "process"
            ]
            diagnostics = []
            for record in process_records:
                try:
                    value = json.loads(record.diagnostics_json)
                except (TypeError, json.JSONDecodeError):
                    continue
                if isinstance(value, dict):
                    diagnostics.append(value)
            metrics = (
                len(event_records),
                len(process_records),
                sum(
                    float(item.get("rainfall_input_mm", 0.0))
                    for item in diagnostics
                ),
                sum(
                    float(item.get("actual_evapotranspiration_mm", 0.0))
                    for item in diagnostics
                ),
                max(
                    (
                        abs(float(item["water_balance_error_mm"]))
                        for item in diagnostics
                        if isinstance(
                            item.get("water_balance_error_mm"), (int, float)
                        )
                    ),
                    default=0.0,
                ),
            )
            if stable_metrics is not None and metrics != stable_metrics:
                raise RuntimeError(
                    f"workload {case.name!r} produced non-repeatable diagnostics"
                )
            stable_metrics = metrics
        assert stable_metrics is not None
        event_count, process_count, rainfall, evapotranspiration, balance_error = (
            stable_metrics
        )
        results.append(
            MixedEventBenchmarkResult(
                name=case.name,
                storm_composition_policy=case.storm_composition_policy,
                horizon_exclusive=case.plan.horizon_exclusive,
                event_plan_fingerprint=case.plan.fingerprint,
                runtime_configuration_fingerprint=backend.plan_fingerprint,
                event_count=len(case.plan.events),
                event_observation_count=event_count,
                process_observation_count=process_count,
                repetitions=repetitions,
                wall_seconds=median(wall_samples),
                peak_traced_memory_bytes=max(peak_samples),
                total_rainfall_cell_depth_sum_mm=rainfall,
                total_actual_evapotranspiration_cell_depth_sum_mm=evapotranspiration,
                maximum_absolute_water_balance_error_mm=balance_error,
            )
        )
    return tuple(results)


def main() -> None:
    """Print benchmark results and execution environment as JSON."""
    report = {
        "python": sys.version,
        "platform": platform.platform(),
        "results": [
            asdict(result) for result in run_mixed_event_benchmark()
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
