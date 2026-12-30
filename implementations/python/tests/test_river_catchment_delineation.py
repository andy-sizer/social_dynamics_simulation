"""Tests for non-overlapping D8-to-river catchment attribution."""

import pytest

from social_dynamics_simulation.geography.rivers.catchment_delineation import (
    delineate_river_catchments,
)
from social_dynamics_simulation.geography.world import RasterLayer


def runoff_layer(values):
    return RasterLayer(
        "runoff",
        "runoff",
        "mm",
        tuple(tuple(row) for row in values),
    )


def test_two_tributaries_are_partitioned_to_distinct_reach_catchments():
    runoff = runoff_layer([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    downstream = (((1, 1), (0, 0), (1, 1)), ((0, 0), None, (0, 2)))
    reaches = (("west", ((0, 0),)), ("east", ((0, 2),)), ("main", ((1, 1),)))

    result = delineate_river_catchments(runoff, downstream, reaches, cell_size_m=10.0)

    catchments = {item.outlet_reach_id: item for item in result.catchments}
    assert catchments["west"].source_cells == ((0, 0), (0, 1), (1, 0))
    assert catchments["east"].source_cells == ((0, 2), (1, 2))
    assert catchments["main"].source_cells == ((1, 1),)
    assert catchments["west"].runoff_volume_m3 == pytest.approx(0.7)
    assert catchments["east"].runoff_volume_m3 == pytest.approx(0.9)
    assert catchments["main"].runoff_volume_m3 == pytest.approx(0.5)
    assert result.assigned_runoff_volume_m3 == pytest.approx(2.1)
    assert result.unassigned_source_cells == ()
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_sink_without_a_reach_remains_explicitly_unassigned():
    result = delineate_river_catchments(
        runoff_layer([[1.0, 2.0]]),
        ((None, None),),
        (("river", ((0, 0),)),),
        cell_size_m=10.0,
    )
    assert result.unassigned_source_cells == ((0, 1),)
    assert result.unassigned_runoff_volume_m3 == pytest.approx(0.2)
    assert result.assigned_runoff_volume_m3 == pytest.approx(0.1)
    assert result.total_runoff_volume_m3 == pytest.approx(0.3)


def test_source_cell_on_reach_is_assigned_to_that_reach_first():
    result = delineate_river_catchments(
        runoff_layer([[1.0, 2.0]]),
        (((0, 1), None),),
        (("river", ((0, 0), (0, 1))),),
        cell_size_m=10.0,
    )
    assert result.catchments[0].source_cells == ((0, 0), (0, 1))


def test_zero_runoff_cells_are_still_partitioned():
    result = delineate_river_catchments(
        runoff_layer([[0.0, 0.0]]),
        (((0, 1), None),),
        (("river", ((0, 1),)),),
        cell_size_m=10.0,
    )
    assert result.catchments[0].source_cells == ((0, 0), (0, 1))
    assert result.total_runoff_volume_m3 == 0.0


def test_no_data_is_preserved_and_no_data_links_are_rejected():
    with pytest.raises(ValueError, match="target valid runoff cells"):
        delineate_river_catchments(
            runoff_layer([[1.0, None]]),
            (((0, 1), None),),
            (("river", ((0, 0),)),),
            cell_size_m=10.0,
        )


def test_overlapping_reach_cells_are_rejected():
    with pytest.raises(ValueError, match="must not overlap"):
        delineate_river_catchments(
            runoff_layer([[1.0, 1.0]]),
            ((None, None),),
            (("a", ((0, 0),)), ("b", ((0, 0),))),
            cell_size_m=10.0,
        )


def test_unknown_or_invalid_downstream_cycle_is_rejected():
    with pytest.raises(ValueError, match="acyclic"):
        delineate_river_catchments(
            runoff_layer([[1.0, 1.0, 1.0]]),
            (((0, 1), (0, 0), None),),
            (("river", ((0, 2),)),),
            cell_size_m=10.0,
        )


def test_shape_and_cell_size_validation():
    with pytest.raises(ValueError, match="dimensions"):
        delineate_river_catchments(
            runoff_layer([[1.0, 1.0]]),
            ((None,),),
            (("river", ((0, 0),)),),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="finite and positive"):
        delineate_river_catchments(
            runoff_layer([[1.0]]),
            ((None,),),
            (("river", ((0, 0),)),),
            cell_size_m=0.0,
        )


def test_duplicate_reach_ids_and_invalid_reach_cells_are_rejected():
    with pytest.raises(ValueError, match="reach IDs must be unique"):
        delineate_river_catchments(
            runoff_layer([[1.0]]),
            ((None,),),
            (("r", ((0, 0),)), ("r", ((0, 0),))),
            cell_size_m=10.0,
        )
    with pytest.raises(ValueError, match="in-bounds"):
        delineate_river_catchments(
            runoff_layer([[1.0]]),
            ((None,),),
            (("r", ((1, 0),)),),
            cell_size_m=10.0,
        )


def test_negative_runoff_is_rejected():
    with pytest.raises(ValueError, match="non-negative"):
        delineate_river_catchments(
            runoff_layer([[-1.0]]),
            ((None,),),
            (("r", ((0, 0),)),),
            cell_size_m=10.0,
        )
