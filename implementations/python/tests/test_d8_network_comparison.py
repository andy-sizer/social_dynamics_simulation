"""Tests for exact D8 downstream graph comparisons."""

# ruff: noqa: I001

import pytest

from social_dynamics_simulation.geography.hydrology.d8_comparison import (
    compare_d8_downstream_graphs,
)
from social_dynamics_simulation.geography.world import GridSpec


def test_compares_changed_and_unchanged_directed_edges():
    grid = GridSpec(rows=3, columns=3, cell_size_m=100.0)
    valid = frozenset({(1, 0), (1, 1), (1, 2), (0, 1)})
    first = (
        (None, None, None),
        (None, (1, 0), (1, 1)),
        (None, None, None),
    )
    second = (
        (None, None, None),
        (None, (0, 1), (1, 1)),
        (None, None, None),
    )

    result = compare_d8_downstream_graphs(first, second, valid, grid)

    assert result.valid_cell_count == 4
    assert result.first_edge_count == 2
    assert result.second_edge_count == 2
    assert result.shared_link_source_count == 2
    assert result.same_downstream_link_count == 1
    assert result.changed_downstream_link_count == 1
    assert result.edge_intersection_count == 1
    assert result.edge_union_count == 3
    assert result.edge_jaccard_fraction == pytest.approx(1 / 3)
    assert result.exact_link_agreement_fraction == pytest.approx(0.5)


def test_counts_outlet_creation_and_newly_connected_sources():
    grid = GridSpec(rows=2, columns=2, cell_size_m=100.0)
    valid = frozenset({(0, 0), (0, 1), (1, 0), (1, 1)})
    first = (((0, 1), None), (None, None))
    second = ((None, (0, 0)), (None, None))

    result = compare_d8_downstream_graphs(first, second, valid, grid)

    assert result.first_outlet_count == 3
    assert result.second_outlet_count == 3
    assert result.newly_created_outlet_count == 1
    assert result.newly_connected_source_count == 1
    assert result.edge_intersection_count == 0
    assert result.edge_union_count == 2
    assert result.edge_jaccard_fraction == 0.0


def test_identical_empty_graphs_have_full_agreement():
    grid = GridSpec(rows=2, columns=2, cell_size_m=100.0)
    valid = frozenset({(0, 0), (0, 1)})
    graph = ((None, None), (None, None))

    result = compare_d8_downstream_graphs(graph, graph, valid, grid)

    assert result.edge_jaccard_fraction == 1.0
    assert result.exact_link_agreement_fraction == 1.0
    assert result.first_outlet_count == 2
    assert result.second_outlet_count == 2


def test_rejects_invalid_dimensions_and_links():
    grid = GridSpec(rows=2, columns=2, cell_size_m=100.0)
    valid = frozenset({(0, 0), (0, 1)})
    graph = ((None, None), (None, None))

    with pytest.raises(ValueError, match="dimensions"):
        compare_d8_downstream_graphs(((None,),), graph, valid, grid)
    with pytest.raises(ValueError, match="valid in-grid"):
        compare_d8_downstream_graphs((((1, 1), None), (None, None)), graph, valid, grid)
    with pytest.raises(ValueError, match="no-data source"):
        compare_d8_downstream_graphs(((None, None), ((0, 0), None)), graph, valid, grid)
    with pytest.raises(ValueError, match="source cell"):
        compare_d8_downstream_graphs(
            (((0, 0), None), (None, None)),
            graph,
            valid,
            grid,
        )
