"""Runtime scheduler registration and per-run scheduler ownership.

This module separates executable scheduler factories from static capability
profiles used by scheduler experiments. A registered factory creates one
backend instance per simulation run. Backends are thin adapters around native
prototype implementations.

Live scheduler switching is not implemented here. Registration metadata
reserves explicit state-transfer capabilities so switching can be introduced
without making scheduler-specific state authoritative.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from threading import RLock
from types import MappingProxyType
from typing import Protocol, runtime_checkable
from uuid import uuid4


@dataclass(frozen=True, slots=True)
class RunConfig:
    """Configuration supplied when a simulation run is created.

    A missing scheduler_id requests the registry's configured default.
    Options contain backend-specific construction settings; model-level
    configuration should remain scheduler-neutral.
    """

    scheduler_id: str | None = None
    options: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.scheduler_id is not None and (
            not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip()
        ):
            raise ValueError("scheduler_id must be a non-empty string or None")
        if not isinstance(self.options, Mapping):
            raise TypeError("options must be a mapping")
        object.__setattr__(self, "options", MappingProxyType(dict(self.options)))


@runtime_checkable
class SchedulerBackend(Protocol):
    """Common adapter boundary for scheduler implementations.

    Native scheduler classes need not implement this protocol directly.
    Each prototype should be wrapped by an adapter that does. The interface
    intentionally keeps model state outside the backend.
    """

    def initialize(self, simulation_state: object) -> None:
        """Attach the backend to the authoritative state for one run."""

    def advance_to(self, horizon: int | float) -> None:
        """Advance execution to the requested model-time horizon."""


SchedulerFactory = Callable[[RunConfig], SchedulerBackend]


@dataclass(frozen=True, slots=True)
class SchedulerRegistration:
    """Executable scheduler registration plus discoverable capabilities."""

    scheduler_id: str
    factory: SchedulerFactory
    description: str
    capabilities: frozenset[str] = frozenset()
    supports_state_export: bool = False
    supports_state_import: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip():
            raise ValueError("scheduler_id must be a non-empty string")
        if not callable(self.factory):
            raise TypeError("factory must be callable")
        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("description must be a non-empty string")
        if not all(
            isinstance(item, str) and item.strip() for item in self.capabilities
        ):
            raise ValueError("capabilities must contain non-empty strings")


@dataclass(frozen=True, slots=True)
class SchedulerInfo:
    scheduler_id: str
    description: str
    capabilities: frozenset[str]
    supports_state_export: bool
    supports_state_import: bool
    is_default: bool


@dataclass(slots=True)
class SimulationRun:
    """One run and its exclusively owned scheduler backend instance."""

    run_id: str
    config: RunConfig
    scheduler_id: str
    scheduler: SchedulerBackend
    simulation_state: object


class SchedulerRegistry:
    """Thread-safe registry of executable scheduler factories."""

    def __init__(self, default_scheduler_id: str | None = None) -> None:
        self._registrations: dict[str, SchedulerRegistration] = {}
        self._default_scheduler_id = default_scheduler_id
        self._lock = RLock()

    @property
    def default_scheduler_id(self) -> str | None:
        with self._lock:
            return self._default_scheduler_id

    def register(
        self, registration: SchedulerRegistration, *, make_default: bool = False
    ) -> None:
        if not isinstance(registration, SchedulerRegistration):
            raise TypeError("registration must be a SchedulerRegistration")
        with self._lock:
            if registration.scheduler_id in self._registrations:
                raise ValueError(
                    f"scheduler already registered: {registration.scheduler_id}"
                )
            self._registrations[registration.scheduler_id] = registration
            if make_default:
                self._default_scheduler_id = registration.scheduler_id

    def set_default(self, scheduler_id: str) -> None:
        with self._lock:
            if scheduler_id not in self._registrations:
                raise KeyError(f"unknown scheduler: {scheduler_id}")
            self._default_scheduler_id = scheduler_id

    def available_schedulers(self) -> tuple[SchedulerInfo, ...]:
        with self._lock:
            return tuple(
                SchedulerInfo(
                    scheduler_id=item.scheduler_id,
                    description=item.description,
                    capabilities=item.capabilities,
                    supports_state_export=item.supports_state_export,
                    supports_state_import=item.supports_state_import,
                    is_default=item.scheduler_id == self._default_scheduler_id,
                )
                for item in self._registrations.values()
            )

    def create_backend(self, config: RunConfig) -> tuple[str, SchedulerBackend]:
        if not isinstance(config, RunConfig):
            raise TypeError("config must be a RunConfig")
        with self._lock:
            scheduler_id = config.scheduler_id or self._default_scheduler_id
            if scheduler_id is None:
                raise RuntimeError("no scheduler selected and no default is configured")
            registration = self._registrations.get(scheduler_id)
            if registration is None:
                raise KeyError(f"unknown scheduler: {scheduler_id}")
        resolved_config = RunConfig(scheduler_id=scheduler_id, options=config.options)
        backend = registration.factory(resolved_config)
        if not isinstance(backend, SchedulerBackend):
            raise TypeError(
                f"scheduler factory {scheduler_id!r} did not return a "
                "SchedulerBackend (initialize and advance_to are required)"
            )
        return scheduler_id, backend


class SchedulerRuntime:
    """Creates and tracks independent runs using registered scheduler backends."""

    def __init__(self, registry: SchedulerRegistry) -> None:
        if not isinstance(registry, SchedulerRegistry):
            raise TypeError("registry must be a SchedulerRegistry")
        self.registry = registry
        self._runs: dict[str, SimulationRun] = {}
        self._lock = RLock()

    def create_run(
        self, config: RunConfig | None = None, *, initial_state: object = None
    ) -> SimulationRun:
        requested = config or RunConfig()
        scheduler_id, backend = self.registry.create_backend(requested)
        resolved_config = RunConfig(
            scheduler_id=scheduler_id, options=requested.options
        )
        backend.initialize(initial_state)
        run = SimulationRun(
            run_id=str(uuid4()),
            config=resolved_config,
            scheduler_id=scheduler_id,
            scheduler=backend,
            simulation_state=initial_state,
        )
        with self._lock:
            self._runs[run.run_id] = run
        return run

    def get_run(self, run_id: str) -> SimulationRun:
        with self._lock:
            try:
                return self._runs[run_id]
            except KeyError:
                raise KeyError(f"unknown run: {run_id}") from None

    def active_runs(self) -> tuple[SimulationRun, ...]:
        with self._lock:
            return tuple(self._runs.values())
