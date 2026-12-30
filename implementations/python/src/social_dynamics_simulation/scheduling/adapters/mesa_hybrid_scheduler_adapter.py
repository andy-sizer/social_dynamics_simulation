""""Runtime adapter for the Mesa-style hybrid ABM scheduler prototype."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from social_dynamics_simulation.core.time import validate_tick

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.hybrid_abm import HybridABM
from social_dynamics_simulation.scheduling.engines.portable_hybrid_abm import PortableHybridABM
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, HybridABM], None]
CallbackRegistryFactory = Callable[[RunContext], CallbackRegistry]


@dataclass(slots=True)
class MesaHybridSchedulerBackend:
    """Adapt HybridABM to the scheduler-neutral runtime contract.

    Portable mode requires each process to implement a versioned
    export_state/import_state protocol. The callback registry is created for
    each run and binds irregular-event callbacks to that run's model state.
    The provider registers processes and events; it must not mutate model state
    during initialization.
    """

    process_provider: ProcessProvider
    step_size: int = 1
    callback_registry_factory: CallbackRegistryFactory | None = None
    _scheduler: HybridABM | None = field(init=False, default=None, repr=False)
    _callback_registry: CallbackRegistry | None = field(
        init=False, default=None, repr=False
    )
    _closed: bool = field(init=False, default=False, repr=False)
    _run_id: str | None = field(init=False, default=None, repr=False)

    def __post_init__(self) -> None:
        if not callable(self.process_provider):
            raise TypeError("process_provider must be callable")
        if self.callback_registry_factory is not None and not callable(
            self.callback_registry_factory
        ):
            raise TypeError("callback_registry_factory must be callable")

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh hybrid scheduler and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._scheduler is not None:
            raise RuntimeError("backend is already initialized")
        run_id = getattr(run_context, "run_id", None)
        if run_id is not None:
            self._run_id = run_id
        registry = None
        if self.callback_registry_factory is None:
            scheduler: HybridABM = HybridABM(step_size=self.step_size)
        else:
            registry = self.callback_registry_factory(run_context)
            if not isinstance(registry, CallbackRegistry):
                raise TypeError(
                    "callback_registry_factory must return a CallbackRegistry"
                )
            scheduler = PortableHybridABM(
                step_size=self.step_size, callback_registry=registry
            )
        if isinstance(scheduler, PortableHybridABM) and self._run_id is not None:
            scheduler.bind_run_identity(self._run_id)
        self.process_provider(run_context, scheduler)
        if isinstance(scheduler, PortableHybridABM):
            scheduler.export_state()
        self._callback_registry = registry
        self._scheduler = scheduler

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "Mesa horizon")
        return self._scheduler.run_before(horizon)

    def export_state(self) -> dict[str, object]:
        """Export portable process and event records at a completed safe point."""
        if not isinstance(self._scheduler, PortableHybridABM):
            raise RuntimeError(
                "Mesa checkpoint export requires portable process and callback state"
            )
        return self._scheduler.export_state()

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore portable process/event state after provider registration."""
        if not isinstance(self._scheduler, PortableHybridABM):
            raise RuntimeError(
                "Mesa checkpoint import requires portable process and callback state"
            )
        self._scheduler.import_state(state)

    @property
    def completion_status(self) -> str:
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return (
            "active"
            if self._scheduler.process_count or self._scheduler.pending_event_count
            else "quiescent"
        )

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

    @property
    def failed(self) -> bool:
        """Expose the native scheduler's fail-stop state."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.failed

    @property
    def pending_event_count(self) -> int:
        """Return the number of active irregular one-off events."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.pending_event_count


def build_mesa_hybrid_registration(
    process_provider: ProcessProvider,
    *,
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistration:
    """Build an executable registry entry for the Mesa-style prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")
    if callback_registry_factory is not None and not callable(
        callback_registry_factory
    ):
        raise TypeError("callback_registry_factory must be callable")
    portable = callback_registry_factory is not None

    def factory(config: RunConfig) -> MesaHybridSchedulerBackend:
        if config.scheduler_id != "mesa_hybrid_abm":
            raise ValueError("Mesa factory received an unexpected scheduler id")
        unknown = set(config.options) - {"step_size"}
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"unsupported Mesa scheduler option(s): {names}")
        return MesaHybridSchedulerBackend(
            process_provider=process_provider,
            step_size=config.options.get("step_size", 1),
            callback_registry_factory=callback_registry_factory,
        )

    return SchedulerRegistration(
        scheduler_id="mesa_hybrid_abm",
        factory=factory,
        description="Hybrid ABM scheduler with staged recurring activations and irregular events",
        capabilities=frozenset(
            {
                "fixed_step_process_activation",
                "staged_process_order",
                "irregular_time_events",
                "deterministic_event_order",
                "event_cancellation",
                "event_rescheduling",
                "integer_model_time",
                "exclusive_horizon",
                "half_open_intervals",
            }
        ),
        supports_state_export=portable,
        supports_state_import=portable,
    )


def build_mesa_hybrid_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "mesa_hybrid_abm",
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistry:
    """Create a registry containing the Mesa-style hybrid adapter.

    For a multi-scheduler runtime, register this adapter's registration in the
    shared registry alongside the other scheduler registrations.
    """
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(
        build_mesa_hybrid_registration(
            process_provider, callback_registry_factory=callback_registry_factory
        )
    )
    return registry
