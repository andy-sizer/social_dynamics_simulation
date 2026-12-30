"""Contract and replay tests for the deterministic scenario runner."""

from dataclasses import replace

import pytest

from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    DeterministicScenarioPlan,
    ScenarioFrame,
    run_deterministic_demo_scenario,
)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"target_ticks": ()},
        {"target_ticks": (0,)},
        {"target_ticks": (2, 2)},
        {"target_ticks": (3, 2)},
        {"target_ticks": (True,)},
        {"target_ticks": (1.5,)},
        {"target_ticks": (1,), "rng_seed": -1},
        {"target_ticks": (1,), "rng_seed": 1 << 128},
        {"target_ticks": (1,), "route_runoff": 1},
        {
            "target_ticks": (1,),
            "route_runoff": False,
            "boundary_cells_are_outlets": True,
        },
        {"target_ticks": (1,), "history_limit": 0},
        {"target_ticks": (1,), "history_limit": 501},
    ],
)
def test_plan_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        DeterministicScenarioPlan(**kwargs)


def test_plan_defaults_to_supported_history_page_limit():
    assert DeterministicScenarioPlan(target_ticks=(1,)).history_limit == 500


def test_runner_emits_one_frame_per_exclusive_tick_boundary():
    plan = DeterministicScenarioPlan(target_ticks=(1, 3, 5, 8))
    result = run_deterministic_demo_scenario(plan)

    assert tuple(frame.tick for frame in result.frames) == (1, 3, 5, 8)
    assert tuple(frame.observation.run.tick for frame in result.frames) == (1, 3, 5, 8)
    assert all(frame.observation.run.run_id == result.run_id for frame in result.frames)
    assert result.final_observation.run.tick == 8


def test_runner_records_lifecycle_events_and_processes_in_authoritative_order():
    result = run_deterministic_demo_scenario(
        DeterministicScenarioPlan(target_ticks=(2, 5, 8))
    )
    records = result.final_observation.history.records

    events = [
        (record.observation.tick, record.observation.event_type)
        for record in records
        if record.kind == "event"
    ]
    assert events == [
        (0, "storm_started"),
        (3, "storm_intensity_changed"),
        (7, "storm_ended"),
    ]
    assert [(record.kind, record.observation.tick) for record in records[:3]] == [
        ("event", 0),
        ("process", 0),
        ("process", 1),
    ]
    for tick in (0, 3, 7):
        event_index = next(
            index
            for index, record in enumerate(records)
            if record.kind == "event" and record.observation.tick == tick
        )
        assert records[event_index + 1].kind == "process"
        assert records[event_index + 1].observation.tick == tick


def _normalised_result(result):
    frames = tuple(
        (
            frame.tick,
            replace(
                frame.observation.environment,
                run_id="<run>",
                rasters=tuple(
                    replace(raster, run_id="<run>")
                    for raster in frame.observation.environment.rasters
                ),
            ),
            tuple(
                (
                    record.kind,
                    replace(record.observation, run_id="<run>"),
                )
                for record in frame.observation.history.records
            ),
        )
        for frame in result.frames
    )
    final_records = tuple(
        (record.kind, replace(record.observation, run_id="<run>"))
        for record in result.final_observation.history.records
    )
    return frames, final_records


def test_repeated_scenario_runs_have_equivalent_observations():
    plan = DeterministicScenarioPlan(
        target_ticks=(1, 3, 5, 8),
        rng_seed=8675309,
        route_runoff=True,
    )
    first = run_deterministic_demo_scenario(plan)
    second = run_deterministic_demo_scenario(plan)

    assert first.run_id != second.run_id
    assert _normalised_result(first) == _normalised_result(second)


def test_runner_can_continue_inside_a_supplied_runtime_facade():
    from social_dynamics_simulation.application.terrain_environment_simulation import (
        TerrainEnvironmentSimulation,
    )

    runtime = TerrainEnvironmentSimulation()
    result = run_deterministic_demo_scenario(
        DeterministicScenarioPlan(target_ticks=(2, 4)),
        simulation=runtime,
    )
    assert runtime.observe(result.run_id).run.tick == 4


def test_scenario_frame_rejects_boundary_mismatch():
    result = run_deterministic_demo_scenario(
        DeterministicScenarioPlan(target_ticks=(1,))
    )
    with pytest.raises(ValueError, match="match the runtime observation boundary"):
        ScenarioFrame(2, result.frames[0].observation)


def test_runner_rejects_history_truncation_instead_of_silently_losing_records():
    with pytest.raises(ValueError, match="history exceeds history_limit"):
        run_deterministic_demo_scenario(
            DeterministicScenarioPlan(target_ticks=(8,), history_limit=1)
        )
