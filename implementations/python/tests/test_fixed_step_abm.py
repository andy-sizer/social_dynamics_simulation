from dataclasses import dataclass

import pytest

from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepContext,
)


@dataclass
class RecordingProcess:
    name: str
    stage: int
    calls: list[tuple[str, int]]
    state_schema_version: str = "recording-process-v1"

    def step(self, context: StepContext) -> None:
        self.calls.append((self.name, context.tick))

    def export_state(self):
        return {}

    def import_state(self, state):
        if state != {}:
            raise ValueError("recording process state must be empty")


def test_processes_run_once_per_tick_in_stage_then_registration_order():
    calls: list[tuple[str, int]] = []
    scheduler = FixedStepABM()
    scheduler.register(RecordingProcess("late", 2, calls))
    scheduler.register(RecordingProcess("early-a", 1, calls))
    scheduler.register(RecordingProcess("early-b", 1, calls))

    scheduler.run(2)

    assert calls == [
        ("early-a", 0),
        ("early-b", 0),
        ("late", 0),
        ("early-a", 1),
        ("early-b", 1),
        ("late", 1),
    ]
    assert scheduler.tick == 2
    assert scheduler.process_names == ("early-a", "early-b", "late")


def test_run_can_continue_without_resetting_global_tick():
    calls: list[tuple[str, int]] = []
    scheduler = FixedStepABM()
    scheduler.register(RecordingProcess("process", 0, calls))

    scheduler.run(2)
    scheduler.run(1)

    assert calls == [("process", 0), ("process", 1), ("process", 2)]
    assert scheduler.tick == 3


@pytest.mark.parametrize("steps", [-1, True, 1.5, "2", None])
def test_invalid_step_counts_are_rejected(steps):
    with pytest.raises(ValueError, match="non-negative integer"):
        FixedStepABM().run(steps)


def test_zero_steps_does_not_invoke_processes_and_closes_registration():
    scheduler = FixedStepABM()
    calls: list[tuple[str, int]] = []
    scheduler.register(RecordingProcess("process", 0, calls))

    scheduler.run(0)

    assert calls == []
    assert scheduler.tick == 0
    with pytest.raises(RuntimeError, match="registration is closed"):
        scheduler.register(RecordingProcess("another", 0, calls))


def test_duplicate_names_are_rejected():
    scheduler = FixedStepABM()
    calls: list[tuple[str, int]] = []
    scheduler.register(RecordingProcess("same", 0, calls))

    with pytest.raises(ValueError, match="duplicate process name"):
        scheduler.register(RecordingProcess("same", 1, calls))


def test_invalid_process_contract_is_rejected():
    scheduler = FixedStepABM()

    with pytest.raises(ValueError, match="non-empty string"):
        scheduler.register(RecordingProcess(" ", 0, []))
    with pytest.raises(ValueError, match="stage must be an integer"):
        scheduler.register(RecordingProcess("bad-stage", True, []))


def test_registration_after_execution_starts_is_rejected():
    scheduler = FixedStepABM()
    scheduler.run(1)

    with pytest.raises(RuntimeError, match="registration is closed"):
        scheduler.register(RecordingProcess("late", 0, []))


def test_process_failure_marks_scheduler_failed_and_prevents_replay():
    class FailingProcess:
        name = "failure"
        stage = 0
        state_schema_version = "failing-process-v1"

        def step(self, context: StepContext) -> None:
            raise LookupError("process failed")

        def export_state(self):
            return {}

        def import_state(self, state):
            if state != {}:
                raise ValueError("failing process state must be empty")

    scheduler = FixedStepABM()
    scheduler.register(FailingProcess())

    with pytest.raises(LookupError, match="process failed"):
        scheduler.run(1)

    assert scheduler.failed is True
    assert scheduler.tick == 0
    with pytest.raises(RuntimeError, match="after a process failure"):
        scheduler.run(1)


def test_export_requires_explicit_process_state_contract():
    class ProcessWithoutCodec:
        name = "no-codec"
        stage = 0
        state_schema_version = "no-codec-v1"

        def step(self, context):
            return None

    scheduler = FixedStepABM()
    scheduler.register(ProcessWithoutCodec())
    scheduler.run(1)

    with pytest.raises(RuntimeError, match="lacks explicit state export/import"):
        scheduler.export_state()


