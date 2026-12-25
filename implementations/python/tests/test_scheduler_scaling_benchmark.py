"""Contract tests for parameterised scheduler workload scaling."""
from __future__ import annotations

import sys
from pathlib import Path

BENCHMARK_ROOT = Path(__file__).resolve().parents[1] / "benchmarks"
sys.path.insert(0, str(BENCHMARK_ROOT))

import run_scheduler_scaling as scaling  # noqa: E402


def test_workload_catalogue_covers_required_scaling_dimensions():
    assert {item.event_density for item in scaling.DEFAULT_WORKLOADS} >= {
        "uniform", "clustered", "sparse"
    }
    assert max(item.process_count for item in scaling.DEFAULT_WORKLOADS) > min(
        item.process_count for item in scaling.DEFAULT_WORKLOADS
    )
    assert max(item.horizon for item in scaling.DEFAULT_WORKLOADS) > min(
        item.horizon for item in scaling.DEFAULT_WORKLOADS
    )
    assert any(item.cancellation_rate > 0 for item in scaling.DEFAULT_WORKLOADS)
    assert any(item.reschedule_rate > 0 for item in scaling.DEFAULT_WORKLOADS)


def test_every_scheduler_executes_exact_workload_counts():
    for workload in scaling.DEFAULT_WORKLOADS:
        expected_regular = workload.process_count * workload.horizon
        expected_events = workload.event_count - int(
            workload.event_count * workload.cancellation_rate
        )
        for scheduler_id in scaling.SCHEDULERS:
            result = scaling.run_case(scheduler_id, workload)
            assert result["regular_activations"] == expected_regular
            assert result["event_callbacks"] == expected_events
            assert result["expected_regular_activations"] == expected_regular
            assert result["expected_event_callbacks"] == expected_events


def test_measurement_retains_raw_samples_and_repeat_order():
    import random

    workload = scaling.DEFAULT_WORKLOADS[0]
    rows, flattened_order = scaling.measure(
        workload, repeats=3, warmups=0, rng=random.Random(91)
    )
    assert len(flattened_order) == 3 * len(scaling.SCHEDULERS)
    for row in rows:
        assert len(row["trial_wall_ns"]) == 3
        assert all(sample > 0 for sample in row["trial_wall_ns"])
        assert len(row["trial_order_by_repeat"]) == 3
        assert all(set(order) == set(scaling.SCHEDULERS)
                   for order in row["trial_order_by_repeat"])
