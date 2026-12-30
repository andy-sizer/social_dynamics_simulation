"""Contract tests for the complete V3 model-history producer binding boundary."""

import pytest

from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    bind_v3_model_history_producers,
    history_aware_v3_provider,
    prepare_v3_model_provider_context,
)
from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryRecorder,
)
from social_dynamics_simulation.core.randomness import RunRandomStreams
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
)
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


def make_producers():
    return V3ModelHistoryProducers(
        groups=GroupRegistry(),
        relationships=RelationshipEpisodeLedger(),
        interactions=SocialInteractionEvidence(),
        observations=ObservationEvidenceLedger(),
        affiliations=AffiliationExperiment(),
    )


def make_context(history=None):
    history = history or RunHistory("integration-run")
    if not history.records:
        history.start_segment("fixed_step", 0)
    return RunContext(
        simulation_state=None,
        rng=RunRandomStreams(123),
        history_recorder=RunHistoryRecorder(history),
        run_id=history.run_id,
    )


def emit_one_record_from_each_producer(producers):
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


def test_complete_v3_producer_inventory_binds_to_one_run_history():
    producers = make_producers()
    history = RunHistory("integration-run")
    context = make_context(history)

    bind_v3_model_history_producers(context, producers)
    emit_one_record_from_each_producer(producers)

    records = history.records
    assert len(records) == 9  # one segment marker plus eight producer records
    assert sum(item.kind == "model_event" for item in records) == 3
    assert sum(item.kind == "observation" for item in records) == 5
    assert {item.tick for item in records[1:]} == {0, 1}


def test_missing_history_recorder_fails_before_any_producer_is_bound():
    producers = make_producers()
    context = RunContext(None, RunRandomStreams(123), None, run_id="no-recorder")

    with pytest.raises(RuntimeError, match="no history recorder"):
        producers.bind_to(context)

    assert all(
        producer._history_recorder is None
        for producer in (
            producers.groups,
            producers.relationships,
            producers.interactions,
            producers.observations,
            producers.affiliations,
        )
    )


def test_bundle_rejects_missing_or_mistyped_producer():
    with pytest.raises(TypeError, match="relationships"):
        V3ModelHistoryProducers(
            groups=GroupRegistry(),
            relationships=None,
            interactions=SocialInteractionEvidence(),
            observations=ObservationEvidenceLedger(),
            affiliations=AffiliationExperiment(),
        )


def test_bundle_rejects_a_ledger_of_the_wrong_producer_type():
    groups = GroupRegistry()
    with pytest.raises(TypeError):
        V3ModelHistoryProducers(
            groups=groups,
            relationships=groups,
            interactions=SocialInteractionEvidence(),
            observations=ObservationEvidenceLedger(),
            affiliations=AffiliationExperiment(),
        )


def test_rebinding_after_restore_uses_same_logical_run_and_appends_continuously():
    producers = make_producers()
    original_history = RunHistory("persistent-run")
    original_history.start_segment("fixed_step", 0)
    first_context = make_context(original_history)
    producers.bind_to(first_context)
    producers.groups.add_individual("a", tick=0)

    restored_history = RunHistory.from_json(original_history.to_json())
    restored_context = make_context(restored_history)
    producers.bind_to(restored_context)
    producers.relationships.start_episode("a", "b", "kinship", 1, "source:2")

    assert restored_history.run_id == "persistent-run"
    assert [record.kind for record in restored_history.records] == [
        "segment_started",
        "model_event",
        "model_event",
    ]
    assert restored_history.records[-1].tick == 1


def test_scheduler_backend_provider_binds_all_producers_before_model_activity():
    class ProviderBackend:
        def __init__(self):
            self.tick = 0
            self.producers = None
            self.emitted = False

        def initialize(self, run_context):
            self.producers = run_context.simulation_state
            bind_v3_model_history_producers(run_context, self.producers)

        def advance_to(self, horizon):
            if not self.emitted:
                emit_one_record_from_each_producer(self.producers)
                self.emitted = True
            self.tick = horizon
            return 1

        @property
        def current_time(self):
            return self.tick

        @property
        def failed(self):
            return False

        @property
        def completion_status(self):
            return "active"

        def close(self):
            pass

    backend = ProviderBackend()
    registry = SchedulerRegistry(default_scheduler_id="provider-test")
    registry.register(
        SchedulerRegistration(
            scheduler_id="provider-test",
            factory=lambda _config: backend,
            description="V3 producer provider integration test",
        ),
        make_default=True,
    )
    runtime = SchedulerRuntime(registry)
    producers = make_producers()
    created = runtime.create_run(RunConfig(rng_seed=456), initial_state=producers)
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.run_id == created.run_id
    assert sum(item.kind == "model_event" for item in history.records) == 3
    assert sum(item.kind == "observation" for item in history.records) == 5
    assert history.records[-1].tick == 1


def test_v3_provider_context_rejects_non_runtime_context():
    with pytest.raises(TypeError, match="RunContext"):
        prepare_v3_model_provider_context(None)


def test_v3_provider_context_rejects_state_without_v3_provider_bundle():
    context = RunContext(
        simulation_state={"not": "a V3 provider state"},
        rng=RunRandomStreams(123),
        history_recorder=RunHistoryRecorder(RunHistory("invalid-provider-state")),
        run_id="invalid-provider-state",
    )
    with pytest.raises(TypeError, match="V3ModelProviderState"):
        prepare_v3_model_provider_context(context)


def test_history_aware_provider_rejects_non_callable_provider():
    with pytest.raises(TypeError, match="provider"):
        history_aware_v3_provider(None)
