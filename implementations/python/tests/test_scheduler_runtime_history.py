"""Runtime integration tests for complete logical-run history."""

# ruff: noqa: I001

import json

import pytest

from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryRecorder,
)
from social_dynamics_simulation.core.history.store import AtomicRunHistoryStore
from social_dynamics_simulation.scheduling.transfer import (
    SchedulerTransferProfile,
    SchedulerTransferProfileRegistry,
    SCHEDULER_IDS,
)
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    RunContext,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
)
from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)


class HistoryBackend:
    def __init__(self):
        self.tick = 0
        self.closed = False

    def initialize(self, context):
        self.context = context

    def advance_to(self, horizon):
        actions = horizon - self.tick
        self.tick = horizon
        return actions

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
        self.closed = True


def make_runtime(tmp_path):
    registry = SchedulerRegistry(default_scheduler_id="history-test")
    registry.register(
        SchedulerRegistration(
            scheduler_id="history-test",
            factory=lambda config: HistoryBackend(),
            description="history test backend",
        ),
        make_default=True,
    )
    store = AtomicRunHistoryStore(tmp_path)
    return SchedulerRuntime(registry, history_store=store), store


def test_runtime_preserves_model_history_and_persists_it_through_stop(tmp_path):
    runtime, store = make_runtime(tmp_path)
    created = runtime.create_run(RunConfig(rng_seed=123))
    runtime.record_model_event(
        created.run_id, "household-founded", {"household_id": "h-1"}
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 4)
    runtime.record_observation(created.run_id, "population", {"individuals": 12})
    stopped = runtime.stop_run(created.run_id)

    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.run_id == created.run_id
    assert history.active_scheduler is None
    assert [record.kind for record in history.records] == [
        "segment_started",
        "model_event",
        "observation",
        "segment_ended",
    ]
    assert history.records[2].tick == 4
    persisted = store.load(created.run_id)
    assert persisted.to_json() == history.to_json()
    assert stopped.state == "stopped"
    assert json.loads(history.to_json())["body"]["records"][-1]["payload"] == {
        "scheduler_id": "history-test",
        "reason": "stopped",
    }


def test_switch_request_is_audited_but_not_performed_without_pair_evidence(tmp_path):
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    source_backend = HistoryBackend()
    target_backend = HistoryBackend()
    registry.register(
        SchedulerRegistration(
            scheduler_id="fixed_step",
            factory=lambda config: source_backend,
            description="fixed-step test backend",
        ),
        make_default=True,
    )
    registry.register(
        SchedulerRegistration(
            scheduler_id="mason_event",
            factory=lambda config: target_backend,
            description="MASON test backend",
        )
    )
    runtime = SchedulerRuntime(registry, history_store=AtomicRunHistoryStore(tmp_path))
    created = runtime.create_run(RunConfig(rng_seed=456))
    runtime.start_run(created.run_id)

    result = runtime.switch_scheduler(created.run_id, "mason_event")

    assert result.outcome == "not_assessed"
    assert result.resulting_scheduler_id == "fixed_step"
    assert result.run_id == created.run_id
    assert source_backend.closed is False
    assert target_backend.closed is False
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.records[-1].kind == "switch_attempt"
    assert history.records[-1].payload["outcome"] == "not_assessed"


def test_switch_to_current_scheduler_is_audited_without_rebuilding_backend(tmp_path):
    runtime, _store = make_runtime(tmp_path)
    created = runtime.create_run(RunConfig(rng_seed=789))
    snapshot_before = runtime.inspect_run(created.run_id)

    result = runtime.switch_scheduler(created.run_id, "history-test")

    assert result.outcome == "already_selected"
    assert result.operation_revision == snapshot_before.revision
    assert runtime.inspect_run(created.run_id) == snapshot_before
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.records[-1].payload["outcome"] == "already_selected"


