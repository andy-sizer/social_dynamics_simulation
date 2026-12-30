"""D14 scheduler-neutral fixed-step process that pumps portable MASON events.

The bounded switching profile permits exactly one instance of this process in a
fixed-step segment. It advances the MASON queue over each half-open tick
interval [t, t+1), retaining the exclusive-horizon boundary.
"""

# ruff: noqa: I001

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field

from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.engines.portable_mason_scheduler import (
    PortableMasonEventScheduler,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunContext,
    SchedulerRegistration,
)
from social_dynamics_simulation.core.process_contracts import (
    RECURRING_PROCESS_PROTOCOL_VERSION,
    SchedulerNeutralProcessContext,
)


EVENT_PUMP_NAME = "mason_event_pump"
EVENT_PUMP_STAGE = 0
EVENT_PUMP_STATE_SCHEMA = "sds-mason-event-pump-state-v1"


EventProvider = Callable[[RunContext, PortableMasonEventScheduler], None]
CallbackRegistryFactory = Callable[[RunContext], CallbackRegistry]


@dataclass(slots=True)
class MasonEventPumpProcess:
    """One recurring fixed-step process owning a portable MASON event queue."""

    run_context: RunContext
    callback_registry: CallbackRegistry
    max_events_per_tick: int = 100_000
    name: str = field(init=False, default=EVENT_PUMP_NAME)
    stage: int = field(init=False, default=EVENT_PUMP_STAGE)
    state_schema_version: str = field(init=False, default=EVENT_PUMP_STATE_SCHEMA)
    process_protocol_version: str = field(
        init=False, default=RECURRING_PROCESS_PROTOCOL_VERSION
    )
    _scheduler: PortableMasonEventScheduler = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.run_context, RunContext):
            raise TypeError("run_context must be a RunContext")
        if not isinstance(self.callback_registry, CallbackRegistry):
            raise TypeError("callback_registry must be a CallbackRegistry")
        if type(self.max_events_per_tick) is not int or self.max_events_per_tick < 1:
            raise ValueError("max_events_per_tick must be a positive integer")
        run_id = self.run_context.run_id
        if not isinstance(run_id, str) or not run_id.strip():
            raise ValueError("event pump requires a stable logical run identity")
        self._scheduler = PortableMasonEventScheduler(self.callback_registry)
        self._scheduler.bind_run_identity(run_id)

    @property
    def event_scheduler(self) -> PortableMasonEventScheduler:
        """Expose the portable queue API to the run's event-provider assembly."""
        return self._scheduler

    @property
    def completion_status(self) -> str:
        """Expose the queue's active/quiescent lifecycle state."""
        return "active" if self._scheduler.pending_count else "quiescent"

    def step(self, context: SchedulerNeutralProcessContext) -> None:
        if not isinstance(context, SchedulerNeutralProcessContext):
            raise TypeError("event pump requires SchedulerNeutralProcessContext")
        if self._scheduler.now != context.tick:
            raise RuntimeError(
                "event-pump queue clock must equal the fixed-step tick boundary"
            )
        self._scheduler.run_before(
            context.tick + 1, max_events=self.max_events_per_tick
        )

    def export_state(self) -> Mapping[str, object]:
        return {"event_queue": self._scheduler.export_state()}

    def import_state(self, state: Mapping[str, object]) -> None:
        if not isinstance(state, Mapping) or set(state) != {"event_queue"}:
            raise ValueError("event-pump process state fields are invalid")
        self._scheduler.import_state(state["event_queue"])


def build_fixed_step_mason_event_process_provider(
    event_provider: EventProvider,
    callback_registry_factory: CallbackRegistryFactory,
    *,
    max_events_per_tick: int = 100_000,
) -> Callable[[RunContext], Iterable[MasonEventPumpProcess]]:
    """Build a fixed-step provider whose sole process is a portable MASON pump.

    The event provider receives the same queue API as a MASON event provider.
    It may register one-off or recurring portable callbacks; arbitrary Python
    callbacks and native event handles are deliberately unavailable.
    """
    if not callable(event_provider):
        raise TypeError("event_provider must be callable")
    if not callable(callback_registry_factory):
        raise TypeError("callback_registry_factory must be callable")
    if type(max_events_per_tick) is not int or max_events_per_tick < 1:
        raise ValueError("max_events_per_tick must be a positive integer")

    def process_provider(run_context: RunContext) -> Iterable[MasonEventPumpProcess]:
        registry = callback_registry_factory(run_context)
        if not isinstance(registry, CallbackRegistry):
            raise TypeError("callback_registry_factory must return CallbackRegistry")
        process = MasonEventPumpProcess(
            run_context, registry, max_events_per_tick=max_events_per_tick
        )
        event_provider(run_context, process.event_scheduler)
        return (process,)

    return process_provider


def build_fixed_step_mason_event_pump_registration(
    event_provider: EventProvider,
    callback_registry_factory: CallbackRegistryFactory,
    *,
    max_events_per_tick: int = 100_000,
) -> SchedulerRegistration:
    """Build the fixed_step runtime registration for the restricted event pump."""
    from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
        build_fixed_step_registration,
    )

    provider = build_fixed_step_mason_event_process_provider(
        event_provider,
        callback_registry_factory,
        max_events_per_tick=max_events_per_tick,
    )
    return build_fixed_step_registration(provider)
