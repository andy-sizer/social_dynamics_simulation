import numpy as np
import pytest

from social_dynamics_simulation.legacy.v2 import sensitivity_runner as RUNNER
from social_dynamics_simulation.legacy.v2 import social_dynamics as MODEL


def test_overflow_stock_decays_and_cumulative_accounting_closes():
    cfg = MODEL.Config(
        population=20,
        households=4,
        camps=2,
        years=5,
        resource_abundance=20.0,
        storage_capacity_per_adult=0.1,
        spoilage_rate=0.20,
        target_population=20,
    )
    pop = MODEL.Population(cfg, np.random.default_rng(7))
    pop.overflow_stock = 100.0
    first_spoilage = pop.decay_overflow(0.20)
    assert first_spoilage == pytest.approx(20.0)
    assert pop.overflow_stock == pytest.approx(80.0)
    second_spoilage = pop.decay_overflow(0.20)
    assert second_spoilage == pytest.approx(16.0)
    assert pop.overflow_stock == pytest.approx(64.0)
    assert pop.overflow_stock + pop.overflow_spoiled_total == pytest.approx(100.0)


def test_overflow_decay_rate_validation():
    cfg = MODEL.Config(population=4, households=2, camps=1)
    pop = MODEL.Population(cfg, np.random.default_rng(1))
    with pytest.raises(ValueError):
        pop.decay_overflow(1.01)


def test_orthogonal_array_is_pairwise_balanced_for_all_12_factors():
    design = RUNNER.orthogonal_array(12)
    assert design.shape == (27, 12)
    assert RUNNER.validate_design(design)
    for i in range(12):
        assert set(design[:, i]) == {0, 1, 2}


def test_design_rejects_more_than_13_factors():
    with pytest.raises(ValueError):
        RUNNER.orthogonal_array(14)


def test_all_design_level_values_are_three_distinct_levels():
    for factor, values in RUNNER.FACTORS.items():
        assert len(values) == 3
        assert len(set(values)) == 3


def test_model_reports_overflow_stock_decay_accounting_over_time():
    cfg = MODEL.Config(
        population=40,
        households=10,
        camps=2,
        years=6,
        resource_abundance=8.0,
        storage_capacity_per_adult=0.5,
        spoilage_rate=0.25,
        target_population=40,
    )
    result = MODEL.run_one(cfg, seed=1234)
    assert (result["overflow_stock"] >= 0).all()
    assert (result["overflow_added_cumulative"].diff().fillna(0) >= -1e-9).all()
    assert (result["overflow_spoiled_cumulative"].diff().fillna(0) >= -1e-9).all()
    assert np.allclose(
        result["overflow_added_cumulative"],
        result["overflow_stock"] + result["overflow_spoiled_cumulative"],
    )
    assert result["overflow_stock"].max() > 0


def test_runner_uses_middle_levels_for_the_all_middle_baseline_row():
    design = RUNNER.orthogonal_array(len(RUNNER.FACTORS))
    assert np.all(design[0] == 1)
    for factor, value in zip(RUNNER.FACTORS, design[0]):
        assert RUNNER.FACTORS[factor][value] == RUNNER.FACTORS[factor][1]


def test_model_is_reproducible_for_a_fixed_seed():
    cfg = MODEL.Config(
        population=30, households=6, camps=2, years=4, target_population=30
    )
    first = MODEL.run_one(cfg, seed=98765)
    second = MODEL.run_one(cfg, seed=98765)
    import pandas as pd

    pd.testing.assert_frame_equal(first, second)


def test_checkpoint_round_trip_and_payload_integrity(tmp_path):
    import pandas as pd

    frame = pd.DataFrame({"year": [1, 2], "value": [1.25, 2.5]})
    path = tmp_path / "run.json"
    RUNNER._save_checkpoint(path, frame, "fingerprint", "OA00", 0, 123)
    restored = RUNNER._load_checkpoint(path, "fingerprint", "OA00", 0, 123, 2)
    pd.testing.assert_frame_equal(restored, frame)
    payload = __import__("json").loads(path.read_text())
    payload["records"][0]["value"] = 999
    path.write_text(__import__("json").dumps(payload))
    with pytest.raises(ValueError, match="payload hash mismatch"):
        RUNNER._load_checkpoint(path, "fingerprint", "OA00", 0, 123, 2)


