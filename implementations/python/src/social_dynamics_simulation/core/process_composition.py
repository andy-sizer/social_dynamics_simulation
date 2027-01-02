"""Deterministic dependency-aware composition for recurring model processes."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class ProcessComponentSpec:
    """Stable identity, dependency and activation metadata for one process."""

    component_id: str
    version: str
    stage: int
    dependencies: tuple[str, ...] = ()
    active_from_tick: int = 0
    active_until_tick: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.component_id, str) or not self.component_id.strip():
            raise ValueError("process component_id must be a non-empty string")
        if not isinstance(self.version, str) or not self.version.strip():
            raise ValueError("process version must be a non-empty string")
        if type(self.stage) is not int or self.stage < 0:
            raise ValueError("process stage must be a non-negative integer")
        if not isinstance(self.dependencies, tuple) or not all(
            isinstance(item, str) and item.strip() for item in self.dependencies
        ):
            raise TypeError("process dependencies must be a tuple of non-empty IDs")
        if len(set(self.dependencies)) != len(self.dependencies):
            raise ValueError("process dependencies must be unique")
        if self.component_id in self.dependencies:
            raise ValueError("a process cannot depend on itself")
        if type(self.active_from_tick) is not int or self.active_from_tick < 0:
            raise ValueError("active_from_tick must be a non-negative integer")
        if self.active_until_tick is not None and (
            type(self.active_until_tick) is not int
            or self.active_until_tick <= self.active_from_tick
        ):
            raise ValueError("active_until_tick must be after active_from_tick")


@dataclass(frozen=True, slots=True)
class ProcessCompositionPlan:
    """A validated process DAG with stable topological execution order."""

    components: tuple[ProcessComponentSpec, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.components, tuple) or not self.components:
            raise ValueError("process composition requires a non-empty tuple")
        if not all(isinstance(item, ProcessComponentSpec) for item in self.components):
            raise TypeError("components must contain ProcessComponentSpec values")
        ids = [item.component_id for item in self.components]
        if len(set(ids)) != len(ids):
            raise ValueError("process component IDs must be unique")
        known = set(ids)
        missing = {
            dependency
            for item in self.components
            for dependency in item.dependencies
            if dependency not in known
        }
        if missing:
            raise ValueError(
                "process dependencies are not registered: " + ", ".join(sorted(missing))
            )
        self.ordered_components()

    def ordered_components(self) -> tuple[ProcessComponentSpec, ...]:
        """Return a deterministic topological order, using stage then ID ties."""
        remaining = {item.component_id: item for item in self.components}
        completed: set[str] = set()
        ordered: list[ProcessComponentSpec] = []
        while remaining:
            ready = sorted(
                (
                    item
                    for item in remaining.values()
                    if set(item.dependencies).issubset(completed)
                ),
                key=lambda item: (item.stage, item.component_id),
            )
            if not ready:
                raise ValueError("process dependency graph contains a cycle")
            item = ready[0]
            ordered.append(item)
            completed.add(item.component_id)
            del remaining[item.component_id]
        return tuple(ordered)

    def active_at(self, tick: int) -> tuple[ProcessComponentSpec, ...]:
        """Return components active at a tick; reject inactive dependencies."""
        if type(tick) is not int or tick < 0:
            raise ValueError("process activation tick must be a non-negative integer")
        active = tuple(
            item
            for item in self.ordered_components()
            if item.active_from_tick <= tick
            and (item.active_until_tick is None or tick < item.active_until_tick)
        )
        active_ids = {item.component_id for item in active}
        for item in active:
            if not set(item.dependencies).issubset(active_ids):
                raise ValueError(
                    f"active process {item.component_id!r} has an inactive dependency"
                )
        return active

    @property
    def fingerprint(self) -> str:
        """Return a canonical digest of process identities and execution rules."""
        payload = {
            "schema_version": "sds-process-composition-v1",
            "components": [
                {
                    "component_id": item.component_id,
                    "version": item.version,
                    "stage": item.stage,
                    "dependencies": sorted(item.dependencies),
                    "active_from_tick": item.active_from_tick,
                    "active_until_tick": item.active_until_tick,
                }
                for item in sorted(
                    self.components, key=lambda value: value.component_id
                )
            ],
        }
        encoded = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class ProcessFactoryRegistration:
    """User-supplied factory and stable metadata for a recurring process.

    Factories are called once for each newly created run. The resulting process
    instance is owned by that run; registering another factory never mutates an
    already-created run's process graph.
    """

    spec: ProcessComponentSpec
    factory: Callable[[object], object]

    def __post_init__(self) -> None:
        if not isinstance(self.spec, ProcessComponentSpec):
            raise TypeError("process registration spec must be a ProcessComponentSpec")
        if not callable(self.factory):
            raise TypeError("process registration factory must be callable")

    def create(self, context: object) -> "StatefulRecurringProcess":
        """Create and validate one run-owned process instance."""
        process = self.factory(context)
        if not isinstance(process, StatefulRecurringProcess):
            raise TypeError(
                "process factory must return a stateful recurring process"
            )
        return process


@runtime_checkable
class StatefulRecurringProcess(Protocol):
    """Minimal stateful recurring-process contract used by the window wrapper."""

    name: str
    stage: int
    process_protocol_version: str

    def step(self, context: object) -> None: ...
    def export_state(self) -> dict[str, object]: ...
    def import_state(self, state: object) -> None: ...


class WindowedRecurringProcess:
    """Apply a component's activation window without changing its delegate."""

    state_schema_version = "process-activation-window-v2"

    def __init__(
        self,
        delegate: StatefulRecurringProcess,
        spec: ProcessComponentSpec,
        *,
        dependency_specs: tuple[ProcessComponentSpec, ...] = (),
        plan_fingerprint: str | None = None,
    ) -> None:
        if not isinstance(delegate, StatefulRecurringProcess):
            raise TypeError(
                "delegate must implement the stateful recurring process contract"
            )
        if not isinstance(spec, ProcessComponentSpec):
            raise TypeError("spec must be a ProcessComponentSpec")
        if not isinstance(dependency_specs, tuple) or not all(
            isinstance(item, ProcessComponentSpec) for item in dependency_specs
        ):
            raise TypeError(
                "dependency_specs must be a tuple of ProcessComponentSpec values"
            )
        if {item.component_id for item in dependency_specs} != set(spec.dependencies):
            raise ValueError("dependency specs must match the component dependencies")
        if plan_fingerprint is not None and (
            not isinstance(plan_fingerprint, str)
            or len(plan_fingerprint) != 64
            or any(char not in "0123456789abcdef" for char in plan_fingerprint)
        ):
            raise ValueError("plan_fingerprint must be a lowercase SHA-256 digest")
        self._delegate = delegate
        self._spec = spec
        self._dependency_specs = dependency_specs
        self._plan_fingerprint = plan_fingerprint
        self.name = delegate.name
        self.stage = spec.stage
        self.process_protocol_version = delegate.process_protocol_version

    def step(self, context: object) -> None:
        tick = getattr(context, "tick", None)
        if type(tick) is not int or tick < 0:
            raise ValueError("process step context must expose a non-negative tick")
        if tick < self._spec.active_from_tick:
            return
        if (
            self._spec.active_until_tick is not None
            and tick >= self._spec.active_until_tick
        ):
            return
        inactive = [
            item.component_id
            for item in self._dependency_specs
            if tick < item.active_from_tick
            or (item.active_until_tick is not None and tick >= item.active_until_tick)
        ]
        if inactive:
            raise RuntimeError(
                "active process has inactive dependencies: " + ", ".join(inactive)
            )
        self._delegate.step(context)

    def export_state(self) -> dict[str, object]:
        return {
            "schema_version": self.state_schema_version,
            "component_id": self._spec.component_id,
            "component_version": self._spec.version,
            "active_from_tick": self._spec.active_from_tick,
            "active_until_tick": self._spec.active_until_tick,
            "plan_fingerprint": self._plan_fingerprint,
            "delegate_state": self._delegate.export_state(),
        }

    def import_state(self, state: object) -> None:
        expected = {
            "schema_version",
            "component_id",
            "component_version",
            "active_from_tick",
            "active_until_tick",
            "plan_fingerprint",
            "delegate_state",
        }
        if not isinstance(state, dict) or set(state) != expected:
            raise ValueError("process activation checkpoint fields are invalid")
        if (
            state["schema_version"] != self.state_schema_version
            or state["component_id"] != self._spec.component_id
            or state["component_version"] != self._spec.version
            or state["active_from_tick"] != self._spec.active_from_tick
            or state["active_until_tick"] != self._spec.active_until_tick
            or state["plan_fingerprint"] != self._plan_fingerprint
        ):
            raise ValueError("process activation checkpoint does not match its plan")
        if not isinstance(state["delegate_state"], dict):
            raise ValueError("process delegate checkpoint state must be an object")
        self._delegate.import_state(state["delegate_state"])
