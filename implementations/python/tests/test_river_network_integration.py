"""Tests for the complete terrain-to-river water-accounting sequence."""

import pytest

from social_dynamics_simulation.geography.rivers.channel_response import (
    RiverReachGeometry,
    RiverReachState,
)
from social_dynamics_simulation.geography.rivers.network_integration import (
    integrate_river_accounting,
)
from social_dynamics_simulation.geography.rivers.reach_network import RiverReachLink
from social_dynamics_simulation.geography.world import RasterLayer


def layers():
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((3.0, 2.0, 1.0),),
    )
    runoff = RasterLayer(
        "runoff",
        "runoff",
        "mm",
        ((1.0, 2.0, 3.0),),
    )
    return elevation, runoff


def geometry(reach_id):
    return RiverReachGeometry(
        reach_id=reach_id,
        length_m=100.0,
        bottom_width_m=4.0,
        side_slope_hv=0.0,
        bankfull_depth_m=2.0,
    )


def test_full_sequence_conserves_water_through_single_reach():
    elevation, runoff = layers()
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(geometry("main"),),
        states=(RiverReachState("main", 20.0),),
        reach_outflow_volumes_m3=(("main", 2.0),),
    )

    # 1 + 2 + 3 mm over 100 m² = 0.6 m³; all cells drain to the reach.
    assert result.assigned_runoff_volume_m3 == pytest.approx(0.6)
    assert result.unassigned_runoff_volume_m3 == pytest.approx(0.0)
    assert result.reach_results[0][1].inflow_volume_m3 == pytest.approx(0.6)
    assert result.reach_results[0][1].state.stored_volume_m3 == pytest.approx(18.6)
    assert result.terminal_export_volume_m3 == pytest.approx(2.0)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)
    assert result.surface_routing.balance_error_m3 == pytest.approx(0.0)
    assert result.catchment_delineation.balance_error_m3 == pytest.approx(0.0)


def test_upstream_outflow_enters_downstream_reach_once():
    elevation = RasterLayer("elevation", "elevation", "m", ((3.0, 2.0, 1.0),))
    runoff = RasterLayer("runoff", "runoff", "mm", ((1.0, 0.0, 0.0),))
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("upper", ((0, 1),)), ("lower", ((0, 2),))),
        reaches=(RiverReachLink("upper", "lower"), RiverReachLink("lower")),
        geometries=(geometry("upper"), geometry("lower")),
        states=(RiverReachState("upper", 0.0), RiverReachState("lower", 0.0)),
        reach_outflow_volumes_m3=(("upper", 0.1), ("lower", 0.0)),
    )

    by_id = dict(result.reach_results)
    assert by_id["upper"].inflow_volume_m3 == pytest.approx(0.1)
    assert by_id["lower"].inflow_volume_m3 == pytest.approx(0.1)
    assert result.terminal_export_volume_m3 == pytest.approx(0.0)
    assert result.final_reach_storage_m3 == pytest.approx(0.1)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)


def test_unassigned_surface_runoff_is_reported_not_lost():
    elevation = RasterLayer("elevation", "elevation", "m", ((1.0, 2.0, 1.0),))
    runoff = RasterLayer("runoff", "runoff", "mm", ((1.0, 2.0, 3.0),))
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("river", ((0, 0),)),),
        reaches=(RiverReachLink("river"),),
        geometries=(geometry("river"),),
        states=(RiverReachState("river", 0.0),),
        reach_outflow_volumes_m3=(("river", 0.0),),
    )

    assert result.assigned_runoff_volume_m3 == pytest.approx(0.3)
    assert result.unassigned_runoff_volume_m3 == pytest.approx(0.3)
    assert result.final_reach_storage_m3 == pytest.approx(0.3)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)


def test_outflow_cannot_exceed_reach_water_and_is_not_inferred():
    elevation, runoff = layers()
    with pytest.raises(ValueError, match="cannot exceed available water"):
        integrate_river_accounting(
            elevation,
            runoff,
            cell_size_m=10.0,
            reach_cells=(("main", ((0, 2),)),),
            reaches=(RiverReachLink("main"),),
            geometries=(geometry("main"),),
            states=(RiverReachState("main", 0.0),),
            reach_outflow_volumes_m3=(("main", 10.0),),
        )


def test_all_reaches_require_geometry_state_and_explicit_outflow():
    elevation, runoff = layers()
    args = dict(
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(),
        states=(RiverReachState("main", 0.0),),
        reach_outflow_volumes_m3=(("main", 0.0),),
    )
    with pytest.raises(ValueError, match="geometry"):
        integrate_river_accounting(elevation, runoff, **args)


def test_duplicate_or_unknown_outflow_ids_are_rejected():
    elevation, runoff = layers()
    args = dict(
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(geometry("main"),),
        states=(RiverReachState("main", 0.0),),
    )
    with pytest.raises(ValueError, match="unique"):
        integrate_river_accounting(
            elevation,
            runoff,
            **args,
            reach_outflow_volumes_m3=(("main", 0.0), ("main", 0.0)),
        )
    with pytest.raises(ValueError, match="unknown outflow"):
        integrate_river_accounting(
            elevation,
            runoff,
            **args,
            reach_outflow_volumes_m3=(("other", 0.0),),
        )