def test_model_provider_can_record_events_and_observations_through_run_context(
    tmp_path,
):
    class RecordingBackend(HistoryBackend):
        def advance_to(self, horizon):
            self.context.history_recorder.record_model_event(
                horizon, "birth", {"individual_id": "i-7"}
            )
            self.context.history_recorder.record_observation(
                horizon, "household-count", {"count": 4}
            )
            return super().advance_to(horizon)

    backend = RecordingBackend()
    registry = SchedulerRegistry(default_scheduler_id="history-test")
    registry.register(
        SchedulerRegistration(
            scheduler_id="history-test",
            factory=lambda config: backend,
            description="history recorder test backend",
        ),
        make_default=True,
    )
    runtime = SchedulerRuntime(registry, history_store=AtomicRunHistoryStore(tmp_path))
    created = runtime.create_run(RunConfig(rng_seed=321))
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)

    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert [item.kind for item in history.records] == [
        "segment_started",
        "model_event",
        "observation",
    ]
    assert history.records[1].payload["event_type"] == "birth"
    assert history.records[2].payload["observation_type"] == "household-count"
    assert history.records[-1].tick == 2
    store_records = AtomicRunHistoryStore(tmp_path).load(created.run_id)
    assert store_records.to_json() == history.to_json()


def test_runtime_requires_transfer_profile_evidence_to_match_assessment(tmp_path):
    source_backend = HistoryBackend()
    target_backend = HistoryBackend()
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(
        SchedulerRegistration(
            scheduler_id="fixed_step",
            factory=lambda config: source_backend,
            description="fixed-step backend",
            supports_state_export=True,
            supports_state_import=True,
        ),
        make_default=True,
    )
    registry.register(
        SchedulerRegistration(
            scheduler_id="mason_event",
            factory=lambda config: target_backend,
            description="MASON backend",
            supports_state_export=True,
            supports_state_import=True,
        )
    )
    transfer_profiles = SchedulerTransferProfileRegistry()
    transfer_profiles.register(
        SchedulerTransferProfile(
            source_scheduler_id="fixed_step",
            target_scheduler_id="mason_event",
            profile_id="fixed-to-mason-v1",
            source_schema="fixed-state-v1",
            target_schema="mason-state-v1",
            translate_state=lambda state: dict(state),
            evidence_refs=("test:trace-1",),
        )
    )
    runtime = SchedulerRuntime(
        registry,
        history_store=AtomicRunHistoryStore(tmp_path),
        transfer_profiles=transfer_profiles,
    )
    runtime.compatibility_matrix.assess(
        "fixed_step",
        "mason_event",
        "SUPPORTED",
        feature_profile="fixed-to-mason-v1",
        evidence_refs=("test:trace-2",),
    )
    created = runtime.create_run(RunConfig(rng_seed=654))
    runtime.start_run(created.run_id)

    result = runtime.switch_scheduler(created.run_id, "mason_event")

    assert result.outcome == "rejected"
    assert result.resulting_scheduler_id == "fixed_step"
    assert source_backend.closed is False
    assert target_backend.closed is False
    assert "evidence" in result.diagnostic


class PopulationCodec:
    component_id = "population"
    schema_version = "population-v1"

    def encode(self, state):
        return {"value": state}

    def decode(self, payload):
        return payload["value"]


class TransferBackend:
    def __init__(
        self,
        mutate_model=False,
        fail_close=False,
        fail_initialize=False,
        fail_import=False,
        consume_rng=False,
        record_history=False,
        bind_group_history=False,
    ):
        self.tick = 0
        self.closed = False
        self.mutate_model = mutate_model
        self.fail_close = fail_close
        self.fail_initialize = fail_initialize
        self.fail_import = fail_import
        self.consume_rng = consume_rng
        self.record_history = record_history
        self.bind_group_history = bind_group_history

    def initialize(self, context):
        self.context = context
        if self.bind_group_history:
            self.groups = GroupRegistry()
            context.bind_history_to(self.groups)
        if self.fail_initialize:
            raise RuntimeError("injected target initialize failure")
        if self.mutate_model:
            self.context.simulation_state["population"] += 1
        if self.consume_rng:
            self.context.rng.stream("target-initialize").next_uint64()
        if self.record_history:
            self.context.history_recorder.record_model_event(
                1, "target-initialize", {"temporary": True}
            )

    def advance_to(self, horizon):
        self.tick = horizon
        return 1

    def export_state(self):
        return {"tick": self.tick, "pending": []}

    def import_state(self, state):
        if self.fail_import:
            raise RuntimeError("injected target import failure")
        self.tick = state["tick"]
        self.imported_state = dict(state)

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
        self.closed = True
        if self.fail_close:
            raise RuntimeError("injected source close failure")


