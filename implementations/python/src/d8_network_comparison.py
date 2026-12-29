"""Compare canonical D8 downstream graphs without claiming hydrological accuracy."""

from __future__ import annotations

from dataclasses import dataclass

from geography_world import Cell, GridSpec


@dataclass(frozen=True, slots=True)
class D8NetworkComparison:
    """Exact-link and outlet differences between two D8 graphs."""

    valid_cell_count: int
    first_edge_count: int
    second_edge_count: int
    shared_link_source_count: int
    same_downstream_link_count: int
    changed_downstream_link_count: int
    first_outlet_count: int
    second_outlet_count: int
    newly_created_outlet_count: int
    newly_connected_source_count: int
    edge_intersection_count: int
    edge_union_count: int
    edge_jaccard_fraction: float
    exact_link_agreement_fraction: float


def compare_d8_downstream_graphs(
    first_graph: tuple[tuple[Cell | None, ...], ...],
    second_graph: tuple[tuple[Cell | None, ...], ...],
    valid_cells: frozenset[Cell],
    grid: GridSpec,
) -> D8NetworkComparison:
    """Compare directed D8 edges over the same explicit valid-cell domain.

    Exact-link agreement means that a source cell points to the same immediate
    downstream cell in both graphs. It is not an angular flow-direction score.
    Edge Jaccard compares sets of directed (source, target) cell pairs. Both
    metrics describe graph change, not hydrological correctness.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(valid_cells, frozenset):
        raise TypeError("valid_cells must be a frozenset")
    for cell in valid_cells:
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            or not grid.contains(cell)
        ):
            raise ValueError("valid_cells must contain in-grid integer cells")

    def validate_graph(
        graph: tuple[tuple[Cell | None, ...], ...],
    ) -> dict[Cell, Cell | None]:
        if not isinstance(graph, tuple) or len(graph) != grid.rows:
            raise ValueError("D8 graph dimensions must match grid")
        if any(
            not isinstance(row, tuple) or len(row) != grid.columns
            for row in graph
        ):
            raise ValueError("D8 graph dimensions must match grid")
        links: dict[Cell, Cell | None] = {}
        for row in range(grid.rows):
            for column in range(grid.columns):
                source = (row, column)
                target = graph[row][column]
                if source not in valid_cells:
                    if target is not None:
                        raise ValueError("no-data source cells cannot have D8 links")
                    continue
                if target is None:
                    links[source] = None
                    continue
                if (
                    not isinstance(target, tuple)
                    or len(target) != 2
                    or any(type(index) is not int for index in target)
                    or not grid.contains(target)
                    or target not in valid_cells
                ):
                    raise ValueError("D8 links must target valid in-grid cells")
                if target == source:
                    raise ValueError("D8 links cannot target the source cell")
                links[source] = target
        return links

    first_links = validate_graph(first_graph)
    second_links = validate_graph(second_graph)
    first_edges = {
        (source, target)
        for source, target in first_links.items()
        if target is not None
    }
    second_edges = {
        (source, target)
        for source, target in second_links.items()
        if target is not None
    }
    shared_sources = {
        source
        for source in valid_cells
        if first_links[source] is not None and second_links[source] is not None
    }
    same_links = sum(
        first_links[source] == second_links[source] for source in shared_sources
    )
    changed_links = len(shared_sources) - same_links
    first_outlets = sum(target is None for target in first_links.values())
    second_outlets = sum(target is None for target in second_links.values())
    newly_created_outlets = sum(
        first_links[source] is not None and second_links[source] is None
        for source in valid_cells
    )
    newly_connected_sources = sum(
        first_links[source] is None and second_links[source] is not None
        for source in valid_cells
    )
    intersection_count = len(first_edges & second_edges)
    union_count = len(first_edges | second_edges)
    edge_jaccard = intersection_count / union_count if union_count else 1.0
    link_agreement = same_links / len(shared_sources) if shared_sources else 1.0

    return D8NetworkComparison(
        valid_cell_count=len(valid_cells),
        first_edge_count=len(first_edges),
        second_edge_count=len(second_edges),
        shared_link_source_count=len(shared_sources),
        same_downstream_link_count=same_links,
        changed_downstream_link_count=changed_links,
        first_outlet_count=first_outlets,
        second_outlet_count=second_outlets,
        newly_created_outlet_count=newly_created_outlets,
        newly_connected_source_count=newly_connected_sources,
        edge_intersection_count=intersection_count,
        edge_union_count=union_count,
        edge_jaccard_fraction=edge_jaccard,
        exact_link_agreement_fraction=link_agreement,
    )
