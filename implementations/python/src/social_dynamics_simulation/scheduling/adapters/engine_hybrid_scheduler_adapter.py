"""Runtime adapter for the engine-level hybrid scheduler prototype."""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.engine_hybrid import EngineHybrid
from social_dynamics_simulation.core.time import validate_tick
from social_dynamics_simulation.scheduling.engines.portable_engine_hybrid import (
    PortableEngineHybrid,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, EngineHybrid], None]
CallbackRegistryFactory = Callable[[RunContext], CallbackRegistry]


@dataclass(slots=True)
class EngineHybridSchedulerBackend:
    """Adapt EngineHybrid to the scheduler-neutral runtime contract.

    The application supplies a provider that registers time-advance processes
    and discrete events against a fresh native engine for each run. Authoritative
    simulation state remains outside the scheduler.
    """

    process_provider: ProcessProvider
    integration_step: int = 1
    callback_registry_factory: CallbackRegistryFactory | None = None
    _engine: EngineHybrid | None = field(init=False, default=None, repr=False)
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
        """Create a fresh hybrid engine and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._engine is not None:
            raise RuntimeError("backend is already initialized")
        run_id = getattr(run_context, "run_id", None)
        if run_id is not None:
            self._run_id = run_id
        registry = None
        if self.callback_registry_factory is None:
            engine: EngineHybrid = EngineHybrid(integration_step=self.integration_step)
        else:
            registry = self.callback_registry_factory(run_context)
            if not isinstance(registry, CallbackRegistry):
                raise TypeError(
                    "callback_registry_factory must return a CallbackRegistry"
                )
            engine = PortableEngineHybrid(
                integration_step=self.integration_step, callback_registry=registry
            )
        if isinstance(engine, PortableEngineHybrid) and self._run_id is not None:
            engine.bind_run_identity(self._run_id)
        self.process_provider(run_context, engine)
        if isinstance(engine, PortableEngineHybrid):
            engine.export_state()
        self._callback_registry = registry
        self._engine = engine

    def advance_to(self, horizon: int) -> int:
        """Advance to an absolute exclusive integer-tick horizon."""
        if self._engine is None:
            raise RuntimeError("backend must be initialized before advancing")
        horizon = validate_tick(horizon, "engine hybrid horizon")
        return self._engine.run_before(horizon)

    @property
    def completion_status(self) -> str:
        if self._engine is None:
            raise RuntimeError("backend has not been initialized")
        return (
            "active"
            if self._engine.process_count or self._engine.pending_event_count
            else "quiescent"
        )

    def export_state(self) -> dict[str, object]:
        """Export portable process and event state at a completed safe point."""
        if not isinstance(self._engine, PortableEngineHybrid):
            raise RuntimeError(
                "engine checkpoint export requires portable process and callback state"
            )
        return self._engine.export_state()

    def import_state(self, state: Mapping[str, object]) -> None:
        """Restore portable process/event state after provider registration."""
        if not isinstance(self._engine, PortableEngineHybrid):
            raise RuntimeError(
                "engine checkpoint import requires portable process and callback state"
            )
        self._engine.import_state(state)

    def close(self) -> None:
        self._engine = None
        self._callback_registry = None
        self._closed = True

    @property
    def current_time(self) -> int:
        """Return the native engine's current model time."""
        if self._engine is None:
            raise RuntimeError("backend has not been initialized")
        return self._engine.now

    @property
    def failed(self) -> bool:
        """Expose the native engine's fail-stop state."""
        if self._engine is None:
            raise RuntimeError("backend has not been initialized")
        return self._engine.failed

    @property
    def pending_event_count(self) -> int:
        """Return the number of active discrete events."""
        if self._engine is None:
            raise RuntimeError("backend has not been initialized")
        return self._engine.pending_event_count


def build_engine_hybrid_registration(
    process_provider: ProcessProvider,
    *,
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistration:
    """Build an executable registry entry for the engine hybrid prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")
    if callback_registry_factory is not None and not callable(
        callback_registry_factory
    ):
        raise TypeError("callback_registry_factory must be callable")
    portable = callback_registry_factory is not None

    def factory(config: RunConfig) -> EngineHybridSchedulerBackend:
        if config.scheduler_id != "engine_hybrid":
            raise ValueError(
                "engine hybrid factory received an unexpected scheduler id"
            )
        unknown = set(config.options) - {"integration_step"}
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"unsupported engine hybrid scheduler option(s): {names}")
        return EngineHybridSchedulerBackend(
            process_provider=process_provider,
            integration_step=config.options.get("integration_step", 1),
            callback_registry_factory=callback_registry_factory,
        )

    return SchedulerRegistration(
        scheduler_id="engine_hybrid",
        factory=factory,
        description=(
            "Engine-level hybrid scheduler with positive-time advancement "
            "and discrete events"
        ),
        capabilities=frozenset(
            {
                "positive_duration_time_advance",
                "irregular_discrete_events",
                "event_time_splitting",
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


def build_engine_hybrid_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "engine_hybrid",
    callback_registry_factory: CallbackRegistryFactory | None = None,
) -> SchedulerRegistry:
    """Create a registry containing the engine hybrid adapter."""
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(
        build_engine_hybrid_registration(
            process_provider, callback_registry_factory=callback_registry_factory
        )
    )
    return registry
