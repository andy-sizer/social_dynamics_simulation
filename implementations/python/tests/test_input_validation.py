"""Unit tests for configuration and public-input validation."""

import math

import numpy as np
import pytest

from social_dynamics_simulation.core.validation.input_validation import (
    require_integer,
    require_number,
)
from social_dynamics_simulation.legacy.v2.social_dynamics import (
    Config,
    Population,
    assign_camps,
    gini,
    run_one,
    season_supply,
    top_share,
)


@pytest.mark.parametrize(
    "field,value",
    [
        ("population", 0),
        ("households", 0),
        ("years", 0),
        ("runs", 0),
        ("seasons_per_year", 0),
        ("target_population", 0),
        ("seed", -1),
        ("predictability", -0.1),
        ("mobility", 1.1),
        ("spoilage_rate", float("nan")),
        ("resource_abundance", float("inf")),
        ("skill_variation", -0.01),
        ("annual_mortality", 1.01),
    ],
)
def test_config_rejects_invalid_values(field, value):
    with pytest.raises(ValueError):
        Config(**{field: value})


def test_config_rejects_households_exceeding_population():
    with pytest.raises(ValueError, match="households cannot exceed population"):
        Config(population=3, households=4)


@pytest.mark.parametrize("value", [True, 1.5, "2", None])
def test_integer_validator_rejects_non_integer_types(value):
    with pytest.raises(ValueError):
        require_integer("count", value)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), "1", True])
def test_number_validator_rejects_non_finite_or_non_numeric_values(value):
    with pytest.raises(ValueError):
        require_number("amount", value)


def test_run_one_rejects_invalid_seed_before_simulation():
    with pytest.raises(ValueError):
        run_one(Config(population=10, households=2, camps=2), -1)


def test_population_rejects_wrong_rng_type():
    with pytest.raises(ValueError, match="numpy.random.Generator"):
        Population(Config(population=10, households=2, camps=2), object())


def test_season_supply_rejects_wrong_rng_type():
    with pytest.raises(ValueError, match="numpy.random.Generator"):
        season_supply(Config(population=10, households=2, camps=2), object())


def test_assign_camps_rejects_population_from_another_config():
    cfg = Config(population=10, households=2, camps=2)
    other = Config(population=10, households=2, camps=2)
    pop = Population(cfg, np.random.default_rng(1))
    with pytest.raises(ValueError, match="created with cfg"):
        assign_camps(pop, other, np.random.default_rng(1))


@pytest.mark.parametrize("values", [[1, math.nan], [1, math.inf], [[1, 2]], ["a", "b"]])
def test_gini_rejects_malformed_numeric_data(values):
    with pytest.raises(ValueError):
        gini(values)


@pytest.mark.parametrize("fraction", [-0.1, 1.1, math.nan, math.inf])
def test_top_share_rejects_invalid_fraction(fraction):
    with pytest.raises(ValueError):
        top_share([1.0, 2.0], fraction)


@pytest.mark.parametrize("values", [[1, -1], [1, math.nan], [[1, 2]], ["x"]])
def test_top_share_rejects_malformed_data(values):
    with pytest.raises(ValueError):
        top_share(values, 0.5)


def test_valid_inputs_continue_to_run_and_remain_seeded():
    cfg = Config(population=20, households=4, camps=2, years=2, target_population=20)
    first = run_one(cfg, 123)
    second = run_one(cfg, 123)
    assert first.equals(second)


def test_overflow_decay_rejects_non_numeric_and_non_finite_inputs():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(1))
    for invalid in ("0.2", True, math.nan, math.inf, -0.1, 1.1):
        with pytest.raises(ValueError):
            pop.decay_overflow(invalid)


def test_sensitivity_cli_rejects_negative_seed_before_creating_output(
    tmp_path, monkeypatch
):
    import sys

    from social_dynamics_simulation.legacy.v2 import sensitivity_runner

    output = tmp_path / "must_not_exist"
    monkeypatch.setattr(
        sys, "argv", ["runner", "--seed", "-1", "--output", str(output)]
    )
    with pytest.raises(SystemExit) as exc:
        sensitivity_runner.main()
    assert exc.value.code == 2
    assert not output.exists()


