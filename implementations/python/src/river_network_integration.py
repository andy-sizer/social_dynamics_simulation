"""Integrated, conservative D8-to-river water accounting for one model interval.

The sequence is explicit: terrain-based surface runoff routing, unique
D8-to-reach catchment attribution, directed reach-network propagation with
reach-local storage/stage updates, and terminal export accounting. Reach
outflow volumes are supplied explicitly by the caller; no discharge,
travel-time, floodplain or flood-extent physics is inferred.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

from geography_world import RasterLayer
from river_catchment_delineation import (
    RiverCatchmentDelineationResult,
    delineate_river_catchments,
)
from river_channel_response import (
    RiverReachGeometry,
    RiverReachState,
    RiverReachStepResult,
    advance_river_reach,
)
from river_reach_network import (
    RiverReachLink,
    route_river_network,
)
from surface_runoff_routing import (
    SurfaceRunoffRoutingResult,
    route_surface_runoff,
)


@dataclass(frozen=True, slots=True)
class IntegratedRiverAccountingResult:
    """One interval's surface, catchment, reach and whole-network diagnostics."""

    schema_version: str
    surface_routing: SurfaceRunoffRoutingResult
    catchment_delineation: RiverCatchmentDelineationResult
    reach_results: tuple[tuple[str, RiverReachStepResult], ...]
    terminal_export_volume_m3: float
    initial_reach_storage_m3: float
    final_reach_storage_m3: float
    assigned_runoff_volume_m3: float
    unassigned_runoff_volume_m3: float
    whole_network_balance_error_m3: float

    def __post_init__(self) -> None:
        if self.schema_version != "sds-integrated-river-accounting-v1":
            raise ValueError("unsupported integrated river accounting schema")
        for name, value in (
            ("terminal_export_volume_m3", self.terminal_export_volume_m3),
            ("initial_reach_storage_m3", self.initial_reach_storage_m3),
            ("final_reach_storage_m3", self.final_reach_storage_m3),
            ("assigned_runoff_volume_m3", self.assigned_runoff_volume_m3),
            ("unassigned_runoff_volume_m3", self.unassigned_runoff_volume_m3),
            ("whole_network_balance_error_m3", self.whole_network_balance_error_m3),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be finite")
        if (
            min(
                self.terminal_export_volume_m3,
                self.initial_reach_storage_m3,
                self.final_reach_storage_m3,
                self.assigned_runoff_volume_m3,
                self.unassigned_runoff_volume_m3,
            )
            < 0
        ):
            raise ValueError("integrated water volumes must be non-negative")
        tolerance = max(
            1e-12,
            (self.initial_reach_storage_m3 + self.assigned_runoff_volume_m3) * 1e-12,
        )
        if abs(self.whole_network_balance_error_m3) > tolerance:
            raise ValueError("integrated river water balance does not close")


@dataclass(frozen=True, slots=True)
class RiverNetworkContinuationState:
    """Serializable state needed to continue successive river intervals."""

    schema_version: str
    interval_index: int
    reach_states: tuple[RiverReachState, ...]

    def __post_init__(self) -> None:
        if self.schema_version != "sds-river-network-continuation-v1":
            raise ValueError("unsupported river continuation schema")
        if type(self.interval_index) is not int or self.interval_index < 0:
            raise ValueError("interval_index must be a non-negative integer")
        if not isinstance(self.reach_states, tuple) or not self.reach_states:
            raise ValueError("reach_states must be a non-empty tuple")
        ids = [state.reach_id for state in self.reach_states]
        if len(set(ids)) != len(ids):
            raise ValueError("continuation reach IDs must be unique")

    @classmethod
    def initial(
        cls, reach_states: tuple[RiverReachState, ...]
    ) -> RiverNetworkContinuationState:
        """Create the initial continuation state at interval zero."""
        return cls(
            schema_version="sds-river-network-continuation-v1",
            interval_index=0,
            reach_states=reach_states,
        )


@dataclass(frozen=True, slots=True)
class RiverNetworkIntervalResult:
    """One deterministic interval result and its next continuation state."""

    interval_index: int
    accounting: IntegratedRiverAccountingResult
    next_state: RiverNetworkContinuationState

    def __post_init__(self) -> None:
        if type(self.interval_index) is not int or self.interval_index < 0:
            raise ValueError("interval_index must be a non-negative integer")
        if self.next_state.interval_index != self.interval_index + 1:
            raise ValueError("next continuation state must advance one interval")


def _topological_order(reaches: tuple[RiverReachLink, ...]) -> tuple[str, ...]:
    by_id = {reach.reach_id: reach for reach in reaches}
    indegree = {reach_id: 0 for reach_id in by_id}
    for reach in reaches:
        if reach.downstream_reach_id is not None:
            indegree[reach.downstream_reach_id] += 1
    ready = deque(
        sorted(reach_id for reach_id, count in indegree.items() if count == 0)
    )
    order: list[str] = []
    while ready:
        reach_id = ready.popleft()
        order.append(reach_id)
        target = by_id[reach_id].downstream_reach_id
        if target is not None:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    if len(order) != len(by_id):
        raise ValueError("river reach network must be acyclic")
    return tuple(order)


def integrate_river_accounting(
    elevation: RasterLayer,
    local_runoff: RasterLayer,
    *,
    cell_size_m: float,
    reach_cells: tuple[tuple[str, tuple[tuple[int, int], ...]], ...],
    reaches: tuple[RiverReachLink, ...],
    geometries: tuple[RiverReachGeometry, ...],
    states: tuple[RiverReachState, ...],
    reach_outflow_volumes_m3: tuple[tuple[str, float], ...],
    boundary_cells_are_outlets: bool = False,
) -> IntegratedRiverAccountingResult:
    """Advance the complete explicit-input river accounting sequence once.

    Each local runoff cell is routed over the terrain and assigned to the
    first declared river cell it reaches. Catchment volumes enter their
    outlet reaches. In topological order, each reach receives its local
    catchment input plus upstream reach outflow, then updates storage/stage.
    Explicit reach outflows are passed downstream exactly once; terminal
    reach outflows are exported. Runoff not reaching a declared river remains
    explicitly unassigned. All volume terms are cubic metres.
    """
    if not isinstance(reaches, tuple) or not reaches:
        raise ValueError("reaches must be a non-empty tuple")
    if not isinstance(geometries, tuple) or not isinstance(states, tuple):
        raise ValueError("geometries and states must be tuples")
    if not isinstance(reach_outflow_volumes_m3, tuple):
        raise ValueError("reach_outflow_volumes_m3 must be a tuple")

    # This validates network identity, topology, catchment outlet references,
    # unique catchment IDs and disjoint source-cell membership.
    surface = route_surface_runoff(
        elevation,
        local_runoff,
        cell_size_m=cell_size_m,
        boundary_cells_are_outlets=boundary_cells_are_outlets,
    )
    delineation = delineate_river_catchments(
        local_runoff,
        surface.downstream_cells,
        reach_cells,
        cell_size_m=cell_size_m,
    )
    route_river_network(reaches, delineation.catchments)
    order = _topological_order(reaches)

    reach_ids = {reach.reach_id for reach in reaches}
    geometry_by_id = {item.reach_id: item for item in geometries}
    state_by_id = {item.reach_id: item for item in states}
    if len(geometry_by_id) != len(geometries) or set(geometry_by_id) != reach_ids:
        raise ValueError("exactly one geometry is required for every reach")
    if len(state_by_id) != len(states) or set(state_by_id) != reach_ids:
        raise ValueError("exactly one state is required for every reach")

    outflow_by_id: dict[str, float] = {}
    for reach_id, volume in reach_outflow_volumes_m3:
        if reach_id not in reach_ids:
            raise ValueError(f"unknown outflow reach: {reach_id}")
        if reach_id in outflow_by_id:
            raise ValueError("reach outflow entries must have unique reach IDs")
        if (
            isinstance(volume, bool)
            or not isinstance(volume, (int, float))
            or not math.isfinite(volume)
            or volume < 0
        ):
            raise ValueError("reach outflow volumes must be finite and non-negative")
        outflow_by_id[reach_id] = float(volume)
    if set(outflow_by_id) != reach_ids:
        raise ValueError("an explicit outflow volume is required for every reach")

    local_inflow = {reach_id: 0.0 for reach_id in reach_ids}
    for catchment in delineation.catchments:
        local_inflow[catchment.outlet_reach_id] += catchment.runoff_volume_m3

    downstream_by_id = {reach.reach_id: reach.downstream_reach_id for reach in reaches}
    inflow_by_id = dict(local_inflow)
    results: dict[str, RiverReachStepResult] = {}
    initial_storage = sum(item.stored_volume_m3 for item in states)
    for reach_id in order:
        result = advance_river_reach(
            geometry_by_id[reach_id],
            state_by_id[reach_id],
            inflow_volume_m3=inflow_by_id[reach_id],
            outflow_volume_m3=outflow_by_id[reach_id],
        )
        results[reach_id] = result
        downstream_id = downstream_by_id[reach_id]
        if downstream_id is not None:
            inflow_by_id[downstream_id] += result.outflow_volume_m3

    terminal_ids = tuple(
        reach_id for reach_id in order if downstream_by_id[reach_id] is None
    )
    terminal_export = sum(outflow_by_id[reach_id] for reach_id in terminal_ids)
    final_storage = sum(result.state.stored_volume_m3 for result in results.values())
    assigned_runoff = delineation.assigned_runoff_volume_m3
    balance_error = initial_storage + assigned_runoff - final_storage - terminal_export

    return IntegratedRiverAccountingResult(
        schema_version="sds-integrated-river-accounting-v1",
        surface_routing=surface,
        catchment_delineation=delineation,
        reach_results=tuple(
            (reach_id, results[reach_id]) for reach_id in sorted(results)
        ),
        terminal_export_volume_m3=terminal_export,
        initial_reach_storage_m3=initial_storage,
        final_reach_storage_m3=final_storage,
        assigned_runoff_volume_m3=assigned_runoff,
        unassigned_runoff_volume_m3=delineation.unassigned_runoff_volume_m3,
        whole_network_balance_error_m3=balance_error,
    )



def advance_river_network_interval(
    continuation: RiverNetworkContinuationState,
    elevation: RasterLayer,
    local_runoff: RasterLayer,
    *,
    cell_size_m: float,
    reach_cells: tuple[tuple[str, tuple[tuple[int, int], ...]], ...],
    reaches: tuple[RiverReachLink, ...],
    geometries: tuple[RiverReachGeometry, ...],
    reach_outflow_volumes_m3: tuple[tuple[str, float], ...],
    boundary_cells_are_outlets: bool = False,
) -> RiverNetworkIntervalResult:
    """Advance one interval from saved reach storage and return next state.

    Reusing the returned state is the explicit mechanism for successive
    intervals, restart and deterministic replay. The caller supplies each
    interval's local runoff and per-reach outflow volumes; no hidden clock or
    automatically inferred flow law is introduced.
    """
    accounting = integrate_river_accounting(
        elevation,
        local_runoff,
        cell_size_m=cell_size_m,
        reach_cells=reach_cells,
        reaches=reaches,
        geometries=geometries,
        states=continuation.reach_states,
        reach_outflow_volumes_m3=reach_outflow_volumes_m3,
        boundary_cells_are_outlets=boundary_cells_are_outlets,
    )
    next_states = tuple(result.state for _, result in accounting.reach_results)
    next_state = RiverNetworkContinuationState(
        schema_version="sds-river-network-continuation-v1",
        interval_index=continuation.interval_index + 1,
        reach_states=next_states,
    )
    return RiverNetworkIntervalResult(
        interval_index=continuation.interval_index,
        accounting=accounting,
        next_state=next_state,
    )
