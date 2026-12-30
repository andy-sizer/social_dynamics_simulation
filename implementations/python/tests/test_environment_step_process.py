"""Tests for recurring storm-forcing and water-accounting processes."""

import pytest

from social_dynamics_simulation.environment.processes.step import (
    EnvironmentalProcessConfig,
    EnvironmentalStepProcess,
)
from social_dynamics_simulation.environment.state import (
    EnvironmentalState,
    advance_water_step,
)
from social_dynamics_simulation.environment.storms.model import (
    StormState,
    rainfall_field,
)
from social_dynamics_simulation.geography.world import RasterLayer, build_demo_world
from social_dynamics_simulation.scheduling.adapters.fixed_step_scheduler_adapter import (
    build_fixed_step_registration,
)
from social_dynamics_simulation.scheduling.engines.fixed_step_abm import StepContext
from social_dynamics_simulation.scheduling.runtime import (
    RunConfig,
    SchedulerRegistry,
    SchedulerRuntime,
)


def make_process(*, route_runoff=False, boundary_cells_are_outlets=False):
    world = build_demo_world()
    shape = (world.grid.rows, world.grid.columns)
    environmental = EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(20.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(0.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
    )
    storm = StormState(
        storm_id="storm-test",
        centre_row=4.0,
        centre_column=5.0,
        radius_cells=3.0,
        peak_rainfall_mm_per_tick=8.0,
        velocity_columns_per_tick=0.5,
    )
    config = EnvironmentalProcessConfig(
        infiltration_capacity_mm=2.0,
        soil_capacity_mm=5.0,
        surface_water_capacity_mm=3.0,
        route_runoff=route_runoff,
        boundary_cells_are_outlets=boundary_cells_are_outlets,
    )
    return EnvironmentalStepProcess(world, environmental, storm, config)


def test_one_step_applies_rainfall_water_accounting_and_storm_motion():
    process = make_process()
    original_storm_column = process.storm.centre_column

    process.step(StepContext(tick=0, step_index=0))

    assert process.steps_completed == 1
    assert process.last_tick == 0
    assert process.storm.centre_column == original_storm_column + 0.5
    assert process.last_result is not None
    assert process.last_result.water_balance_error_mm == pytest.approx(0.0)
    assert any(
        value is not None and value > 0
        for row in process.last_result.rainfall_input_mm
        for value in row
    )
    assert process.runoff_cell_depth_sum_mm >= 0


def test_process_requires_consecutive_ticks():
    process = make_process()
    process.step(StepContext(tick=0, step_index=0))
    with pytest.raises(ValueError, match="consecutive"):
        process.step(StepContext(tick=2, step_index=2))


def test_process_checkpoint_round_trip_preserves_environment_and_storm():
    original = make_process(route_runoff=True)
    original.step(StepContext(tick=0, step_index=0))
    original.step(StepContext(tick=1, step_index=1))
    checkpoint = original.export_state()

    restored = make_process(route_runoff=True)
    restored.import_state(checkpoint)

    assert restored.export_state() == checkpoint
    assert restored.steps_completed == 2
    assert restored.last_tick == 1
    assert restored.storm == original.storm


def test_fixed_step_runtime_dispatches_environment_process_for_each_tick():
    process = make_process()
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(build_fixed_step_registration(lambda _context: [process]))
    runtime = SchedulerRuntime(registry)
    created = runtime.create_run(
        RunConfig(scheduler_id="fixed_step", rng_seed=42),
        initial_state=object(),
    )
    runtime.start_run(created.run_id)

    result = runtime.advance_run(created.run_id, 3)

    assert result.resulting_tick == 3
    assert process.steps_completed == 3
    assert process.last_tick == 2
    assert process.storm.centre_column == pytest.approx(6.5)


def test_environment_process_config_rejects_nonfinite_values():
    with pytest.raises(ValueError, match="finite non-negative"):
        EnvironmentalProcessConfig(float("nan"), 10.0, 5.0)


def test_checkpoint_rejects_inconsistent_tick_and_step_count():
    process = make_process()
    checkpoint = dict(process.export_state())
    checkpoint["steps_completed"] = 2
    with pytest.raises(ValueError, match="inconsistent"):
        process.import_state(checkpoint)


def test_checkpoint_rejects_nonfinite_runoff_diagnostic():
    process = make_process()
    checkpoint = dict(process.export_state())
    checkpoint["runoff_cell_depth_sum_mm"] = float("nan")
    with pytest.raises(ValueError, match="finite and non-negative"):
        process.import_state(checkpoint)


def test_process_routes_runoff_and_retains_water_at_sinks():
    process = make_process(route_runoff=True)
    base_result = advance_water_step(
        process.environmental_state,
        rainfall_field(process.world, process.storm),
        infiltration_capacity_mm=process.config.infiltration_capacity_mm,
        soil_capacity_mm=process.config.soil_capacity_mm,
        surface_water_capacity_mm=process.config.surface_water_capacity_mm,
    )

    process.step(StepContext(tick=0, step_index=0))

    routing = process.last_routing_result
    assert routing is not None
    assert routing.balance_error_m3 == pytest.approx(0.0)
    assert routing.input_volume_m3 == pytest.approx(
        routing.retained_volume_m3 + routing.outlet_volume_m3
    )
    assert process.last_result is not None
    assert process.last_result.state == process.environmental_state
    for base_row, retained_row, actual_row in zip(
        base_result.state.surface_water_mm.values,
        routing.retained_surface_water.values,
        process.environmental_state.surface_water_mm.values,
        strict=True,
    ):
        for base, retained, actual in zip(
            base_row, retained_row, actual_row, strict=True
        ):
            if base is None:
                assert actual is None
            else:
                assert actual == pytest.approx(base + (retained or 0.0))


def test_process_can_route_to_explicit_domain_boundary_outlets():
    process = make_process(route_runoff=True, boundary_cells_are_outlets=True)

    process.step(StepContext(tick=0, step_index=0))

    assert process.last_routing_result is not None
    assert process.last_routing_result.outlet_volume_m3 >= 0.0
    assert process.last_routing_result.balance_error_m3 == pytest.approx(0.0)


def test_routing_configuration_requires_boolean_values():
    with pytest.raises(ValueError, match="route_runoff must be a boolean"):
        EnvironmentalProcessConfig(2.0, 5.0, 3.0, route_runoff=1)