def test_targeted_interactions_cli_rejects_invalid_inputs_before_creating_output(
    tmp_path, monkeypatch
):
    import sys

    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted_interactions

    output = tmp_path / "must_not_exist"
    monkeypatch.setattr(sys, "argv", ["runner", "--runs", "1", "--output", str(output)])
    with pytest.raises(SystemExit) as exc:
        targeted_interactions.main()
    assert exc.value.code == 2
    assert not output.exists()


def test_mutated_configuration_is_revalidated_at_simulation_boundary():
    cfg = Config(population=10, households=2, camps=1)
    cfg.predictability = 1.5
    with pytest.raises(ValueError, match="predictability"):
        run_one(cfg, 17)


def test_run_experiment_rejects_invalid_mutated_run_count():
    from social_dynamics_simulation.legacy.v2.social_dynamics import run_experiment

    cfg = Config(population=10, households=2, camps=1)
    cfg.runs = 0
    with pytest.raises(ValueError, match="runs"):
        run_experiment(cfg)


def test_targeted_runner_configuration_respects_background_and_pair_overrides():
    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted

    base = Config(population=20, households=4, camps=2, target_population=20)
    cfg = targeted.cfg_for(base, targeted.PAIRS[0], "scarcity_unpredictable", 1.25, 7.5)
    assert cfg.resource_abundance == pytest.approx(base.resource_abundance * 1.25)
    assert cfg.storage_capacity_per_adult == pytest.approx(7.5)
    assert cfg.predictability == pytest.approx(0.25)


def test_targeted_runner_atomic_json_creates_parent_directories(tmp_path):
    import json

    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted

    path = tmp_path / "nested" / "state.json"
    targeted.atomic_json(path, {"status": "ok", "count": 2})
    assert json.loads(path.read_text()) == {"status": "ok", "count": 2}


def test_targeted_runner_completes_and_resumes_verified_checkpoints(
    tmp_path, monkeypatch
):
    import sys

    import pandas as pd

    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted

    out = tmp_path / "targeted"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "targeted",
            "--runs",
            "2",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            str(out),
        ],
    )
    calls = {"count": 0}

    def fake_run_one(cfg, seed):
        calls["count"] += 1
        return pd.DataFrame(
            [{metric: float(seed % 13) for metric in targeted.sr.METRICS}]
        )

    monkeypatch.setattr(targeted.V2, "run_one", fake_run_one)
    targeted.main()
    assert calls["count"] == 162
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["completed_simulations"] == 162
    assert (out / "targeted_interaction_contrasts.csv").exists()
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "targeted",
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
    targeted.main()
    assert calls["count"] == 162
    checkpoint = next((out / "checkpoints").glob("*.json"))
    import json

    payload = json.loads(checkpoint.read_text())
    payload["seed"] += 1
    checkpoint.write_text(json.dumps(payload))
    with pytest.raises(RuntimeError, match="Invalid checkpoint"):
        targeted.main()


def test_demographic_extinction_accounts_for_reserves_before_regulation():
    cfg = Config(
        population=4,
        households=2,
        camps=1,
        target_population=4,
        annual_mortality=1.0,
        annual_birth_probability=0.0,
    )
    pop = Population(cfg, np.random.default_rng(11))
    for household in pop.households.values():
        household["store"] = 2.5
    pop.update_demography()
    assert pop.population_size() == 4
    assert pop.commons_store == pytest.approx(5.0)
    assert len(pop.households) == 1


def test_demographic_births_are_subject_to_target_population_regulation():
    cfg = Config(
        population=10,
        households=2,
        camps=1,
        target_population=10,
        annual_mortality=0.0,
        annual_birth_probability=1.0,
    )
    pop = Population(cfg, np.random.default_rng(12))
    for person in pop.people.values():
        person["age"] = 30
    pop.update_demography()
    assert pop.population_size() == 10
    assert all(person["age"] >= 0 for person in pop.people.values())


