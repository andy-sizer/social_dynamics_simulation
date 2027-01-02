"""Tests for independent storm lifecycle and rainfall composition."""

import pytest

from social_dynamics_simulation.environment.storms.collection import (
    StormCollectionPlan,
    StormInstancePlan,
    StormLifecycleTransition,
    StormTrackFix,
    compose_storm_rainfall,
)
from social_dynamics_simulation.environment.storms.model import StormState
from social_dynamics_simulation.geography.world import build_demo_world


def storm(storm_id, row, column, peak=8.0):
    return StormState(
        storm_id=storm_id,
        centre_row=row,
        centre_column=column,
        radius_cells=3.0,
        peak_rainfall_mm_per_tick=peak,
    )


def instance(storm_id, state, start=0, end=3, track=()):
    return StormInstancePlan(
        storm_id,
        state,
        (
            StormLifecycleTransition(start, "start"),
            StormLifecycleTransition(end, "end"),
        ),
        track,
    )


def test_two_storms_have_independent_lifecycles_and_tracks():
    world = build_demo_world()
    first = instance(
        "alpha",
        storm("alpha", 3.0, 3.0),
        track=(StormTrackFix(1, 3.0, 4.0, 0.0, 0.5),),
    )
    second = instance(
        "beta",
        storm("beta", 7.0, 7.0, 5.0),
        start=1,
        end=4,
    )
    frames = compose_storm_rainfall(
        world, StormCollectionPlan((second, first), 5, "additive")
    )
    assert [frame.tick for frame in frames] == list(range(5))
    assert tuple(name for name, _ in frames[1].per_storm_peak_rainfall_mm) == (
        "alpha",
        "beta",
    )
    assert dict(frames[0].per_storm_peak_rainfall_mm)["beta"] == 0.0
    assert dict(frames[4].per_storm_peak_rainfall_mm)["alpha"] == 0.0
    assert dict(frames[3].per_storm_peak_rainfall_mm)["beta"] > 0.0


def test_overlap_policy_is_explicit_and_deterministic():
    world = build_demo_world()
    first = instance("alpha", storm("alpha", 4.0, 4.0))
    second = instance("beta", storm("beta", 4.0, 4.0, peak=5.0))
    additive = compose_storm_rainfall(
        world, StormCollectionPlan((first, second), 4, "additive")
    )
    maximum = compose_storm_rainfall(
        world, StormCollectionPlan((second, first), 4, "maximum")
    )
    add_centre = additive[0].rainfall.values[4][4]
    max_centre = maximum[0].rainfall.values[4][4]
    assert add_centre == pytest.approx(13.0)
    assert max_centre == pytest.approx(8.0)
    assert add_centre > max_centre


def test_intensity_change_is_scoped_to_its_storm():
    world = build_demo_world()
    alpha = StormInstancePlan(
        "alpha",
        storm("alpha", 4.0, 4.0),
        (
            StormLifecycleTransition(0, "start"),
            StormLifecycleTransition(2, "intensity_change", 2.0),
            StormLifecycleTransition(4, "end"),
        ),
    )
    beta = instance("beta", storm("beta", 4.0, 4.0), end=4)
    frames = compose_storm_rainfall(
        world, StormCollectionPlan((alpha, beta), 5, "additive")
    )
    alpha_totals = [dict(frame.per_storm_peak_rainfall_mm)["alpha"] for frame in frames]
    beta_totals = [dict(frame.per_storm_peak_rainfall_mm)["beta"] for frame in frames]
    assert alpha_totals[2] == pytest.approx(alpha_totals[1] * 2.0)
    assert beta_totals[2] == pytest.approx(beta_totals[1])


