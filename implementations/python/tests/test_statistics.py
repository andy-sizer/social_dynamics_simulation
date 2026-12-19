import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).parent
MODEL_SPEC = importlib.util.spec_from_file_location("model_v203_tests", ROOT.parent / "src" / "social_dynamics.py")
MODEL = importlib.util.module_from_spec(MODEL_SPEC)
sys.modules[MODEL_SPEC.name] = MODEL
MODEL_SPEC.loader.exec_module(MODEL)
RUNNER_SPEC = importlib.util.spec_from_file_location("runner_v203_tests", ROOT.parent / "src" / "sensitivity_runner.py")
RUNNER = importlib.util.module_from_spec(RUNNER_SPEC)
sys.modules[RUNNER_SPEC.name] = RUNNER
RUNNER_SPEC.loader.exec_module(RUNNER)


def test_overflow_stock_decays_and_cumulative_accounting_closes():
    cfg = MODEL.Config(population=20, households=4, camps=2, years=5,
                       resource_abundance=20.0, storage_capacity_per_adult=0.1,
                       spoilage_rate=0.20, target_population=20)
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
    cfg = MODEL.Config(population=40, households=10, camps=2, years=6,
                       resource_abundance=8.0, storage_capacity_per_adult=0.5,
                       spoilage_rate=0.25, target_population=40)
    result = MODEL.run_one(cfg, seed=1234)
    assert (result["overflow_stock"] >= 0).all()
    assert (result["overflow_added_cumulative"].diff().fillna(0) >= -1e-9).all()
    assert (result["overflow_spoiled_cumulative"].diff().fillna(0) >= -1e-9).all()
    assert np.allclose(result["overflow_added_cumulative"],
                       result["overflow_stock"] + result["overflow_spoiled_cumulative"])
    assert result["overflow_stock"].max() > 0


def test_runner_uses_middle_levels_for_the_all_middle_baseline_row():
    design = RUNNER.orthogonal_array(len(RUNNER.FACTORS))
    assert np.all(design[0] == 1)
    for factor, value in zip(RUNNER.FACTORS, design[0]):
        assert RUNNER.FACTORS[factor][value] == RUNNER.FACTORS[factor][1]


def test_model_is_reproducible_for_a_fixed_seed():
    cfg = MODEL.Config(population=30, households=6, camps=2, years=4,
                       target_population=30)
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