def test_export_import_roundtrip_preserves_process_owned_state():
    class StatefulProcess:
        name = "stateful"
        stage = 0
        state_schema_version = "stateful-v1"

        def __init__(self):
            self.calls = 0

        def step(self, context):
            self.calls += 1

        def export_state(self):
            return {"calls": self.calls}

        def import_state(self, state):
            self.calls = state["calls"]

    first_process = StatefulProcess()
    first = FixedStepABM()
    first.register(first_process)
    first.run(3)
    saved = first.export_state()

    restored_process = StatefulProcess()
    restored = FixedStepABM()
    restored.register(restored_process)
    restored.import_state(saved)
    restored.run(2)

    assert restored.tick == 5
    assert restored_process.calls == 5


def test_import_rejects_boolean_process_registration_order():
    process = RecordingProcess("process", 0, [])
    scheduler = FixedStepABM()
    scheduler.register(process)
    scheduler.run(1)
    saved = scheduler.export_state()
    saved["processes"][0]["registration_order"] = False

    restored = FixedStepABM()
    restored.register(RecordingProcess("process", 0, []))
    with pytest.raises(ValueError, match="identity/order"):
        restored.import_state(saved)


def test_import_rejects_process_state_schema_mismatch():
    first = FixedStepABM()
    first.register(RecordingProcess("process", 0, []))
    first.run(1)
    saved = first.export_state()
    saved["processes"][0]["state_schema_version"] = "future-v2"

    restored = FixedStepABM()
    restored.register(RecordingProcess("process", 0, []))
    with pytest.raises(ValueError, match="identity/order"):
        restored.import_state(saved)


def test_import_validates_all_process_records_before_mutating_any_process():
    class StatefulProcess:
        def __init__(self, name):
            self.name = name
            self.stage = 0
            self.state_schema_version = "stateful-process-v1"
            self.calls = 0

        def step(self, context):
            self.calls += 1

        def export_state(self):
            return {"calls": self.calls}

        def import_state(self, state):
            self.calls = state["calls"]

    source_first = StatefulProcess("first")
    source_second = StatefulProcess("second")
    source = FixedStepABM()
    source.register(source_first)
    source.register(source_second)
    source.run(3)
    saved = source.export_state()
    saved["processes"][1]["state_schema_version"] = "incompatible-v2"

    restored_first = StatefulProcess("first")
    restored_second = StatefulProcess("second")
    restored = FixedStepABM()
    restored.register(restored_first)
    restored.register(restored_second)

    with pytest.raises(ValueError, match="identity/order"):
        restored.import_state(saved)

    assert restored_first.calls == 0
    assert restored_second.calls == 0
    assert restored.tick == 0
    assert restored._started is False


def test_export_rejects_non_string_process_state_object_keys():
    class InvalidKeyProcess:
        name = "invalid-key"
        stage = 0
        state_schema_version = "invalid-key-v1"

        def step(self, context):
            return None

        def export_state(self):
            return {"nested": {1: "integer key"}}

        def import_state(self, state):
            return None

    scheduler = FixedStepABM()
    scheduler.register(InvalidKeyProcess())
    scheduler.run(1)

    with pytest.raises(ValueError, match="object key.*must be a string"):
        scheduler.export_state()


def test_import_rejects_non_string_process_state_object_keys():
    class StatefulProcess:
        name = "stateful"
        stage = 0
        state_schema_version = "stateful-v1"

        def __init__(self):
            self.calls = 0

        def step(self, context):
            self.calls += 1

        def export_state(self):
            return {"calls": self.calls}

        def import_state(self, state):
            self.calls = state["calls"]

    source = FixedStepABM()
    source.register(StatefulProcess())
    source.run(1)
    saved = source.export_state()
    saved["processes"][0]["state"] = {"nested": {1: "integer key"}}

    restored_process = StatefulProcess()
    restored = FixedStepABM()
    restored.register(restored_process)

    with pytest.raises(ValueError, match="object key.*must be a string"):
        restored.import_state(saved)

    assert restored_process.calls == 0
    assert restored.tick == 0
    assert restored._started is False


def test_completion_status_aggregates_process_lifecycle_conservatively():
    class QuiescentProcess(RecordingProcess):
        @property
        def completion_status(self):
            return "quiescent"

    class CompletedProcess(RecordingProcess):
        @property
        def completion_status(self):
            return "completed"

    mixed = FixedStepABM()
    mixed.register(QuiescentProcess("quiescent", 0, []))
    mixed.register(CompletedProcess("completed", 1, []))
    assert mixed.completion_status == "quiescent"

    completed = FixedStepABM()
    completed.register(CompletedProcess("completed-a", 0, []))
    completed.register(CompletedProcess("completed-b", 1, []))
    assert completed.completion_status == "completed"

    legacy = FixedStepABM()
    legacy.register(RecordingProcess("legacy", 0, []))
    assert legacy.completion_status == "active"
