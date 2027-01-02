"""Regression tests for the first seven environmental hazard event families."""

import pytest

from social_dynamics_simulation.experiments.environment_event_runner import (
    EnvironmentalEvent,
)
from social_dynamics_simulation.experiments.terrain_environment_event_backend import (
    EnvironmentalHazardEvent,
    EnvironmentalHazardEventHandler,
    TerrainEnvironmentEventBackend,
)


HAZARDS = (
    (
        "river_flood_event",
        {"action": "onset", "affected_cells": [[1, 1]], "water_level_m": 2.3},
    ),
    (
        "tsunami_event",
        {"action": "arrival", "affected_cells": [[1, 1]], "wave_height_m": 4.5},
    ),
    (
        "storm_surge_event",
        {"action": "onset", "affected_cells": [[1, 1]], "surge_height_m": 1.8},
    ),
    (
        "volcanic_eruption",
        {
            "action": "eruption_start",
            "product": "ashfall",
            "affected_cells": [[1, 1]],
            "intensity": 2.0,
            "intensity_unit": "kg_m2",
        },
    ),
    (
        "earthquake_event",
        {
            "action": "occur",
            "affected_cells": [[1, 1]],
            "epicentre_row": 1,
            "epicentre_column": 1,
            "magnitude": 6.2,
            "depth_km": 12.0,
            "shaking_intensity": 7.0,
            "intensity_scale": "MMI",
        },
    ),
    (
        "wildfire_event",
        {
            "action": "ignition",
            "affected_cells": [[1, 1]],
            "intensity": 2000.0,
            "intensity_unit": "kW_m",
        },
    ),
)


@pytest.mark.parametrize(("event_type", "payload"), HAZARDS)
def test_hazard_handler_translates_family_specific_spatial_event(event_type, payload):
    event = EnvironmentalEvent.create("hazard-1", event_type, 0, payload)

    translated = EnvironmentalHazardEventHandler(event_type).translate(event)

    assert isinstance(translated, EnvironmentalHazardEvent)
    assert translated.event_type == event_type
    assert translated.affected_cells == ((1, 1),)
    assert translated.action == payload["action"]


@pytest.mark.parametrize(("event_type", "payload"), HAZARDS)
def test_hazard_event_is_dispatched_and_retained_in_runtime_history(event_type, payload):
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    event = EnvironmentalEvent.create("hazard-1", event_type, 0, payload)
    backend.schedule(event)

    backend.start()
    backend.advance_to(1)
    observation = backend.observe()

    records = [
        record.observation
        for record in observation.history.records
        if record.kind == "event"
    ]
    hazard_record = next(
        record for record in records if record.event_id == "hazard-1"
    )
    assert hazard_record.event_type == f"{event_type}_recorded"
    assert hazard_record.source_subsystem == "environmental_hazard_handler"


def test_hazard_footprint_must_fit_the_active_world_grid():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    event = EnvironmentalEvent.create(
        "outside-grid",
        "tsunami_event",
        0,
        {"action": "arrival", "affected_cells": [[99, 99]], "wave_height_m": 2.0},
    )
    backend.schedule(event)

    with pytest.raises(ValueError, match="outside the world grid"):
        backend.prepare()


def test_volcanic_product_is_an_explicit_supported_product():
    event = EnvironmentalEvent.create(
        "bad-product",
        "volcanic_eruption",
        0,
        {
            "action": "eruption_start",
            "product": "generic_damage",
            "affected_cells": [[1, 1]],
            "intensity": 1.0,
            "intensity_unit": "custom",
        },
    )

    with pytest.raises(ValueError, match="volcanic product"):
        EnvironmentalHazardEventHandler("volcanic_eruption").translate(event)


def test_earthquake_requires_explicit_intensity_scale():
    event = EnvironmentalEvent.create(
        "bad-earthquake",
        "earthquake_event",
        0,
        {
            "action": "occur",
            "affected_cells": [[1, 1]],
            "epicentre_row": 1,
            "epicentre_column": 1,
            "magnitude": 5.0,
            "depth_km": 8.0,
            "shaking_intensity": 6.0,
            "intensity_scale": "unknown",
        },
    )

    with pytest.raises(ValueError, match="intensity_scale"):
        EnvironmentalHazardEventHandler("earthquake_event").translate(event)



def test_mixed_hazard_events_at_one_tick_keep_plan_order():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    events = [
        EnvironmentalEvent.create("flood", "river_flood_event", 0, HAZARDS[0][1]),
        EnvironmentalEvent.create("wave", "tsunami_event", 0, HAZARDS[1][1]),
        EnvironmentalEvent.create("surge", "storm_surge_event", 0, HAZARDS[2][1]),
        EnvironmentalEvent.create("eruption", "volcanic_eruption", 0, HAZARDS[3][1]),
        EnvironmentalEvent.create("quake", "earthquake_event", 0, HAZARDS[4][1]),
        EnvironmentalEvent.create("fire", "wildfire_event", 0, HAZARDS[5][1]),
    ]
    for event in events:
        backend.schedule(event)

    backend.start()
    backend.advance_to(1)
    observation = backend.observe()

    recorded_ids = [
        record.observation.event_id
        for record in observation.history.records
        if record.kind == "event"
        and record.observation.source_subsystem == "environmental_hazard_handler"
    ]
    assert recorded_ids == [event.event_id for event in events]


def test_earthquake_epicentre_must_fit_active_world_grid():
    backend = TerrainEnvironmentEventBackend(horizon_exclusive=2)
    event = EnvironmentalEvent.create(
        "outside-epicentre",
        "earthquake_event",
        0,
        {
            "action": "occur",
            "affected_cells": [[1, 1]],
            "epicentre_row": 99,
            "epicentre_column": 1,
            "magnitude": 5.0,
            "depth_km": 8.0,
            "shaking_intensity": 6.0,
            "intensity_scale": "MMI",
        },
    )
    backend.schedule(event)

    with pytest.raises(ValueError, match="epicentre must lie inside"):
        backend.prepare()
