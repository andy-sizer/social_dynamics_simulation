"""Tests for scheduler-owned river and floodplain evolution."""

import pytest

from social_dynamics_simulation.environment.water.river_floodplain import (
    RiverFloodplainStepProcess,
)
from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.world import RasterLayer
from social_dynamics_simulation.scheduling.engines.fixed_step_abm import (
    FixedStepABM,
    StepContext,
)


def make_process():
    elevation = RasterLayer("elevation", "elevation", "m", ((0.0, 0.0),))
    floodplain = RasterLayer(
        "floodplain_water_depth", "floodplain_water_depth", "m", ((0.0, 0.0),)
    )
    geometry = RiverReachGeometry(
        "main",
        length_m=100.0,
        bottom_width_m=4.0,
        side_slope_hv=1.0,
        bankfull_depth_m=2.0,
    )
    return RiverFloodplainStepProcess(
        elevation,
        geometry,
        RiverReachState("main", 1100.0),
        floodplain,
        ((0, 0), (0, 1)),
        cell_size_m=10.0,
        channel_inflow_schedule_m3=(200.0, 0.0),
        channel_outflow_schedule_m3=(0.0, 0.0),
        floodplain_drainage_schedule_m3=(0.0, 10.0),
    )


def test_one_tick_moves_channel_overbank_volume_to_floodplain():
    process = make_process()
    process.step(StepContext(tick=0, step_index=0))
    assert process.channel_state.stored_volume_m3 == pytest.approx(1200.0)
    assert process.last_overbank_volume_m3 == pytest.approx(100.0)
    assert process.last_floodplain_result is not None
    assert process.last_floodplain_result.final_storage_m3 == pytest.approx(100.0)
    assert process.last_floodplain_result.balance_error_m3 == pytest.approx(0.0)
    assert process.floodplain_state.values == ((0.5, 0.5),)


def test_later_tick_recedes_floodplain_by_explicit_drainage():
    process = make_process()
    process.step(StepContext(tick=0, step_index=0))
    process.step(StepContext(tick=1, step_index=1))
    assert process.last_floodplain_result is not None
    assert process.last_floodplain_result.initial_storage_m3 == pytest.approx(100.0)
    assert process.last_floodplain_result.final_storage_m3 == pytest.approx(90.0)
    assert process.last_floodplain_result.balance_error_m3 == pytest.approx(0.0)


def test_process_requires_consecutive_ticks_and_declared_forcing():
    process = make_process()
    with pytest.raises(ValueError, match="consecutive"):
        process.step(StepContext(tick=1, step_index=1))
    process.step(StepContext(tick=0, step_index=0))
    process.step(StepContext(tick=1, step_index=1))
    with pytest.raises(ValueError, match="configured"):
        process.step(StepContext(tick=2, step_index=2))


def test_checkpoint_round_trip_preserves_channel_and_floodplain_state():
    original = make_process()
    original.step(StepContext(tick=0, step_index=0))
    checkpoint = original.export_state()
    restored = make_process()
    restored.import_state(checkpoint)
    assert restored.export_state() == checkpoint
    restored.step(StepContext(tick=1, step_index=1))
    assert restored.last_floodplain_result is not None
    assert restored.last_floodplain_result.final_storage_m3 == pytest.approx(90.0)


def test_fixed_step_scheduler_invokes_river_floodplain_process():
    process = make_process()
    scheduler = FixedStepABM()
    scheduler.register(process)
    scheduler.run(1)
    assert scheduler.tick == 1
    assert process.last_tick == 0
    assert process.last_overbank_volume_m3 == pytest.approx(100.0)


def test_checkpoint_rejects_inconsistent_tick_count():
    process = make_process()
    checkpoint = dict(process.export_state())
    checkpoint["steps_completed"] = 2
    with pytest.raises(ValueError, match="inconsistent"):
        process.import_state(checkpoint)


def test_invalid_forcing_schedule_is_rejected():
    with pytest.raises(ValueError, match="equal lengths"):
        RiverFloodplainStepProcess(
            RasterLayer("elevation", "elevation", "m", ((0.0,),)),
            RiverReachGeometry("r", 10.0, 2.0, 0.0, 1.0),
            RiverReachState("r", 0.0),
            RasterLayer(
                "floodplain_water_depth", "floodplain_water_depth", "m", ((0.0,),)
            ),
            ((0, 0),),
            cell_size_m=10.0,
            channel_inflow_schedule_m3=(1.0,),
            channel_outflow_schedule_m3=(0.0, 0.0),
            floodplain_drainage_schedule_m3=(0.0,),
        )
