"""Runtime adapter for the engine-level hybrid scheduler prototype."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import ClassVar

from engine_hybrid import EngineHybrid, EventCallback, TimeAdvanceProcess
from model_time import validate_tick
from scheduler_runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
)

ProcessProvider = Callable[[RunContext, EngineHybrid], None]
ProcessResolver = Callable[\n    [RunContext, str, str, Mapping[str, object]], TimeAdvanceProcess\n]
CallbackResolver = Callable[[RunContext, str, str, Mapping[str, object]], EventCallback]


@dataclass(slots=True)
class EngineHybridSchedulerBackend:
    """Adapt EngineHybrid to the scheduler-neutral runtime contract.

    The application supplies a provider that registers time-advance processes
    and discrete events against a fresh native engine for each run. Authoritative
    simulation state remains outside the scheduler.
    """

    process_provider: ProcessProvider
    integration_step: int = 1
    process_resolver: ProcessResolver | None = None
    callback_resolver: CallbackResolver | None = None
    _engine: EngineHybrid | None = None
    _closed: bool = False

    checkpoint_implementation_version: ClassVar[str] = "1.0.0"
    checkpoint_state_schema_version: ClassVar[str] = "engine-hybrid-state-v1"

    def __post_init__(self) -> None:
        if not callable(self.process_provider):
            raise TypeError("process_provider must be callable")
        if self.process_resolver is not None and not callable(self.process_resolver):
            raise TypeError("process_resolver must be callable or None")
        if self.callback_resolver is not None and not callable(self.callback_resolver):
            raise TypeError("callback_resolver must be callable or None")

    def initialize(self, run_context: RunContext) -> None:
        """Create a fresh hybrid engine and populate this run."""
        if self._closed:
            raise RuntimeError("backend is closed")
        if self._engine is not None:
            raise RuntimeError("backend is already initialized")
        engine = EngineHybrid(integration_step=self.integration_step)
        self.process_provider(run_context, engine)
        self._engine = engine

    def export_checkpoint_state(self) -> dict[str, object]:
        """Export time-advance process state and pending discrete events."""
        if self._engine is None:
            raise RuntimeError("backend must be initialized before checkpoint export")
        return self._engine.export_checkpoint_state()

    def restore_checkpoint_state(
        self, run_context: RunContext, payload: object
    ) -> None:
        """Restore engine continuation without calling the initial process provider."""
        if self._closed or self._engine is not None:
            raise RuntimeError("engine checkpoint restore requires a fresh backend")
        if self.process_resolver is None or self.callback_resolver is None:
            raise NotImplementedError(
                "engine checkpoint restore requires process and callback resolvers"
            )
        engine = EngineHybrid(integration_step=self.integration_step)

        def resolve_process(
            process_id: str, schema_version: str, state: Mapping[str, object]
        ) -> TimeAdvanceProcess:
            return self.process_resolver(run_context, process_id, schema_version, state)

        def resolve_callback(
            callback_id: str, schema_version: str, state: Mapping[str, object]
        ) -> EventCallback:
            return self.callback_resolver(
                run_context, callback_id, schema_version, state
            )

        engine.restore_checkpoint_state(payload, resolve_process, resolve_callback)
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

    def close(self) -> None:
        self._engine = None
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
    process_resolver: ProcessResolver | None = None,
    callback_resolver: CallbackResolver | None = None,
) -> SchedulerRegistration:
    """Build an executable registry entry for the engine hybrid prototype."""
    if not callable(process_provider):
        raise TypeError("process_provider must be callable")
    if process_resolver is not None and not callable(process_resolver):
        raise TypeError("process_resolver must be callable or None")
    if callback_resolver is not None and not callable(callback_resolver):
        raise TypeError("callback_resolver must be callable or None")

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
            process_resolver=process_resolver,
            callback_resolver=callback_resolver,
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
        supports_state_export=(
            process_resolver is not None and callback_resolver is not None
        ),
        supports_state_import=(
            process_resolver is not None and callback_resolver is not None
        ),
    )


def build_engine_hybrid_scheduler_registry(
    process_provider: ProcessProvider,
    *,
    default_scheduler_id: str = "engine_hybrid",
    process_resolver: ProcessResolver | None = None,
    callback_resolver: CallbackResolver | None = None,
) -> SchedulerRegistry:
    """Create a registry containing the engine hybrid adapter."""
    if not isinstance(default_scheduler_id, str) or not default_scheduler_id.strip():
        raise ValueError("default_scheduler_id must be a non-empty string")
    registry = SchedulerRegistry(default_scheduler_id=default_scheduler_id)
    registry.register(
        build_engine_hybrid_registration(
            process_provider,
            process_resolver=process_resolver,
            callback_resolver=callback_resolver,
        )
    )
    return registry
