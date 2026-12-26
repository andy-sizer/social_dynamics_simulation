"""Runtime adapter for the MASON-style discrete-event scheduler."""

from __future__ import annotations

from collections.abc import Callable

from event_scheduler import EventScheduler
from model_time import validate_tick
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

EventProvider = Callable[[RunContext, EventScheduler], None]


class MasonEventSchedulerBackend:
    """Adapt EventScheduler to the scheduler-neutral runtime contract.

    The application supplies an event provider that translates authoritative
    model state into scheduled callbacks. The adapter owns the native event
    queue for this run; it does not inspect or own model state.
    """

    def __init__(self, event_provider: EventProvider) -> None:
        if not callable(event_provider):
            raise TypeError("event_provider must be callable")
        self._event_provider = event_provider
        self._scheduler: EventScheduler | None = None
        self._closed = False

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh native scheduler and populate this run's events."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._scheduler is not None:
            raise RuntimeError("backend is already initialized")
        scheduler = EventScheduler()
        self._event_provider(run_context, scheduler)
        self._scheduler = scheduler

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "MASON horizon")
        return self._scheduler.run_before(horizon)

    @property
    def failed(self) -> bool:
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.failed

    @property
    def completion_status(self) -> str:
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return "active" if self._scheduler.pending_count else "quiescent"

    def close(self) -> None:
        self._scheduler = None
        self._closed = True

    @property
    def current_time(self) -> int:
        """Return the native scheduler's current model time."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.now


def build_mason_event_registration(
    event_provider: EventProvider,
) -> SchedulerRegistration:
    """Build an executable registry entry for the MASON-style prototype."""
    if not callable(event_provider):
        raise TypeError("event_provider must be callable")

    def factory(config: RunConfig) -> MasonEventSchedulerBackend:
        if config.scheduler_id != "mason_event":
            raise ValueError("MASON factory received an unexpected scheduler id")
        return MasonEventSchedulerBackend(event_provider)

    return SchedulerRegistration(
        scheduler_id="mason_event",
        factory=factory,
        description="Deterministic priority-queue discrete-event scheduler",
        capabilities=frozenset(
            {
                "irregular_time_events",
                "deterministic_event_order",
                "event_cancellation",
                "event_rescheduling",
                "recurring_events",
                "sparse_time_advance",
                "integer_model_time",
                "exclusive_horizon",
                "half_open_intervals",
            }
        ),
        supports_state_export=False,
        supports_state_import=False,
    )


def build_mason_scheduler_registry(
    event_provider: EventProvider,
    *,
    default_scheduler_id: str = "fixed_step",
) -> SchedulerRegistry:
    """Create a registry containing the MASON adapter.

    The caller may register additional adapters before creating a runtime.
    Set default_scheduler_id to mason_event to make this adapter the default.
    """
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(build_mason_event_registration(event_provider))
    return registry
