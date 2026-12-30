"""Public API contract and property-based tests for the V2.0.4 model in V2.0.5."""

import inspect
from dataclasses import fields

import numpy as np
import pandas as pd
import pytest
from benchmarks import run_baseline as benchmark
from hypothesis import given, settings
from hypothesis import strategies as st

import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity
import social_dynamics_simulation.legacy.v2.social_dynamics as model
import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted


def _parameters(callable_):
    return tuple(inspect.signature(callable_).parameters)


@pytest.mark.parametrize(
    "callable_,expected",
    [
        (
            model.Config,
            (
                "population",
                "households",
                "camps",
                "years",
                "seasons_per_year",
                "runs",
                "resource_abundance",
                "predictability",
                "concentration",
                "mobility",
                "cooperation",
                "sanction_strength",
                "hoarding_threshold",
                "storage_capacity_per_adult",
                "spoilage_rate",
                "skill_variation",
                "cultural_skill_transmission",
                "competitive_effort",
                "annual_mortality",
                "annual_birth_probability",
                "target_population",
                "subsistence_need",
                "seed",
            ),
        ),
        (model.Population, ("cfg", "rng")),
        (model.Population.population_size, ("self",)),
        (model.Population.validate_state, ("self",)),
        (model.Population.decay_overflow, ("self", "spoilage_rate")),
        (model.Population.update_demography, ("self",)),
        (model.gini, ("values",)),
        (model.assign_camps, ("pop", "cfg", "rng")),
        (model.season_supply, ("cfg", "rng")),
        (model.run_one, ("cfg", "seed")),
        (model.top_share, ("values", "fraction")),
        (model.run_experiment, ("cfg",)),
        (sensitivity.projective_columns, ()),
        (sensitivity.orthogonal_array, ("n_factors",)),
        (sensitivity.validate_design, ("design",)),
        (sensitivity.config_for, ("base", "factors", "values")),
        (sensitivity.seed_for, ("base_seed", "run_index")),
        (
            sensitivity.run_design_condition,
            ("base", "factors", "design_row", "design_id", "runs"),
        ),
        (sensitivity.ci95, ("series",)),
        (sensitivity.paired_block_contrasts, ("run_df", "factors")),
        (sensitivity.summarize, ("annual", "factors")),
        (sensitivity.make_plots, ("main_effects", "out")),
        (sensitivity.main, ()),
        (model.main, ()),
        (targeted.main, ()),
        (targeted.atomic_json, ("path", "obj")),
        (targeted.cfg_for, ("base", "pair", "bg", "v1", "v2")),
        (benchmark.build_config, ("years", "population", "seed")),
        (benchmark.measure, ("years", "population", "seed")),
        (benchmark.main, ()),
    ],
)
def test_public_api_parameter_names_are_stable(callable_, expected):
    assert _parameters(callable_) == expected


def test_config_dataclass_field_schema_matches_public_constructor():
    assert tuple(field.name for field in fields(model.Config)) == _parameters(
        model.Config
    )


def test_config_validation_contract_returns_same_instance():
    cfg = model.Config(population=12, households=3, camps=1)
    assert cfg.validate() is cfg


def test_public_model_rejects_invalid_seed_before_simulation():
    cfg = model.Config(population=12, households=3, camps=1, years=1)
    with pytest.raises(ValueError, match="seed"):
        model.run_one(cfg, -1)


def test_public_model_is_seed_reproducible():
    cfg = model.Config(
        population=20, households=4, camps=2, years=3, target_population=20, runs=1
    )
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


@given(
    st.integers(min_value=0, max_value=10**12),
    st.integers(min_value=0, max_value=10**6),
)
def test_seed_schedule_is_deterministic_and_collision_free_for_distinct_indices(
    base, index
):
    assert sensitivity.seed_for(base, index) == base + index * 7919
    assert sensitivity.seed_for(base, index) >= base


