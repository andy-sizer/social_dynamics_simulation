"""Deterministic composition of independently identified storm instances.

This module is a pure forcing planner. It does not own simulation time or
mutate a runtime. Every storm has its own lifecycle and track; one explicit
composition policy produces the rainfall raster consumed by the water process.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, replace
from typing import Literal

from social_dynamics_simulation.environment.storms.model import (
    StormState,
    advance_storm,
    rainfall_field,
)
from social_dynamics_simulation.geography.world import RasterLayer, World


StormCompositionPolicy = Literal["additive", "maximum"]


@dataclass(frozen=True, slots=True)
class StormLifecycleTransition:
    """One transition belonging to a single storm identity."""

    tick: int
    action: Literal["start", "intensity_change", "end"]
    intensity_multiplier: float | None = None

    def __post_init__(self) -> None:
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("storm transition tick must be a non-negative integer")
        if not isinstance(self.action, str) or self.action not in {
            "start",
            "intensity_change",
            "end",
        }:
            raise ValueError("unsupported storm lifecycle action")
        if self.action == "intensity_change":
            value = self.intensity_multiplier
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value < 0
            ):
                raise ValueError("intensity multiplier must be finite and non-negative")
        elif self.intensity_multiplier is not None:
            raise ValueError("only intensity changes accept an intensity multiplier")


@dataclass(frozen=True, slots=True)
class StormTrackFix:
    """Absolute model-grid position and velocity update for one storm."""

    tick: int
    centre_row: float
    centre_column: float
    velocity_rows_per_tick: float
    velocity_columns_per_tick: float

    def __post_init__(self) -> None:
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("track-fix tick must be a non-negative integer")
        for name, value in (
            ("centre_row", self.centre_row),
            ("centre_column", self.centre_column),
            ("velocity_rows_per_tick", self.velocity_rows_per_tick),
            ("velocity_columns_per_tick", self.velocity_columns_per_tick),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):
                raise ValueError(f"{name} must be a finite number")


@dataclass(frozen=True, slots=True)
class StormInstancePlan:
    """Independent initial conditions, lifecycle and track for one storm."""

    storm_id: str
    initial_state: StormState
    lifecycle: tuple[StormLifecycleTransition, ...]
    track_fixes: tuple[StormTrackFix, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.storm_id, str) or not self.storm_id.strip():
            raise ValueError("storm_id must be a non-empty string")
        if not isinstance(self.initial_state, StormState):
            raise TypeError("initial_state must be a StormState")
        if self.initial_state.storm_id != self.storm_id:
            raise ValueError("storm_id must match the initial StormState identity")
        if not isinstance(self.lifecycle, tuple):
            raise TypeError("lifecycle must be a tuple")
        if not self.lifecycle:
            raise ValueError("lifecycle must be a non-empty tuple")
        if not all(
            isinstance(item, StormLifecycleTransition) for item in self.lifecycle
        ):
            raise TypeError("lifecycle must contain StormLifecycleTransition values")
        if tuple(sorted(item.tick for item in self.lifecycle)) != tuple(
            item.tick for item in self.lifecycle
        ):
            raise ValueError("storm lifecycle transitions must be ordered by tick")
        if sum(item.action == "start" for item in self.lifecycle) != 1:
            raise ValueError("each storm requires exactly one start transition")
        if sum(item.action == "end" for item in self.lifecycle) != 1:
            raise ValueError("each storm requires exactly one end transition")
        start = next(item.tick for item in self.lifecycle if item.action == "start")
        end = next(item.tick for item in self.lifecycle if item.action == "end")
        if end <= start:
            raise ValueError("storm end must occur after storm start")
        intensity_ticks = [
            item.tick for item in self.lifecycle if item.action == "intensity_change"
        ]
        start_index = next(
            index for index, item in enumerate(self.lifecycle) if item.action == "start"
        )
        if any(not start <= tick < end for tick in intensity_ticks) or any(
            item.tick == start and index < start_index
            for index, item in enumerate(self.lifecycle)
            if item.action == "intensity_change"
        ):
            raise ValueError("intensity changes must follow start and precede end")
        if len(set(intensity_ticks)) != len(intensity_ticks):
            raise ValueError("a storm may have only one intensity change per tick")
        if not isinstance(self.track_fixes, tuple):
            raise TypeError("track_fixes must be a tuple")
        if not all(isinstance(item, StormTrackFix) for item in self.track_fixes):
            raise TypeError("track_fixes must contain StormTrackFix values")
        track_ticks = [item.tick for item in self.track_fixes]
        if track_ticks != sorted(track_ticks):
            raise ValueError("storm track fixes must be ordered by tick")
        if len(set(track_ticks)) != len(track_ticks):
            raise ValueError("a storm may have only one track fix per tick")
        if any(not start < tick < end for tick in track_ticks):
            raise ValueError("track fixes must be strictly inside the active interval")


@dataclass(frozen=True, slots=True)
class StormCollectionPlan:
    """A set of independent storms and an explicit overlap composition rule."""

    storms: tuple[StormInstancePlan, ...]
    horizon_exclusive: int
    composition_policy: StormCompositionPolicy = "additive"

    def __post_init__(self) -> None:
        if not isinstance(self.storms, tuple) or not self.storms:
            raise ValueError("storms must be a non-empty tuple")
        if not all(isinstance(item, StormInstancePlan) for item in self.storms):
            raise TypeError("storms must contain StormInstancePlan values")
        ids = [item.storm_id for item in self.storms]
        if len(set(ids)) != len(ids):
            raise ValueError("storm IDs must be unique within a collection")
        if type(self.horizon_exclusive) is not int or self.horizon_exclusive <= 0:
            raise ValueError("horizon_exclusive must be a positive integer")
        if not isinstance(
            self.composition_policy, str
        ) or self.composition_policy not in {"additive", "maximum"}:
            raise ValueError("composition_policy must be additive or maximum")
        if any(
            item.lifecycle[-1].tick >= self.horizon_exclusive for item in self.storms
        ):
            raise ValueError("every storm must end before the exclusive run horizon")


    @property
    def fingerprint(self) -> str:
        """Return a canonical digest of every storm input and overlap policy."""
        payload = {
            "schema_version": "sds-storm-collection-plan-v1",
            "horizon_exclusive": self.horizon_exclusive,
            "composition_policy": self.composition_policy,
            "storms": [
                {
                    "storm_id": item.storm_id,
                    "initial_state": {
                        "centre_row": item.initial_state.centre_row,
                        "centre_column": item.initial_state.centre_column,
                        "radius_cells": item.initial_state.radius_cells,
                        "peak_rainfall_mm_per_tick": item.initial_state.peak_rainfall_mm_per_tick,
                        "velocity_rows_per_tick": item.initial_state.velocity_rows_per_tick,
                        "velocity_columns_per_tick": item.initial_state.velocity_columns_per_tick,
                        "intensity_multiplier": item.initial_state.intensity_multiplier,
                    },
                    "lifecycle": [
                        {
                            "tick": event.tick,
                            "action": event.action,
                            "intensity_multiplier": event.intensity_multiplier,
                        }
                        for event in item.lifecycle
                    ],
                    "track_fixes": [
                        {
                            "tick": fix.tick,
                            "centre_row": fix.centre_row,
                            "centre_column": fix.centre_column,
                            "velocity_rows_per_tick": fix.velocity_rows_per_tick,
                            "velocity_columns_per_tick": fix.velocity_columns_per_tick,
                        }
                        for fix in item.track_fixes
                    ],
                }
                for item in sorted(self.storms, key=lambda value: value.storm_id)
            ],
        }
        encoded = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class StormRainfallFrame:
    """One composed rainfall field and per-storm valid-cell totals."""

    tick: int
    rainfall: RasterLayer
    per_storm_peak_rainfall_mm: tuple[tuple[str, float], ...]


def compose_storm_rainfall(
    world: World, plan: StormCollectionPlan
) -> tuple[StormRainfallFrame, ...]:
    """Evaluate all storm lifecycles and compose their fields deterministically.

    Additive composition sums independently generated storm fields. Maximum
    composition takes the cell-wise maximum. Neither policy models physical
    storm-storm interaction; the selected policy is explicit in the plan.
    """
    if not isinstance(plan, StormCollectionPlan):
        raise TypeError("plan must be a StormCollectionPlan")
    if not isinstance(world, World):
        raise TypeError("world must be a World")
    ordered = tuple(sorted(plan.storms, key=lambda item: item.storm_id))
    states = {
        item.storm_id: {
            "storm": item.initial_state,
            "active": False,
            "lifecycle_cursor": 0,
            "track_cursor": 0,
        }
        for item in ordered
    }
    frames: list[StormRainfallFrame] = []
    for tick in range(plan.horizon_exclusive):
        fields: list[tuple[str, RasterLayer]] = []
        peaks: list[tuple[str, float]] = []
        for instance in ordered:
            state = states[instance.storm_id]
            storm = state["storm"]
            while state["lifecycle_cursor"] < len(instance.lifecycle):
                transition = instance.lifecycle[state["lifecycle_cursor"]]
                if transition.tick != tick:
                    break
                if transition.action == "start":
                    if state["active"]:
                        raise ValueError(f"storm {instance.storm_id} is already active")
                    state["active"] = True
                elif transition.action == "intensity_change":
                    if not state["active"]:
                        raise ValueError(f"storm {instance.storm_id} is inactive")
                    storm = replace(
                        storm,
                        intensity_multiplier=float(transition.intensity_multiplier),
                    )
                else:
                    if not state["active"]:
                        raise ValueError(f"storm {instance.storm_id} is inactive")
                    state["active"] = False
                state["lifecycle_cursor"] += 1
            while state["track_cursor"] < len(instance.track_fixes):
                fix = instance.track_fixes[state["track_cursor"]]
                if fix.tick != tick:
                    break
                if not state["active"]:
                    raise ValueError(
                        f"storm {instance.storm_id} track update while inactive"
                    )
                storm = replace(
                    storm,
                    centre_row=fix.centre_row,
                    centre_column=fix.centre_column,
                    velocity_rows_per_tick=fix.velocity_rows_per_tick,
                    velocity_columns_per_tick=fix.velocity_columns_per_tick,
                )
                state["track_cursor"] += 1
            state["storm"] = storm
            layer = rainfall_field(
                world,
                replace(
                    storm,
                    intensity_multiplier=storm.intensity_multiplier
                    if state["active"]
                    else 0.0,
                ),
            )
            valid_values = [
                value for row in layer.values for value in row if value is not None
            ]
            fields.append((instance.storm_id, layer))
            peaks.append((instance.storm_id, max(valid_values, default=0.0)))
            if state["active"]:
                state["storm"] = advance_storm(storm)
        combined_rows: list[tuple[float | None, ...]] = []
        for row_index in range(world.grid.rows):
            row_values: list[float | None] = []
            for column_index in range(world.grid.columns):
                values = [layer.values[row_index][column_index] for _, layer in fields]
                valid = [value for value in values if value is not None]
                if not valid:
                    row_values.append(None)
                elif plan.composition_policy == "additive":
                    row_values.append(sum(valid))
                else:
                    row_values.append(max(valid))
            combined_rows.append(tuple(row_values))
        frames.append(
            StormRainfallFrame(
                tick,
                RasterLayer(
                    f"composed-storm-rainfall-{tick}",
                    "rainfall",
                    "mm",
                    tuple(combined_rows),
                ),
                tuple(peaks),
            )
        )
    return tuple(frames)
