"""Unit and invariant tests for conservative environmental water updates."""

import pytest

from social_dynamics_simulation.environment.state import (
    EnvironmentalState,
    advance_water_step,
)
from social_dynamics_simulation.geography.world import RasterLayer


def _layer(layer_id: str, semantic: str, unit: str, values):
    return RasterLayer(layer_id, semantic, unit, values)


def _state(soil=((10.0, 95.0, 0.0),), surface=((0.0, 2.0, 0.0),)):
    return EnvironmentalState(
        temperature_c=_layer(
            "temperature", "temperature", "degC", ((18.0, 19.0, 20.0),)
        ),
        soil_moisture_mm=_layer("soil_moisture", "soil_moisture", "mm", soil),
        surface_water_mm=_layer("surface_water", "surface_water", "mm", surface),
    )


def test_water_step_accounts_for_rain_infiltration_and_runoff() -> None:
    result = advance_water_step(
        _state(),
        _layer("rain", "rainfall", "mm", ((20.0, 20.0, 5.0),)),
        infiltration_capacity_mm=12.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=5.0,
    )

    assert result.infiltration_mm == ((12.0, 5.0, 5.0),)
    assert result.runoff_mm == ((3.0, 12.0, 0.0),)
    assert result.state.soil_moisture_mm.values == ((22.0, 100.0, 5.0),)
    assert result.state.surface_water_mm.values == ((5.0, 5.0, 0.0),)
    assert result.water_balance_error_mm == pytest.approx(0.0)


@pytest.mark.parametrize(
    ("soil", "surface", "rain"),
    [
        (0.0, 0.0, 0.0),
        (0.0, 0.0, 100.0),
        (50.0, 4.0, 20.0),
        (100.0, 10.0, 1.0),
        (99.5, 0.0, 0.5),
    ],
)
def test_water_balance_closes_for_boundary_and_overflow_cases(
    soil, surface, rain
) -> None:
    state = _state(soil=((soil, 0.0, 0.0),), surface=((surface, 0.0, 0.0),))
    rainfall = _layer("rain", "rainfall", "mm", ((rain, 0.0, 0.0),))

    result = advance_water_step(
        state,
        rainfall,
        infiltration_capacity_mm=8.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=5.0,
    )
    final_soil = result.state.soil_moisture_mm.values[0][0]
    final_surface = result.state.surface_water_mm.values[0][0]
    runoff = result.runoff_mm[0][0]

    assert soil + surface + rain == pytest.approx(final_soil + final_surface + runoff)
    assert result.water_balance_error_mm == pytest.approx(0.0)


def test_no_data_is_preserved_and_not_interpreted_as_dry_ground() -> None:
    state = EnvironmentalState(
        temperature_c=_layer("temperature", "temperature", "degC", ((18.0, None),)),
        soil_moisture_mm=_layer("soil_moisture", "soil_moisture", "mm", ((0.0, None),)),
        surface_water_mm=_layer("surface_water", "surface_water", "mm", ((0.0, None),)),
    )
    result = advance_water_step(
        state,
        _layer("rain", "rainfall", "mm", ((10.0, 10.0),)),
        infiltration_capacity_mm=5.0,
        soil_capacity_mm=20.0,
        surface_water_capacity_mm=2.0,
    )

    assert result.state.soil_moisture_mm.values == ((5.0, None),)
    assert result.runoff_mm == ((3.0, None),)
    assert result.infiltration_mm == ((5.0, None),)


@pytest.mark.parametrize(
    "bad_capacity",
    [-1.0, float("nan"), float("inf"), True],
)
def test_negative_or_nonfinite_capacity_is_rejected(bad_capacity) -> None:
    with pytest.raises(ValueError):
        advance_water_step(
            _state(),
            _layer("rain", "rainfall", "mm", ((1.0, 1.0, 1.0),)),
            infiltration_capacity_mm=bad_capacity,
            soil_capacity_mm=100.0,
            surface_water_capacity_mm=5.0,
        )


def test_rainfall_contract_and_grid_shape_are_enforced() -> None:
    state = _state()
    with pytest.raises(ValueError, match="semantic"):
        advance_water_step(
            state,
            _layer("wrong", "precipitation", "mm", ((1.0, 1.0, 1.0),)),
            infiltration_capacity_mm=1.0,
            soil_capacity_mm=100.0,
            surface_water_capacity_mm=5.0,
        )
    with pytest.raises(ValueError, match="shape"):
        advance_water_step(
            state,
            _layer("rain", "rainfall", "mm", ((1.0,),)),
            infiltration_capacity_mm=1.0,
            soil_capacity_mm=100.0,
            surface_water_capacity_mm=5.0,
        )


