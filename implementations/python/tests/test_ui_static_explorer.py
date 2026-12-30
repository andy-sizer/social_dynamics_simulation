"""Tests for the dependency-free static terrain explorer."""

from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.geography.world import RasterLayer, build_demo_world
from social_dynamics_simulation.ui.ui_observation_contracts import (
    build_environment_snapshot,
)
from social_dynamics_simulation.ui.ui_static_explorer import (
    render_static_terrain_explorer,
)


def make_snapshot():
    world = build_demo_world()
    shape = (world.grid.rows, world.grid.columns)
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(18.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(2.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(shape[1])) for _ in range(shape[0])),
        ),
    )
    return build_environment_snapshot("explorer-run", 3, world, state)


def test_explorer_is_self_contained_and_contains_all_observed_layers():
    page = render_static_terrain_explorer(make_snapshot())

    assert page.startswith("<!doctype html>")
    assert "explorer-run" in page
    assert "Terrain and environment explorer" in page
    assert "elevation" in page
    assert "temperature" in page
    assert "soil_moisture" in page
    assert "surface_water" in page
    assert "river-main" in page
    assert "lake-north" in page
    assert "addEventListener" in page


def test_explorer_embeds_data_safely_and_preserves_no_data():
    snapshot = make_snapshot()
    page = render_static_terrain_explorer(snapshot)

    assert "application/json" in page
    assert "null" in page
    assert "No data" in page
    assert "https://" not in page
