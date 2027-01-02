"""Deterministic basin partition diagnostics for directed D8 drainage graphs."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from social_dynamics_simulation.geography.world import Cell, GridSpec


@dataclass(frozen=True, slots=True)
class D8BasinPartition:
    """Terminal-root labels and basin sizes for one directed D8 graph."""

    basin_labels: tuple[tuple[Cell | None, ...], ...] | None
    terminal_cells: tuple[Cell, ...]
    outlet_cells: tuple[Cell, ...]
    sink_cells: tuple[Cell, ...]
    basin_sizes: tuple[tuple[Cell, int], ...]
    valid_cell_count: int


def partition_d8_basins(
    downstream_cells: tuple[tuple[Cell | None, ...], ...],
    valid_cells: frozenset[Cell],
    grid: GridSpec,
    *,
    outlet_cells: frozenset[Cell] = frozenset(),
    include_labels: bool = True,
) -> D8BasinPartition:
    """Assign every valid cell to its reachable terminal D8 cell.

    Outlet classification is explicit: supplied terminal cells are outlets;
    other terminal cells are sinks. This is a graph diagnostic, not validation.
    """
    if not isinstance(grid, GridSpec):
        raise TypeError("grid must be a GridSpec")
    if not isinstance(downstream_cells, tuple) or len(downstream_cells) != grid.rows:
        raise ValueError("downstream_cells dimensions must match grid")
    if any(
        not isinstance(row, tuple) or len(row) != grid.columns
        for row in downstream_cells
    ):
        raise ValueError("downstream_cells dimensions must match grid")
    if not isinstance(valid_cells, frozenset) or not isinstance(outlet_cells, frozenset):
        raise TypeError("valid_cells and outlet_cells must be frozensets")
    if not isinstance(include_labels, bool):
        raise ValueError("include_labels must be a boolean")
    for cell in valid_cells | outlet_cells:
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(type(index) is not int for index in cell)
            or not grid.contains(cell)
        ):
            raise ValueError("cell sets must contain in-grid integer cells")
    if not outlet_cells <= valid_cells:
        raise ValueError("outlet_cells must be a subset of valid_cells")

    upstream_count = {cell: 0 for cell in valid_cells}
    downstream: dict[Cell, Cell | None] = {}
    for cell in valid_cells:
        target = downstream_cells[cell[0]][cell[1]]
        if target is None:
            downstream[cell] = None
            continue
        if (
            not isinstance(target, tuple)
            or len(target) != 2
            or any(type(index) is not int for index in target)
            or target not in valid_cells
        ):
            raise ValueError("D8 links must target valid in-grid cells")
        if target == cell:
            raise ValueError("D8 links cannot target the source cell")
        if max(abs(target[0] - cell[0]), abs(target[1] - cell[1])) != 1:
            raise ValueError("D8 links must connect adjacent cells")
        downstream[cell] = target
        upstream_count[target] += 1

    ready = deque(
        sorted(cell for cell, count in upstream_count.items() if count == 0)
    )
    order: list[Cell] = []
    while ready:
        cell = ready.popleft()
        order.append(cell)
        target = downstream[cell]
        if target is not None:
            upstream_count[target] -= 1
            if upstream_count[target] == 0:
                ready.append(target)
    if len(order) != len(valid_cells):
        raise ValueError("D8 downstream graph must be acyclic")

    terminals = tuple(
        sorted(cell for cell in valid_cells if downstream[cell] is None)
    )
    if not outlet_cells <= set(terminals):
        raise ValueError("outlet_cells must be terminal cells")
    basin_for: dict[Cell, Cell] = {}
    for cell in reversed(order):
        target = downstream[cell]
        basin_for[cell] = cell if target is None else basin_for[target]
    sizes: dict[Cell, int] = {}
    for terminal in basin_for.values():
        sizes[terminal] = sizes.get(terminal, 0) + 1
    labels = (
        tuple(
            tuple(
                basin_for[(row, column)]
                if (row, column) in valid_cells
                else None
                for column in range(grid.columns)
            )
            for row in range(grid.rows)
        )
        if include_labels
        else None
    )
    outlets = tuple(sorted(outlet_cells))
    sinks = tuple(cell for cell in terminals if cell not in outlet_cells)
    return D8BasinPartition(
        basin_labels=labels,
        terminal_cells=terminals,
        outlet_cells=outlets,
        sink_cells=sinks,
        basin_sizes=tuple(sorted(sizes.items())),
        valid_cell_count=len(valid_cells),
    )