def make_transfer_runtime(
    target_mutates_model=False,
    source_close_fails=False,
    target_factory_fails=False,
    history_store=None,
    target_init_fails=False,
    target_import_fails=False,
    target_consumes_rng=False,
    target_records_history=False,
    bind_group_history=False,
):
    source_instances = []
    target_instances = []

    def source_factory(config):
        backend = TransferBackend(
            fail_close=source_close_fails,
            bind_group_history=bind_group_history,
        )
        source_instances.append(backend)
        return backend

    def target_factory(config):
        if target_factory_fails:
            raise RuntimeError("injected target factory failure")
        backend = TransferBackend(
            mutate_model=target_mutates_model,
            fail_initialize=target_init_fails,
            fail_import=target_import_fails,
            consume_rng=target_consumes_rng,
            record_history=target_records_history,
            bind_group_history=bind_group_history,
        )
        target_instances.append(backend)
        return backend

    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(
        SchedulerRegistration(
            scheduler_id="fixed_step",
            factory=source_factory,
            description="source transfer backend",
            supports_state_export=True,
            supports_state_import=True,
        ),
        make_default=True,
    )
    registry.register(
        SchedulerRegistration(
            scheduler_id="mason_event",
            factory=target_factory,
            description="target transfer backend",
            supports_state_export=True,
            supports_state_import=True,
        )
    )
    evidence = ("test:fixed-to-mason:exact-continuation",)
    profiles = SchedulerTransferProfileRegistry()
    profiles.register(
        SchedulerTransferProfile(
            source_scheduler_id="fixed_step",
            target_scheduler_id="mason_event",
            profile_id="fixed-to-mason-v1",
            source_schema="fixed-state-v1",
            target_schema="mason-state-v1",
            translate_state=lambda state: dict(state),
            evidence_refs=evidence,
        )
    )
    runtime = SchedulerRuntime(
        registry, transfer_profiles=profiles, history_store=history_store
    )
    runtime.compatibility_matrix.assess(
        "fixed_step",
        "mason_event",
        "SUPPORTED",
        feature_profile="fixed-to-mason-v1",
        evidence_refs=evidence,
    )
    return runtime, source_instances, target_instances


def export_population(model):
    return {"population": model["population"]}


def clone_population(decoded):
    return {"population": decoded["population"]}


def test_two_phase_switch_preserves_run_history_model_rng_and_checkpoint_restore(
    tmp_path,
):
    store = AtomicRunHistoryStore(tmp_path)
    runtime, source_instances, target_instances = make_transfer_runtime(
        history_store=store
    )
    model = {"population": 4}
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=654), initial_state=model
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)
    rng_before = runtime._record(created.run_id).context.rng.to_snapshot_json()

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )

    assert result.outcome == "switched", result.diagnostic
    assert result.resulting_scheduler_id == "mason_event"
    assert source_instances[0].closed is True
    assert target_instances[0].closed is False
    assert target_instances[0].context.simulation_state == model
    assert target_instances[0].context.simulation_state is not model
    assert target_instances[0].context.rng.to_snapshot_json() == rng_before
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.active_scheduler == "mason_event"
    assert [item.kind for item in history.records] == [
        "segment_started",
        "switch_attempt",
        "segment_ended",
        "segment_started",
    ]
    assert history.records[1].payload["outcome"] == "switched"
    assert store.load(created.run_id).to_json() == history.to_json()

    codecs = StateCodecRegistry([PopulationCodec()])
    checkpoint = runtime.checkpoint_run(
        created.run_id,
        state_codecs=codecs,
        model_components={"population": 4},
    )
    assert checkpoint.run_history_json == history.to_json()

    restored_runtime, _sources, _targets = make_transfer_runtime()
    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=RunConfig(scheduler_id="mason_event", rng_seed=654),
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_factory=clone_population,
    )
    assert restored.scheduler_id == "mason_event"
    restored_history = RunHistory.from_json(
        restored_runtime.run_history_json(created.run_id)
    )
    assert restored_history.to_json() == history.to_json()
    assert restored_history.records[0].payload["scheduler_id"] == "fixed_step"


