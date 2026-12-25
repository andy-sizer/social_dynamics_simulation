"""Parameterised workload scaling study for the five V3.0.2 scheduler adapters.

All schedulers receive the same number of recurring activations and one-off
event callbacks. Engine-hybrid records recurring activity at interval ends;
other adapters record it at interval starts. Timing includes setup and trace
collection and is not an isolated scheduler-core measurement.
"""
from __future__ import annotations

# ruff: noqa: E402, I001

import argparse
import json
import os
import platform
import random
import statistics
import subprocess
import sys
import time
import tracemalloc
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SCHEDULERS = ("fixed_step", "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid")


@dataclass(frozen=True)
class Workload:
    workload_id: str
    process_count: int
    horizon: int
    event_count: int
    event_density: str
    cancellation_rate: float
    reschedule_rate: float


DEFAULT_WORKLOADS = (
    Workload("W01-small", 1, 20, 10, "uniform", 0.0, 0.0),
    Workload("W02-process-scale", 10, 20, 10, "uniform", 0.0, 0.0),
    Workload("W03-large-process", 50, 20, 10, "uniform", 0.0, 0.0),
    Workload("W04-horizon-scale", 10, 200, 100, "uniform", 0.0, 0.0),
    Workload("W05-event-dense", 10, 100, 1000, "uniform", 0.0, 0.0),
    Workload("W06-event-clustered", 10, 100, 1000, "clustered", 0.0, 0.0),
    Workload("W07-cancel-reschedule", 10, 100, 500, "uniform", 0.25, 0.25),
    Workload("W08-sparse-long-horizon", 10, 1000, 20, "sparse", 0.0, 0.0),
)


def load_scheduler(scheduler_id: str):
    """Import only the selected adapter, keeping RSS baselines meaningful."""
    if scheduler_id == "fixed_step":
        from fixed_step_abm import FixedStepABM
        return FixedStepABM
    if scheduler_id == "mason_event":
        from event_scheduler import EventScheduler
        return EventScheduler
    if scheduler_id == "simpy_process":
        from process_des import Environment
        return Environment
    if scheduler_id == "mesa_hybrid":
        from hybrid_abm import HybridABM
        return HybridABM
    if scheduler_id == "engine_hybrid":
        from engine_hybrid import EngineHybrid
        return EngineHybrid
    raise ValueError(f"unknown scheduler: {scheduler_id}")


