"""Contract tests for runtime scheduler registration and run creation."""

import pytest

from scheduler_runtime import (
    RunConfig,
    SchedulerBackend,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
)


class FakeBackend:
    def __init__(self, label):
        self.label = label
        self.initialized_with = None
        self.horizons = []

    def initialize(self, simulation_state):
        self.initialized_with = simulation_state

    def advance_to(self, horizon):
        self.horizons.append(horizon)


def registration(scheduler_id, *, make_backend=None, capabilities=()):
    factory = make_backend or (lambda config: FakeBackend(scheduler_id))
    return SchedulerRegistration(
        scheduler_id=scheduler_id,
        factory=factory,
        description=f"{scheduler_id} test backend",
        capabilities=frozenset(capabilities),
    )


def test_registry_registers_and_discovers_executable_schedulers():
    registry = SchedulerRegistry()
    registry.register(registration("alpha"), make_default=True)
    registry.register(registration("beta", capabilities=("irregular-events",)))
    discovered = registry.available_schedulers()
    assert [item.scheduler_id for item in discovered] == ["alpha", "beta"]
    assert discovered[0].is_default
    assert not discovered[1].is_default
    assert discovered[1].capabilities == frozenset({"irregular-events"})


def test_duplicate_registration_is_rejected():
    registry = SchedulerRegistry()
    registry.register(registration("alpha"))
    with pytest.raises(ValueError, match="already registered"):
        registry.register(registration("alpha"))


def test_default_can_be_changed_only_to_registered_scheduler():
    registry = SchedulerRegistry()
    registry.register(registration("alpha"), make_default=True)
    registry.register(registration("beta"))
    registry.set_default("beta")
    assert registry.default_scheduler_id == "beta"
    with pytest.raises(KeyError, match="unknown scheduler"):
        registry.set_default("missing")


def test_run_uses_explicit_scheduler_selection():
    registry = SchedulerRegistry(default_scheduler_id="alpha")
    registry.register(registration("alpha"))
    registry.register(registration("beta"))
    state = {"tick": 0}
    run = SchedulerRuntime(registry).create_run(
        RunConfig(scheduler_id="beta"), initial_state=state
    )
    assert run.scheduler_id == "beta"
    assert run.config.scheduler_id == "beta"
    assert run.scheduler.label == "beta"
    assert run.scheduler.initialized_with is state


def test_run_uses_default_when_scheduler_is_not_selected():
    registry = SchedulerRegistry(default_scheduler_id="beta")
    registry.register(registration("alpha"))
    registry.register(registration("beta"))
    run = SchedulerRuntime(registry).create_run(initial_state={"tick": 0})
    assert run.scheduler_id == "beta"
    assert run.config.scheduler_id == "beta"


def test_missing_default_and_missing_selection_is_an_error():
    runtime = SchedulerRuntime(SchedulerRegistry())
    with pytest.raises(RuntimeError, match="no scheduler selected"):
        runtime.create_run()


def test_unknown_scheduler_selection_is_an_error():
    registry = SchedulerRegistry()
    registry.register(registration("alpha"))
    with pytest.raises(KeyError, match="unknown scheduler"):
        SchedulerRuntime(registry).create_run(RunConfig("missing"))


def test_each_run_receives_an_independent_backend_instance():
    registry = SchedulerRegistry(default_scheduler_id="alpha")
    registry.register(registration("alpha"))
    runtime = SchedulerRuntime(registry)
    first = runtime.create_run(initial_state={"run": 1})
    second = runtime.create_run(initial_state={"run": 2})
    assert first.run_id != second.run_id
    assert first.scheduler is not second.scheduler
    assert first.simulation_state is not second.simulation_state
    assert len(runtime.active_runs()) == 2


def test_run_options_are_passed_to_factory_and_are_read_only():
    captured = {}

    def factory(config):
        captured.update(config.options)
        return FakeBackend("configured")

    registry = SchedulerRegistry(default_scheduler_id="configured")
    registry.register(registration("configured", make_backend=factory))
    options = {"step_size": 2}
    run = SchedulerRuntime(registry).create_run(
        RunConfig(options=options), initial_state={}
    )
    assert captured == {"step_size": 2}
    options["step_size"] = 99
    assert run.config.options["step_size"] == 2
    with pytest.raises(TypeError):
        run.config.options["step_size"] = 3


def test_factory_must_return_a_scheduler_backend():
    registry = SchedulerRegistry()
    registry.register(
        registration("invalid", make_backend=lambda config: object()),
        make_default=True,
    )
    with pytest.raises(TypeError, match="SchedulerBackend"):
        SchedulerRuntime(registry).create_run()


def test_backend_protocol_is_runtime_checkable():
    assert isinstance(FakeBackend("valid"), SchedulerBackend)


def test_runtime_can_retrieve_runs_and_rejects_unknown_ids():
    registry = SchedulerRegistry(default_scheduler_id="alpha")
    registry.register(registration("alpha"))
    runtime = SchedulerRuntime(registry)
    run = runtime.create_run()
    assert runtime.get_run(run.run_id) is run
    with pytest.raises(KeyError, match="unknown run"):
        runtime.get_run("missing")


def test_backend_factory_receives_resolved_run_configuration():
    seen = []

    def factory(config):
        seen.append(config.scheduler_id)
        return FakeBackend("alpha")

    registry = SchedulerRegistry(default_scheduler_id="alpha")
    registry.register(registration("alpha", make_backend=factory))
    run = SchedulerRuntime(registry).create_run()
    assert seen == ["alpha"]
    assert run.config.scheduler_id == "alpha"


def test_state_transfer_capabilities_are_discoverable_but_not_assumed():
    registry = SchedulerRegistry()
    registry.register(
        SchedulerRegistration(
            scheduler_id="alpha",
            factory=lambda config: FakeBackend("alpha"),
            description="No state transfer yet",
        ),
        make_default=True,
    )
    info = registry.available_schedulers()[0]
    assert not info.supports_state_export
    assert not info.supports_state_import