@given(
    st.lists(
        st.floats(min_value=0, max_value=1e6, allow_nan=False, allow_infinity=False),
        min_size=1,
        max_size=100,
    ),
    st.floats(min_value=0.01, max_value=100, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=100, deadline=None)
def test_gini_is_invariant_to_positive_rescaling(values, multiplier):
    assert model.gini(np.asarray(values) * multiplier) == pytest.approx(
        model.gini(values), abs=1e-10
    )


@given(st.integers(min_value=0, max_value=10**9))
def test_integer_validator_accepts_nonnegative_integer_domain(value):
    from social_dynamics_simulation.core.validation.input_validation import (
        require_integer,
    )

    assert require_integer("generated_count", value) == value


@given(st.integers(min_value=-(10**6), max_value=-1))
def test_integer_validator_rejects_negative_seed_domain(value):
    from social_dynamics_simulation.core.validation.input_validation import (
        require_integer,
    )

    with pytest.raises(ValueError):
        require_integer("seed", value, minimum=0)


def test_targeted_pair_definitions_reference_only_supported_sensitivity_factors():
    assert len(targeted.PAIRS) == 3
    for pair in targeted.PAIRS:
        assert len(pair) == 2
        assert all(factor in sensitivity.FACTORS for factor in pair)


@pytest.mark.parametrize(
    "bad_design",
    [
        np.zeros((26, 2), dtype=int),
        np.zeros((27, 14), dtype=int),
        np.full((27, 2), 3, dtype=int),
        np.zeros((27, 2), dtype=float),
        np.zeros((27, 2, 1), dtype=int),
    ],
)
def test_sensitivity_design_rejects_malformed_shape_or_levels(bad_design):
    with pytest.raises(ValueError):
        sensitivity.validate_design(bad_design)


@pytest.mark.parametrize(
    "factors,values",
    [
        (["mobility"], []),
        (["not_a_factor"], [0.5]),
        (["mobility", "mobility"], [0.0, 1.0]),
        (["mobility"], [0.4]),
    ],
)
def test_sensitivity_config_builder_rejects_unknown_or_misaligned_factor_inputs(
    factors, values
):
    base = model.Config(population=20, households=4, camps=2)
    with pytest.raises(ValueError):
        sensitivity.config_for(base, factors, values)


def test_sensitivity_config_builder_does_not_mutate_base_configuration():
    base = model.Config(population=20, households=4, camps=2)
    original = base.mobility
    changed = sensitivity.config_for(base, ["mobility"], [1.0])
    assert base.mobility == original
    assert changed.mobility == 1.0


def test_sensitivity_run_condition_rejects_mismatched_design_row():
    base = model.Config(population=20, households=4, camps=2, years=1)
    with pytest.raises(ValueError, match="equal lengths"):
        sensitivity.run_design_condition(base, ["mobility"], [], "OA00", 1)


def test_sensitivity_seed_schedule_rejects_invalid_integer_inputs():
    with pytest.raises(ValueError):
        sensitivity.seed_for(-1, 0)
    with pytest.raises(ValueError):
        sensitivity.seed_for(1, -1)
    with pytest.raises(ValueError):
        sensitivity.seed_for(True, 0)


def test_sensitivity_confidence_interval_rejects_infinite_observations():
    with pytest.raises(ValueError, match="finite"):
        sensitivity.ci95([1.0, float("inf")])


@pytest.mark.parametrize(
    "pair,bg,v1,v2",
    [
        (("mobility", "cooperation"), "central", 0.5, 0.75),
        (("concentration",), "central", 0.25, 0.5),
        (("concentration", "cooperation"), "unknown", 0.25, 0.75),
        (("concentration", "cooperation"), "central", 0.2, 0.75),
    ],
)
def test_targeted_config_builder_rejects_unsupported_pair_background_or_levels(
    pair, bg, v1, v2
):
    base = model.Config(population=20, households=4, camps=2)
    with pytest.raises(ValueError):
        targeted.cfg_for(base, pair, bg, v1, v2)


def test_targeted_config_builder_returns_independent_validated_configuration():
    base = model.Config(population=20, households=4, camps=2)
    changed = targeted.cfg_for(base, targeted.PAIRS[0], "central", 1.25, 7.5)
    assert changed is not base
    assert changed.resource_abundance == pytest.approx(base.resource_abundance * 1.25)
    assert base.resource_abundance == pytest.approx(1.65)


def test_targeted_atomic_json_rejects_non_finite_payload_and_cleans_temporary_file(
    tmp_path,
):
    path = tmp_path / "bad.json"
    with pytest.raises(ValueError):
        targeted.atomic_json(path, {"not_finite": float("nan")})
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []


def test_sensitivity_pipeline_integrates_design_runs_summary_and_seed_block_contrasts():
    base = model.Config(
        population=20, households=4, camps=2, years=1, target_population=20, runs=1
    )
    design = sensitivity.orthogonal_array(1)
    annual_frames = [
        sensitivity.run_design_condition(base, ["mobility"], row, f"OA{index:02d}", 1)
        for index, row in enumerate(design)
    ]
    annual = pd.concat(annual_frames, ignore_index=True)
    run_results, main_effects, interactions, summary_contrasts = sensitivity.summarize(
        annual, ["mobility"]
    )
    contrasts = sensitivity.paired_block_contrasts(run_results, ["mobility"])
    assert len(annual) == 27
    assert len(run_results) == 27
    assert set(main_effects["level"]) == {"low", "middle", "high"}
    assert len(contrasts) == 2 * len(sensitivity.METRICS)
    assert interactions.empty
    assert len(summary_contrasts) == len(contrasts)
    assert set(contrasts["independent_seed_blocks"]) == {1}


def test_seasonal_supply_log_normal_draws_recover_configured_mean():
    cfg = model.Config(
        population=10,
        households=2,
        camps=1,
        resource_abundance=1.65,
        predictability=0.75,
    )
    rng = np.random.default_rng(314159)
    samples = np.asarray([model.season_supply(cfg, rng) for _ in range(5000)])
    assert np.isfinite(samples).all()
    assert samples.mean() == pytest.approx(cfg.resource_abundance, rel=0.025)


def test_unbalanced_orthogonal_array_is_rejected():
    invalid = np.zeros((27, 2), dtype=int)
    with pytest.raises(AssertionError, match="not pairwise balanced"):
        sensitivity.validate_design(invalid)


def test_sensitivity_analysis_rejects_non_dataframe_and_missing_required_columns():
    with pytest.raises(ValueError, match="DataFrame"):
        sensitivity.summarize([], ["mobility"])
    with pytest.raises(ValueError, match="missing required columns"):
        sensitivity.summarize(pd.DataFrame([{"year": 1}]), ["mobility"])
    with pytest.raises(ValueError, match="missing required columns"):
        sensitivity.paired_block_contrasts(
            pd.DataFrame([{"run_index": 0}]), ["mobility"]
        )


def test_sensitivity_plotting_rejects_malformed_summary_before_writing(tmp_path):
    with pytest.raises(ValueError, match="missing required columns"):
        sensitivity.make_plots(pd.DataFrame([{"factor": "mobility"}]), tmp_path)
    valid = {"factor": "mobility", "parameter_value": 0.5}
    for metric in [
        "household_reserve_gini",
        "top_10pct_reserve_share",
        "food_insecurity_rate",
        "mean_reserve_per_person",
        "population",
        "overflow_stock",
    ]:
        valid[f"time_mean_{metric}_mean"] = 0.5
    with pytest.raises(ValueError, match="output directory"):
        sensitivity.make_plots(pd.DataFrame([valid]), "")


def test_orthogonal_array_rejects_boolean_factor_count():
    with pytest.raises(ValueError, match="integer"):
        sensitivity.orthogonal_array(True)


def test_run_experiment_integrates_replicates_with_documented_seed_schedule():
    cfg = model.Config(
        population=20,
        households=4,
        camps=2,
        years=2,
        target_population=20,
        runs=3,
        seed=987,
    )
    results = model.run_experiment(cfg)
    assert len(results) == cfg.years * cfg.runs
    assert set(results["run_seed"]) == {987, 987 + 7919, 987 + 2 * 7919}
    assert results.groupby("run_seed")["year"].apply(list).tolist() == [[1, 2]] * 3
    assert np.isfinite(results.select_dtypes(include=[np.number]).to_numpy()).all()


def test_sensitivity_design_validator_accepts_plain_nested_sequences():
    design = sensitivity.orthogonal_array(2).tolist()
    assert sensitivity.validate_design(design)


def test_benchmark_configuration_supports_small_population_and_validates_inputs():
    from benchmarks import run_baseline as benchmark

    cfg = benchmark.build_config(1, 1, 0)
    assert cfg.population == cfg.households == cfg.camps == cfg.target_population == 1
    with pytest.raises(ValueError):
        benchmark.build_config(0, 1, 0)
    with pytest.raises(ValueError):
        benchmark.build_config(1, 0, 0)
    with pytest.raises(ValueError):
        benchmark.build_config(1, 1, -1)


def test_benchmark_measure_runs_a_valid_small_population_smoke_workload():
    from benchmarks import run_baseline as benchmark

    result = benchmark.measure(1, 1, 42)
    assert result["status"] == "complete"
    assert result["annual_rows"] == 1
    assert result["final_population"] == 1


def test_sensitivity_cli_rejects_empty_output_path(tmp_path, monkeypatch):
    import sys

    monkeypatch.setattr(sys, "argv", ["runner", "--output", ""])
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_sensitivity_resume_rejects_malformed_manifest_json(tmp_path, monkeypatch):
    import sys

    out = tmp_path / "malformed_manifest"
    out.mkdir()
    (out / "manifest.json").write_text("{")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "runner",
            "--runs",
            "2",
            "--years",
            "1",
            "--population",
            "20",
            "--factors",
            "mobility",
            "--output",
            str(out),
            "--resume",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_targeted_resume_rejects_malformed_manifest_json(tmp_path, monkeypatch):
    import sys

    out = tmp_path / "malformed_targeted_manifest"
    out.mkdir()
    (out / "manifest.json").write_text("{")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "runner",
            "--runs",
            "2",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            str(out),
            "--resume",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        targeted.main()
    assert exc.value.code == 2


def test_projective_column_generator_returns_thirteen_unique_representatives():
    columns = sensitivity.projective_columns()
    assert len(columns) == 13
    assert len(set(columns)) == 13
    assert all(len(column) == 3 and any(column) for column in columns)


def test_sensitivity_factor_validator_rejects_string_and_non_iterable_inputs():
    base = model.Config(population=20, households=4, camps=2)
    for factors in ("mobility", None):
        with pytest.raises(ValueError):
            sensitivity.config_for(base, factors, [0.5])


def test_sensitivity_config_builder_rejects_non_iterable_values():
    base = model.Config(population=20, households=4, camps=2)
    with pytest.raises(ValueError, match="sequence matching factors"):
        sensitivity.config_for(base, ["mobility"], None)


@pytest.mark.parametrize(
    "row,design_id,runs",
    [
        (None, "OA00", 1),
        ([3], "OA00", 1),
        ([1], "", 1),
        ([1], "OA00", 0),
    ],
)
def test_sensitivity_run_condition_rejects_invalid_row_identifier_or_run_count(
    row, design_id, runs
):
    base = model.Config(population=20, households=4, camps=2, years=1)
    with pytest.raises(ValueError):
        sensitivity.run_design_condition(base, ["mobility"], row, design_id, runs)


def test_sensitivity_run_condition_rejects_invalid_base_configuration():
    with pytest.raises(ValueError):
        sensitivity.run_design_condition(object(), ["mobility"], [1], "OA00", 1)


def test_sensitivity_confidence_interval_rejects_non_numeric_values():
    with pytest.raises(ValueError, match="numeric observations"):
        sensitivity.ci95(["not numeric"])


def test_targeted_atomic_json_rejects_invalid_path():
    with pytest.raises(ValueError, match="filesystem path"):
        targeted.atomic_json(None, {"status": "ok"})


def test_targeted_atomic_json_cleanup_tolerates_already_missing_temp_file(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        targeted.os, "unlink", lambda path: (_ for _ in ()).throw(FileNotFoundError())
    )
    with pytest.raises(ValueError):
        targeted.atomic_json(tmp_path / "bad.json", {"not_finite": float("nan")})


def test_sensitivity_factor_validator_rejects_empty_factor_selection():
    base = model.Config(population=20, households=4, camps=2)
    with pytest.raises(ValueError, match="unknown or empty"):
        sensitivity.config_for(base, [], [])


def test_sensitivity_analysis_rejects_empty_frame_even_with_expected_columns():
    columns = [
        "design_id",
        "run_index",
        "run_seed",
        "year",
        "factor_mobility",
        *sensitivity.METRICS,
    ]
    with pytest.raises(ValueError, match="must not be empty"):
        sensitivity.summarize(pd.DataFrame(columns=columns), ["mobility"])


def _minimal_annual_row(mobility=0.5):
    row = {
        "design_id": "OA00",
        "run_index": 0,
        "run_seed": 10,
        "year": 1,
        "factor_mobility": mobility,
    }
    row.update({metric: 1.0 for metric in sensitivity.METRICS})
    return row


def test_sensitivity_summary_rejects_non_finite_and_non_numeric_observations():
    non_finite = _minimal_annual_row()
    non_finite["population"] = float("inf")
    with pytest.raises(ValueError, match="finite"):
        sensitivity.summarize(pd.DataFrame([non_finite]), ["mobility"])
    non_numeric = _minimal_annual_row()
    non_numeric["year"] = "not a year"
    with pytest.raises(ValueError, match="numeric values"):
        sensitivity.summarize(pd.DataFrame([non_numeric]), ["mobility"])


def test_sensitivity_summary_rejects_factor_values_outside_declared_levels():
    with pytest.raises(ValueError, match="unsupported values"):
        sensitivity.summarize(pd.DataFrame([_minimal_annual_row(0.4)]), ["mobility"])


def test_sensitivity_plotting_rejects_unsupported_factor_level():
    row = {"factor": "mobility", "parameter_value": 0.4}
    for metric in [
        "household_reserve_gini",
        "top_10pct_reserve_share",
        "food_insecurity_rate",
        "mean_reserve_per_person",
        "population",
        "overflow_stock",
    ]:
        row[f"time_mean_{metric}_mean"] = 0.5
    with pytest.raises(ValueError, match="unsupported levels"):
        sensitivity.make_plots(pd.DataFrame([row]), "unused")


def test_sensitivity_resume_rejects_invalid_json_failure_history(tmp_path, monkeypatch):
    import sys

    out = tmp_path / "invalid_failure_history"
    monkeypatch.setattr(sensitivity, "make_plots", lambda main_effects, output: None)
    args = [
        "runner",
        "--runs",
        "2",
        "--years",
        "1",
        "--population",
        "20",
        "--factors",
        "mobility",
        "--output",
        str(out),
    ]
    monkeypatch.setattr(sys, "argv", args)
    sensitivity.main()
    (out / "failures.json").write_text("{")
    monkeypatch.setattr(sys, "argv", [*args, "--resume"])
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_targeted_resume_rejects_manifest_with_wrong_study_fingerprint(
    tmp_path, monkeypatch
):
    import json
    import sys

    out = tmp_path / "wrong_targeted_fingerprint"
    out.mkdir()
    (out / "manifest.json").write_text(json.dumps({"fingerprint": "wrong"}))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "runner",
            "--runs",
            "2",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            str(out),
            "--resume",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        targeted.main()
    assert exc.value.code == 2


@pytest.mark.parametrize(
    "field,value",
    [
        ("design_id", ""),
        ("run_index", -1),
        ("year", 1.5),
    ],
)
def test_sensitivity_summary_rejects_invalid_identifiers_and_integer_indices(
    field, value
):
    row = _minimal_annual_row()
    row[field] = value
    with pytest.raises(ValueError):
        sensitivity.summarize(pd.DataFrame([row]), ["mobility"])


def test_sensitivity_paired_contrasts_reject_unsupported_factor_values():
    row = {"run_index": 0, "factor_mobility": 0.4}
    for metric in sensitivity.METRICS:
        row[f"final_{metric}"] = 1.0
        row[f"time_mean_{metric}"] = 1.0
    with pytest.raises(ValueError, match="unsupported values"):
        sensitivity.paired_block_contrasts(pd.DataFrame([row]), ["mobility"])


def test_sensitivity_plotting_rejects_unknown_factor_names():
    row = {"factor": "unknown", "parameter_value": 0.5}
    for metric in [
        "household_reserve_gini",
        "top_10pct_reserve_share",
        "food_insecurity_rate",
        "mean_reserve_per_person",
        "population",
        "overflow_stock",
    ]:
        row[f"time_mean_{metric}_mean"] = 0.5
    with pytest.raises(ValueError, match="unsupported factor"):
        sensitivity.make_plots(pd.DataFrame([row]), "unused")


def test_sensitivity_resume_reproduces_uninterrupted_annual_results(
    tmp_path, monkeypatch
):
    import sys

    interrupted = tmp_path / "interrupted_study"
    clean = tmp_path / "clean_study"
    args = [
        "runner",
        "--runs",
        "2",
        "--years",
        "1",
        "--population",
        "20",
        "--factors",
        "mobility",
    ]
    monkeypatch.setattr(sensitivity, "make_plots", lambda main_effects, output: None)
    original_run_one = sensitivity.V2.run_one
    calls = {"count": 0}

    def fail_once(cfg, seed):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("controlled interruption")
        return original_run_one(cfg, seed)

    monkeypatch.setattr(sensitivity.V2, "run_one", fail_once)
    monkeypatch.setattr(sys, "argv", [*args, "--output", str(interrupted)])
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2
    first_manifest = __import__("json").loads(
        (interrupted / "manifest.json").read_text()
    )
    assert first_manifest["status"] == "incomplete"
    assert first_manifest["completed_simulations"] == 53

    monkeypatch.setattr(sys, "argv", [*args, "--output", str(interrupted), "--resume"])
    sensitivity.main()
    resumed_manifest = __import__("json").loads(
        (interrupted / "manifest.json").read_text()
    )
    assert resumed_manifest["status"] == "complete"
    assert resumed_manifest["completed_simulations"] == 54
    assert calls["count"] == 55  # 54 initial attempts plus exactly one retry

    monkeypatch.setattr(sys, "argv", [*args, "--output", str(clean)])
    sensitivity.main()
    resumed = pd.read_csv(interrupted / "annual_run_results.csv")
    uninterrupted = pd.read_csv(clean / "annual_run_results.csv")
    pd.testing.assert_frame_equal(resumed, uninterrupted)


def test_population_invariants_hold_after_construction_and_demographic_update():
    cfg = model.Config(population=30, households=6, camps=2, target_population=30)
    population = model.Population(cfg, np.random.default_rng(700))
    assert population.validate_state()
    population.update_demography()
    assert population.validate_state()


@pytest.mark.parametrize(
    "corruption",
    [
        "members_not_list",
        "duplicate_member",
        "missing_member",
        "wrong_owner",
        "orphan_person",
        "negative_store",
        "invalid_camp",
        "invalid_age",
        "invalid_skill",
        "negative_ledger",
        "invalid_next_id",
        "invalid_next_household",
    ],
)
def test_population_invariant_validator_rejects_corrupted_state(corruption):
    cfg = model.Config(population=4, households=2, camps=1)
    population = model.Population(cfg, np.random.default_rng(701))
    household_id = next(iter(population.households))
    person_id = next(iter(population.people))
    household = population.households[household_id]
    person = population.people[person_id]
    if corruption == "members_not_list":
        household["members"] = None
    elif corruption == "duplicate_member":
        household["members"].append(household["members"][0])
    elif corruption == "missing_member":
        household["members"].append(99999)
    elif corruption == "wrong_owner":
        person["household"] = 99999
    elif corruption == "orphan_person":
        household["members"].remove(person_id)
    elif corruption == "negative_store":
        household["store"] = -1.0
    elif corruption == "invalid_camp":
        household["camp"] = -1
    elif corruption == "invalid_age":
        person["age"] = -1
    elif corruption == "invalid_skill":
        person["skill"] = float("nan")
    elif corruption == "negative_ledger":
        population.commons_store = -1.0
    elif corruption == "invalid_next_id":
        population.next_id = 0
    elif corruption == "invalid_next_household":
        population.next_household = 0
    with pytest.raises(ValueError):
        population.validate_state()


def test_population_invariant_validator_rejects_unhashable_member_ids():
    cfg = model.Config(population=4, households=2, camps=1)
    population = model.Population(cfg, np.random.default_rng(702))
    household_id = next(iter(population.households))
    population.households[household_id]["members"] = [{}]
    with pytest.raises(ValueError, match="valid person IDs"):
        population.validate_state()


def test_benchmark_measure_rejects_wrong_annual_row_count(tmp_path, monkeypatch):
    monkeypatch.setattr(benchmark, "run_one", lambda cfg, seed: pd.DataFrame())
    with pytest.raises(RuntimeError, match="Expected 1 annual rows"):
        benchmark.measure(1, 10, 5)


def test_benchmark_measure_rejects_wrong_final_year(monkeypatch):
    monkeypatch.setattr(
        benchmark, "run_one", lambda cfg, seed: pd.DataFrame([{"year": 2}])
    )
    with pytest.raises(RuntimeError, match="did not reach"):
        benchmark.measure(1, 10, 5)


def test_benchmark_main_writes_a_validated_small_workload_report(tmp_path, monkeypatch):
    import json
    import sys

    monkeypatch.setattr(benchmark, "HORIZONS", (1,))
    output = tmp_path / "benchmark.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "benchmark",
            "--population",
            "1",
            "--repeats",
            "1",
            "--seed",
            "5",
            "--output",
            str(output),
        ],
    )
    benchmark.main()
    report = json.loads(output.read_text())
    assert report["workload"]["population"] == 1
    assert report["workload"]["households"] == 1
    assert report["workload"]["camps"] == 1
    assert report["summary"][0]["horizon_years"] == 1


def test_benchmark_main_rejects_negative_seed_before_running(tmp_path, monkeypatch):
    import sys

    monkeypatch.setattr(
        sys,
        "argv",
        ["benchmark", "--seed", "-1", "--output", str(tmp_path / "unused.json")],
    )
    with pytest.raises(SystemExit) as exc:
        benchmark.main()
    assert exc.value.code == 2


def test_benchmark_script_entrypoint_executes_main_parser(tmp_path, monkeypatch):
    import runpy
    import sys

    monkeypatch.setattr(sys, "argv", ["benchmark", "--help"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(benchmark.__file__, run_name="__main__")
    assert exc.value.code == 0


def test_benchmark_main_rejects_whitespace_output_path(tmp_path, monkeypatch):
    import sys

    monkeypatch.setattr(sys, "argv", ["benchmark", "--output", " "])
    with pytest.raises(SystemExit) as exc:
        benchmark.main()
    assert exc.value.code == 2
