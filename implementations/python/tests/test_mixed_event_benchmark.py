"""Correctness checks for repeatable mixed-event benchmark workloads."""

import runpy
from pathlib import Path

import pytest

BENCHMARK = runpy.run_path(
    str(
        Path(__file__).parents[1]
        / "benchmarks"
        / "benchmark_mixed_event_scenarios.py"
    )
)
build_mixed_event_benchmark_cases = BENCHMARK["build_mixed_event_benchmark_cases"]
run_mixed_event_benchmark = BENCHMARK["run_mixed_event_benchmark"]


def test_benchmark_cases_cover_progressively_richer_event_compositions():
    cases = build_mixed_event_benchmark_cases()

    assert [case.name for case in cases] == [
        "single-storm-control",
        "two-storms-additive",
        "two-storms-maximum",
        "storms-drought-rainfall-additive",
        "storms-drought-rainfall-maximum",
    ]
    assert cases[0].plan.horizon_exclusive == 28
    assert len(cases[-1].plan.events) > len(cases[0].plan.events)


def test_benchmark_rejects_invalid_horizons_repetitions_and_cases():
    with pytest.raises(ValueError, match="at least 28"):
        build_mixed_event_benchmark_cases(27)
    with pytest.raises(ValueError, match="positive integer"):
        run_mixed_event_benchmark(repetitions=0)
    with pytest.raises(TypeError, match="MixedEventBenchmarkCase"):
        run_mixed_event_benchmark(cases=(object(),))


def test_benchmark_reports_runtime_and_process_diagnostics_for_each_case():
    results = run_mixed_event_benchmark(repetitions=2)

    assert len(results) == 5
    assert all(item.repetitions == 2 for item in results)
    assert all(item.wall_seconds >= 0 for item in results)
    assert all(item.peak_traced_memory_bytes > 0 for item in results)
    assert all(item.event_observation_count == item.event_count for item in results)
    assert all(len(item.event_plan_fingerprint) == 64 for item in results)
    assert all(len(item.runtime_configuration_fingerprint) == 64 for item in results)
    assert all(item.process_observation_count > 0 for item in results)
    assert all(item.maximum_absolute_water_balance_error_mm < 1e-8 for item in results)

    mixed_additive = next(
        item for item in results if item.name == "storms-drought-rainfall-additive"
    )
    mixed_maximum = next(
        item for item in results if item.name == "storms-drought-rainfall-maximum"
    )
    assert mixed_additive.event_plan_fingerprint == mixed_maximum.event_plan_fingerprint
    assert (
        mixed_additive.runtime_configuration_fingerprint
        != mixed_maximum.runtime_configuration_fingerprint
    )
    assert mixed_additive.total_rainfall_cell_depth_sum_mm > 0
    assert mixed_additive.total_actual_evapotranspiration_cell_depth_sum_mm > 0
    assert (
        mixed_additive.total_rainfall_cell_depth_sum_mm
        > mixed_maximum.total_rainfall_cell_depth_sum_mm
    )
