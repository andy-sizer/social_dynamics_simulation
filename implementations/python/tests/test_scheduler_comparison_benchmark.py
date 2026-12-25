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
        "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid"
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
