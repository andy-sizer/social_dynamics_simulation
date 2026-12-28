"""Smoke tests for the runnable terrain-explorer example."""

from examples.render_terrain_explorer import build_demo_snapshot


def test_demo_snapshot_is_consistent_and_has_environment_layers():
    snapshot = build_demo_snapshot()

    assert snapshot.run_id == "demo-valley"
    assert snapshot.tick == 0
    assert snapshot.world.rows == 9
    assert snapshot.world.columns == 12
    assert {raster.layer_id for raster in snapshot.rasters} == {
        "elevation",
        "temperature",
        "soil_moisture",
        "surface_water",
    }
