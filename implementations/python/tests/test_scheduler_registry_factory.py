"""Contract tests for the unified V3 scheduler registry factory."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.scheduling.runtime import RunConfig, SchedulerRuntime
from social_dynamics_simulation.core.history.records import RunHistory
from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)
from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
)
from social_dynamics_simulation.application.scheduler_registry import (
    build_v3_model_scheduler_registry,
    SUPPORTED_SCHEDULER_IDS,
    build_v3_scheduler_registry,
)


def make_registry(default_scheduler_id="fixed_step"):
    return build_v3_scheduler_registry(
        fixed_step_process_provider=lambda state: (),
        mason_event_provider=lambda state, scheduler: None,
        simpy_process_provider=lambda state, environment: None,
        mesa_process_provider=lambda state, scheduler: None,
        engine_hybrid_process_provider=lambda state, engine: None,
        default_scheduler_id=default_scheduler_id,
    )


def test_registry_discovers_all_five_supported_schedulers():
    registry = make_registry()
    available = tuple(item.scheduler_id for item in registry.available_schedulers())
    assert available == SUPPORTED_SCHEDULER_IDS


def test_fixed_step_is_the_default_and_any_registered_scheduler_is_selectable():
    runtime = SchedulerRuntime(make_registry())
    default_run = runtime.create_run(RunConfig(rng_seed=1234))
    assert default_run.scheduler_id == "fixed_step"
    assert default_run.state == "created"

    runs = [
        runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
        for scheduler_id in SUPPORTED_SCHEDULER_IDS
    ]
    assert tuple(run.scheduler_id for run in runs) == SUPPORTED_SCHEDULER_IDS
    assert len({run.run_id for run in runs}) == len(SUPPORTED_SCHEDULER_IDS)


def test_each_selected_scheduler_run_gets_a_separate_backend_instance():
    runtime = SchedulerRuntime(make_registry())
    runs = [
        runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
        for scheduler_id in SUPPORTED_SCHEDULER_IDS
    ]
    assert len({run.run_id for run in runs}) == len(runs)
    assert all(not hasattr(run, "scheduler") for run in runs)


def test_application_can_choose_a_different_default_scheduler():
    runtime = SchedulerRuntime(make_registry(default_scheduler_id="engine_hybrid"))
    run = runtime.create_run(RunConfig(rng_seed=1234))
    assert run.scheduler_id == "engine_hybrid"


def test_unknown_default_scheduler_is_rejected():
    with pytest.raises(ValueError, match="default_scheduler_id"):
        make_registry(default_scheduler_id="unknown")


@pytest.mark.parametrize(
    ("provider_name", "provider"),
    [
        ("fixed_step_process_provider", None),
        ("mason_event_provider", None),
        ("simpy_process_provider", None),
        ("mesa_process_provider", None),
        ("engine_hybrid_process_provider", None),
    ],
)
def test_non_callable_providers_are_rejected(provider_name, provider):
    providers = {
        "fixed_step_process_provider": lambda state: (),
        "mason_event_provider": lambda state, scheduler: None,
        "simpy_process_provider": lambda state, environment: None,
        "mesa_process_provider": lambda state, scheduler: None,
        "engine_hybrid_process_provider": lambda state, engine: None,
    }
    providers[provider_name] = provider
    with pytest.raises(TypeError, match=provider_name):
        build_v3_scheduler_registry(**providers)


@pytest.mark.parametrize("scheduler_id", SUPPORTED_SCHEDULER_IDS)
def test_all_five_adapters_obey_runtime_lifecycle_and_exclusive_horizon(scheduler_id):
    runtime = SchedulerRuntime(make_registry())
    run = runtime.create_run(RunConfig(scheduler_id, rng_seed=1234))
    assert run.state == "created"
    assert run.tick == 0
    assert runtime.start_run(run.run_id).state == "running"
    result = runtime.advance_run(run.run_id, 2)
    assert result.requested_target_tick == 2
    assert result.resulting_tick == 2
    assert result.outcome == "quiescent"
    stopped = runtime.stop_run(run.run_id)
    assert stopped.state == "stopped"
    assert stopped.tick == 2


@pytest.mark.parametrize("scheduler_id", SUPPORTED_SCHEDULER_IDS)
def test_all_five_adapters_support_idempotent_close_and_reject_reuse(scheduler_id):
    registry = make_registry()
    backend_config = RunConfig(scheduler_id, rng_seed=1234)
    _, backend = registry.create_backend(backend_config)
    backend.initialize(None)
    backend.close()
    backend.close()
    with pytest.raises(RuntimeError, match="closed"):
        backend.initialize(None)


def test_all_five_scheduler_adapters_receive_same_run_owned_rng_stream():
    observed = {}

    def capture(name):
        def provider(run_context, scheduler):
            observed[name] = run_context.rng.stream("scheduler_parity", 5).next_uint64()

        return provider

    def fixed_provider(run_context):
        observed["fixed_step"] = run_context.rng.stream(
            "scheduler_parity", 5
        ).next_uint64()
        return ()

    registry = build_v3_scheduler_registry(
        fixed_step_process_provider=fixed_provider,
        mason_event_provider=capture("mason_event"),
        simpy_process_provider=capture("simpy_process"),
        mesa_process_provider=capture("mesa_hybrid_abm"),
        engine_hybrid_process_provider=capture("engine_hybrid"),
    )
    runtime = SchedulerRuntime(registry)

    for scheduler_id in SUPPORTED_SCHEDULER_IDS:
        runtime.create_run(RunConfig(scheduler_id, rng_seed=987654321))

    assert tuple(observed) == SUPPORTED_SCHEDULER_IDS
    assert len(set(observed.values())) == 1


def make_v3_provider_state(application_state=None):
    producers = V3ModelHistoryProducers(
        groups=GroupRegistry(),
        relationships=RelationshipEpisodeLedger(),
        interactions=SocialInteractionEvidence(),
        observations=ObservationEvidenceLedger(),
        affiliations=AffiliationExperiment(),
    )
    return V3ModelProviderState(application_state, producers)


def emit_v3_provider_records(producers):
    producers.groups.add_individual("a", tick=0)
    producers.groups.create_group("g", 0)
    producers.relationships.start_episode("a", "b", "kinship", 0, "source:1")
    producers.interactions.record_window("a", "b", 0, complete=True)
    producers.interactions.record_interaction("a", "b", 0, "care")
    producers.affiliations.record_opportunity("a", "b", 0)
    producers.affiliations.record_association("a", "b", 0, True)
    producers.observations.record(
        "a",
        "b",
        "trust",
        "present",
        "observer-1",
        "interview",
        "protocol-1",
        0,
        1,
        "field-note:1",
    )


@pytest.mark.parametrize("scheduler_id", SUPPORTED_SCHEDULER_IDS)
def test_v3_model_registry_binds_all_producers_before_each_scheduler_provider(
    scheduler_id,
):
    application_state = {"model_marker": "application-state"}
    observed = []

    def fixed_provider(context):
        observed.append(("fixed_step", context.simulation_state))
        return ()

    def provider(name):
        def register(context, _scheduler):
            observed.append((name, context.simulation_state))

        return register

    registry = build_v3_model_scheduler_registry(
        fixed_step_process_provider=fixed_provider,
        mason_event_provider=provider("mason_event"),
        simpy_process_provider=provider("simpy_process"),
        mesa_process_provider=provider("mesa_hybrid_abm"),
        engine_hybrid_process_provider=provider("engine_hybrid"),
    )
    runtime = SchedulerRuntime(registry)
    state = make_v3_provider_state(application_state)
    created = runtime.create_run(
        RunConfig(scheduler_id, rng_seed=987), initial_state=state
    )

    assert observed == [(scheduler_id, application_state)]
    record = runtime._record(created.run_id)
    assert record.context.simulation_state is state
    assert all(
        producer._history_recorder is record.context.history_recorder
        for producer in (
            state.history_producers.groups,
            state.history_producers.relationships,
            state.history_producers.interactions,
            state.history_producers.observations,
            state.history_producers.affiliations,
        )
    )

    emit_v3_provider_records(state.history_producers)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.run_id == created.run_id
    assert sum(item.kind == "model_event" for item in history.records) == 3
    assert sum(item.kind == "observation" for item in history.records) == 5


def test_v3_model_provider_state_rejects_an_incomplete_producer_bundle():
    with pytest.raises(TypeError, match="history_producers"):
        V3ModelProviderState(None, None)