def test_core_model_cli_writes_results_and_plots(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.social_dynamics as social_dynamics

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "social_dynamics",
            "--runs",
            "1",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            "smoke_output",
        ],
    )
    social_dynamics.main()
    out = tmp_path / "smoke_output"
    assert (out / "annual_results.csv").exists()
    assert (out / "annual_summary.csv").exists()
    assert (out / "v2_inequality.png").exists()
    assert (out / "v2_food_security.png").exists()


def test_config_validator_rejects_non_config_and_unsupported_dataclass():
    from dataclasses import dataclass

    from social_dynamics_simulation.core.validation.input_validation import (
        validate_config,
    )

    @dataclass
    class IncompleteConfig:
        population: int = 10

    for invalid in (object(), Config):
        with pytest.raises(ValueError):
            validate_config(invalid)
    with pytest.raises(ValueError, match="supported model schema"):
        validate_config(IncompleteConfig())


def test_sensitivity_runner_seed_and_interval_helpers_cover_edge_cases(monkeypatch):
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    assert sensitivity.seed_for(10, 2) == 10 + 2 * 7919
    assert sensitivity.ci95([])[0] != sensitivity.ci95([])[0]
    assert sensitivity.ci95([3.0]) == (3.0, math.nan, math.nan) or (
        sensitivity.ci95([3.0])[0] == 3.0 and math.isnan(sensitivity.ci95([3.0])[1])
    )
    mean, low, high = sensitivity.ci95([1.0, 3.0])
    assert mean == 2.0 and low < mean < high
    base = Config(population=10, households=2, camps=1, years=1)

    def fake_run_one(cfg, seed):
        return pd.DataFrame(
            [{"year": 1, "population": cfg.population, "run_seed": seed}]
        )

    monkeypatch.setattr(sensitivity.V2, "run_one", fake_run_one)
    frame = sensitivity.run_design_condition(base, ["mobility"], [1], "OA00", 2)
    assert len(frame) == 2
    assert frame["factor_mobility"].tolist() == [0.5, 0.5]
    assert frame["run_seed"].tolist() == [base.seed, base.seed + 7919]


def test_sensitivity_checkpoint_rejects_non_object_json(tmp_path):
    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    path = tmp_path / "invalid.json"
    path.write_text("[]")
    with pytest.raises(ValueError, match="checkpoint must be an object"):
        sensitivity._load_checkpoint(path, "fingerprint", "OA00", 0, 1, 1)


def test_config_validate_method_returns_the_validated_instance():
    cfg = Config(population=10, households=2, camps=1)
    assert cfg.validate() is cfg


def test_zero_need_configuration_is_valid_and_runs_without_consumption():
    cfg = Config(
        population=10,
        households=2,
        camps=1,
        years=1,
        target_population=10,
        subsistence_need=0.0,
    )
    result = run_one(cfg, 23)
    assert len(result) == 1
    assert result.loc[0, "food_insecurity_rate"] == 0.0


def test_assign_camps_handles_a_valid_population_with_no_households():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(2))
    pop.households.clear()
    camps = assign_camps(pop, cfg, np.random.default_rng(3))
    assert camps == [[]]


def test_extinct_empty_household_with_zero_reserve_is_removed_without_transfer():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(4))
    empty_id = next(iter(pop.households))
    pop.households[empty_id]["members"].clear()
    pop.households[empty_id]["store"] = 0.0
    pop._return_extinct_reserves()
    assert empty_id not in pop.households
    assert pop.commons_store == 0.0


def test_sensitivity_summary_builds_pairwise_interaction_surfaces():
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    factors = ["mobility", "cooperation"]
    rows = []
    for run_index in range(2):
        for i, v1 in enumerate(sensitivity.FACTORS[factors[0]]):
            for j, v2 in enumerate(sensitivity.FACTORS[factors[1]]):
                if (i, j) == (0, 0):
                    continue
                row = {
                    "design_id": f"R{run_index}",
                    "run_index": run_index,
                    "run_seed": 100 + run_index,
                    "year": 1,
                    f"factor_{factors[0]}": v1,
                    f"factor_{factors[1]}": v2,
                }
                for metric_index, metric in enumerate(sensitivity.METRICS):
                    row[metric] = float(10 + run_index + i + j + metric_index)
                rows.append(row)
    run_df, main, interactions, contrasts = sensitivity.summarize(
        pd.DataFrame(rows), factors
    )
    assert len(run_df) == 16
    assert len(main) == 6
    assert len(interactions) == 9
    missing_cell = interactions[
        (interactions.value_1 == sensitivity.FACTORS["mobility"][0])
        & (interactions.value_2 == sensitivity.FACTORS["cooperation"][0])
    ]
    assert missing_cell.iloc[0]["n_runs"] == 0
    assert len(contrasts) == len(factors) * len(sensitivity.METRICS) * 2


