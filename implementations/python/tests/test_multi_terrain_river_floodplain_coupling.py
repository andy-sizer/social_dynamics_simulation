"""Coupled rainfall/runoff/river/floodplain checks across terrain forms.

The cases are controlled synthetic surfaces. They exercise conservation and
checkpoint behaviour; they are not calibrated hydrological reference models.
"""

import json
from dataclasses import replace

import pytest

from environment_step_process import (
    EnvironmentalProcessConfig,
    EnvironmentalStepProcess,
)
from environment_state import EnvironmentalState
from fixed_step_abm import StepContext
from geography_world import RasterLayer, build_demo_river_floodplain_world
from rainfall_river_floodplain_process import RainfallRiverFloodplainStepProcess
from river_channel_response import RiverReachGeometry, RiverReachState
from river_reach_network import RiverReachLink
from storm_model import StormState


FLOODPLAIN_CELLS = (
    (3, 4),
    (4, 4),
    (5, 4),
    (3, 7),
    (4, 7),
    (5, 7),
)
REACH_CELLS = (
    ("north", ((2, 5),)),
    ("south", ((6, 5),)),
    ("main", ((4, 5),)),
)
REACHES = (
    RiverReachLink("north", "main"),
    RiverReachLink("south", "main"),
    RiverReachLink("main"),
)
GEOMETRIES = (
    RiverReachGeometry("north", 200.0, 2.0, 1.0, 0.75),
    RiverReachGeometry("south", 200.0, 2.0, 1.0, 0.75),
    RiverReachGeometry("main", 200.0, 2.0, 1.0, 0.75),
)
INITIAL_REACH_STATES = (
    RiverReachState("north", 0.0),
    RiverReachState("south", 0.0),
    RiverReachState("main", 0.0),
)


def _terrain_world(profile):
    base = build_demo_river_floodplain_world(world_id=f"coupled-{profile}")
    rows = base.elevation.values
    if profile == "valley":
        values = rows
    elif profile == "steepened":
        values = tuple(
            tuple(
                value + 4.0 * abs(column - 5.5) + 2.5 * abs(row - 4)
                for column, value in enumerate(line)
            )
            for row, line in enumerate(rows)
        )
    elif profile == "low_gradient":
        values = tuple(
            tuple(22.75 + (value - 22.75) * 0.15 for value in line)
            for line in rows
        )
    else:
        raise ValueError("unknown test terrain profile")
    elevation = RasterLayer("elevation", "elevation", "m", values)
    return replace(base, elevation=elevation)


def _build_processes(profile):
    world = _terrain_world(profile)
    rows, columns = world.grid.rows, world.grid.columns
    environmental_state = EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(20.0 for _ in range(columns)) for _ in range(rows)),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows)),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows)),
        ),
    )
    storm = StormState(
        storm_id="multi-terrain-storm",
        centre_row=4.0,
        centre_column=5.0,
        radius_cells=3.0,
        peak_rainfall_mm_per_tick=8.0,
        velocity_columns_per_tick=0.5,
    )
    environmental = EnvironmentalStepProcess(
        world,
        environmental_state,
        storm,
        EnvironmentalProcessConfig(
            infiltration_capacity_mm=2.0,
            soil_capacity_mm=5.0,
            surface_water_capacity_mm=3.0,
        ),
    )
    selected = set(FLOODPLAIN_CELLS)
    floodplain = RasterLayer(
        "floodplain_water_depth",
        "floodplain_water_depth",
        "m",
        tuple(
            tuple(
                0.0 if (row, column) in selected else None
                for column in range(columns)
            )
            for row in range(rows)
        ),
    )
    river = RainfallRiverFloodplainStepProcess(
        environmental,
        world.elevation,
        cell_size_m=world.grid.cell_size_m,
        reach_cells=REACH_CELLS,
        reaches=REACHES,
        geometries=GEOMETRIES,
        initial_reach_states=INITIAL_REACH_STATES,
        floodplain_state=floodplain,
        floodplain_cells=FLOODPLAIN_CELLS,
        reach_outflow_schedule_m3=tuple(
            (("north", 0.0), ("south", 0.0), ("main", 0.0))
            for _ in range(16)
        ),
        floodplain_drainage_schedule_m3=tuple(0.0 for _ in range(16)),
    )
    return environmental, river


def _advance(environmental, river, start_tick, end_tick):
    for tick in range(start_tick, end_tick):
        context = StepContext(tick=tick, step_index=tick)
        environmental.step(context)
        river.step(context)


@pytest.mark.parametrize("profile", ("valley", "steepened", "low_gradient"))
def test_coupled_water_accounting_closes_across_terrain_profiles(profile):
    environmental, river = _build_processes(profile)

    _advance(environmental, river, 0, 8)

    accounting = river.last_accounting_result
    floodplain = river.last_floodplain_result
    assert accounting is not None
    assert floodplain is not None
    assert accounting.surface_routing.balance_error_m3 == pytest.approx(0.0)
    assert (
        accounting.assigned_runoff_volume_m3
        + accounting.unassigned_runoff_volume_m3
    ) == pytest.approx(
        accounting.surface_routing.input_volume_m3
    )
    assert accounting.whole_network_balance_error_m3 == pytest.approx(0.0)
    assert floodplain.incoming_volume_m3 == pytest.approx(
        river.last_overbank_volume_m3
    )
    assert floodplain.balance_error_m3 == pytest.approx(0.0, abs=1e-8)
    assert all(
        value is None or value >= 0.0
        for row in river.floodplain_state.values
        for value in row
    )

    post_partition_channel_storage = sum(
        state.stored_volume_m3 for state in river.continuation.reach_states
    )
    assert (
        accounting.initial_reach_storage_m3
        + accounting.assigned_runoff_volume_m3
    ) == pytest.approx(
        post_partition_channel_storage
        + accounting.terminal_export_volume_m3
        + river.last_overbank_volume_m3
    )

    # The end-to-end balance treats unassigned catchment runoff as an explicit
    # terminal sink, and counts channel overbank only in floodplain storage.
    assert (
        accounting.surface_routing.input_volume_m3
        + accounting.initial_reach_storage_m3
        + floodplain.initial_storage_m3
    ) == pytest.approx(
        accounting.unassigned_runoff_volume_m3
        + post_partition_channel_storage
        + accounting.terminal_export_volume_m3
        + floodplain.final_storage_m3
        + floodplain.drainage_volume_m3
    )


@pytest.mark.parametrize("profile", ("valley", "steepened", "low_gradient"))
def test_coupled_process_checkpoint_continuation_is_deterministic(profile):
    uninterrupted_environment, uninterrupted_river = _build_processes(profile)
    _advance(uninterrupted_environment, uninterrupted_river, 0, 10)

    split_environment, split_river = _build_processes(profile)
    _advance(split_environment, split_river, 0, 4)
    environment_state = json.loads(json.dumps(split_environment.export_state()))
    river_state = json.loads(json.dumps(split_river.export_state()))

    restored_environment, restored_river = _build_processes(profile)
    restored_environment.import_state(environment_state)
    restored_river.import_state(river_state)
    _advance(restored_environment, restored_river, 4, 10)

    assert restored_environment.export_state() == (
        uninterrupted_environment.export_state()
    )
    assert restored_river.export_state() == uninterrupted_river.export_state()
    assert restored_river.floodplain_state == uninterrupted_river.floodplain_state
    assert restored_river.continuation == uninterrupted_river.continuation
