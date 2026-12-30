"""Tests for explicit directed river-network water accounting."""

import pytest

from social_dynamics_simulation.geography.rivers.reach_network import (
    CatchmentRunoff,
    RiverReachLink,
    route_river_network,
)


def test_two_upstream_reaches_converge_without_double_counting():
    reaches = (
        RiverReachLink("upper-west", "main"),
        RiverReachLink("upper-east", "main"),
        RiverReachLink("main"),
    )
    catchments = (
        CatchmentRunoff("west-catchment", "upper-west", 12.0, ((0, 0), (0, 1))),
        CatchmentRunoff("east-catchment", "upper-east", 8.0, ((1, 0),)),
        CatchmentRunoff("main-catchment", "main", 5.0, ((2, 0),)),
    )

    result = route_river_network(reaches, catchments)

    assert dict(result.reach_inflow_volumes_m3) == {
        "main": 25.0,
        "upper-east": 8.0,
        "upper-west": 12.0,
    }
    assert dict(result.reach_outflow_volumes_m3)["main"] == 25.0
    assert result.terminal_reach_ids == ("main",)
    assert result.total_catchment_input_m3 == 25.0
    assert result.total_terminal_export_m3 == 25.0
    assert result.balance_error_m3 == pytest.approx(0.0)


def test_disconnected_network_components_export_independently():
    result = route_river_network(
        (RiverReachLink("a"), RiverReachLink("b")),
        (
            CatchmentRunoff("ca", "a", 2.5, ((0, 0),)),
            CatchmentRunoff("cb", "b", 4.5, ((1, 0),)),
        ),
    )
    assert result.terminal_reach_ids == ("a", "b")
    assert result.total_terminal_export_m3 == pytest.approx(7.0)


def test_empty_catchment_input_is_valid_and_exports_zero():
    result = route_river_network((RiverReachLink("outlet"),), ())
    assert result.total_catchment_input_m3 == 0.0
    assert result.total_terminal_export_m3 == 0.0


def test_catchment_source_cells_cannot_overlap():
    with pytest.raises(ValueError, match="must not overlap"):
        route_river_network(
            (RiverReachLink("r"),),
            (
                CatchmentRunoff("c1", "r", 1.0, ((0, 0),)),
                CatchmentRunoff("c2", "r", 1.0, ((0, 0),)),
            ),
        )


def test_duplicate_catchment_and_reach_ids_are_rejected():
    with pytest.raises(ValueError, match="catchment IDs"):
        route_river_network(
            (RiverReachLink("r"),),
            (
                CatchmentRunoff("c", "r", 1.0, ((0, 0),)),
                CatchmentRunoff("c", "r", 1.0, ((0, 1),)),
            ),
        )
    with pytest.raises(ValueError, match="reach IDs"):
        route_river_network((RiverReachLink("r"), RiverReachLink("r")), ())


def test_unknown_reach_references_and_cycles_are_rejected():
    with pytest.raises(ValueError, match="unknown downstream"):
        route_river_network((RiverReachLink("r", "missing"),), ())
    with pytest.raises(ValueError, match="unknown catchment outlet"):
        route_river_network(
            (RiverReachLink("r"),),
            (CatchmentRunoff("c", "missing", 1.0, ((0, 0),)),),
        )
    with pytest.raises(ValueError, match="acyclic"):
        route_river_network((RiverReachLink("a", "b"), RiverReachLink("b", "a")), ())


@pytest.mark.parametrize("volume", [-1.0, float("nan"), float("inf")])
def test_invalid_catchment_runoff_is_rejected(volume):
    with pytest.raises(ValueError, match="finite non-negative"):
        CatchmentRunoff("c", "r", volume, ((0, 0),))


def test_invalid_source_cell_is_rejected():
    with pytest.raises(ValueError, match="non-negative integer"):
        CatchmentRunoff("c", "r", 1.0, ((-1, 0),))


def test_invalid_duplicate_source_cells_within_catchment_are_rejected():
    with pytest.raises(ValueError, match="unique"):
        CatchmentRunoff("c", "r", 1.0, ((0, 0), (0, 0)))
