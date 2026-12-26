"""Runtime adapter for the SimPy-style generator-process DES prototype."""

from __future__ import annotations

from collections.abc import Callable

from model_time import validate_tick
from process_des import Environment
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, Environment], None]


class SimPyProcessSchedulerBackend:
    """Adapt generator-process execution to the scheduler-neutral runtime API."""

    def __init__(self, process_provider: ProcessProvider) -> None:
        if not callable(process_provider):
            raise TypeError("process_provider must be callable")
        self._process_provider = process_provider
        self._environment: Environment | None = None
        self._closed = False

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh process environment and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._environment is not None:
            raise RuntimeError("backend is already initialized")
        environment = Environment()
        self._environment = environment
        try:
            self._process_provider(run_context, environment)
        except Exception:
            try:
                environment.close()
            except Exception:
                self._environment = environment
            else:
                self._environment = None
                self._closed = True
            raise

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._environment is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "SimPy horizon")
        return self._environment.run_before(horizon)

    @property
    def completion_status(self) -> str:
        """Return conservative active, quiescent, or process-completed status."""
        if self._environment is None:
            raise RuntimeError("backend has not been initialized")
        if self._environment.is_complete:
            return "completed"
        if self._environment.process_count == 0 or self._environment.is_quiescent:
            return "quiescent"
        return "active"

    def close(self) -> None:
        """Close live process continuations and release the native environment."""
        if self._environment is None:
            self._closed = True
            return
        environment = self._environment
        environment.close()
        self._environment = None
        self._closed = True

    @property
    def current_time(self) -> int:
        """Return the process environment's current model time."""
        if self._environment is None:
            raise RuntimeError("backend has not been initialized")
        return self._environment.now

    @property
    def failed(self) -> bool:
        """Expose the native environment's fail-stop state."""
        if self._environment is None:
            raise RuntimeError("backend has not been initialized")
        return self._environment.failed


def build_simpy_process_registration(
    process_provider: ProcessProvider,
) -> SchedulerRegistration:
    """Build an executable registry entry for the SimPy-style prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")

    def factory(config: RunConfig) -> SimPyProcessSchedulerBackend:
        if config.scheduler_id != "simpy_process":
            raise ValueError("SimPy factory received an unexpected scheduler id")
        return SimPyProcessSchedulerBackend(process_provider)

    return SchedulerRegistration(
        scheduler_id="simpy_process",
        factory=factory,
        description="Generator-process discrete-event scheduler",
        capabilities=frozenset(
            {
                "process_suspension",
                "timeout_events",
                "single_fire_events",
                "deterministic_same_time_order",
                "sparse_time_advance",
                "integer_model_time",
                "exclusive_horizon",
                "half_open_intervals",
            }
        ),
        supports_state_export=False,
        supports_state_import=False,
    )


def build_simpy_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "fixed_step",
) -> SchedulerRegistry:
    """Create a registry containing the SimPy-style adapter."""
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(build_simpy_process_registration(process_provider))
    return registry
