"""Tests for the self-contained deterministic scenario replay timeline."""

from dataclasses import replace

import pytest

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
    EnvironmentalEventRunner,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    TerrainEnvironmentEventBackend,
)
from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    DeterministicScenarioPlan,
    ScenarioFrame,
    ScenarioResult,
    run_deterministic_demo_scenario,
)
from social_dynamics_simulation.ui.ui_scenario_timeline import render_scenario_timeline


def make_result():
    return run_deterministic_demo_scenario(
        DeterministicScenarioPlan(target_ticks=(2, 5, 8))
    )


def test_timeline_renders_frames_layers_events_and_process_activity():
    page = render_scenario_timeline(make_result())

    assert page.startswith("<!doctype html>")
    assert "Terrain and environment scenario replay" in page
    assert "Recorded exclusive tick boundary" in page
    assert 'id="frame-slider"' in page
    assert 'id="play"' in page
    assert 'id="event-list"' in page
    assert "elevation" in page
    assert "surface_water" in page
    assert '"origin_y_m":' in page
    assert "Storm started" in page
    assert "Storm intensity changed" in page
    assert "Storm ended" in page
    assert "Rainfall, infiltration and surface-water state updated" in page
    assert "they do not advance or change the simulator" in page


def test_timeline_rejects_a_frame_from_another_run():
    result = make_result()
    first = result.frames[0]
    observation = first.observation
    other_run = replace(observation.run, run_id="another-run")
    other_environment = replace(
        observation.environment,
        run_id="another-run",
        rasters=tuple(
            replace(raster, run_id="another-run")
            for raster in observation.environment.rasters
        ),
    )
    other_observation = replace(
        observation, run=other_run, environment=other_environment
    )
    other_frame = ScenarioFrame(first.tick, other_observation)
    invalid = replace(result, frames=(other_frame, *result.frames[1:]))

    with pytest.raises(ValueError, match="belong to the scenario run"):
        render_scenario_timeline(invalid)


def test_timeline_rejects_incomplete_history_pages():
    result = make_result()
    history = replace(
        result.final_observation.history,
        next_cursor="sds-history-v1:10:5",
        has_more=True,
    )
    final_observation = replace(result.final_observation, history=history)
    invalid = replace(result, final_observation=final_observation)

    with pytest.raises(ValueError, match="history must be complete"):
        render_scenario_timeline(invalid)


def test_timeline_escapes_embedded_json_from_script_termination():
    result = make_result()
    frames = []
    for frame in result.frames:
        snapshot = frame.observation.environment
        world = replace(
            snapshot.world,
            world_id="</script><script>alert(1)</script>",
        )
        rasters = tuple(
            replace(raster, world_id=world.world_id) for raster in snapshot.rasters
        )
        environment = replace(snapshot, world=world, rasters=rasters)
        observation = replace(frame.observation, environment=environment)
        frames.append(ScenarioFrame(frame.tick, observation))
    final_snapshot = result.final_observation.environment
    final_world = replace(
        final_snapshot.world, world_id="</script><script>alert(1)</script>"
    )
    final_rasters = tuple(
        replace(raster, world_id=final_world.world_id)
        for raster in final_snapshot.rasters
    )
    final_environment = replace(
        final_snapshot, world=final_world, rasters=final_rasters
    )
    final_observation = replace(result.final_observation, environment=final_environment)
    altered = ScenarioResult(
        result.run_id,
        result.plan,
        tuple(frames),
        final_observation,
    )

    page = render_scenario_timeline(altered)

    assert "</script><script>alert(1)</script>" not in page
    assert r"\u003c/script\u003e" in page


def test_timeline_rejects_inconsistent_raster_layer_sets():
    result = make_result()
    first = result.frames[0]
    environment = replace(
        first.observation.environment,
        rasters=first.observation.environment.rasters[:-1],
    )
    observation = replace(first.observation, environment=environment)
    invalid_frame = ScenarioFrame(first.tick, observation)
    invalid = replace(result, frames=(invalid_frame, *result.frames[1:]))

    with pytest.raises(ValueError, match="consistent raster layer set"):
        render_scenario_timeline(invalid)



def test_timeline_renders_custom_environment_event_runner_result():
    plan = EnvironmentalEventPlan(
        (
            EnvironmentalEvent.create(
                "storm-start", "storm_lifecycle", 0, {"action": "start"}
            ),
            EnvironmentalEvent.create(
                "storm-end", "storm_lifecycle", 4, {"action": "end"}
            ),
        ),
        6,
        "single",
    )
    result = EnvironmentalEventRunner().run(
        plan, TerrainEnvironmentEventBackend(scenario_id="valley_storm")
    )

    page = render_scenario_timeline(result)

    assert "Environmental event scenario" in page
    assert "Recorded exclusive tick boundary" in page
    assert "Storm started" in page
    assert "Storm ended" in page