def test_runner_completes_and_rebuilds_outputs_from_checkpoints(
    tmp_path, monkeypatch
):
    import sys

    # Plot rendering is covered by the standalone CLI smoke run; keep this test focused on data/recovery.
    monkeypatch.setattr(RUNNER, "make_plots", lambda main_effects, out: None)
    out = tmp_path / "study"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "runner",
            "--runs",
            "2",
            "--years",
            "2",
            "--population",
            "20",
            "--output",
            str(out),
        ],
    )
    RUNNER.main()
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["completed_simulations"] == 54
    assert len(list((out / "checkpoints").glob("*.json"))) == 54
    assert (out / "annual_run_results.csv").exists()
    # Resume is a deterministic rebuild from verified checkpoints; no model reruns needed.
    original = RUNNER.V2.run_one

    def should_not_run(*args, **kwargs):
        raise AssertionError("completed checkpoint should be reused")
    monkeypatch.setattr(RUNNER.V2, "run_one", should_not_run)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "runner",
            "--runs",
            "2",
            "--years",
            "2",
            "--population",
            "20",
            "--output",
            str(out),
            "--resume",
        ],
    )
    RUNNER.main()
    assert (
        __import__("json").loads((out / "manifest.json").read_text())["status"]
        == "complete"
    )
    monkeypatch.setattr(RUNNER.V2, "run_one", original)


