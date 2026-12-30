"""Runtime adapter for the fixed-step ABM scheduler prototype."""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field

from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepProcess,
)
from social_dynamics_simulation.core.time import validate_tick
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)


ProcessProvider = Callable[[RunContext], Iterable[StepProcess]]


@dataclass(slots=True)
class FixedStepSchedulerBackend:
    """Adapt FixedStepABM to the scheduler-neutral runtime contract.

    The application supplies a process provider that translates authoritative
    model state into fresh scheduler process objects for each run. The adapter
    does not inspect or own the model state.
    """

    process_provider: ProcessProvider
    _scheduler: FixedStepABM | None = field(init=False, default=None, repr=False)
    _initialized: bool = field(init=False, default=False, repr=False)
    _closed: bool = field(init=False, default=False, repr=False)

    def __post_init__(self) -> None:
        if not callable(self.process_provider):
            raise TypeError("process_provider must be callable")

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh native scheduler and register this run's processes."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._initialized:
            raise RuntimeError("backend is already initialized")
        scheduler = FixedStepABM()
        processes = self.process_provider(run_context)
        for process in processes:
            scheduler.register(process)
        self._scheduler = scheduler
        self._initialized = True

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute integer tick boundary."""
        if not self._initialized or self._scheduler is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "fixed-step horizon")
        if horizon < self._scheduler.tick:
            raise ValueError("horizon cannot move simulation time backwards")
        steps = horizon - self._scheduler.tick
        actions = steps * len(self._scheduler.process_names)
        self._scheduler.run(steps)
        return actions

    def export_state(self) -> dict[str, object]:
        """Export native scheduler state at a completed advancement boundary."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.export_state()

    def import_state(self, state: object) -> None:
        """Restore native scheduler state after fresh processes are registered."""
        if not self._initialized or self._scheduler is None or self._closed:
            raise RuntimeError("backend must be initialized before state import")
        self._scheduler.import_state(state)

    @property
    def failed(self) -> bool:
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.failed

    @property
    def completion_status(self) -> str:
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        # FixedStepABM aggregates optional process lifecycle declarations.
        return self._scheduler.completion_status

    def close(self) -> None:
        self._scheduler = None
        self._initialized = True
        self._closed = True

    @property
    def current_time(self) -> int:
        """Return the next integer tick boundary."""
        if self._scheduler is None:
            raise RuntimeError("backend has not been initialized")
        return self._scheduler.tick


def build_fixed_step_registration(
    process_provider: ProcessProvider,
) -> SchedulerRegistration:
    """Build an executable registry entry for the fixed-step prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")

    def factory(config: RunConfig) -> FixedStepSchedulerBackend:
        if config.scheduler_id != "fixed_step":
            raise ValueError("fixed-step factory received an unexpected scheduler id")
        return FixedStepSchedulerBackend(process_provider)

    return SchedulerRegistration(
        scheduler_id="fixed_step",
        factory=factory,
        description="Deterministic global fixed-step ABM scheduler",
        capabilities=frozenset(
            {
                "fixed_step",
                "integer_time",
                "deterministic_stage_order",
                "integer_model_time",
                "exclusive_horizon",
                "half_open_intervals",
            }
        ),
        supports_state_export=True,
        supports_state_import=True,
    )


def build_default_scheduler_registry(
    process_provider: ProcessProvider,
) -> SchedulerRegistry:
    """Create the runtime registry with fixed-step as its initial default."""
    registry = SchedulerRegistry()
    registry.register(
        build_fixed_step_registration(process_provider), make_default=True
    )
    return registry