def event_times(workload: Workload) -> list[float]:
    """Deterministic event times; no random workload drift between adapters."""
    count, horizon = workload.event_count, workload.horizon
    if count == 0:
        return []
    if workload.event_density == "clustered":
        return [float(1 + (index % max(1, horizon // 10))) for index in range(count)]
    if workload.event_density == "sparse":
        return [float(1 + round(index * (horizon - 2) / max(1, count - 1))) for index in range(count)]
    if workload.event_density == "uniform":
        return [float(1 + round(index * (horizon - 2) / max(1, count))) for index in range(count)]
    raise ValueError(f"unknown event density: {workload.event_density}")


def run_workload(scheduler_id: str, workload: Workload) -> dict:
    """Run one adapter and return counts, trace digest inputs and timing metadata."""
    regular = 0
    irregular = 0
    regular_times: list[float] = []
    irregular_times: list[float] = []
    times = event_times(workload)
    cancel_n = int(workload.event_count * workload.cancellation_rate)
    reschedule_n = int((workload.event_count - cancel_n) * workload.reschedule_rate)
    retained = [time for time in times[cancel_n:]]
    # Move selected events by one integer tick, preserving the common time grid.
    for index in range(min(reschedule_n, len(retained))):
        retained[index] = min(workload.horizon - 1, retained[index] + 1)
    expected_events = len(retained)
    events_by_tick: dict[int, list[int]] = {}
    for target in retained:
        events_by_tick.setdefault(int(target), []).append(int(target))

    def event_callback(_handle, current_time):
        nonlocal irregular
        irregular += 1
        irregular_times.append(float(current_time))

    if scheduler_id == "fixed_step":
        class Process:
            def __init__(self, index: int):
                self.name, self.stage = f"agent-{index}", index
            def step(self, context):
                nonlocal regular
                regular += 1
                regular_times.append(float(context.tick))
                if self.stage == 0:
                    for target in events_by_tick.get(context.tick, []):
                        event_callback(None, target)
        scheduler = load_scheduler(scheduler_id)()
        for index in range(workload.process_count):
            scheduler.register(Process(index))
        scheduler.run(workload.horizon)

    elif scheduler_id == "mason_event":
        scheduler = load_scheduler(scheduler_id)()
        for index in range(workload.process_count):
            scheduler.schedule_every(1, lambda _h, t: record_regular(t), start_time=0, priority=index)
        handles = [scheduler.schedule_at(t, event_callback) for t in times]
        for handle in handles[:cancel_n]:
            scheduler.cancel(handle)
        for index, handle in enumerate(handles[cancel_n:cancel_n + reschedule_n]):
            scheduler.reschedule(handle, retained[index])
        scheduler.run_until(workload.horizon - 1)

    elif scheduler_id == "simpy_process":
        scheduler = load_scheduler(scheduler_id)()
        for _index in range(workload.process_count):
            def recurring():
                for tick in range(workload.horizon):
                    record_regular(scheduler.now)
                    if tick + 1 < workload.horizon:
                        yield scheduler.timeout(1)
            scheduler.process(recurring())
        for event_time in retained:
            def one_off(target=event_time):
                yield scheduler.timeout(target)
                event_callback(None, scheduler.now)
            scheduler.process(one_off())
        # This Environment includes events at the numeric run horizon.
        scheduler.run(until=workload.horizon - 1)

    elif scheduler_id == "mesa_hybrid":
        scheduler = load_scheduler(scheduler_id)(step_size=1)
        class Process:
            def __init__(self, index: int):
                self.name, self.stage = f"agent-{index}", index
            def step(self, context):
                record_regular(context.time)
        for index in range(workload.process_count):
            scheduler.register(Process(index))
        handles = [scheduler.schedule_at(t, event_callback) for t in times]
        for handle in handles[:cancel_n]:
            scheduler.cancel(handle)
        for index, handle in enumerate(handles[cancel_n:cancel_n + reschedule_n]):
            scheduler.reschedule(handle, retained[index])
        scheduler.run_until(workload.horizon - 1)

    elif scheduler_id == "engine_hybrid":
        scheduler = load_scheduler(scheduler_id)(integration_step=1)
        class Process:
            def __init__(self, index: int):
                self.name = f"agent-{index}"
            def advance(self, context):
                record_regular(context.end_time)
        for index in range(workload.process_count):
            scheduler.register(Process(index))
        handles = [scheduler.schedule_at(t, event_callback) for t in times]
        for handle in handles[:cancel_n]:
            scheduler.cancel(handle)
        for index, handle in enumerate(handles[cancel_n:cancel_n + reschedule_n]):
            scheduler.reschedule(handle, retained[index])
        scheduler.run_until(workload.horizon)
    else:
        raise ValueError(f"unknown scheduler: {scheduler_id}")

    if scheduler_id != "fixed_step":
        regular = _ACTIVE_SINK["count"]
        regular_times = list(_ACTIVE_SINK["times"])
    expected_regular = workload.process_count * workload.horizon
    if regular != expected_regular or irregular != expected_events:
        raise AssertionError(
            f"{scheduler_id}/{workload.workload_id}: expected "
            f"{expected_regular} regular + {expected_events} event callbacks, "
            f"observed {regular} + {irregular}"
        )
    return {
        "scheduler_id": scheduler_id,
        "regular_activations": regular,
        "event_callbacks": irregular,
        "expected_regular_activations": expected_regular,
        "expected_event_callbacks": expected_events,
        "regular_time_convention": (
            "interval_end" if scheduler_id == "engine_hybrid" else "interval_start"
        ),
        "regular_trace_bounds": [min(regular_times), max(regular_times)] if regular_times else [],
        "event_trace_bounds": [min(irregular_times), max(irregular_times)] if irregular_times else [],
    }


def record_regular(current_time: float) -> None:
    # Bound to the active run by replacing this function's module-level sink.
    _ACTIVE_SINK["count"] += 1
    _ACTIVE_SINK["times"].append(float(current_time))


_ACTIVE_SINK: dict = {"count": 0, "times": []}


def run_case(scheduler_id: str, workload: Workload) -> dict:
    global _ACTIVE_SINK
    # For adapters using record_regular, bridge their sink into the same count
    # checks as fixed-step's direct callback.
    _ACTIVE_SINK = {"count": 0, "times": []}
    result = run_workload(scheduler_id, workload)
    if scheduler_id not in {"fixed_step"}:
        result["regular_activations"] = _ACTIVE_SINK["count"]
        result["regular_trace_bounds"] = (
            [min(_ACTIVE_SINK["times"]), max(_ACTIVE_SINK["times"])]
            if _ACTIVE_SINK["times"] else []
        )
    return result


def measure(workload: Workload, repeats: int, warmups: int, rng: random.Random) -> tuple[list[dict], list[list[str]]]:
    order = list(SCHEDULERS)
    for scheduler_id in order:
        for _ in range(warmups):
            run_case(scheduler_id, workload)
    samples = {scheduler_id: [] for scheduler_id in SCHEDULERS}
    peaks = {scheduler_id: [] for scheduler_id in SCHEDULERS}
    counts = {}
    orders = []
    for _trial in range(repeats):
        trial_order = list(SCHEDULERS)
        rng.shuffle(trial_order)
        orders.append(trial_order)
        for scheduler_id in trial_order:
            tracemalloc.start()
            started = time.perf_counter_ns()
            try:
                counts[scheduler_id] = run_case(scheduler_id, workload)
                elapsed = time.perf_counter_ns() - started
                _current, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            samples[scheduler_id].append(elapsed)
            peaks[scheduler_id].append(peak)
    rows = []
    for scheduler_id in SCHEDULERS:
        timings = samples[scheduler_id]
        rows.append({
            "scheduler_id": scheduler_id,
            "trial_wall_ns": timings,
            "trial_order_by_repeat": orders,
            "median_wall_ns": statistics.median(timings),
            "mean_wall_ns": statistics.mean(timings),
            "stdev_wall_ns": statistics.stdev(timings) if repeats > 1 else 0.0,
            "median_tracemalloc_peak_bytes": statistics.median(peaks[scheduler_id]),
            "work_counts": counts[scheduler_id],
        })
    return rows, orders


def _rss_bytes(raw_value: int) -> int:
    """Convert resource.ru_maxrss to bytes (Linux reports KiB; macOS bytes)."""
    return int(raw_value if sys.platform == "darwin" else raw_value * 1024)


def isolated_rss_sample(scheduler_id: str, workload_id: str) -> dict:
    """Run one workload in a fresh child process and return its RSS high-water."""
    completed = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve()),
            "--rss-case",
            scheduler_id,
            workload_id,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=7)
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument("--order-seed", type=int, default=20261225)
    parser.add_argument("--output", type=Path, default=Path("scheduler-scaling.json"))
    parser.add_argument("--rss-repeats", type=int, default=3)
    parser.add_argument("--rss-case", nargs=2, metavar=("SCHEDULER", "WORKLOAD_ID"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.rss_case:
        if os.name != "posix":
            parser.error("isolated RSS measurement currently requires a POSIX runner")
        import resource

        scheduler_id, workload_id = args.rss_case
        if scheduler_id not in SCHEDULERS:
            parser.error(f"unknown scheduler: {scheduler_id}")
        workload = next((item for item in DEFAULT_WORKLOADS if item.workload_id == workload_id), None)
        if workload is None:
            parser.error(f"unknown workload: {workload_id}")
        load_scheduler(scheduler_id)
        before = _rss_bytes(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        counts = run_case(scheduler_id, workload)
        after = _rss_bytes(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        print(json.dumps({
            "scheduler_id": scheduler_id,
            "workload_id": workload_id,
            "rss_high_water_bytes": after,
            "rss_before_workload_bytes": before,
            "rss_incremental_high_water_bytes": max(0, after - before),
            "work_counts": counts,
        }, allow_nan=False))
        return
    if args.repeats < 1 or args.warmups < 0 or args.rss_repeats < 1:
        parser.error("--repeats and --rss-repeats must be >= 1; --warmups must be >= 0")
    rng = random.Random(args.order_seed)
    results = []
    for workload in DEFAULT_WORKLOADS:
        rows, trial_orders = measure(workload, args.repeats, args.warmups, rng)
        for row in rows:
            rss_samples = [
                isolated_rss_sample(row["scheduler_id"], workload.workload_id)
                for _ in range(args.rss_repeats)
            ]
            row["isolated_process_rss_samples"] = rss_samples
            row["median_process_rss_high_water_bytes"] = statistics.median(
                sample["rss_high_water_bytes"] for sample in rss_samples
            )
            row["median_process_rss_incremental_high_water_bytes"] = statistics.median(
                sample["rss_incremental_high_water_bytes"] for sample in rss_samples
            )
        results.append({
            "workload": asdict(workload),
            "trial_order_by_repeat": trial_orders,
            "results": rows,
        })
    report = {
        "project": "Social Dynamics Simulation",
        "study": "V3.0.2 parameterised scheduler workload scaling",
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python": sys.version, "implementation": platform.python_implementation(),
            "platform": platform.platform(), "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "method": {
            "timer": "time.perf_counter_ns",
            "memory": "tracemalloc peak Python-traced allocations plus isolated child-process ru_maxrss high-water samples; RSS includes interpreter/import baseline and is not directly additive to tracemalloc",
            "rss_method": "resource.getrusage(RUSAGE_SELF).ru_maxrss in a fresh child process per sample; converted to bytes (Linux KiB, macOS bytes); incremental high-water is after minus pre-workload high-water, floored at zero",
            "rss_repeats": args.rss_repeats,
            "timed_scope": "workload construction, scheduler setup, execution and callback counting",
            "correctness_gate": "exact expected callback totals checked on every warmup and timed trial",
            "repeats": args.repeats, "warmups": args.warmups,
            "order_seed": args.order_seed,
            "semantic_qualification": "EngineHybrid records recurring activity at interval ends; other adapters record at interval starts. Counts are comparable; timestamps are not identical.",
            "selection_policy": "No aggregate score, ranking, winner or default-scheduler change.",
        },
        "results": results,
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Report written to {args.output}")


if __name__ == "__main__":
    main()