def test_sensitivity_make_plots_creates_all_metric_outputs(tmp_path):
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    rows = []
    for value, level in zip(sensitivity.FACTORS["mobility"], sensitivity.LEVEL_NAMES):
        row = {"factor": "mobility", "parameter_value": value}
        for metric in [
            "household_reserve_gini",
            "top_10pct_reserve_share",
            "food_insecurity_rate",
            "mean_reserve_per_person",
            "population",
            "overflow_stock",
        ]:
            row[f"time_mean_{metric}_mean"] = float(value)
        rows.append(row)
    sensitivity.make_plots(pd.DataFrame(rows), tmp_path)
    assert len(list(tmp_path.glob("main_effect_mobility_*.png"))) == 6


def test_sensitivity_atomic_json_removes_temporary_file_on_serialization_error(
    tmp_path,
):
    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    path = tmp_path / "invalid.json"
    with pytest.raises(TypeError):
        sensitivity._atomic_json(path, {"not_serializable": object()})
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []


def test_sensitivity_runner_records_interrupted_study_for_resume(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "interrupted"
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
        ],
    )
    monkeypatch.setattr(
        sensitivity.V2,
        "run_one",
        lambda cfg, seed: (_ for _ in ()).throw(KeyboardInterrupt()),
    )
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 130
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "interrupted"