def test_two_phase_switch_rolls_back_when_target_initialization_changes_model():
    runtime, source_instances, target_instances = make_transfer_runtime(
        target_mutates_model=True
    )
    model = {"population": 8}
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=987), initial_state=model
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 3)
    source_rng_before = runtime._record(created.run_id).context.rng.to_snapshot_json()

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )

    assert result.outcome == "failed"
    assert result.resulting_scheduler_id == "fixed_step"
    assert model == {"population": 8}
    assert source_instances[0].closed is False
    assert target_instances[0].closed is True
    assert (
        runtime._record(created.run_id).context.rng.to_snapshot_json()
        == source_rng_before
    )
    assert runtime.inspect_run(created.run_id).state == "running"
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.active_scheduler == "fixed_step"
    assert history.records[-1].payload["outcome"] == "failed"


def test_all_twenty_unassessed_production_pairs_are_rejected_without_target_creation():
    for source_id in SCHEDULER_IDS:
        source_backend = HistoryBackend()
        target_factory_calls = []
        registry = SchedulerRegistry(default_scheduler_id=source_id)
        for scheduler_id in SCHEDULER_IDS:
            if scheduler_id == source_id:

                def factory(config, backend=source_backend):
                    return backend

            else:

                def factory(config, target=scheduler_id):
                    target_factory_calls.append(target)
                    return HistoryBackend()

            registry.register(
                SchedulerRegistration(
                    scheduler_id=scheduler_id,
                    factory=factory,
                    description=f"test adapter for {scheduler_id}",
                ),
                make_default=scheduler_id == source_id,
            )
        runtime = SchedulerRuntime(registry)
        created = runtime.create_run(RunConfig(scheduler_id=source_id, rng_seed=111))
        runtime.start_run(created.run_id)

        for target_id in SCHEDULER_IDS:
            if target_id == source_id:
                continue
            result = runtime.switch_scheduler(created.run_id, target_id)
            assert result.outcome == "not_assessed"
            assert result.resulting_scheduler_id == source_id
            assert source_backend.closed is False
            assert target_factory_calls == []

        history = RunHistory.from_json(runtime.run_history_json(created.run_id))
        assert history.active_scheduler == source_id
        assert sum(item.kind == "switch_attempt" for item in history.records) == 4


def test_source_cleanup_failure_after_commit_is_explicit_and_terminal():
    runtime, source_instances, target_instances = make_transfer_runtime(
        source_close_fails=True
    )
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=753),
        initial_state={"population": 6},
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )

    assert result.outcome == "switched_cleanup_failed"
    assert result.resulting_scheduler_id == "mason_event"
    assert result.reason_code == "CLEANUP_FAILED"
    assert runtime.inspect_run(created.run_id).state == "failed"
    assert source_instances[0].closed is True
    assert target_instances[0].closed is True
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.active_scheduler is None
    assert history.records[-1].payload["reason"] == "switch_cleanup_failed"


def test_target_factory_failure_leaves_source_run_and_history_intact():
    runtime, source_instances, target_instances = make_transfer_runtime(
        target_factory_fails=True
    )
    model = {"population": 10}
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=159), initial_state=model
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )

    assert result.outcome == "failed"
    assert result.resulting_scheduler_id == "fixed_step"
    assert model == {"population": 10}
    assert source_instances[0].closed is False
    assert target_instances == []
    assert runtime.inspect_run(created.run_id).state == "running"
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.active_scheduler == "fixed_step"
    assert history.records[-1].payload["outcome"] == "failed"


