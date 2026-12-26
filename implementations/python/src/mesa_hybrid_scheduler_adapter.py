"""Runtime adapter for the Mesa-style hybrid ABM scheduler prototype."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import ClassVar

from hybrid_abm import EventCallback, HybridABM, HybridProcess
from model_time import validate_tick
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, HybridABM], None]
ProcessResolver = Callable[[RunContext, str, str, Mapping[str, object]], HybridProcess]
CallbackResolver = Callable[[RunContext, str, str, Mapping[str, object]], EventCallback]


@dataclass(slots=True)
class MesaHybridSchedulerBackend:
    """Adapt HybridABM to the scheduler-neutral runtime contract.

    The application supplies a provider that registers recurring processes
    and irregular events against a fresh native scheduler for each run.
    Authoritative simulation state remains outside the scheduler.
    """

    process_provider: ProcessProvider
    step_size: int = 1
    process_resolver: ProcessResolver | None = None
    callback_resolver: CallbackResolver | None = None
    _scheduler: HybridABM | None = None
    _closed: bool = False

    checkpoint_implementation_version: ClassVar[str] = "1.0.0"
    checkpoint_state_schema_version: ClassVar[str] = "mesa-hybrid-state-v1"

    def __post_init__(self) -> None:
        if not callable(self.process_provider):
            raise TypeError("process_provider must be callable")
        if self.process_resolver is not None and not callable(self.process_resolver):
            raise TypeError("process_resolver must be callable or None")
        if self.callback_resolver is not None and not callable(self.callback_resolver):
            raise TypeError("callback_resolver must be callable or None")

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh hybrid scheduler and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._scheduler is not None:
            raise RuntimeError("backend is already initialized")
        scheduler = HybridABM(step_size=self.step_size)
        self.process_provider(run_context, scheduler)
        self._scheduler = scheduler

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export process activations, pending events and callback state."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before checkpoint export")
        return self._scheduler.export_checkpoint_state()

    def restore_checkpoint_state(
        self, run_context: RunContext, payload: object
    ) -> None:
        """Restore process and event state without invoking the initial provider."""
        if self._closed or self._scheduler is not None:
            raise RuntimeError("Mesa checkpoint restore requires a fresh backend")
        if self.process_resolver is None or self.callback_resolver is None:
            raise NotImplementedError(
                "Mesa checkpoint restore requires process and callback resolvers"
            )
        scheduler = HybridABM(step_size=self.step_size)

        def resolve_process(
            process_id: str, schema_version: str, state: Mapping[str, object]
        ) -> HybridProcess:
            return self.process_resolver(run_context, process_id, schema_version, state)

        def resolve_callback(
            callback_id: str, schema_version: str, state: Mapping[str, object]
        ) -> EventCallback:
            return self.callback_resolver(
                run_context, callback_id, schema_version, state
            )

        scheduler.restore_checkpoint_state(payload, resolve_process, resolve_callback)
        self._scheduler = scheduler

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._scheduler is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "Mesa horizon")
        return self._scheduler.run_before(horizon)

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
    process_resolver: ProcessResolver | None = None,
    callback_resolver: CallbackResolver | None = None,
) -> SchedulerRegistration:
    """Build an executable registry entry for the Mesa-style prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")
    if process_resolver is not None and not callable(process_resolver):
        raise TypeError("process_resolver must be callable or None")
    if callback_resolver is not None and not callable(callback_resolver):
        raise TypeError("callback_resolver must be callable or None")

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
            process_resolver=process_resolver,
            callback_resolver=callback_resolver,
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
        supports_state_export=(
            process_resolver is not None and callback_resolver is not None
        ),
        supports_state_import=(
            process_resolver is not None and callback_resolver is not None
        ),
    )


def build_mesa_hybrid_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "mesa_hybrid_abm",
    process_resolver: ProcessResolver | None = None,
    callback_resolver: CallbackResolver | None = None,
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
            process_provider,
            process_resolver=process_resolver,
            callback_resolver=callback_resolver,
        )
    )
    return registry
