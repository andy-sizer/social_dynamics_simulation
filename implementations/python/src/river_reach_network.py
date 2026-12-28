"""Conservative routing over an explicit directed river-reach network.

Catchment runoff enters exactly once at its declared outlet reach. Each reach
has at most one downstream reach; multiple upstream reaches may converge at
a confluence. Routing is instantaneous within one accounting interval and
does not infer discharge, travel time, channel storage or flood extent.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

Cell = tuple[int, int]


def _nonempty_id(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _volume(value: float, name: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{name} must be a finite non-negative number")
    return float(value)


@dataclass(frozen=True, slots=True)
class RiverReachLink:
    """One reach and its optional immediate downstream reach."""

    reach_id: str
    downstream_reach_id: str | None = None

    def __post_init__(self) -> None:
        _nonempty_id(self.reach_id, "reach_id")
        if self.downstream_reach_id is not None:
            _nonempty_id(self.downstream_reach_id, "downstream_reach_id")
            if self.downstream_reach_id == self.reach_id:
                raise ValueError("a reach cannot drain to itself")


@dataclass(frozen=True, slots=True)
class CatchmentRunoff:
    """One non-overlapping catchment's runoff volume entering one reach."""

    catchment_id: str
    outlet_reach_id: str
    runoff_volume_m3: float
    source_cells: tuple[Cell, ...]

    def __post_init__(self) -> None:
        _nonempty_id(self.catchment_id, "catchment_id")
        _nonempty_id(self.outlet_reach_id, "outlet_reach_id")
        _volume(self.runoff_volume_m3, "runoff_volume_m3")
        if not isinstance(self.source_cells, tuple) or not self.source_cells:
            raise ValueError("source_cells must be a non-empty tuple")
        for cell in self.source_cells:
            if (
                not isinstance(cell, tuple)
                or len(cell) != 2
                or any(type(index) is not int or index < 0 for index in cell)
            ):
                raise ValueError("source_cells must contain non-negative integer cells")
        if len(set(self.source_cells)) != len(self.source_cells):
            raise ValueError("source_cells must be unique within a catchment")


@dataclass(frozen=True, slots=True)
class RiverNetworkRoutingResult:
    """Per-reach routed volumes and whole-network conservation diagnostics."""

    schema_version: str
    reach_inflow_volumes_m3: tuple[tuple[str, float], ...]
    reach_outflow_volumes_m3: tuple[tuple[str, float], ...]
    terminal_reach_ids: tuple[str, ...]
    total_catchment_input_m3: float
    total_terminal_export_m3: float
    balance_error_m3: float

    def __post_init__(self) -> None:
        if self.schema_version != "sds-river-network-routing-v1":
            raise ValueError("unsupported river-network routing schema")
        for name, value in (
            ("total_catchment_input_m3", self.total_catchment_input_m3),
            ("total_terminal_export_m3", self.total_terminal_export_m3),
            ("balance_error_m3", self.balance_error_m3),
        ):
            if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
                raise ValueError(f"{name} must be finite")
        if min(self.total_catchment_input_m3, self.total_terminal_export_m3) < 0:
            raise ValueError("network volumes must be non-negative")
        tolerance = max(1e-12, self.total_catchment_input_m3 * 1e-12)
        if abs(self.balance_error_m3) > tolerance:
            raise ValueError("river-network water balance does not close")


def route_river_network(
    reaches: tuple[RiverReachLink, ...],
    catchments: tuple[CatchmentRunoff, ...],
) -> RiverNetworkRoutingResult:
    """Route each catchment input once through an acyclic reach network.

    Reach outflow equals total reach inflow for this zero-storage routing
    increment. The full outflow is passed to the declared downstream reach,
    or exported at a terminal reach. Catchment source-cell sets must be
    disjoint, preventing overlapping catchment inputs from being counted
    twice. The function does not derive those inputs from D8 accumulation.
    """
    if not isinstance(reaches, tuple) or not reaches:
        raise ValueError("reaches must be a non-empty tuple")
    if not isinstance(catchments, tuple):
        raise ValueError("catchments must be a tuple")
    reach_by_id: dict[str, RiverReachLink] = {}
    for reach in reaches:
        if not isinstance(reach, RiverReachLink):
            raise TypeError("reaches must contain RiverReachLink values")
        if reach.reach_id in reach_by_id:
            raise ValueError("reach IDs must be unique")
        reach_by_id[reach.reach_id] = reach
    for reach in reaches:
        target = reach.downstream_reach_id
        if target is not None and target not in reach_by_id:
            raise ValueError(f"unknown downstream reach: {target}")

    catchment_ids: set[str] = set()
    assigned_cells: set[Cell] = set()
    for catchment in catchments:
        if not isinstance(catchment, CatchmentRunoff):
            raise TypeError("catchments must contain CatchmentRunoff values")
        if catchment.catchment_id in catchment_ids:
            raise ValueError("catchment IDs must be unique")
        catchment_ids.add(catchment.catchment_id)
        if catchment.outlet_reach_id not in reach_by_id:
            raise ValueError(
                f"unknown catchment outlet reach: {catchment.outlet_reach_id}"
            )
        overlap = assigned_cells.intersection(catchment.source_cells)
        if overlap:
            raise ValueError("catchment source cells must not overlap")
        assigned_cells.update(catchment.source_cells)

    upstream_count = {reach_id: 0 for reach_id in reach_by_id}
    for reach in reaches:
        if reach.downstream_reach_id is not None:
            upstream_count[reach.downstream_reach_id] += 1

    # Kahn ordering is deterministic and also rejects cycles.
    ready = deque(
        sorted(
            reach_id
            for reach_id, count in upstream_count.items()
            if count == 0
        )
    )
    order: list[str] = []
    while ready:
        reach_id = ready.popleft()
        order.append(reach_id)
        target = reach_by_id[reach_id].downstream_reach_id
        if target is not None:
            upstream_count[target] -= 1
            if upstream_count[target] == 0:
                ready.append(target)
    if len(order) != len(reach_by_id):
        raise ValueError("river reach network must be acyclic")

    inflow = {reach_id: 0.0 for reach_id in reach_by_id}
    for catchment in catchments:
        inflow[catchment.outlet_reach_id] += catchment.runoff_volume_m3

    for reach_id in order:
        target = reach_by_id[reach_id].downstream_reach_id
        if target is not None:
            inflow[target] += inflow[reach_id]

    outflow = dict(inflow)
    terminals = tuple(
        sorted(
            reach_id
            for reach_id, reach in reach_by_id.items()
            if reach.downstream_reach_id is None
        )
    )
    total_input = sum(item.runoff_volume_m3 for item in catchments)
    total_export = sum(outflow[reach_id] for reach_id in terminals)
    balance_error = total_input - total_export
    return RiverNetworkRoutingResult(
        schema_version="sds-river-network-routing-v1",
        reach_inflow_volumes_m3=tuple(
            (reach_id, inflow[reach_id]) for reach_id in sorted(inflow)
        ),
        reach_outflow_volumes_m3=tuple(
            (reach_id, outflow[reach_id]) for reach_id in sorted(outflow)
        ),
        terminal_reach_ids=terminals,
        total_catchment_input_m3=total_input,
        total_terminal_export_m3=total_export,
        balance_error_m3=balance_error,
    )
