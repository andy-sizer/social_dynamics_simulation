"""Unit and invariant tests for conservative environmental water updates."""

import pytest

from environment_state import EnvironmentalState, advance_water_step
from geography_world import RasterLayer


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
