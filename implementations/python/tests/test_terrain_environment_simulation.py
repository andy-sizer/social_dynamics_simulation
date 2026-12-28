"""Integration tests for runtime-owned terrain/environment observations."""

import json

import pytest

from observation_history import EventObservation, ObservationHistory
from terrain_environment_simulation import TerrainEnvironmentSimulation


def test_runtime_advance_publishes_same_run_and_boundary_tick_snapshot():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run(rng_seed=42)
    simulation.start_run(created.run_id)

    result, observed = simulation.advance_run(created.run_id, 3)

    assert result.resulting_tick == 3
    assert observed.run.run_id == created.run_id
    assert observed.environment.run_id == created.run_id
    assert observed.run.tick == observed.environment.tick == 3
    assert [record.observation.tick for record in observed.history.records] == [0, 1, 2]
    assert all(record.kind == "process" for record in observed.history.records)
    assert observed.environment.rasters[0].layer_id == "elevation"
    assert json.loads(observed.history.records[-1].observation.diagnostics_json)[
        "water_balance_error_mm"
    ] == pytest.approx(0.0)


def test_event_observation_must_be_recorded_at_current_safe_point():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)

    event = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="storm-intensity-change-2",
        run_id=created.run_id,
        tick=2,
        event_type="storm_intensity_changed",
        label="Storm intensity changed",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json='{"multiplier": 1.5}',
    )
    simulation.record_event(created.run_id, event)

    page = simulation.observe(created.run_id).history
    assert [record.kind for record in page.records] == ["process", "process", "event"]
    assert page.records[-1].observation.tick == 2

    stale = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="stale-event",
        run_id=created.run_id,
        tick=1,
        event_type="storm_started",
        label="Storm started",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json="{}",
    )
    with pytest.raises(ValueError, match="safe-point tick"):
        simulation.record_event(created.run_id, stale)


def test_pause_resume_and_advance_keep_observation_ticks_contiguous():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)
    paused = simulation.pause_run(created.run_id)
    assert paused.state == "paused"
    simulation.resume_run(created.run_id)

    _, observed = simulation.advance_run(created.run_id, 4)

    assert observed.run.tick == 4
    assert [record.observation.tick for record in observed.history.records] == [
        0,
        1,
        2,
        3,
    ]


def test_two_runs_have_separate_histories_and_world_snapshots():
    simulation = TerrainEnvironmentSimulation()
    first = simulation.create_demo_run(rng_seed=10)
    second = simulation.create_demo_run(rng_seed=11)
    simulation.start_run(first.run_id)
    simulation.start_run(second.run_id)
    simulation.advance_run(first.run_id, 2)
    simulation.advance_run(second.run_id, 1)

    first_view = simulation.observe(first.run_id)
    second_view = simulation.observe(second.run_id)

    assert first_view.environment.run_id != second_view.environment.run_id
    assert first_view.environment.tick == 2
    assert second_view.environment.tick == 1
    assert len(first_view.history.records) == 2
    assert len(second_view.history.records) == 1


def test_observation_history_json_round_trip_preserves_typed_records():
    simulation = TerrainEnvironmentSimulation()
    created = simulation.create_demo_run()
    simulation.start_run(created.run_id)
    simulation.advance_run(created.run_id, 2)
    event = EventObservation(
        schema_version="sds-event-observation-v1",
        event_id="event-round-trip",
        run_id=created.run_id,
        tick=2,
        event_type="storm_intensity_changed",
        label="Storm intensity changed",
        source_subsystem="storm_model",
        data_schema_version="storm-event-v1",
        data_json='{"multiplier": 1.5}',
        related_feature_ids=("river-main",),
    )
    simulation.record_event(created.run_id, event)
    original = simulation.observe(created.run_id).history
    encoded = simulation._states[created.run_id].observations.history.to_json()

    restored = ObservationHistory.from_json(encoded)

    assert restored == simulation._states[created.run_id].observations.history
    assert [record.kind for record in restored.records] == [
        "process",
        "process",
        "event",
    ]
    assert restored.records[-1].observation.related_feature_ids == ("river-main",)
    assert (
        json.loads(restored.to_json())["schema_version"] == "sds-observation-history-v1"
    )
    assert original.snapshot_count == len(restored.records)


def test_history_restore_rejects_mismatched_run_identity():
    history = ObservationHistory("run-a")
    encoded = history.to_json().replace('"run-a"', '"run-b"')
    with pytest.raises(ValueError, match="run_id"):
        restored = ObservationHistory.from_json(encoded)
        restored.append(
            "bad",
            EventObservation(
                "sds-event-observation-v1",
                "event-1",
                "run-a",
                0,
                "storm_started",
                "Storm started",
                "storm_model",
                "storm-event-v1",
                "{}",
            ),
        )
