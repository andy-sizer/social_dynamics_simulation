"""Regression checks against the immutable V2.0.4 source baseline."""
import importlib.util
from pathlib import Path
import subprocess
import sys

import pandas as pd
import pytest

import social_dynamics_simulation.legacy.v2.social_dynamics as current_model


V204_BASELINE_COMMIT = "f3af834a0f46f137d572e22b5e9e8d96129ea994"


@pytest.fixture(scope="module")
def frozen_v204_model():
    repository_root = Path(__file__).resolve().parents[3]
    source_path = "implementations/python/src/social_dynamics_simulation/legacy/v2/social_dynamics.py"
    result = subprocess.run(
        ["git", "show", f"{V204_BASELINE_COMMIT}:{source_path}"],
        cwd=repository_root,
        check=True,
        capture_output=True,
        text=True,
    )
    # The temporary module is created outside the repository working tree.
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "frozen_v204_model.py"
        path.write_text(result.stdout, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("_frozen_v204_model", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            yield module
        finally:
            sys.modules.pop(spec.name, None)


@pytest.mark.parametrize("seed", [101, 202, 303])
def test_seeded_model_outputs_match_immutable_v204_baseline(frozen_v204_model, seed):
    config = {
        "population": 30,
        "households": 6,
        "camps": 3,
        "years": 12,
        "runs": 1,
        "target_population": 30,
    }
    baseline_config = frozen_v204_model.Config(**config)
    current_config = current_model.Config(**config)
    baseline_results = frozen_v204_model.run_one(baseline_config, seed)
    current_results = current_model.run_one(current_config, seed)
    # V2.0.6 may add measurement columns, but every frozen V2.0.4
    # output column must remain exactly unchanged for the same seed.
    assert set(baseline_results.columns).issubset(current_results.columns)
    pd.testing.assert_frame_equal(
        current_results.loc[:, baseline_results.columns],
        baseline_results,
        check_exact=True,
    )


def test_current_configuration_schema_matches_frozen_v204_schema(frozen_v204_model):
    from dataclasses import fields
    assert [field.name for field in fields(current_model.Config)] == [
        field.name for field in fields(frozen_v204_model.Config)
    ]
