"""Contract tests for parameterised scheduler workload scaling."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

BENCHMARK_ROOT = Path(__file__).resolve().parents[1] / "benchmarks"
sys.path.insert(0, str(BENCHMARK_ROOT))

import merge_scheduler_rss as rss_merge  # noqa: E402
import run_scheduler_scaling as scaling  # noqa: E402



pytestmark = pytest.mark.fast

def test_workload_catalogue_covers_required_scaling_dimensions():
    assert {item.event_density for item in scaling.DEFAULT_WORKLOADS} >= {
        "uniform",
        "clustered",
        "sparse",
    }
    assert max(item.process_count for item in scaling.DEFAULT_WORKLOADS) > min(
        item.process_count for item in scaling.DEFAULT_WORKLOADS
    )
    assert max(item.horizon for item in scaling.DEFAULT_WORKLOADS) > min(
        item.horizon for item in scaling.DEFAULT_WORKLOADS
    )
    assert any(item.cancellation_rate > 0 for item in scaling.DEFAULT_WORKLOADS)
    assert any(item.reschedule_rate > 0 for item in scaling.DEFAULT_WORKLOADS)
    assert any(
        item.process_count == 0 and item.horizon >= 1000 and item.event_count > 0
        for item in scaling.DEFAULT_WORKLOADS
    )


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


@pytest.mark.benchmark
@pytest.mark.benchmark
def test_measurement_retains_raw_samples_and_repeat_order():
    import random

    workload = scaling.DEFAULT_WORKLOADS[0]
    rows, trial_orders = scaling.measure(
        workload, repeats=3, warmups=0, rng=random.Random(91)
    )
    assert len(rows) == len(scaling.SCHEDULERS)
    assert {row["scheduler_id"] for row in rows} == set(scaling.SCHEDULERS)
    assert len(trial_orders) == 3
    assert all(len(order) == len(scaling.SCHEDULERS) for order in trial_orders)
    for row in rows:
        assert len(row["trial_wall_ns"]) == 3
        assert all(sample > 0 for sample in row["trial_wall_ns"])
        assert row["trial_order_by_repeat"] == trial_orders


@pytest.mark.benchmark
@pytest.mark.benchmark
def test_isolated_rss_sample_reports_validated_work_and_memory():
    import os

    if os.name != "posix":
        return
    import json
    import subprocess

    completed = subprocess.run(
        [
            sys.executable,
            str(
                Path(__file__).resolve().parents[1]
                / "benchmarks"
                / "run_scheduler_scaling.py"
            ),
            "--rss-case",
            "fixed_step",
            "W01-small",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    sample = json.loads(completed.stdout)
    assert sample["rss_high_water_bytes"] > 0
    assert sample["rss_before_workload_bytes"] > 0
    assert sample["rss_incremental_high_water_bytes"] >= 0
    assert sample["work_counts"]["regular_activations"] == 20
    assert sample["work_counts"]["event_callbacks"] == 10


def test_rss_merge_checks_work_counts_and_computes_medians():
    workload = scaling.DEFAULT_WORKLOADS[0]
    report = {
        "method": {},
        "results": [
            {
                "workload": {
                    "workload_id": workload.workload_id,
                    "process_count": workload.process_count,
                    "horizon": workload.horizon,
                    "event_count": workload.event_count,
                    "cancellation_rate": workload.cancellation_rate,
                },
                "results": [{"scheduler_id": "fixed_step"}],
            }
        ],
    }
    sample = {
        "workload_id": workload.workload_id,
        "scheduler_id": "fixed_step",
        "rss_high_water_bytes": 1000,
        "rss_before_workload_bytes": 900,
        "rss_incremental_high_water_bytes": 100,
        "work_counts": {
            "regular_activations": 20,
            "event_callbacks": 10,
        },
    }
    merged = rss_merge.merge_rss(
        report, [sample, {**sample, "rss_high_water_bytes": 1200}], 2
    )
    row = merged["results"][0]["results"][0]
    assert row["median_process_rss_high_water_bytes"] == 1100
    assert row["median_process_rss_incremental_high_water_bytes"] == 100
    try:
        rss_merge.merge_rss(
            report,
            [
                {
                    **sample,
                    "work_counts": {"regular_activations": 19, "event_callbacks": 10},
                }
            ],
            1,
        )
    except ValueError as error:
        assert "recurring count mismatch" in str(error)
    else:
        raise AssertionError("RSS merge must reject mismatched callback counts")
