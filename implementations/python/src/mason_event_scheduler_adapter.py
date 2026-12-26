"""Runtime adapter for the MASON-style discrete-event scheduler."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import ClassVar

from event_scheduler import EventCallback, EventScheduler
from model_time import validate_tick
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

EventProvider = Callable[[RunContext, EventScheduler], None]
CallbackResolver = Callable[[RunContext, str, str, Mapping[str, object]], EventCallback]


class MasonEventSchedulerBackend:
    """Adapt EventScheduler to the scheduler-neutral runtime contract.

    The application supplies an event provider that translates authoritative
    model state into scheduled callbacks. The adapter owns the native event
    queue for this run; it does not inspect or own model state.
    """

    checkpoint_implementation_version: ClassVar[str] = "1.0.0"
    checkpoint_state_schema_version: ClassVar[str] = "mason-event-state-v1"

    def __init__(
        self,
        event_provider: EventProvider,
        callback_resolver: CallbackResolver | None = None,
    ) -> None:
        if not callable(event_provider):
            raise TypeError("event_provider must be callable")
        if callback_resolver is not None and not callable(callback_resolver):
            raise TypeError("callback_resolver must be callable or None")
        self._event_provider = event_provider
        self._callback_resolver = callback_resolver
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

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export the native pending-event queue and callback continuation state."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before checkpoint export")
        return self._scheduler.export_checkpoint_state()

    def restore_checkpoint_state(
        self, run_context: RunContext, payload: object
    ) -> None:
        """Restore queue and callbacks without calling the normal event provider."""
        if self._closed or self._scheduler is not None:
            raise RuntimeError("checkpoint restore requires a fresh MASON backend")
        if self._callback_resolver is None:
            raise NotImplementedError(
                "MASON checkpoint restore requires an explicit callback resolver"
            )
        scheduler = EventScheduler()

        def resolve(
            callback_id: str, schema_version: str, state: Mapping[str, object]
        ) -> EventCallback:
            return self._callback_resolver(
                run_context, callback_id, schema_version, state
            )

        scheduler.restore_checkpoint_state(payload, resolve)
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
    callback_resolver: CallbackResolver | None = None,
) -> SchedulerRegistration:
    """Build an executable registry entry for the MASON-style prototype."""
    if not callable(event_provider):
        raise TypeError("event_provider must be callable")
    if callback_resolver is not None and not callable(callback_resolver):
        raise TypeError("callback_resolver must be callable or None")

    def factory(config: RunConfig) -> MasonEventSchedulerBackend:
        if config.scheduler_id != "mason_event":
            raise ValueError("MASON factory received an unexpected scheduler id")
        return MasonEventSchedulerBackend(event_provider, callback_resolver)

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
        supports_state_export=callback_resolver is not None,
        supports_state_import=callback_resolver is not None,
    )


def build_mason_scheduler_registry(
    event_provider: EventProvider,
    *,
    default_scheduler_id: str = "fixed_step",
    callback_resolver: CallbackResolver | None = None,
) -> SchedulerRegistry:
    """Create a registry containing the MASON adapter.

    The caller may register additional adapters before creating a runtime.
    Set default_scheduler_id to mason_event to make this adapter the default.
    """
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(
        build_mason_event_registration(event_provider, callback_resolver)
    )
    return registry