@pytest.mark.parametrize(
    "lifecycle",
    [
        (StormLifecycleTransition(0, "start"),),
        (
            StormLifecycleTransition(2, "start"),
            StormLifecycleTransition(1, "end"),
        ),
        (
            StormLifecycleTransition(0, "start"),
            StormLifecycleTransition(2, "end"),
            StormLifecycleTransition(3, "end"),
        ),
        (
            StormLifecycleTransition(0, "start"),
            StormLifecycleTransition(1, "intensity_change", 1.2),
            StormLifecycleTransition(1, "end"),
        ),
    ],
)
def test_invalid_storm_lifecycle_is_rejected(lifecycle):
    with pytest.raises(ValueError):
        StormInstancePlan("alpha", storm("alpha", 2.0, 2.0), lifecycle)


def test_track_fixes_must_be_inside_the_storm_active_interval():
    with pytest.raises(ValueError, match="strictly inside"):
        StormInstancePlan(
            "alpha",
            storm("alpha", 2.0, 2.0),
            (
                StormLifecycleTransition(0, "start"),
                StormLifecycleTransition(3, "end"),
            ),
            (StormTrackFix(3, 2.0, 2.0, 0.0, 0.0),),
        )


def test_collection_rejects_duplicate_ids_and_unknown_composition_policy():
    alpha = instance("alpha", storm("alpha", 2.0, 2.0))
    with pytest.raises(ValueError, match="unique"):
        StormCollectionPlan((alpha, alpha), 4)
    with pytest.raises(ValueError, match="composition_policy"):
        StormCollectionPlan((alpha,), 4, "average")


def test_composition_preserves_world_nodata_cells():
    world = build_demo_world()
    alpha = instance("alpha", storm("alpha", 4.0, 4.0))
    frame = compose_storm_rainfall(world, StormCollectionPlan((alpha,), 4))[0]
    for row_index, row in enumerate(world.elevation.values):
        for column_index, value in enumerate(row):
            if value is None:
                assert frame.rainfall.values[row_index][column_index] is None


def test_storm_collection_fingerprint_is_order_independent_and_policy_sensitive():
    alpha = instance("alpha", storm("alpha", 2.0, 2.0))
    beta = instance("beta", storm("beta", 5.0, 5.0))
    first = StormCollectionPlan((alpha, beta), 5, "additive")
    reordered = StormCollectionPlan((beta, alpha), 5, "additive")
    maximum = StormCollectionPlan((alpha, beta), 5, "maximum")
    assert first.fingerprint == reordered.fingerprint
    assert first.fingerprint != maximum.fingerprint
    assert len(first.fingerprint) == 64


@pytest.mark.parametrize(
    "kwargs",
    [
        {"tick": -1, "action": "start"},
        {"tick": 0, "action": "unknown"},
        {"tick": 0, "action": "intensity_change", "intensity_multiplier": -1.0},
        {"tick": 0, "action": "intensity_change", "intensity_multiplier": float("nan")},
        {"tick": 0, "action": "start", "intensity_multiplier": 1.0},
    ],
)
def test_invalid_lifecycle_transition_fields_are_rejected(kwargs):
    with pytest.raises((TypeError, ValueError)):
        StormLifecycleTransition(**kwargs)


@pytest.mark.parametrize(
    "kwargs",
    [
        {
            "tick": -1,
            "centre_row": 0,
            "centre_column": 0,
            "velocity_rows_per_tick": 0,
            "velocity_columns_per_tick": 0,
        },
        {
            "tick": 1,
            "centre_row": True,
            "centre_column": 0,
            "velocity_rows_per_tick": 0,
            "velocity_columns_per_tick": 0,
        },
        {
            "tick": 1,
            "centre_row": 0,
            "centre_column": 0,
            "velocity_rows_per_tick": 0,
            "velocity_columns_per_tick": float("inf"),
        },
    ],
)
def test_invalid_track_fix_fields_are_rejected(kwargs):
    with pytest.raises(ValueError):
        StormTrackFix(**kwargs)