@pytest.mark.parametrize(
    "failure_mode",
    [
        "target_init_fails",
        "target_import_fails",
        "target_consumes_rng",
        "target_records_history",
    ],
)
def test_target_preparation_failures_roll_back_without_touching_source(
    failure_mode,
):
    runtime, source_instances, target_instances = make_transfer_runtime(
        **{failure_mode: True}
    )
    model = {"population": 11}
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=852), initial_state=model
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)
    source_rng_before = runtime._record(created.run_id).context.rng.to_snapshot_json()

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )

    assert result.outcome == "failed"
    assert result.resulting_scheduler_id == "fixed_step"
    assert model == {"population": 11}
    assert source_instances[0].closed is False
    assert target_instances[0].closed is True
    assert (
        runtime._record(created.run_id).context.rng.to_snapshot_json()
        == source_rng_before
    )
    assert runtime.inspect_run(created.run_id).state == "running"
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    assert history.active_scheduler == "fixed_step"
    assert history.records[-1].payload["outcome"] == "failed"


def test_run_context_binds_model_event_and_observation_producers():
    history = RunHistory("producer-binding")
    history.start_segment("fixed_step", 0)
    context = RunContext({}, object(), RunHistoryRecorder(history))
    groups = GroupRegistry()
    interactions = SocialInteractionEvidence()
    affiliations = AffiliationExperiment()

    context.bind_history_to(groups, interactions, affiliations)
    groups.create_group("g1", 1)
    interactions.record_window("a", "b", 1, complete=True)
    affiliations.record_opportunity("a", "b", 1)
    affiliations.record_association("a", "b", 1, associated=True)

    assert [item.kind for item in history.records] == [
        "segment_started",
        "model_event",
        "observation",
        "observation",
        "observation",
    ]


def test_run_context_rejects_history_binding_without_a_recorder():
    context = RunContext({}, object())

    with pytest.raises(RuntimeError, match="no history recorder"):
        context.bind_history_to(GroupRegistry())


def test_run_context_validates_all_producers_before_binding_any():
    history = RunHistory("producer-binding-validation")
    history.start_segment("fixed_step", 0)
    context = RunContext({}, object(), RunHistoryRecorder(history))
    groups = GroupRegistry()

    with pytest.raises(TypeError, match="bind_history_recorder"):
        context.bind_history_to(groups, object())

    groups.create_group("g1", 1)
    assert [item.kind for item in history.records] == ["segment_started"]


def test_model_history_producers_remain_connected_across_scheduler_switch():
    runtime, source_instances, target_instances = make_transfer_runtime(
        bind_group_history=True
    )
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=971),
        initial_state={"population": 3},
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 1)
    source_instances[0].groups.add_individual("i-1", tick=1)
    source_instances[0].groups.create_group("g-before", 1)

    result = runtime.switch_scheduler(
        created.run_id,
        "mason_event",
        state_codecs=StateCodecRegistry([PopulationCodec()]),
        model_state_exporter=export_population,
        model_state_factory=clone_population,
    )
    assert result.outcome == "switched", result.diagnostic

    target_instances[0].groups.create_group("g-after", 2)
    history = RunHistory.from_json(runtime.run_history_json(created.run_id))
    model_events = [item for item in history.records if item.kind == "model_event"]
    assert [item.payload["event_type"] for item in model_events] == [
        "INDIVIDUAL_ADDED",
        "GROUP_CREATED",
        "GROUP_CREATED",
    ]
    assert model_events[0].payload["data"]["individual_id"] == "i-1"
    assert [item.payload["data"]["group_id"] for item in model_events[1:]] == [
        "g-before",
        "g-after",
    ]
    assert source_instances[0].closed is True
    assert target_instances[0].closed is False