def test_continuation_state_advances_storage_across_intervals():
    from social_dynamics_simulation.geography.rivers.network_integration import (
        RiverNetworkContinuationState,
        advance_river_network_interval,
    )

    elevation, runoff = layers()
    initial = RiverNetworkContinuationState.initial((RiverReachState("main", 0.0),))
    first = advance_river_network_interval(
        initial,
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(geometry("main"),),
        reach_outflow_volumes_m3=(("main", 0.0),),
    )
    assert first.interval_index == 0
    assert first.next_state.interval_index == 1
    assert first.next_state.reach_states[0].stored_volume_m3 == pytest.approx(0.6)

    dry_runoff = RasterLayer(
        "runoff",
        "runoff",
        "mm",
        ((0.0, 0.0, 0.0),),
    )
    second = advance_river_network_interval(
        first.next_state,
        elevation,
        dry_runoff,
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(geometry("main"),),
        reach_outflow_volumes_m3=(("main", 0.1),),
    )
    assert second.interval_index == 1
    assert second.next_state.interval_index == 2
    assert second.accounting.initial_reach_storage_m3 == pytest.approx(0.6)
    assert second.accounting.final_reach_storage_m3 == pytest.approx(0.5)
    assert second.accounting.whole_network_balance_error_m3 == pytest.approx(0.0)


def test_continuation_replay_is_deterministic():
    from social_dynamics_simulation.geography.rivers.network_integration import (
        RiverNetworkContinuationState,
        advance_river_network_interval,
    )

    elevation, runoff = layers()
    initial = RiverNetworkContinuationState.initial((RiverReachState("main", 2.0),))
    kwargs = dict(
        cell_size_m=10.0,
        reach_cells=(("main", ((0, 2),)),),
        reaches=(RiverReachLink("main"),),
        geometries=(geometry("main"),),
        reach_outflow_volumes_m3=(("main", 0.2),),
    )
    first = advance_river_network_interval(initial, elevation, runoff, **kwargs)
    replay = advance_river_network_interval(initial, elevation, runoff, **kwargs)
    assert first == replay


def test_continuation_state_rejects_duplicate_reach_ids():
    from social_dynamics_simulation.geography.rivers.network_integration import (
        RiverNetworkContinuationState,
    )

    with pytest.raises(ValueError, match="unique"):
        RiverNetworkContinuationState(
            schema_version="sds-river-network-continuation-v1",
            interval_index=0,
            reach_states=(
                RiverReachState("main", 0.0),
                RiverReachState("main", 1.0),
            ),
        )


def test_continuation_state_rejects_invalid_interval_index():
    from social_dynamics_simulation.geography.rivers.network_integration import (
        RiverNetworkContinuationState,
    )

    with pytest.raises(ValueError, match="non-negative integer"):
        RiverNetworkContinuationState(
            schema_version="sds-river-network-continuation-v1",
            interval_index=True,
            reach_states=(RiverReachState("main", 0.0),),
        )


def test_multiple_tributaries_converge_without_double_counting():
    elevation = RasterLayer(
        "elevation",
        "elevation",
        "m",
        ((5.0, 4.0, 3.0, 2.0, 1.0),),
    )
    runoff = RasterLayer(
        "runoff",
        "runoff",
        "mm",
        ((1.0, 1.0, 1.0, 1.0, 1.0),),
    )
    result = integrate_river_accounting(
        elevation,
        runoff,
        cell_size_m=10.0,
        reach_cells=(
            ("west", ((0, 1),)),
            ("east", ((0, 3),)),
            ("main", ((0, 4),)),
        ),
        reaches=(
            RiverReachLink("west", "main"),
            RiverReachLink("east", "main"),
            RiverReachLink("main"),
        ),
        geometries=(
            geometry("west"),
            geometry("east"),
            geometry("main"),
        ),
        states=(
            RiverReachState("west", 0.0),
            RiverReachState("east", 0.0),
            RiverReachState("main", 0.0),
        ),
        reach_outflow_volumes_m3=(
            ("west", 0.2),
            ("east", 0.2),
            ("main", 0.1),
        ),
    )

    by_id = dict(result.reach_results)
    assert by_id["west"].inflow_volume_m3 == pytest.approx(0.2)
    assert by_id["east"].inflow_volume_m3 == pytest.approx(0.2)
    assert by_id["main"].inflow_volume_m3 == pytest.approx(0.5)
    assert result.assigned_runoff_volume_m3 == pytest.approx(0.5)
    assert result.final_reach_storage_m3 == pytest.approx(0.4)
    assert result.terminal_export_volume_m3 == pytest.approx(0.1)
    assert result.whole_network_balance_error_m3 == pytest.approx(0.0)