def test_evapotranspiration_and_deep_percolation_are_bounded_by_soil_water():
    result = advance_water_step(
        _state(soil=((20.0, 5.0, 0.0),), surface=((0.0, 0.0, 0.0),)),
        _layer("rain", "rainfall", "mm", ((0.0, 0.0, 0.0),)),
        infiltration_capacity_mm=10.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=5.0,
        evapotranspiration_demand_mm=_layer(
            "et_demand", "evapotranspiration_demand", "mm", ((10.0, 10.0, 10.0),)
        ),
        deep_percolation_demand_mm=_layer(
            "percolation_demand", "deep_percolation_demand", "mm", ((15.0, 10.0, 10.0),)
        ),
    )

    assert result.evapotranspiration_mm == ((10.0, 5.0, 0.0),)
    assert result.deep_percolation_mm == ((10.0, 0.0, 0.0),)
    assert result.state.soil_moisture_mm.values == ((0.0, 0.0, 0.0),)
    assert result.water_balance_error_mm == pytest.approx(0.0)


def test_seasonal_forcing_drives_wetting_and_drying_of_antecedent_soil_store():
    state = _state(soil=((40.0, 0.0, 0.0),), surface=((0.0, 0.0, 0.0),))
    rainfall = (30.0, 0.0, 0.0, 20.0)
    evapotranspiration = (0.0, 10.0, 15.0, 0.0)
    percolation = (0.0, 5.0, 5.0, 0.0)
    observed_soil = []

    for rain, et, drainage in zip(
        rainfall, evapotranspiration, percolation, strict=True
    ):
        result = advance_water_step(
            state,
            _layer("rain", "rainfall", "mm", ((rain, 0.0, 0.0),)),
            infiltration_capacity_mm=30.0,
            soil_capacity_mm=100.0,
            surface_water_capacity_mm=5.0,
            evapotranspiration_demand_mm=_layer(
                "et_demand", "evapotranspiration_demand", "mm", ((et, 0.0, 0.0),)
            ),
            deep_percolation_demand_mm=_layer(
                "percolation_demand",
                "deep_percolation_demand",
                "mm",
                ((drainage, 0.0, 0.0),),
            ),
        )
        state = result.state
        observed_soil.append(state.soil_moisture_mm.values[0][0])
        assert result.water_balance_error_mm == pytest.approx(0.0)

    assert observed_soil == [70.0, 55.0, 35.0, 55.0]


def test_environmental_process_seasonal_forcing_survives_checkpoint_state_round_trip():
    from social_dynamics_simulation.environment.processes.step import (
        EnvironmentalProcessConfig,
        EnvironmentalStepProcess,
    )
    from social_dynamics_simulation.environment.storms.model import StormState
    from social_dynamics_simulation.geography.world import build_demo_world
    from social_dynamics_simulation.scheduling.engines.fixed_step_abm import StepContext

    world = build_demo_world()
    rows, columns = world.grid.rows, world.grid.columns

    def forcing(layer_id, semantic, value):
        return _layer(
            layer_id,
            semantic,
            "mm",
            tuple(tuple(value for _ in range(columns)) for _ in range(rows)),
        )

    initial = EnvironmentalState(
        temperature_c=_layer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(20.0 for _ in range(columns)) for _ in range(rows)),
        ),
        soil_moisture_mm=forcing("soil", "soil_moisture", 40.0),
        surface_water_mm=forcing("surface", "surface_water", 0.0),
    )
    storm = StormState(
        storm_id="dry-season-test",
        centre_row=2.0,
        centre_column=2.0,
        radius_cells=1.0,
        peak_rainfall_mm_per_tick=0.0,
    )
    config = EnvironmentalProcessConfig(
        infiltration_capacity_mm=10.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=5.0,
    )
    et_schedule = (
        forcing("et0", "evapotranspiration_demand", 0.0),
        forcing("et1", "evapotranspiration_demand", 10.0),
        forcing("et2", "evapotranspiration_demand", 15.0),
    )
    percolation_schedule = (
        forcing("perc0", "deep_percolation_demand", 0.0),
        forcing("perc1", "deep_percolation_demand", 5.0),
        forcing("perc2", "deep_percolation_demand", 5.0),
    )

    process = EnvironmentalStepProcess(
        world,
        initial,
        storm,
        config,
        evapotranspiration_schedule_mm=et_schedule,
        deep_percolation_schedule_mm=percolation_schedule,
    )
    process.step(StepContext(0))
    process.step(StepContext(1))
    checkpoint_state = process.export_state()

    restored = EnvironmentalStepProcess(world, initial, storm, config)
    restored.import_state(checkpoint_state)
    process.step(StepContext(2))
    restored.step(StepContext(2))

    assert restored.environmental_state == process.environmental_state
    assert restored.last_result == process.last_result
    assert restored.export_state() == process.export_state()

    # Checkpoints written before seasonal forcing fields were added remain valid.
    legacy_state = {
        key: value
        for key, value in checkpoint_state.items()
        if key
        not in {
            "evapotranspiration_schedule_mm",
            "deep_percolation_schedule_mm",
        }
    }
    legacy_restored = EnvironmentalStepProcess(world, initial, storm, config)
    legacy_restored.import_state(legacy_state)
    assert legacy_restored.evapotranspiration_schedule_mm == ()
    assert legacy_restored.deep_percolation_schedule_mm == ()


