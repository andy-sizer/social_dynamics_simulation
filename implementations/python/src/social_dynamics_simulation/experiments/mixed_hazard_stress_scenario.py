"""Deterministic mixed-hazard workloads for integration and scale testing."""

from __future__ import annotations

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
    EnvironmentalEventPlan,
)


def build_mixed_hazard_plan(
    *,
    horizon_exclusive: int = 1_000,
    events_per_family: int = 10,
    rows: int = 16,
    columns: int = 16,
) -> EnvironmentalEventPlan:
    """Build an overlapping schedule containing all seven event families.

    The cyclone family uses the existing storm lifecycle handler. The other six
    families use prescribed/observed spatial event-record handlers. Footprints
    deliberately overlap to exercise dispatch and history pressure; they do
    not imply physical cross-hazard coupling.
    """
    if type(horizon_exclusive) is not int or not 10 <= horizon_exclusive <= 10_000:
        raise ValueError("horizon_exclusive must be an integer from 10 to 10000")
    if type(events_per_family) is not int or events_per_family < 2:
        raise ValueError("events_per_family must be an integer of at least 2")
    if type(rows) is not int or type(columns) is not int or rows < 4 or columns < 4:
        raise ValueError("rows and columns must both be integers of at least 4")

    events: list[EnvironmentalEvent] = [
        EnvironmentalEvent.create(
            "cyclone-000-start",
            "storm_lifecycle",
            0,
            {
                "action": "start",
                "storm_id": "demo-storm",
                "centre_row": rows / 2,
                "centre_column": columns / 2,
                "radius_cells": max(1.0, min(rows, columns) / 4),
                "peak_rainfall_mm_per_tick": 2.0,
                "velocity_rows_per_tick": 0.01,
                "velocity_columns_per_tick": 0.02,
            },
        )
    ]

    def event_tick(index: int) -> int:
        if index == 0:
            return 0
        return 1 + index * (horizon_exclusive - 2) // (events_per_family - 1)

    flood_actions = ("onset", "update", "peak", "recession", "end")
    tsunami_actions = ("arrival", "wave_update", "recession", "end")
    surge_actions = ("onset", "update", "peak", "recession", "end")
    fire_actions = (
        "ignition",
        "spread",
        "intensity_change",
        "containment",
        "extinction",
    )
    volcanic_products = ("ashfall", "lava", "pyroclastic_flow", "gas")

    for index in range(events_per_family):
        tick = event_tick(index)
        row = 1 + index % (rows - 2)
        column = 1 + (index * 3) % (columns - 2)
        cells = [[row, column], [min(rows - 2, row + 1), column]]
        sequence = f"{index:04d}"
        events.extend(
            (
                EnvironmentalEvent.create(
                    f"flood-{sequence}",
                    "river_flood_event",
                    tick,
                    {
                        "action": flood_actions[index % len(flood_actions)],
                        "affected_cells": cells,
                        "water_level_m": 1.0 + index * 0.1,
                        "discharge_m3_s": 20.0 + index,
                        "reach_id": "stress-reach",
                        "source_id": "synthetic-stress-plan",
                    },
                ),
                EnvironmentalEvent.create(
                    f"tsunami-{sequence}",
                    "tsunami_event",
                    tick,
                    {
                        "action": tsunami_actions[index % len(tsunami_actions)],
                        "affected_cells": cells,
                        "wave_height_m": 1.5 + index * 0.05,
                        "source_id": "synthetic-stress-plan",
                    },
                ),
                EnvironmentalEvent.create(
                    f"surge-{sequence}",
                    "storm_surge_event",
                    tick,
                    {
                        "action": surge_actions[index % len(surge_actions)],
                        "affected_cells": cells,
                        "surge_height_m": 0.8 + index * 0.04,
                        "tide_level_m": 0.3,
                        "wave_height_m": 0.5,
                        "source_id": "synthetic-stress-plan",
                    },
                ),
                EnvironmentalEvent.create(
                    f"volcano-{sequence}",
                    "volcanic_eruption",
                    tick,
                    {
                        "action": (
                            "eruption_start"
                            if index == 0
                            else "eruption_end"
                            if index == events_per_family - 1
                            else "product_update"
                        ),
                        "product": volcanic_products[index % len(volcanic_products)],
                        "affected_cells": cells,
                        "intensity": 1.0 + index * 0.2,
                        "intensity_unit": "kg_m2",
                        "volcano_id": "stress-volcano",
                        "source_id": "synthetic-stress-plan",
                    },
                ),
                EnvironmentalEvent.create(
                    f"earthquake-{sequence}",
                    "earthquake_event",
                    tick,
                    {
                        "action": "occur",
                        "affected_cells": cells,
                        "epicentre_row": float(row),
                        "epicentre_column": float(column),
                        "magnitude": 4.5 + (index % 4) * 0.3,
                        "depth_km": 10.0 + index,
                        "shaking_intensity": 5.0 + (index % 3),
                        "intensity_scale": "MMI",
                        "source_id": "synthetic-stress-plan",
                    },
                ),
                EnvironmentalEvent.create(
                    f"wildfire-{sequence}",
                    "wildfire_event",
                    tick,
                    {
                        "action": fire_actions[index % len(fire_actions)],
                        "affected_cells": cells,
                        "intensity": 500.0 + index * 25.0,
                        "intensity_unit": "kW_m",
                        "fire_id": "stress-fire",
                        "source_id": "synthetic-stress-plan",
                    },
                ),
            )
        )

    for index in range(1, events_per_family - 1):
        events.append(
            EnvironmentalEvent.create(
                f"cyclone-{index:04d}-intensity",
                "storm_lifecycle",
                event_tick(index),
                {
                    "action": "intensity_change",
                    "storm_id": "demo-storm",
                    "intensity_multiplier": 1.0 + index * 0.05,
                },
            )
        )
    events.append(
        EnvironmentalEvent.create(
            "cyclone-final-end",
            "storm_lifecycle",
            horizon_exclusive - 1,
            {"action": "end", "storm_id": "demo-storm"},
        )
    )
    events.sort(key=lambda event: event.tick)
    return EnvironmentalEventPlan(tuple(events), horizon_exclusive, "concurrent")
