"""Explicit-input river-reach storage and stage response.

This is a conservative reach-local accounting mechanism, not a calibrated
hydraulic routing model. Inflow and outflow volumes are supplied explicitly;
the module converts resulting channel storage into water depth for a
rectangular channel with symmetric side slopes. It is intentionally isolated
from terrain-derived catchment and network routing. It does not infer discharge,
route between reaches, or calculate flood extent.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


def _finite_nonnegative(value: float, name: str) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError(f"{name} must be a finite non-negative number")
    return float(value)


@dataclass(frozen=True, slots=True)
class RiverReachGeometry:
    """Prismatic reach geometry; side_slope_hv is horizontal per vertical."""

    reach_id: str
    length_m: float
    bottom_width_m: float
    side_slope_hv: float
    bankfull_depth_m: float

    def __post_init__(self) -> None:
        if not isinstance(self.reach_id, str) or not self.reach_id.strip():
            raise ValueError("reach_id must be a non-empty string")
        for name in ("length_m", "bottom_width_m", "bankfull_depth_m"):
            value = _finite_nonnegative(getattr(self, name), name)
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        _finite_nonnegative(self.side_slope_hv, "side_slope_hv")


@dataclass(frozen=True, slots=True)
class RiverReachState:
    """Water stored within one reach, measured as cubic metres."""

    reach_id: str
    stored_volume_m3: float

    def __post_init__(self) -> None:
        if not isinstance(self.reach_id, str) or not self.reach_id.strip():
            raise ValueError("reach_id must be a non-empty string")
        _finite_nonnegative(self.stored_volume_m3, "stored_volume_m3")


@dataclass(frozen=True, slots=True)
class RiverReachStepResult:
    """One conservative reach update and its derived water-level response."""

    state: RiverReachState
    inflow_volume_m3: float
    outflow_volume_m3: float
    water_depth_m: float
    bankfull_exceedance_m: float
    balance_error_m3: float


def _depth_from_volume(geometry: RiverReachGeometry, volume_m3: float) -> float:
    """Invert V/L = b*y + z*y² for non-negative water depth y."""
    area = volume_m3 / geometry.length_m
    if area == 0:
        return 0.0
    side = geometry.side_slope_hv
    width = geometry.bottom_width_m
    if side == 0:
        return area / width
    return (2.0 * area) / (width + math.sqrt(width * width + 4.0 * side * area))


def advance_river_reach(
    geometry: RiverReachGeometry,
    state: RiverReachState,
    *,
    inflow_volume_m3: float,
    outflow_volume_m3: float = 0.0,
) -> RiverReachStepResult:
    """Apply explicit reach inflow/outflow and derive channel water depth.

    Continuity is exact up to floating-point precision:
        initial storage + inflow = final storage + outflow

    Outflow is an explicit input in this first increment. No rating curve,
    travel time, downstream reach coupling, sediment transport or floodplain
    exchange is inferred.
    """
    if state.reach_id != geometry.reach_id:
        raise ValueError("state and geometry reach_id must match")
    inflow = _finite_nonnegative(inflow_volume_m3, "inflow_volume_m3")
    outflow = _finite_nonnegative(outflow_volume_m3, "outflow_volume_m3")
    available = state.stored_volume_m3 + inflow
    tolerance = max(1e-12, available * 1e-12)
    if outflow > available + tolerance:
        raise ValueError("outflow_volume_m3 cannot exceed available water")
    final_volume = max(0.0, available - outflow)
    depth = _depth_from_volume(geometry, final_volume)
    balance_error = available - final_volume - outflow
    next_state = RiverReachState(geometry.reach_id, final_volume)
    return RiverReachStepResult(
        state=next_state,
        inflow_volume_m3=inflow,
        outflow_volume_m3=outflow,
        water_depth_m=depth,
        bankfull_exceedance_m=max(0.0, depth - geometry.bankfull_depth_m),
        balance_error_m3=balance_error,
    )
