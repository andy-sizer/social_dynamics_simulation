"""Tests for the comparative scheduler benchmark driver."""

from __future__ import annotations

import sys
from pathlib import Path

BENCHMARK_ROOT = Path(__file__).resolve().parents[1] / "benchmarks"
sys.path.insert(0, str(BENCHMARK_ROOT))

import run_scheduler_comparison as benchmark  # noqa: E402


def test_benchmark_catalogue_has_explicit_capability_exclusions():
    assert set(benchmark.SCENARIOS["S01"]) == set(benchmark.SCHEDULERS)
    assert set(benchmark.SCENARIOS["S02"]) == {
        "mason_event",
        "simpy_process",
        "mesa_hybrid",
        "engine_hybrid",
    }
    assert set(benchmark.SCENARIOS["S08"]) == {"simpy_process"}
    assert set(benchmark.SCENARIOS["S09"]) == {"engine_hybrid"}


def test_every_applicable_case_passes_correctness_and_repeatability():
    for scenario_id, schedulers in benchmark.SCENARIOS.items():
        for scheduler_id in schedulers:
            digest = benchmark.verify_case(scenario_id, scheduler_id)
            assert len(digest) == 64


def test_split_horizon_scenario_preserves_scheduler_state():
    for scheduler_id in benchmark.SCENARIOS["S14"]:
        continuous = benchmark.execute("S14", scheduler_id, split=False)
        split = benchmark.execute("S14", scheduler_id, split=True)
        assert continuous.trace == split.trace


def test_interleaved_measurements_retain_raw_samples_and_reproducible_order():
    import random

    first = benchmark.measure_scenario(
        "S01", repeats=3, warmups=0, rng=random.Random(73)
    )
    second = benchmark.measure_scenario(
        "S01", repeats=3, warmups=0, rng=random.Random(73)
    )
    assert [item["scheduler_id"] for item in first] == [
        item["scheduler_id"] for item in second
    ]
    for left, right in zip(first, second, strict=True):
        sample = left["measurements"][0]
        repeated = right["measurements"][0]
        assert len(sample["trial_wall_ns"]) == 3
        assert all(value > 0 for value in sample["trial_wall_ns"])
        assert sample["trial_order_by_repeat"] == repeated["trial_order_by_repeat"]
        assert len(sample["trial_order_by_repeat"]) == 3
        assert all(
            set(order) == set(benchmark.SCENARIOS["S01"])
            for order in sample["trial_order_by_repeat"]
        )
