"""Reproducible microbenchmarks for the V3.0.2 scheduler scenario harness.

These measurements time the complete native-adapter scenario, including trace
recording. They are not isolated scheduler-core timings or scientific-model
benchmarks. Capability exclusions are intentional and reported explicitly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

PYTHON_ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = PYTHON_ROOT / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from social_dynamics_simulation.experiments.scheduling.scenarios import (  # noqa: E402
    expected_cancellation_rescheduling_trace,
    expected_equal_tie_breaking_trace,
    expected_irregular_event_timing_trace,
    expected_long_inactive_interval_trace,
    expected_mixed_regular_irregular_trace,
    expected_multi_rate_activity_trace,
    expected_positive_time_and_zero_time_trace,
    expected_process_suspension_trace,
    expected_regular_activity_trace,
    expected_same_time_ordering_trace,
    run_cancellation_rescheduling,
    run_equal_tie_breaking,
    run_irregular_event_timing,
    run_long_inactive_interval,
    run_mixed_regular_irregular,
    run_multi_rate_activity,
    run_positive_time_and_zero_time_events,
    run_process_suspension_and_event_waiting,
    run_regular_activity,
    run_same_time_ordering,
    run_split_horizon_continuity,
)

SCHEDULERS = (
    "fixed_step",
    "mason_event",
    "simpy_process",
    "mesa_hybrid",
    "engine_hybrid",
)

# A None expected-trace factory means the scenario's own adapter performs
# internal invariant checks; repeated-run determinism is still checked below.
SCENARIOS: dict[str, dict[str, Callable | None]] = {
    "S01": {
        "fixed_step": (run_regular_activity, expected_regular_activity_trace),
        "mason_event": (run_regular_activity, expected_regular_activity_trace),
        "simpy_process": (run_regular_activity, expected_regular_activity_trace),
        "mesa_hybrid": (run_regular_activity, expected_regular_activity_trace),
        "engine_hybrid": (run_regular_activity, expected_regular_activity_trace),
    },
    "S02": {
        key: (run_irregular_event_timing, expected_irregular_event_timing_trace)
        for key in ("mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid")
    },
    "S03": {
        key: (run_same_time_ordering, expected_same_time_ordering_trace)
        for key in SCHEDULERS
    },
    "S04": {
        key: (run_mixed_regular_irregular, expected_mixed_regular_irregular_trace)
        for key in ("mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid")
    },
    "S05": {
        key: (run_cancellation_rescheduling, expected_cancellation_rescheduling_trace)
        for key in ("mason_event", "mesa_hybrid", "engine_hybrid")
    },
    "S06": {
        key: (run_long_inactive_interval, expected_long_inactive_interval_trace)
        for key in ("mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid")
    },
    "S07": {
        key: (
            run_multi_rate_activity,
            lambda key=key: expected_multi_rate_activity_trace(key),
        )
        for key in ("mason_event", "simpy_process")
    },
    "S08": {
        "simpy_process": (
            lambda _key: run_process_suspension_and_event_waiting(),
            expected_process_suspension_trace,
        )
    },
    "S09": {
        "engine_hybrid": (
            lambda _key: run_positive_time_and_zero_time_events(),
            expected_positive_time_and_zero_time_trace,
        )
    },
    "S10": {
        key: (run_equal_tie_breaking, expected_equal_tie_breaking_trace)
        for key in SCHEDULERS
    },
    "S14": {
        key: (
            lambda scheduler, split=False: run_split_horizon_continuity(
                scheduler, split=split
            ),
            None,
        )
        for key in SCHEDULERS
    },
}


def trace_digest(records: tuple) -> str:
    payload = [
        {
            "time": record.time,
            "sequence": record.sequence,
            "kind": record.kind,
            "name": record.name,
            "payload": list(record.payload),
        }
        for record in records
    ]
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def execute(scenario_id: str, scheduler_id: str, split: bool = False):
    runner, _expected = SCENARIOS[scenario_id][scheduler_id]
    if scenario_id == "S14":
        return runner(scheduler_id, split=split)
    if scenario_id in {"S08", "S09"}:
        return runner(scheduler_id)
    return runner(scheduler_id)


def verify_case(scenario_id: str, scheduler_id: str) -> str:
    _runner, expected_factory = SCENARIOS[scenario_id][scheduler_id]
    first = execute(scenario_id, scheduler_id)
    second = execute(scenario_id, scheduler_id)
    first_digest = trace_digest(first.trace)
    if first_digest != trace_digest(second.trace):
        raise AssertionError(
            f"{scenario_id}/{scheduler_id}: repeated runs produced different traces"
        )
    if expected_factory is not None:
        expected = expected_factory()
        from social_dynamics_simulation.experiments.scheduling.contracts import (
            assert_trace_equal,
        )  # noqa: I001

        assert_trace_equal(expected, first.trace)
    if first.scheduler_id != scheduler_id or first.scenario_id != scenario_id:
        raise AssertionError(f"{scenario_id}/{scheduler_id}: adapter identity mismatch")
    return first_digest


def measure_scenario(
    scenario_id: str, repeats: int, warmups: int, rng: random.Random
) -> list[dict]:
    """Measure applicable schedulers in shuffled, interleaved repeat rounds."""
    scheduler_ids = [s for s in SCHEDULERS if s in SCENARIOS[scenario_id]]
    split_modes = (False, True) if scenario_id == "S14" else (False,)
    by_scheduler = {s: [] for s in scheduler_ids}
    for split in split_modes:
        digests = {s: verify_case(scenario_id, s) for s in scheduler_ids}
        for scheduler_id in scheduler_ids:
            for _ in range(warmups):
                execute(scenario_id, scheduler_id, split=split)
        samples = {s: [] for s in scheduler_ids}
        peaks = {s: [] for s in scheduler_ids}
        last_results = {}
        round_orders = []
        for _trial in range(repeats):
            order = list(scheduler_ids)
            rng.shuffle(order)
            round_orders.append(order)
            for scheduler_id in order:
                tracemalloc.start()
                started = time.perf_counter_ns()
                try:
                    result = execute(scenario_id, scheduler_id, split=split)
                    elapsed_ns = time.perf_counter_ns() - started
                    _current, peak = tracemalloc.get_traced_memory()
                finally:
                    tracemalloc.stop()
                samples[scheduler_id].append(elapsed_ns)
                peaks[scheduler_id].append(peak)
                last_results[scheduler_id] = result
        for scheduler_id in scheduler_ids:
            timings = samples[scheduler_id]
            last_result = last_results[scheduler_id]
            by_scheduler[scheduler_id].append(
                {
                    "split_horizon": split if scenario_id == "S14" else None,
                    "repeats": repeats,
                    "trial_wall_ns": timings,
                    "trial_order_by_repeat": round_orders,
                    "median_wall_ns": statistics.median(timings),
                    "mean_wall_ns": statistics.mean(timings),
                    "stdev_wall_ns": statistics.stdev(timings) if repeats > 1 else 0.0,
                    "min_wall_ns": min(timings),
                    "max_wall_ns": max(timings),
                    "median_tracemalloc_peak_bytes": statistics.median(
                        peaks[scheduler_id]
                    ),
                    "trace_sha256": digests[scheduler_id],
                    "trace_records": len(last_result.trace),
                    "final_model_time": last_result.final_time,
                    "mapping_note": last_result.mapping_note,
                }
            )
    return [
        {
            "scenario_id": scenario_id,
            "scheduler_id": s,
            "status": "measured",
            "measurements": by_scheduler[s],
        }
        for s in scheduler_ids
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=15)
    parser.add_argument("--warmups", type=int, default=3)
    parser.add_argument("--order-seed", type=int, default=20261225)
    parser.add_argument(
        "--scenarios", nargs="+", choices=tuple(SCENARIOS), default=list(SCENARIOS)
    )
    parser.add_argument(
        "--output", type=Path, default=Path("scheduler-comparison.json")
    )
    args = parser.parse_args()
    if args.repeats < 1 or args.warmups < 0:
        parser.error("--repeats must be >= 1 and --warmups must be >= 0")
    rng = random.Random(args.order_seed)
    results = []
    for scenario_id in args.scenarios:
        applicable = set(SCENARIOS[scenario_id])
        for scheduler_id in SCHEDULERS:
            if scheduler_id not in applicable:
                results.append(
                    {
                        "scenario_id": scenario_id,
                        "scheduler_id": scheduler_id,
                        "status": "not_applicable",
                        "reason": "The current prototype does not expose the scenario's required native capability.",
                    }
                )
        scenario_results = measure_scenario(
            scenario_id, args.repeats, args.warmups, rng
        )
        results.extend(scenario_results)
        for result in scenario_results:
            for measurement in result["measurements"]:
                print(
                    f"{scenario_id} {result['scheduler_id']:14} "
                    f"{measurement['median_wall_ns'] / 1e6:9.4f} ms "
                    f"{measurement['median_tracemalloc_peak_bytes'] / 1024:8.1f} KiB"
                )
    report = {
        "project": "Social Dynamics Simulation",
        "study": "V3.0.2 comparative scheduler microbenchmarks",
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version,
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "method": {
            "timer": "time.perf_counter_ns",
            "memory": "tracemalloc peak Python-traced allocations; excludes total process RSS and native allocations not tracked by tracemalloc",
            "timed_scope": "complete scenario adapter invocation, including scheduler setup, callbacks/processes and common trace recording",
            "correctness_gate": "expected trace comparison where defined plus deterministic repeated-run trace digest before measurement",
            "warmups": args.warmups,
            "repeats": args.repeats,
            "order_strategy": "seeded per-repeat shuffle; each repeat round interleaves applicable schedulers for the scenario",
            "order_seed": args.order_seed,
            "raw_samples": "trial_wall_ns stores every timed sample in nanoseconds; trial_order_by_repeat stores the exact scheduler order for each repeat",
            "selection_policy": "capability-based applicability; no aggregate score, weighting, ranking or scheduler winner",
        },
        "results": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