def test_sensitivity_runner_rejects_non_object_resume_manifest(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "bad_manifest"
    out.mkdir()
    (out / "manifest.json").write_text("[]")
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


def test_sensitivity_output_writer_skips_empty_annual_data(tmp_path):
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    sensitivity._write_outputs(pd.DataFrame(), ["mobility"], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_sensitivity_paired_contrasts_skip_missing_low_or_high_levels(monkeypatch):
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    monkeypatch.setattr(sensitivity, "METRICS", ["population"])
    frame = pd.DataFrame(
        {
            "run_index": [0, 1],
            "factor_mobility": [0.5, 0.5],
            "final_population": [10.0, 11.0],
            "time_mean_population": [10.0, 11.0],
        }
    )
    result = sensitivity.paired_block_contrasts(frame, ["mobility"])
    assert result.empty


def test_sensitivity_design_validator_rejects_unbalanced_matrix():
    import numpy as np

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    with pytest.raises(AssertionError, match="not pairwise balanced"):
        sensitivity.validate_design(np.zeros((27, 2), dtype=int))


@pytest.mark.parametrize(("cooperation", "expected_sanctions"), [(0.0, 1), (1.0, 0)])
def test_model_sharing_and_sanction_paths(cooperation, expected_sanctions, monkeypatch):
    import social_dynamics_simulation.legacy.v2.social_dynamics as social_dynamics

    OriginalPopulation = social_dynamics.Population

    class UnevenPopulation(OriginalPopulation):
        def __init__(self, cfg, rng):
            super().__init__(cfg, rng)
            self.people = {
                0: {"age": 30, "household": 0, "skill": 10.0},
                1: {"age": 30, "household": 0, "skill": 10.0},
                2: {"age": 30, "household": 1, "skill": 0.1},
                3: {"age": 30, "household": 1, "skill": 0.1},
            }
            self.households = {
                0: {"members": [0, 1], "store": 0.0, "camp": 0},
                1: {"members": [2, 3], "store": 0.0, "camp": 0},
            }
            self.next_id = 4
            self.next_household = 2

        def update_demography(self):
            return None

    monkeypatch.setattr(social_dynamics, "Population", UnevenPopulation)
    cfg = Config(
        population=4,
        households=2,
        camps=1,
        years=1,
        seasons_per_year=1,
        resource_abundance=100.0,
        predictability=1.0,
        concentration=0.0,
        mobility=0.0,
        cooperation=cooperation,
        sanction_strength=1.0,
        hoarding_threshold=0.1,
        storage_capacity_per_adult=1000.0,
        spoilage_rate=0.0,
        skill_variation=0.0,
        annual_mortality=0.0,
        annual_birth_probability=0.0,
        target_population=4,
        subsistence_need=1.0,
    )
    result = social_dynamics.run_one(cfg, 31)
    assert int(result.loc[0, "sanction_events"]) == expected_sanctions


def test_model_handles_camps_without_active_households(monkeypatch):
    import social_dynamics_simulation.legacy.v2.social_dynamics as social_dynamics

    OriginalPopulation = social_dynamics.Population

    class EmptyPopulation(OriginalPopulation):
        def __init__(self, cfg, rng):
            super().__init__(cfg, rng)
            self.people.clear()
            for household in self.households.values():
                household["members"].clear()
                household["store"] = 0.0

        def update_demography(self):
            return None

    monkeypatch.setattr(social_dynamics, "Population", EmptyPopulation)
    cfg = Config(
        population=4,
        households=2,
        camps=1,
        years=1,
        seasons_per_year=1,
        target_population=4,
    )
    result = social_dynamics.run_one(cfg, 41)
    assert result.loc[0, "population"] == 0
    assert result.loc[0, "household_reserve_gini"] == 0.0
    assert result.loc[0, "mean_age"] == 0.0


def test_extinct_household_rejects_negative_custodial_reserve():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(51))
    empty_id = next(iter(pop.households))
    pop.households[empty_id]["members"].clear()
    pop.households[empty_id]["store"] = -1.0
    with pytest.raises(ValueError, match="cannot be negative"):
        pop._return_extinct_reserves()


def test_demography_applies_age_related_mortality_adjustments():
    cfg = Config(
        population=2,
        households=1,
        camps=1,
        target_population=2,
        annual_mortality=0.0,
        annual_birth_probability=0.0,
    )
    pop = Population(cfg, np.random.default_rng(1))
    for person in pop.people.values():
        person["age"] = 65
    pop.update_demography()
    assert all(person["age"] == 66 for person in pop.people.values())


def test_assign_camps_rejects_invalid_rng_argument():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(53))
    with pytest.raises(ValueError, match="numpy.random.Generator"):
        assign_camps(pop, cfg, object())


def test_core_model_cli_rejects_invalid_counts(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.social_dynamics as social_dynamics

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["social_dynamics", "--runs", "0"])
    with pytest.raises(SystemExit) as exc:
        social_dynamics.main()
    assert exc.value.code == 2
    assert not (tmp_path / "social_dynamics_v2_0_4_results").exists()


def test_targeted_runner_records_failed_simulation_and_marks_study_incomplete(
    tmp_path, monkeypatch
):
    import sys

    import pandas as pd

    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted

    out = tmp_path / "incomplete_targeted"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "targeted",
            "--runs",
            "2",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            str(out),
        ],
    )
    calls = {"count": 0}

    def fail_once(cfg, seed):
        calls["count"] += 1
        if calls["count"] == 1:
            raise RuntimeError("deliberate targeted failure")
        return pd.DataFrame([{metric: 1.0 for metric in targeted.sr.METRICS}])

    monkeypatch.setattr(targeted.V2, "run_one", fail_once)
    with pytest.raises(SystemExit) as exc:
        targeted.main()
    assert exc.value.code == 2
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    failures = __import__("json").loads((out / "failures.json").read_text())
    assert manifest["status"] == "incomplete"
    assert manifest["failed_simulations"] == 1
    assert len(failures) == 1

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "targeted",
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
    targeted.main()
    assert calls["count"] == 163  # only the missing simulation is rerun
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["completed_simulations"] == 162
    assert __import__("json").loads((out / "failures.json").read_text()) == []


