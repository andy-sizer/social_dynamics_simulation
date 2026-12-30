"""Runtime adapter for the MASON-style discrete-event scheduler."""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Callable, Mapping

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.event_scheduler import EventScheduler
from social_dynamics_simulation.core.time import validate_tick
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

EventProvider = Callable[[RunContext, EventScheduler], None]
CallbackRegistryFactory = Callable[[RunContext], CallbackRegistry]


class MasonEventSchedulerBackend:
    """Adapt the native or portable MASON queue to the runtime contract.

    In portable mode the callback-registry factory creates run-scoped callback
    factories bound to that run's model state. The event provider only registers
    events; it must not mutate model state during initialization.
    """

    def __init__(
        self,
        event_provider: EventProvider,
        callback_registry_factory: CallbackRegistryFactory | None = None,
    ) -> None:
        if not callable(event_provider):
            raise TypeError("event_provider must be callable")
        if callback_registry_factory is not None and not callable(
            callback_registry_factory
        ):
            raise TypeError("callback_registry_factory must be callable")
        self._event_provider = event_provider
        self._callback_registry_factory = callback_registry_factory
        self._callback_registry: CallbackRegistry | None = None
        self._scheduler: EventScheduler | None = None
        self._closed = False
        self._run_id: str | None = None

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh run-scoped queue and populate its initial events."""
        if self._closed:
            raise RuntimeError("backend is closed")
        run_id = getattr(run_context, "run_id", None)
        if run_id is not None:
            self._run_id = run_id
        if self._scheduler is not None:
            raise RuntimeError("backend is already initialized")
        registry = None
        if self._callback_registry_factory is None:
            scheduler: EventScheduler = EventScheduler()
        else:
            registry = self._callback_registry_factory(run_context)
            if not isinstance(registry, CallbackRegistry):
                raise TypeError(
                    "callback_registry_factory must return a CallbackRegistry"
                )
            scheduler = PortableMasonEventScheduler(registry)
        if isinstance(scheduler, PortableMasonEventScheduler) and run_id:
            scheduler.bind_run_identity(run_id)
        self._event_provider(run_context, scheduler)
        self._callback_registry = registry
        self._scheduler = scheduler

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "MASON horizon")
        return self._scheduler.run_before(horizon)

    def export_state(self) -> dict[str, object]:
        """Export portable event records at a completed advancement boundary."""
        if not isinstance(self._scheduler, PortableMasonEventScheduler):
            raise RuntimeError(
                "MASON checkpoint export requires a portable callback registry"
            )
        return self._scheduler.export_state()

    def import_state(self, state: Mapping[str, object]) -> None:
        """Validate and replace the queue with portable records atomically."""
        if self._closed or self._scheduler is None:
            raise RuntimeError("backend must be initialized before state import")
        if self._callback_registry is None:
            raise RuntimeError(
                "MASON checkpoint import requires a portable callback registry"
            )
        self._scheduler.import_state(state)
        if self._run_id is not None:
            self._scheduler.bind_run_identity(self._run_id)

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
        self._callback_registry = None
        self._closed = True

    @property
    def current_time(self) -> int:
        """Return the native scheduler's current model time."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.now


def build_mason_event_registration(
    event_provider: EventProvider,
    *,
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistration:
    """Build an executable MASON registration.

    Portable checkpoint support is advertised only when a run-scoped callback
    registry factory is supplied. Legacy arbitrary-callable providers retain
    their existing behavior and remain non-checkpointable.
    """
    if not callable(event_provider):
        raise TypeError("event_provider must be callable")
    if callback_registry_factory is not None and not callable(
        callback_registry_factory
    ):
        raise TypeError("callback_registry_factory must be callable")
    portable = callback_registry_factory is not None

    def factory(config: RunConfig) -> MasonEventSchedulerBackend:
        if config.scheduler_id != "mason_event":
            raise ValueError("MASON factory received an unexpected scheduler id")
        return MasonEventSchedulerBackend(event_provider, callback_registry_factory)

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
        supports_state_export=portable,
        supports_state_import=portable,
    )


def build_mason_scheduler_registry(
    event_provider: EventProvider,
    *,
    default_scheduler_id: str = "fixed_step",
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistry:
    """Create a registry containing the MASON adapter.

    The caller may register additional adapters before creating a runtime.
    Set default_scheduler_id to mason_event to make this adapter the default.
    """
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(
        build_mason_event_registration(
            event_provider, callback_registry_factory=callback_registry_factory
        )
    )
    return registry
