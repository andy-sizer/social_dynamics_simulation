"""Runtime adapter for the Mesa-style hybrid ABM scheduler prototype."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from hybrid_abm import HybridABM
from model_time import validate_tick
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, HybridABM], None]


@dataclass(slots=True)
class MesaHybridSchedulerBackend:
    """Adapt HybridABM to the scheduler-neutral runtime contract.

    The application supplies a provider that registers recurring processes
    and irregular events against a fresh native scheduler for each run.
    Authoritative simulation state remains outside the scheduler.
    """

    process_provider: ProcessProvider
    step_size: int = 1
    _scheduler: HybridABM | None = None
    _closed: bool = False

    def __post_init__(self) -> None:
        if not callable(self.process_provider):
            raise TypeError("process_provider must be callable")

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh hybrid scheduler and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._scheduler is not None:
            raise RuntimeError("backend is already initialized")
        scheduler = HybridABM(step_size=self.step_size)
        self.process_provider(run_context, scheduler)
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
) -> SchedulerRegistration:
    """Build an executable registry entry for the Mesa-style prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")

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
        supports_state_export=False,
        supports_state_import=False,
    )


def build_mesa_hybrid_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "mesa_hybrid_abm",
) -> SchedulerRegistry:
    """Create a registry containing the Mesa-style hybrid adapter.

    For a multi-scheduler runtime, register this adapter's registration in the
    shared registry alongside the other scheduler registrations.
    """
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(build_mesa_hybrid_registration(process_provider))
    return registry
