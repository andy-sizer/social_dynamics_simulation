# ruff: noqa: I001

"""Compatibility checks for canonical and legacy observation imports."""

from observation_history import ObservationHistory
from social_dynamics_simulation.core.observability import (
    EventObservation,
    ProcessObservation,
)
from ui_observation_contracts import (
    EventObservation as LegacyEventObservation,
    ProcessObservation as LegacyProcessObservation,
)


def test_ui_contract_reexports_the_canonical_observation_types():
    assert LegacyEventObservation is EventObservation
    assert LegacyProcessObservation is ProcessObservation


def test_canonical_event_and_process_records_roundtrip_through_history():
    event = EventObservation(
        "sds-event-observation-v1",
        "event-1",
        "run-1",
        2,
        "storm_changed",
        "Storm changed",
        "storm_model",
        "storm-v1",
        "{}",
    )
    process = ProcessObservation(
        "sds-process-observation-v1",
        "run-1",
        2,
        "water-step",
        "Water step",
        "water-v1",
        "Water state updated",
        "{}",
    )
    history = ObservationHistory("run-1").append("record-1", event)
    history = history.append("record-2", process)

    restored = ObservationHistory.from_json(history.to_json())

    assert restored == history
    assert type(restored.records[0].observation) is EventObservation
    assert type(restored.records[1].observation) is ProcessObservation
