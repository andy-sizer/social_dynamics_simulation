"""Common scenario catalogue and trace schema for the V3.0.2 scheduler study."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import TypeAlias

Time: TypeAlias = int
Scalar: TypeAlias = str | int | float | bool | None


class Capability(StrEnum):
    PERIODIC_ACTIVITY = "periodic_activity"
    IRREGULAR_TIME_EVENTS = "irregular_time_events"
    DETERMINISTIC_ORDER = "deterministic_order"
    CANCELLATION = "cancellation"
    RESCHEDULING = "rescheduling"
    SPARSE_TIME_ADVANCE = "sparse_time_advance"
    MULTI_RATE_ACTIVITY = "multi_rate_activity"
    PROCESS_SUSPENSION = "process_suspension"
    EVENT_WAITING = "event_waiting"
    TIME_ADVANCE_INTERVALS = "time_advance_intervals"
    ZERO_DURATION_EVENTS = "zero_duration_events"
    INTEGER_MODEL_TIME = "integer_model_time"
    EXCLUSIVE_HORIZON = "exclusive_horizon"
    HALF_OPEN_INTERVALS = "half_open_intervals"


@dataclass(frozen=True, slots=True)
class SchedulerProfile:
    scheduler_id: str
    description: str
    capabilities: frozenset[Capability]


@dataclass(frozen=True, slots=True)
class ScenarioDefinition:
    scenario_id: str
    title: str
    purpose: str
    required_capabilities: frozenset[Capability]
    observations: tuple[str, ...]
    comparability_note: str


@dataclass(frozen=True, slots=True)
class TraceRecord:
    time: Time
    sequence: int
    kind: str
    name: str
    payload: tuple[tuple[str, Scalar], ...] = ()


@dataclass(frozen=True, slots=True)
class Applicability:
    scheduler_id: str
    scenario_id: str
    applicable: bool
    missing_capabilities: tuple[Capability, ...]


class TraceRecorder:
    """Record scheduler-neutral observable events in insertion order."""

    def __init__(self) -> None:
        self._records: list[TraceRecord] = []

    def record(
        self, time: Time, kind: str, name: str, **payload: Scalar
    ) -> TraceRecord:
        self._validate_time(time)
        if not isinstance(kind, str) or not kind.strip():
            raise ValueError("trace kind must be a non-empty string")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("trace name must be a non-empty string")
        for key, value in payload.items():
            if not isinstance(key, str) or not key:
                raise ValueError("trace payload keys must be non-empty strings")
            if not isinstance(value, (str, int, float, bool, type(None))):
                raise ValueError("trace payload values must be scalar")
            if isinstance(value, float) and not math.isfinite(value):
                raise ValueError("trace payload floats must be finite")
        record = TraceRecord(
            time, len(self._records), kind, name, tuple(sorted(payload.items()))
        )
        self._records.append(record)
        return record

    def snapshot(self) -> tuple[TraceRecord, ...]:
        return tuple(self._records)

    @staticmethod
    def _validate_time(time: Time) -> None:
        if isinstance(time, bool) or not isinstance(time, int) or time < 0:
            raise ValueError("trace time must be a non-negative integer tick")


SCHEDULER_PROFILES: tuple[SchedulerProfile, ...] = (
    SchedulerProfile(
        "fixed_step",
        "Conventional global fixed-step ABM scheduler.",
        frozenset(
            {
                Capability.PERIODIC_ACTIVITY,
                Capability.DETERMINISTIC_ORDER,
                Capability.INTEGER_MODEL_TIME,
                Capability.EXCLUSIVE_HORIZON,
                Capability.HALF_OPEN_INTERVALS,
            }
        ),
    ),
    SchedulerProfile(
        "mason_event",
        "Priority-queue discrete-event scheduler.",
        frozenset(
            {
                Capability.PERIODIC_ACTIVITY,
                Capability.INTEGER_MODEL_TIME,
                Capability.EXCLUSIVE_HORIZON,
                Capability.HALF_OPEN_INTERVALS,
                Capability.IRREGULAR_TIME_EVENTS,
                Capability.DETERMINISTIC_ORDER,
                Capability.CANCELLATION,
                Capability.RESCHEDULING,
                Capability.SPARSE_TIME_ADVANCE,
                Capability.MULTI_RATE_ACTIVITY,
            }
        ),
    ),
    SchedulerProfile(
        "simpy_process",
        "Generator-process discrete-event environment.",
        frozenset(
            {
                Capability.PERIODIC_ACTIVITY,
                Capability.INTEGER_MODEL_TIME,
                Capability.EXCLUSIVE_HORIZON,
                Capability.HALF_OPEN_INTERVALS,
                Capability.IRREGULAR_TIME_EVENTS,
                Capability.DETERMINISTIC_ORDER,
                Capability.SPARSE_TIME_ADVANCE,
                Capability.MULTI_RATE_ACTIVITY,
                Capability.PROCESS_SUSPENSION,
                Capability.EVENT_WAITING,
            }
        ),
    ),
    SchedulerProfile(
        "mesa_hybrid",
        "Recurring staged ABM activations combined with irregular events.",
        frozenset(
            {
                Capability.PERIODIC_ACTIVITY,
                Capability.INTEGER_MODEL_TIME,
                Capability.EXCLUSIVE_HORIZON,
                Capability.HALF_OPEN_INTERVALS,
                Capability.IRREGULAR_TIME_EVENTS,
                Capability.DETERMINISTIC_ORDER,
                Capability.CANCELLATION,
                Capability.RESCHEDULING,
                Capability.SPARSE_TIME_ADVANCE,
            }
        ),
    ),
    SchedulerProfile(
        "engine_hybrid",
        "Positive-duration time advancement plus zero-duration events.",
        frozenset(
            {
                Capability.PERIODIC_ACTIVITY,
                Capability.INTEGER_MODEL_TIME,
                Capability.EXCLUSIVE_HORIZON,
                Capability.HALF_OPEN_INTERVALS,
                Capability.IRREGULAR_TIME_EVENTS,
                Capability.DETERMINISTIC_ORDER,
                Capability.CANCELLATION,
                Capability.RESCHEDULING,
                Capability.SPARSE_TIME_ADVANCE,
                Capability.TIME_ADVANCE_INTERVALS,
                Capability.ZERO_DURATION_EVENTS,
            }
        ),
    ),
)


SCENARIOS: tuple[ScenarioDefinition, ...] = (
    ScenarioDefinition(
        "S01",
        "Regular activity",
        "Exercise periodic or regularly recurring work without irregular events.",
        frozenset({Capability.PERIODIC_ACTIVITY, Capability.DETERMINISTIC_ORDER}),
        ("activation times", "activation order", "final model time"),
        "All five can express periodic activity, but their native representations differ; adapters must document the mapping.",
    ),
    ScenarioDefinition(
        "S02",
        "Irregular event timing",
        "Exercise one-off activity at non-uniform model times.",
        frozenset({Capability.IRREGULAR_TIME_EVENTS}),
        ("event times", "event order", "final model time"),
        "Not applicable to fixed-step without quantising event times; do not emulate by polling each tick.",
    ),
    ScenarioDefinition(
        "S03",
        "Same-time ordering",
        "Exercise multiple activities due at the same model time.",
        frozenset({Capability.DETERMINISTIC_ORDER}),
        ("same-time execution order", "repeatability"),
        "Compare only after recording each scheduler's native tie-breaking rule and mapping ordering inputs.",
    ),
    ScenarioDefinition(
        "S04",
        "Mixed regular and irregular activity",
        "Combine recurring activity with irregular events.",
        frozenset({Capability.PERIODIC_ACTIVITY, Capability.IRREGULAR_TIME_EVENTS}),
        ("combined event trace", "interleaving", "final model time"),
        "Fixed-step is excluded for non-grid event times; integer-grid variants may be documented separately.",
    ),
    ScenarioDefinition(
        "S05",
        "Cancellation and rescheduling",
        "Cancel or move a pending event before it executes.",
        frozenset({Capability.CANCELLATION, Capability.RESCHEDULING}),
        ("executed events", "cancelled events", "rescheduled event time"),
        "Not natively supported by Prototypes 1 and 3; do not simulate cancellation with flags in the common harness.",
    ),
    ScenarioDefinition(
        "S06",
        "Long inactive interval",
        "Advance across a long period with no scheduled activity, then resume.",
        frozenset({Capability.SPARSE_TIME_ADVANCE}),
        ("clock progression", "number of activations", "wake-up time"),
        "Fixed-step is excluded from sparse-event efficiency comparison because it deliberately activates on each tick.",
    ),
    ScenarioDefinition(
        "S07",
        "Multiple activity rates",
        "Run independent recurring processes with different intervals.",
        frozenset({Capability.MULTI_RATE_ACTIVITY}),
        ("each process's activation times", "interleaving", "final model time"),
        "Native multi-rate support differs; report workarounds separately from native support.",
    ),
    ScenarioDefinition(
        "S08",
        "Process suspension and event waiting",
        "Suspend a process and resume it when a timeout or event occurs.",
        frozenset({Capability.PROCESS_SUSPENSION, Capability.EVENT_WAITING}),
        ("suspension time", "resume time", "value delivered"),
        "Specific to the process-based prototype in this initial set; this is a capability study.",
    ),
    ScenarioDefinition(
        "S09",
        "Positive-time advancement and zero-time events",
        "Advance time-dependent state over intervals and execute discrete events at exact times.",
        frozenset({Capability.TIME_ADVANCE_INTERVALS, Capability.ZERO_DURATION_EVENTS}),
        ("advance intervals", "event times", "boundary ordering"),
        "Specific to the engine-level hybrid prototype in this initial set; this is a capability study.",
    ),
    ScenarioDefinition(
        "S10",
        "Equal-priority and equal-stage tie-breaking",
        "Expose native tie-breaking when all simultaneous activities share the same priority or stage.",
        frozenset({Capability.DETERMINISTIC_ORDER}),
        (
            "same-time execution order",
            "registration or insertion sequence",
            "repeatability",
        ),
        "No priority or stage distinction is supplied. The observed order therefore reveals each implementation's native secondary tie-breaker.",
    ),
    ScenarioDefinition(
        "S14",
        "Split run-horizon continuity",
        "Compare one uninterrupted run with two consecutive runs over adjacent horizons.",
        frozenset({Capability.PERIODIC_ACTIVITY, Capability.DETERMINISTIC_ORDER}),
        ("event trace", "final model time", "accumulated state"),
        "Compare observable process results and final state, not internal interval segmentation; both runs use the same total horizon and initial conditions.",
    ),
)


def scenario_applicability(
    profile: SchedulerProfile, scenario: ScenarioDefinition
) -> Applicability:
    missing = tuple(
        sorted(
            scenario.required_capabilities - profile.capabilities,
            key=lambda capability: capability.value,
        )
    )
    return Applicability(
        profile.scheduler_id, scenario.scenario_id, not missing, missing
    )


def applicability_matrix() -> tuple[Applicability, ...]:
    return tuple(
        scenario_applicability(profile, scenario)
        for scenario in SCENARIOS
        for profile in SCHEDULER_PROFILES
    )


def assert_trace_equal(
    expected: tuple[TraceRecord, ...], actual: tuple[TraceRecord, ...]
) -> None:
    """Raise a useful assertion at the first trace mismatch."""
    if expected == actual:
        return
    limit = min(len(expected), len(actual))
    for index in range(limit):
        if expected[index] != actual[index]:
            raise AssertionError(
                f"trace differs at index {index}: "
                f"expected {expected[index]!r}, got {actual[index]!r}"
            )
    raise AssertionError(
        f"trace lengths differ: expected {len(expected)}, got {len(actual)}"
    )
