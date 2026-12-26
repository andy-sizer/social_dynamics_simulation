"""Runtime integration tests for complete logical-run history."""

import json

from run_history import RunHistory
from run_history_store import AtomicRunHistoryStore
from scheduler_runtime import (
    RunConfig,
    SchedulerBackend,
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
    runtime.record_observation(
        created.run_id, "population", {"individuals": 12}
    )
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