def test_sensitivity_cli_rejects_resume_without_manifest(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "no_manifest"
    out.mkdir()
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


def test_sensitivity_cli_rejects_existing_study_without_resume(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "existing_study"
    out.mkdir()
    (out / "manifest.json").write_text("{}")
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
        ],
    )
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_sensitivity_cli_rejects_empty_factor_selection(tmp_path, monkeypatch):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    monkeypatch.setattr(
        sys, "argv", ["runner", "--factors", "--output", str(tmp_path / "out")]
    )
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_sensitivity_runner_rejects_malformed_failure_history_on_resume(
    tmp_path, monkeypatch
):
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "bad_failures"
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
    (out / "failures.json").write_text("{}")
    monkeypatch.setattr(sys, "argv", [*args, "--resume"])
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2


def test_sensitivity_runner_handles_all_model_runs_returning_wrong_row_count(
    tmp_path, monkeypatch
):
    import sys

    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    out = tmp_path / "wrong_rows"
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
        ],
    )
    monkeypatch.setattr(sensitivity.V2, "run_one", lambda cfg, seed: pd.DataFrame())
    with pytest.raises(SystemExit) as exc:
        sensitivity.main()
    assert exc.value.code == 2
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "incomplete"
    assert manifest["completed_simulations"] == 0
    assert manifest["missing_simulations"] == 54


def test_sensitivity_atomic_json_tolerates_already_missing_temporary_file(
    tmp_path, monkeypatch
):
    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    monkeypatch.setattr(
        sensitivity.os,
        "unlink",
        lambda path: (_ for _ in ()).throw(FileNotFoundError()),
    )
    with pytest.raises(TypeError):
        sensitivity._atomic_json(tmp_path / "bad.json", {"bad": object()})
    monkeypatch.undo()
    for path in tmp_path.iterdir():
        path.unlink()


def test_core_model_script_entrypoint_executes_main(tmp_path, monkeypatch):
    import runpy
    import sys

    import social_dynamics_simulation.legacy.v2.social_dynamics as social_dynamics

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "social_dynamics",
            "--runs",
            "1",
            "--years",
            "1",
            "--population",
            "20",
            "--output",
            "entrypoint_output",
        ],
    )
    runpy.run_path(social_dynamics.__file__, run_name="__main__")
    assert (tmp_path / "entrypoint_output" / "annual_results.csv").exists()


def test_sensitivity_script_entrypoint_handles_invalid_cli(tmp_path, monkeypatch):
    import runpy
    import sys

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sensitivity_runner",
            "--runs",
            "1",
            "--output",
            str(tmp_path / "should_not_exist"),
        ],
    )
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(sensitivity.__file__, run_name="__main__")
    assert exc.value.code == 2
    assert not (tmp_path / "should_not_exist").exists()


def test_targeted_runner_script_entrypoint_handles_invalid_cli(tmp_path, monkeypatch):
    import runpy
    import sys

    import social_dynamics_simulation.legacy.v2.targeted_interactions as targeted

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "targeted_interactions",
            "--runs",
            "1",
            "--output",
            str(tmp_path / "should_not_exist"),
        ],
    )
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(targeted.__file__, run_name="__main__")
    assert exc.value.code == 2
    assert not (tmp_path / "should_not_exist").exists()


def test_sensitivity_checkpoint_rejects_metadata_and_schema_corruption(tmp_path):
    import json

    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    cases = [
        ("metadata", lambda item: item.update(run_seed=999), "run_seed mismatch"),
        ("row_count", lambda item: item.update(row_count=1), "expected 2 annual rows"),
        (
            "record_type",
            lambda item: item["records"].__setitem__(0, "not-an-object"),
            "records must be objects",
        ),
        (
            "columns",
            lambda item: item["columns"].append("unexpected"),
            "column schema mismatch",
        ),
    ]
    for name, mutate, message in cases:
        path = tmp_path / f"{name}.json"
        sensitivity._save_checkpoint(
            path,
            pd.DataFrame({"year": [1, 2], "value": [2.0, 3.0]}),
            "fingerprint",
            "OA00",
            0,
            123,
        )
        payload = json.loads(path.read_text())
        mutate(payload)
        path.write_text(json.dumps(payload))
        with pytest.raises(ValueError, match=message):
            sensitivity._load_checkpoint(path, "fingerprint", "OA00", 0, 123, 2)


