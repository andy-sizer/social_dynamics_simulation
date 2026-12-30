# fmt: off
"""Trace-light, bounded stress tests for the V3.0.2 scheduler adapters.

These workloads use agent-like callbacks as scheduler-engine proxies. They are
not integrated Social Dynamics Simulation model runs. Large runs retain only
counters and rolling checksums, never per-callback traces.
"""
# ruff: noqa: I001
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
import tracemalloc
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

# fmt: off

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
SCHEDULERS = ("fixed_step", "mason_event", "simpy_process", "mesa_hybrid", "engine_hybrid")


@dataclass(frozen=True)
class StressCase:
    case_id: str
    population: int
    horizon: int
    event_count: int = 0
    interaction_fanout: int = 0
    churn_period: int = 0
    compound: bool = False
    activity_period: int = 0
    active_ticks: int = 0
    event_burst_width: int = 0


CASES = (
    StressCase("P100-T1K", 100, 1_000),
    StressCase("P1K-T1K", 1_000, 1_000),
    StressCase("P100-T10K", 100, 10_000),
    StressCase("EVENT-P100-T1K", 100, 1_000, event_count=10_000),
    StressCase("INTERACTION-P100-T1K", 100, 1_000, interaction_fanout=8),
    StressCase("CHURN-P100-T1K", 100, 1_000, churn_period=100),
    StressCase("COMPOUND-P100-T1K", 100, 1_000, event_count=2_000,
               interaction_fanout=4, churn_period=100, compound=True),
    StressCase("ACTIVITY-10PCT-P100-T1K", 100, 1_000,
               activity_period=10, active_ticks=1),
    StressCase("ACTIVITY-50PCT-P100-T1K", 100, 1_000,
               activity_period=10, active_ticks=5),
    StressCase("BURST-EVENT-P100-T1K", 100, 1_000, event_count=10_000,
               event_burst_width=5),
)


def _load(scheduler_id):
    if scheduler_id == "fixed_step":
        from social_dynamics_simulation.scheduling.engines.fixed_step_abm import FixedStepABM
        return FixedStepABM
    if scheduler_id == "mason_event":
        from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
        return EventScheduler
    if scheduler_id == "simpy_process":
        from social_dynamics_simulation.scheduling.engines.process_des import Environment
        return Environment
    if scheduler_id == "mesa_hybrid":
        from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridABM
        return HybridABM
    if scheduler_id == "engine_hybrid":
        from social_dynamics_simulation.scheduling.engines.engine_hybrid import EngineHybrid
        return EngineHybrid
    raise ValueError(f"unknown scheduler: {scheduler_id}")