def test_spatial_soil_properties_vary_infiltration_and_storage_by_cell() -> None:
    result = advance_water_step(
        _state(soil=((0.0, 0.0, 0.0),), surface=((0.0, 0.0, 0.0),)),
        _layer("rain", "rainfall", "mm", ((20.0, 20.0, 20.0),)),
        infiltration_capacity_mm=100.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=5.0,
        infiltration_capacity_by_cell_mm=_layer(
            "infiltration_capacity",
            "infiltration_capacity",
            "mm",
            ((2.0, 10.0, 20.0),),
        ),
        soil_capacity_by_cell_mm=_layer(
            "soil_water_capacity",
            "soil_water_capacity",
            "mm",
            ((100.0, 5.0, 10.0),),
        ),
    )

    assert result.infiltration_mm == ((2.0, 5.0, 10.0),)
    assert result.runoff_mm == ((13.0, 10.0, 5.0),)
    assert result.state.soil_moisture_mm.values == ((2.0, 5.0, 10.0),)
    assert result.water_balance_error_mm == pytest.approx(0.0)


def test_no_data_in_spatial_soil_property_preserves_no_data_cell() -> None:
    result = advance_water_step(
        _state(soil=((0.0, 0.0, 0.0),), surface=((0.0, 0.0, 0.0),)),
        _layer("rain", "rainfall", "mm", ((10.0, 10.0, 10.0),)),
        infiltration_capacity_mm=10.0,
        soil_capacity_mm=20.0,
        surface_water_capacity_mm=5.0,
        soil_capacity_by_cell_mm=_layer(
            "soil_water_capacity",
            "soil_water_capacity",
            "mm",
            ((20.0, None, 20.0),),
        ),
    )

    assert result.state.soil_moisture_mm.values == ((10.0, None, 10.0),)
    assert result.infiltration_mm == ((10.0, None, 10.0),)
    assert result.runoff_mm == ((0.0, None, 0.0),)


@pytest.mark.parametrize(
    ("layer", "message"),
    [
        (
            _layer("wrong", "soil_water_capacity", "m", ((10.0, 10.0, 10.0),)),
            "semantic",
        ),
        (
            _layer("wrong", "wrong_semantic", "mm", ((10.0, 10.0, 10.0),)),
            "semantic",
        ),
        (
            _layer("wrong_shape", "soil_water_capacity", "mm", ((10.0,),)),
            "shape",
        ),
    ],
)
def test_spatial_soil_property_contract_is_validated(layer, message) -> None:
    with pytest.raises(ValueError, match=message):
        advance_water_step(
            _state(),
            _layer("rain", "rainfall", "mm", ((0.0, 0.0, 0.0),)),
            infiltration_capacity_mm=10.0,
            soil_capacity_mm=20.0,
            surface_water_capacity_mm=5.0,
            soil_capacity_by_cell_mm=layer,
        )


def test_environmental_process_applies_spatial_soil_properties() -> None:
    from social_dynamics_simulation.environment.processes.step import (
        EnvironmentalProcessConfig,
        EnvironmentalStepProcess,
    )
    from social_dynamics_simulation.environment.storms.model import StormState
    from social_dynamics_simulation.geography.world import build_demo_world
    from social_dynamics_simulation.scheduling.engines.fixed_step_abm import StepContext

    world = build_demo_world()
    rows, columns = world.grid.rows, world.grid.columns

    def raster(layer_id, semantic, unit, value):
        return _layer(
            layer_id,
            semantic,
            unit,
            tuple(tuple(value for _ in range(columns)) for _ in range(rows)),
        )

    initial = EnvironmentalState(
        temperature_c=raster("temperature", "temperature", "degC", 20.0),
        soil_moisture_mm=raster("soil", "soil_moisture", "mm", 0.0),
        surface_water_mm=raster("surface", "surface_water", "mm", 0.0),
    )
    config = EnvironmentalProcessConfig(
        infiltration_capacity_mm=100.0,
        soil_capacity_mm=100.0,
        surface_water_capacity_mm=100.0,
        infiltration_capacity_by_cell_mm=raster(
            "infiltration_capacity", "infiltration_capacity", "mm", 1.0
        ),
        soil_capacity_by_cell_mm=raster(
            "soil_water_capacity", "soil_water_capacity", "mm", 100.0
        ),
    )
    process = EnvironmentalStepProcess(
        world,
        initial,
        StormState(
            storm_id="spatial-soil-property-test",
            centre_row=(rows - 1) / 2,
            centre_column=(columns - 1) / 2,
            radius_cells=100.0,
            peak_rainfall_mm_per_tick=10.0,
        ),
        config,
    )

    process.step(StepContext(0))

    assert process.last_result is not None
    valid_infiltration = [
        value
        for row in process.last_result.infiltration_mm
        for value in row
        if value is not None
    ]
    assert valid_infiltration
    assert max(valid_infiltration) <= 1.0