def test_sensitivity_checkpoint_requires_complete_annual_year_field(tmp_path):
    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    missing_year = tmp_path / "missing_year.json"
    sensitivity._save_checkpoint(
        missing_year, pd.DataFrame({"value": [2.0, 3.0]}), "fingerprint", "OA00", 0, 123
    )
    with pytest.raises(ValueError, match="annual year field is missing"):
        sensitivity._load_checkpoint(missing_year, "fingerprint", "OA00", 0, 123, 2)
    incomplete_years = tmp_path / "incomplete_years.json"
    sensitivity._save_checkpoint(
        incomplete_years, pd.DataFrame({"year": [1, 3]}), "fingerprint", "OA00", 0, 123
    )
    with pytest.raises(ValueError, match="annual years are incomplete"):
        sensitivity._load_checkpoint(incomplete_years, "fingerprint", "OA00", 0, 123, 2)


def test_demography_tolerates_person_missing_from_household_membership():
    cfg = Config(
        population=4,
        households=2,
        camps=1,
        target_population=4,
        annual_mortality=1.0,
        annual_birth_probability=0.0,
    )
    pop = Population(cfg, np.random.default_rng(61))
    person_id = next(iter(pop.people))
    household_id = pop.people[person_id]["household"]
    pop.households[household_id]["members"].remove(person_id)
    pop.update_demography()
    assert pop.population_size() == 4
    assert all(
        person_id not in household["members"] for household in pop.households.values()
    )


def test_extinct_reserve_ledger_handles_truthy_zero_member_recipient():
    cfg = Config(population=4, households=2, camps=1)
    pop = Population(cfg, np.random.default_rng(71))
    empty_id, recipient_id = list(pop.households)
    pop.households[empty_id]["members"].clear()
    pop.households[empty_id]["store"] = 5.0

    class TruthyZeroMembers:
        def __bool__(self):
            return True

        def __len__(self):
            return 0

    pop.households[recipient_id]["members"] = TruthyZeroMembers()
    pop._return_extinct_reserves()
    assert pop.commons_store == pytest.approx(5.0)


def test_demography_skips_birth_if_parent_disappears_before_birth_processing():
    cfg = Config(
        population=4,
        households=2,
        camps=1,
        target_population=4,
        annual_mortality=0.0,
        annual_birth_probability=1.0,
    )
    pop = Population(cfg, np.random.default_rng(72))
    for person in pop.people.values():
        person["age"] = 30

    class DisappearingItemsDict(dict):
        def items(self):
            snapshot = list(super().items())
            self.clear()
            return snapshot

    pop.people = DisappearingItemsDict(pop.people)
    pop.update_demography()
    assert pop.population_size() == 4
    assert all(person["age"] == 0 for person in pop.people.values())


def test_sensitivity_module_import_guard_rejects_missing_loader(monkeypatch):
    import importlib.util
    import runpy

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    monkeypatch.setattr(
        importlib.util, "spec_from_file_location", lambda *args, **kwargs: None
    )
    with pytest.raises(RuntimeError, match="Cannot load V2 model"):
        runpy.run_path(sensitivity.__file__, run_name="sensitivity_import_guard")


def test_sensitivity_checkpoint_rejects_non_finite_numeric_payload(
    tmp_path, monkeypatch
):
    import hashlib
    import json

    import pandas as pd

    import social_dynamics_simulation.legacy.v2.sensitivity_runner as sensitivity

    path = tmp_path / "non_finite.json"
    sensitivity._save_checkpoint(
        path, pd.DataFrame({"year": [1], "value": [1.0]}), "fingerprint", "OA00", 0, 123
    )
    payload = json.loads(path.read_text())
    payload["records"][0]["value"] = float("inf")

    def canonical(value):
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=True)

    payload["payload_sha256"] = hashlib.sha256(
        canonical(payload["records"]).encode("utf-8")
    ).hexdigest()
    path.write_text(json.dumps(payload, allow_nan=True))
    monkeypatch.setattr(sensitivity, "_canonical_json", canonical)
    with pytest.raises(ValueError, match="non-finite numeric data"):
        sensitivity._load_checkpoint(path, "fingerprint", "OA00", 0, 123, 1)