def run_case(scheduler_id: str, case: StressCase) -> dict:
    """Execute one case with bounded counters and no callback trace retention."""
    regular = 0
    events = 0
    active_callbacks = 0
    checksum = 0
    event_count = case.event_count
    if case.event_burst_width:
        cluster_count = max(1, case.horizon // 100)
        cluster_span = max(1, case.horizon // cluster_count)
        event_times = [
            1 + (i % cluster_count) * cluster_span
            + (i // cluster_count) % case.event_burst_width
            for i in range(event_count)
        ]
        event_times = [min(case.horizon - 1, t) for t in event_times]
    else:
        event_times = [1 + (i * max(1, case.horizon - 2) // max(1, event_count))
                       for i in range(event_count)]

    def agent_callback(agent_id, tick):
        nonlocal regular, active_callbacks, checksum
        regular += 1
        if case.activity_period:
            active = (int(tick) % case.activity_period) < case.active_ticks
        else:
            active = (not case.churn_period or
                      ((tick // case.churn_period + agent_id) % 4 != 0))
        if active:
            active_callbacks += 1
            value = (agent_id + 1) * (int(tick) + 1)
            for offset in range(case.interaction_fanout):
                value = (value * 31 + agent_id + offset + int(tick)) & 0xFFFFFFFF
            checksum = (checksum + value) & 0xFFFFFFFFFFFFFFFF

    def event_callback(_handle, _time):
        nonlocal events
        events += 1

    if scheduler_id == "fixed_step":
        class Agent:
            stage = 0
            def __init__(self, agent_id):
                self.name = f"agent-{agent_id}"
                self.agent_id = agent_id
            def step(self, context):
                agent_callback(self.agent_id, context.tick)
                if self.agent_id == 0:
                    for target in event_times_by_tick.get(context.tick, ()):
                        event_callback(None, target)
        event_times_by_tick = {}
        for target in event_times:
            event_times_by_tick.setdefault(target, []).append(target)
        scheduler = _load(scheduler_id)()
        for agent_id in range(case.population):
            scheduler.register(Agent(agent_id))
        scheduler.run(case.horizon)

    elif scheduler_id == "mason_event":
        scheduler = _load(scheduler_id)()
        for agent_id in range(case.population):
            scheduler.schedule_every(
                1, lambda _h, t, aid=agent_id: agent_callback(aid, t),
                start_time=0, priority=agent_id)
        for target in event_times:
            scheduler.schedule_at(target, event_callback)
        scheduler.run_until(case.horizon - 1)

    elif scheduler_id == "simpy_process":
        scheduler = _load(scheduler_id)()
        for agent_id in range(case.population):
            def agent_process(aid=agent_id):
                for tick in range(case.horizon):
                    agent_callback(aid, scheduler.now)
                    if tick + 1 < case.horizon:
                        yield scheduler.timeout(1)
            scheduler.process(agent_process())
        for target in event_times:
            def event_process(due=target):
                yield scheduler.timeout(due)
                event_callback(None, scheduler.now)
            scheduler.process(event_process())
        scheduler.run(until=case.horizon - 1)

    elif scheduler_id == "mesa_hybrid":
        class Agent:
            stage = 0
            def __init__(self, agent_id):
                self.name = f"agent-{agent_id}"
                self.agent_id = agent_id
            def step(self, context):
                agent_callback(self.agent_id, context.time)
        scheduler = _load(scheduler_id)(step_size=1)
        for agent_id in range(case.population):
            scheduler.register(Agent(agent_id))
        for target in event_times:
            scheduler.schedule_at(target, event_callback)
        scheduler.run_until(case.horizon - 1)

    elif scheduler_id == "engine_hybrid":
        class Agent:
            def __init__(self, agent_id):
                self.name = f"agent-{agent_id}"
                self.agent_id = agent_id
            def advance(self, context):
                agent_callback(self.agent_id, context.end_time)
        scheduler = _load(scheduler_id)(integration_step=1)
        for agent_id in range(case.population):
            scheduler.register(Agent(agent_id))
        for target in event_times:
            scheduler.schedule_at(target, event_callback)
        scheduler.run_until(case.horizon)
    else:
        raise ValueError(scheduler_id)

    expected_regular = case.population * case.horizon
    if regular != expected_regular or events != event_count:
        raise AssertionError(
            f"{scheduler_id}/{case.case_id}: regular {regular}/{expected_regular}; "
            f"events {events}/{event_count}")
    return {
        "regular_callbacks": regular,
        "expected_regular_callbacks": expected_regular,
        "event_callbacks": events,
        "expected_event_callbacks": event_count,
        "active_agent_callbacks_proxy": active_callbacks,
        "interaction_fanout_proxy": case.interaction_fanout,
        "lifecycle_churn_period_proxy": case.churn_period,
        "activity_period": case.activity_period,
        "active_ticks_per_period": case.active_ticks,
        "event_burst_width_proxy": case.event_burst_width,
        "rolling_checksum": checksum,
        "final_time": getattr(scheduler, "now", getattr(scheduler, "tick", None)),
    }


def run_one(scheduler_id, case, repeats):
    samples, peaks, work = [], [], None
    for _ in range(repeats):
        tracemalloc.start()
        start = time.perf_counter_ns()
        try:
            work = run_case(scheduler_id, case)
            samples.append(time.perf_counter_ns() - start)
            _, peak = tracemalloc.get_traced_memory()
            peaks.append(peak)
        finally:
            tracemalloc.stop()
    return {
        "scheduler_id": scheduler_id,
        "wall_ns_samples": samples,
        "median_wall_ns": statistics.median(samples),
        "tracemalloc_peak_bytes_median": statistics.median(peaks),
        "work": work,
    }


def run_isolation_check():
    """Independent instances of every adapter retain separate state and clocks."""
    from social_dynamics_simulation.scheduling.engines.fixed_step_abm import FixedStepABM
    from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
    from social_dynamics_simulation.scheduling.engines.process_des import Environment
    from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridABM
    from social_dynamics_simulation.scheduling.engines.engine_hybrid import EngineHybrid

    checks = {}

    class FixedAgent:
        stage = 0
        def __init__(self, name, counts):
            self.name, self.counts = name, counts
        def step(self, context):
            self.counts[self.name] += 1

    counts = {"left": 0, "right": 0}
    left, right = FixedStepABM(), FixedStepABM()
    left.register(FixedAgent("left", counts))
    right.register(FixedAgent("right", counts))
    left.run(2)
    right.run(3)
    assert counts == {"left": 2, "right": 3} and left.tick == 2 and right.tick == 3
    checks["fixed_step"] = True

    counts = {"left": 0, "right": 0}
    left, right = EventScheduler(), EventScheduler()
    left.schedule_at(2, lambda *_: counts.__setitem__("left", counts["left"] + 1))
    right.schedule_at(3, lambda *_: counts.__setitem__("right", counts["right"] + 1))
    left.run_until(2)
    right.run_until(3)
    assert counts == {"left": 1, "right": 1} and left.now == 2 and right.now == 3
    checks["mason_event"] = True

    counts = {"left": 0, "right": 0}
    left, right = Environment(), Environment()
    def process(env, key, delay):
        yield env.timeout(delay)
        counts[key] += 1
    left.process(process(left, "left", 2))
    right.process(process(right, "right", 3))
    left.run(until=2)
    right.run(until=3)
    assert counts == {"left": 1, "right": 1} and left.now == 2 and right.now == 3
    checks["simpy_process"] = True

    class MesaAgent:
        stage = 0
        def __init__(self, key, counts):
            self.name, self.key, self.counts = key, key, counts
        def step(self, context):
            self.counts[self.key] += 1
    counts = {"left": 0, "right": 0}
    left, right = HybridABM(), HybridABM()
    left.register(MesaAgent("left", counts))
    right.register(MesaAgent("right", counts))
    left.run_until(2)
    right.run_until(3)
    assert counts["left"] > 0 and counts["right"] > counts["left"]
    assert left.now == 2 and right.now == 3
    checks["mesa_hybrid"] = True

    class EngineAgent:
        def __init__(self, key, counts):
            self.name, self.key, self.counts = key, key, counts
        def advance(self, context):
            self.counts[self.key] += 1
    counts = {"left": 0, "right": 0}
    left, right = EngineHybrid(), EngineHybrid()
    left.register(EngineAgent("left", counts))
    right.register(EngineAgent("right", counts))
    left.run_until(2)
    right.run_until(3)
    assert counts["left"] > 0 and counts["right"] > counts["left"]
    assert left.now == 2 and right.now == 3
    checks["engine_hybrid"] = True
    return {"passed": all(checks.values()), "adapters": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tier", choices=("smoke", "medium", "large"), default="smoke")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("scheduler-stress.json"))
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be >= 1")
    selected = {
        "smoke": CASES[:1] + CASES[3:],
        "medium": CASES,
        "large": CASES + (StressCase("P1K-T10K", 1_000, 10_000),
                          StressCase("P10K-T1K", 10_000, 1_000)),
    }[args.tier]
    results, failures = [], []
    for case in selected:
        for scheduler_id in SCHEDULERS:
            started = time.perf_counter()
            try:
                result = run_one(scheduler_id, case, args.repeats)
                result["elapsed_seconds"] = time.perf_counter() - started
                results.append({"case": asdict(case), "result": result, "status": "passed"})
            except Exception as exc:
                failures.append({"case_id": case.case_id, "scheduler_id": scheduler_id,
                                 "error": repr(exc)})
                results.append({"case": asdict(case), "scheduler_id": scheduler_id,
                                 "status": "failed", "error": repr(exc)})
    report = {
        "project": "Social Dynamics Simulation",
        "study": "V3.0.2 trace-light scheduler-engine stress proxies",
        "tier": args.tier,
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "machine": platform.machine()},
        "method": {
            "trace_mode": "counter and rolling checksum only; no per-callback timestamp retention",
            "model_scope": "scheduler-engine proxies, not integrated social-model runs",
            "population": "one recurring scheduler process per proxy agent",
            "duration": "integer tick horizon; EngineHybrid interval-end semantics differ",
            "events": "deterministic spread or clustered/burst event-time distributions",
            "activity": "deterministic periodic duty-cycle sweep; activity is callback work suppression, not agent removal",
            "interaction": "bounded deterministic arithmetic fanout proxy, not social network interaction",
            "lifecycle": "active/inactive callback classification proxy; does not dynamically register or remove scheduler processes",
            "scheduler_lifecycle": "adapter registration/removal capabilities are not uniform; no cross-adapter dynamic process add/remove claim is made",
            "resource_guard": "bounded named tiers; large tier is opt-in",
            "ranking": "no aggregate ranking, winner, or default scheduler change",
        },
        "isolation_check": run_isolation_check(),
        "results": results,
        "failures": failures,
        "summary": {"cases": len(selected), "scheduler_runs": len(results),
                    "passed": len(results) - len(failures), "failed": len(failures)},
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"]))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
# fmt: on