def test_storm_instance_rejects_identity_and_structure_errors():
    state = storm("alpha", 2.0, 2.0)
    valid = (
        StormLifecycleTransition(0, "start"),
        StormLifecycleTransition(3, "end"),
    )
    with pytest.raises(ValueError, match="non-empty"):
        StormInstancePlan(" ", state, valid)
    with pytest.raises(ValueError, match="match"):
        StormInstancePlan("beta", state, valid)
    with pytest.raises(ValueError, match="non-empty"):
        StormInstancePlan("alpha", state, ())
    with pytest.raises(TypeError, match="tuple"):
        StormInstancePlan("alpha", state, list(valid))
    with pytest.raises(ValueError, match="ordered"):
        StormInstancePlan(
            "alpha",
            state,
            (StormLifecycleTransition(3, "end"), StormLifecycleTransition(0, "start")),
        )
    with pytest.raises(ValueError, match="exactly one start"):
        StormInstancePlan(
            "alpha",
            state,
            (
                StormLifecycleTransition(0, "start"),
                StormLifecycleTransition(1, "start"),
            ),
        )


def test_storm_instance_rejects_invalid_intensity_and_track_sequences():
    state = storm("alpha", 2.0, 2.0)
    with pytest.raises(ValueError, match="follow start"):
        StormInstancePlan(
            "alpha",
            state,
            (
                StormLifecycleTransition(0, "start"),
                StormLifecycleTransition(3, "end"),
                StormLifecycleTransition(4, "intensity_change", 2.0),
            ),
        )
    with pytest.raises(ValueError, match="only one intensity change"):
        StormInstancePlan(
            "alpha",
            state,
            (
                StormLifecycleTransition(0, "start"),
                StormLifecycleTransition(1, "intensity_change", 1.5),
                StormLifecycleTransition(1, "intensity_change", 2.0),
                StormLifecycleTransition(3, "end"),
            ),
        )
    valid = (
        StormLifecycleTransition(0, "start"),
        StormLifecycleTransition(3, "end"),
    )
    with pytest.raises(TypeError, match="tuple"):
        StormInstancePlan("alpha", state, valid, [StormTrackFix(1, 2, 2, 0, 0)])
    with pytest.raises(ValueError, match="ordered"):
        StormInstancePlan(
            "alpha",
            state,
            valid,
            (StormTrackFix(2, 2, 2, 0, 0), StormTrackFix(1, 3, 3, 0, 0)),
        )
    with pytest.raises(ValueError, match="only one track fix per tick"):
        StormInstancePlan(
            "alpha",
            state,
            valid,
            (StormTrackFix(1, 2, 2, 0, 0), StormTrackFix(1, 3, 3, 0, 0)),
        )


def test_collection_plan_rejects_invalid_shape_horizon_and_storm_end():
    alpha = instance("alpha", storm("alpha", 2.0, 2.0))
    with pytest.raises(ValueError, match="non-empty"):
        StormCollectionPlan((), 4)
    with pytest.raises(TypeError, match="StormInstancePlan"):
        StormCollectionPlan((object(),), 4)
    with pytest.raises(ValueError, match="positive"):
        StormCollectionPlan((alpha,), 0)
    with pytest.raises(ValueError, match="before"):
        StormCollectionPlan((alpha,), 3)
    with pytest.raises(TypeError):
        compose_storm_rainfall(build_demo_world(), object())
    with pytest.raises(TypeError):
        compose_storm_rainfall(object(), StormCollectionPlan((alpha,), 4))


def test_delayed_storm_does_not_move_before_its_start_tick():
    world = build_demo_world()
    delayed = StormInstancePlan(
        "delayed",
        StormState(
            "delayed",
            centre_row=4.0,
            centre_column=2.0,
            radius_cells=2.0,
            peak_rainfall_mm_per_tick=7.0,
            velocity_columns_per_tick=1.0,
        ),
        (
            StormLifecycleTransition(2, "start"),
            StormLifecycleTransition(4, "end"),
        ),
    )
    frames = compose_storm_rainfall(world, StormCollectionPlan((delayed,), 5))
    assert frames[2].rainfall.values[4][2] == pytest.approx(7.0)
    assert frames[3].rainfall.values[4][3] == pytest.approx(7.0)
