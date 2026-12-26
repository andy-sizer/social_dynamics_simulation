"""Runtime integration tests for complete logical-run history."""

# ruff: noqa: I001

import json

from run_history import RunHistory
from run_history_store import AtomicRunHistoryStore
from scheduler_transfer import (
    SchedulerTransferProfile,
    SchedulerTransferProfileRegistry,
)
from scheduler_runtime import (
    RunConfig,
    SchedulerRegistration,
    SchedulerRegistry,
    SchedulerRuntime,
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
    runtime = SchedulerRuntime(
        registry, history_store=AtomicRunHistoryStore(tmp_path)
    )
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