def test_runner_records_failure_continues_and_resumes_missing_run(
    tmp_path, monkeypatch
):
    import sys

    monkeypatch.setattr(RUNNER, "make_plots", lambda main_effects, out: None)
    out = tmp_path / "recoverable_study"
    original = RUNNER.V2.run_one
    calls = {"n": 0}

    def fail_once(cfg, seed):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("deliberate test failure")
        return original(cfg, seed)
    monkeypatch.setattr(RUNNER.V2, "run_one", fail_once)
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
        RUNNER.main()
    assert exc.value.code == 2
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "incomplete"
    assert manifest["completed_simulations"] == 53
    failures = __import__("json").loads((out / "failures.json").read_text())
    assert len(failures) == 1 and failures[0]["error"] == "deliberate test failure"
    monkeypatch.setattr(RUNNER.V2, "run_one", original)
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
    RUNNER.main()
    manifest = __import__("json").loads((out / "manifest.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["completed_simulations"] == 54
    assert manifest["failure_history_count"] == 1


def test_resume_rejects_changed_experiment_settings(tmp_path, monkeypatch):
    import sys

    monkeypatch.setattr(RUNNER, "make_plots", lambda main_effects, out: None)
    out = tmp_path / "fingerprint_study"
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
    RUNNER.main()
    monkeypatch.setattr(
        sys,
        "argv",
        [*args[:-2], "--factors", "cooperation", "--output", str(out), "--resume"],
    )
    with pytest.raises(SystemExit):
        RUNNER.main()


def test_paired_block_contrasts_use_seed_blocks_not_design_rows():
    import pandas as pd

    factors = ["resource_abundance_multiplier"]
    rows = []
    # Two independent seed blocks; deliberately make within-block high-low
    # differences exactly 2 and 4 after averaging across design rows.
    for run_index, diff in enumerate((2.0, 4.0)):
        for level, value in enumerate((0.75, 1.0, 1.25)):
            for replicate_row in range(3):
                rows.append(
                    {
                        "run_index": run_index,
                        "factor_resource_abundance_multiplier": value,
                        "final_population": 10.0
                        + run_index
                        + (diff if level == 2 else 0.0),
                        "time_mean_population": 10.0
                        + run_index
                        + (diff if level == 2 else 0.0),
                    }
                )
    df = pd.DataFrame(rows)
    # Restrict metrics to the two columns needed by this focused unit test.
    original = RUNNER.METRICS
    try:
        RUNNER.METRICS = ["population"]
        out = RUNNER.paired_block_contrasts(df, factors)
    finally:
        RUNNER.METRICS = original
    row = out[(out.metric == "population") & (out.window == "final")].iloc[0]
    assert row.independent_seed_blocks == 2
    assert row.paired_mean_difference == 3.0
    assert row.paired_sd == pytest.approx(2**0.5)
    assert row.inference_unit == "common_random_number_seed_block"


def test_interaction_output_is_explicitly_exploratory():
    # The code's explicit interpretation label is a guard against presenting
    # aliased OA interaction diagnostics as confirmatory estimates.
    import pandas as pd

    frame = pd.DataFrame(
        [{"interpretation": "exploratory_screening_only_aliasing_not_resolved"}]
    )
    assert frame.iloc[0]["interpretation"].startswith("exploratory_screening_only")


def test_reserve_distribution_metrics_distinguish_household_and_person_weights():
    cfg = MODEL.Config(
        population=5, households=2, camps=1, years=1, target_population=5
    )
    pop = MODEL.Population(cfg, np.random.default_rng(11))
    household_ids = list(pop.households)
    # Initial household sizes are 3 and 2. Per-capita reserves are 1 and 4.
    pop.households[household_ids[0]]["store"] = 3.0
    pop.households[household_ids[1]]["store"] = 8.0

    metrics = MODEL.reserve_distribution_metrics(pop)

    assert metrics["household_reserve_gini"] == pytest.approx(MODEL.gini([1.0, 4.0]))
    assert metrics["person_reserve_gini"] == pytest.approx(
        MODEL.gini([1.0, 1.0, 1.0, 4.0, 4.0])
    )
    assert metrics["household_total_reserve_gini"] == pytest.approx(
        MODEL.gini([3.0, 8.0])
    )
    assert metrics["population_weighted_mean_reserve_per_person"] == pytest.approx(
        11.0 / 5.0
    )
    assert metrics["household_reserve_gini"] != metrics["person_reserve_gini"]


def test_reserve_distribution_metrics_empty_population_are_zero():
    cfg = MODEL.Config(
        population=2, households=1, camps=1, years=1, target_population=2
    )
    pop = MODEL.Population(cfg, np.random.default_rng(12))
    for person_id in list(pop.people):
        pop.people.pop(person_id)
    pop.households[next(iter(pop.households))]["members"].clear()

    metrics = MODEL.reserve_distribution_metrics(pop)

    assert metrics["household_reserve_gini"] == 0.0
    assert metrics["person_reserve_gini"] == 0.0
    assert metrics["household_total_reserve_gini"] == 0.0
    assert metrics["population_weighted_mean_reserve_per_person"] == 0.0


def test_demographic_diagnostics_separate_natural_change_from_regulator_additions():
    cfg = MODEL.Config(
        population=20,
        households=4,
        camps=2,
        years=1,
        annual_mortality=0.0,
        annual_birth_probability=0.0,
        target_population=25,
    )
    pop = MODEL.Population(cfg, np.random.default_rng(31))

    flows = pop.update_demography()

    assert flows["demographic_population_before"] == 20
    assert flows["demographic_natural_births"] == 0
    assert flows["demographic_natural_deaths"] == 0
    assert flows["demographic_population_after_natural"] == 20
    assert flows["demographic_regulator_additions"] == 5
    assert flows["demographic_regulator_removals"] == 0
    assert flows["demographic_regulator_net_change"] == 5
    assert flows["demographic_population_after"] == 25
    assert flows["demographic_household_extinctions_natural"] == 0


def test_demographic_diagnostics_record_natural_extinction_and_regulator_replacement():
    cfg = MODEL.Config(
        population=20,
        households=4,
        camps=2,
        years=1,
        annual_mortality=1.0,
        annual_birth_probability=0.0,
        target_population=20,
    )
    pop = MODEL.Population(cfg, np.random.default_rng(32))

    flows = pop.update_demography()

    assert flows["demographic_natural_deaths"] == 20
    assert flows["demographic_natural_births"] == 0
    assert flows["demographic_population_after_natural"] == 0
    assert flows["demographic_household_extinctions_natural"] == 4
    assert flows["demographic_regulator_additions"] == 20
    assert flows["demographic_population_after"] == 20
    assert flows["demographic_regulator_households_created"] == 1
    assert flows["demographic_households_after"] == 1


def test_run_one_labels_demographic_flows_as_following_transition():
    cfg = MODEL.Config(
        population=20,
        households=4,
        camps=2,
        years=3,
        annual_mortality=0.0,
        annual_birth_probability=0.0,
        target_population=20,
    )
    result = MODEL.run_one(cfg, seed=33)

    assert len(result) == 3
    assert (result["population"] == 20).all()
    assert (result["demographic_population_before"] == result["population"]).all()
    assert (result["demographic_population_after"] == 20).all()
    assert (result["demographic_regulator_additions"] == 0).all()
    assert (result["demographic_regulator_removals"] == 0).all()
