"""Public API contract and property-based tests for the V2.0.4 model in V2.0.5."""
import inspect
from dataclasses import fields

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings, strategies as st

import sensitivity_runner as sensitivity
import social_dynamics as model
import targeted_interactions as targeted


def _parameters(callable_):
    return tuple(inspect.signature(callable_).parameters)


@pytest.mark.parametrize("callable_,expected", [
    (model.Config, ("population", "households", "camps", "years", "seasons_per_year",
                    "runs", "resource_abundance", "predictability", "concentration",
                    "mobility", "cooperation", "sanction_strength", "hoarding_threshold",
                    "storage_capacity_per_adult", "spoilage_rate", "skill_variation",
                    "cultural_skill_transmission", "competitive_effort", "annual_mortality",
                    "annual_birth_probability", "target_population", "subsistence_need", "seed")),
    (model.Population, ("cfg", "rng")),
    (model.gini, ("values",)),
    (model.assign_camps, ("pop", "cfg", "rng")),
    (model.season_supply, ("cfg", "rng")),
    (model.run_one, ("cfg", "seed")),
    (model.top_share, ("values", "fraction")),
    (model.run_experiment, ("cfg",)),
    (sensitivity.orthogonal_array, ("n_factors",)),
    (sensitivity.validate_design, ("design",)),
    (sensitivity.config_for, ("base", "factors", "values")),
    (sensitivity.seed_for, ("base_seed", "run_index")),
    (sensitivity.run_design_condition, ("base", "factors", "design_row", "design_id", "runs")),
    (sensitivity.ci95, ("series",)),
    (sensitivity.paired_block_contrasts, ("run_df", "factors")),
    (sensitivity.summarize, ("annual", "factors")),
    (sensitivity.make_plots, ("main_effects", "out")),
    (targeted.atomic_json, ("path", "obj")),
    (targeted.cfg_for, ("base", "pair", "bg", "v1", "v2")),
])
def test_public_api_parameter_names_are_stable(callable_, expected):
    assert _parameters(callable_) == expected


def test_config_dataclass_field_schema_matches_public_constructor():
    assert tuple(field.name for field in fields(model.Config)) == _parameters(model.Config)


def test_config_validation_contract_returns_same_instance():
    cfg = model.Config(population=12, households=3, camps=1)
    assert cfg.validate() is cfg


def test_public_model_rejects_invalid_seed_before_simulation():
    cfg = model.Config(population=12, households=3, camps=1, years=1)
    with pytest.raises(ValueError, match="seed"):
        model.run_one(cfg, -1)


def test_public_model_is_seed_reproducible():
    cfg = model.Config(population=20, households=4, camps=2, years=3,
                       target_population=20, runs=1)
    left = model.run_one(cfg, 8765)
    right = model.run_one(cfg, 8765)
    pd.testing.assert_frame_equal(left, right)


def test_sensitivity_design_contract_is_pairwise_orthogonal_for_all_supported_sizes():
    for count in range(1, 14):
        design = sensitivity.orthogonal_array(count)
        assert design.shape == (27, count)
        assert sensitivity.validate_design(design)
        for left in range(count):
            for right in range(left + 1, count):
                observed = np.zeros((3, 3), dtype=int)
                for a, b in design[:, [left, right]]:
                    observed[a, b] += 1
                np.testing.assert_array_equal(observed, np.full((3, 3), 3))


@given(st.integers(min_value=0, max_value=10**12),
       st.integers(min_value=0, max_value=10**6))
def test_seed_schedule_is_deterministic_and_collision_free_for_distinct_indices(base, index):
    assert sensitivity.seed_for(base, index) == base + index * 7919
    assert sensitivity.seed_for(base, index) >= base


@given(st.lists(st.floats(min_value=0, max_value=1e6, allow_nan=False,
                          allow_infinity=False), min_size=1, max_size=100),
       st.floats(min_value=0.01, max_value=100, allow_nan=False,
                 allow_infinity=False))
@settings(max_examples=100, deadline=None)
def test_gini_is_invariant_to_positive_rescaling(values, multiplier):
    assert model.gini(np.asarray(values) * multiplier) == pytest.approx(
        model.gini(values), abs=1e-10
    )


@given(st.integers(min_value=0, max_value=10**9))
def test_integer_validator_accepts_nonnegative_integer_domain(value):
    from input_validation import require_integer
    assert require_integer("generated_count", value) == value


@given(st.integers(min_value=-10**6, max_value=-1))
def test_integer_validator_rejects_negative_seed_domain(value):
    from input_validation import require_integer
    with pytest.raises(ValueError):
        require_integer("seed", value, minimum=0)


def test_targeted_pair_definitions_reference_only_supported_sensitivity_factors():
    assert len(targeted.PAIRS) == 3
    for pair in targeted.PAIRS:
        assert len(pair) == 2
        assert all(factor in sensitivity.FACTORS for factor in pair)
