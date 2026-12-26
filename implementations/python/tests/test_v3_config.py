"""Tests for the initial versioned V3 configuration structure."""

import json

import pytest

from v3_config import (
    V3_CONFIG_SCHEMA_VERSION,
    V3_MODEL_SCHEMA_VERSION,
    V3ModelConfig,
    V3RunConfig,
    V3RuntimeConfig,
    canonical_config_json,
)


def test_v3_run_config_separates_model_and_runtime_settings():
    config = V3RunConfig(
        schema_version=V3_CONFIG_SCHEMA_VERSION,
        model=V3ModelConfig(),
        runtime=V3RuntimeConfig(scheduler_id="fixed_step"),
    )

    assert config.model.schema_version == V3_MODEL_SCHEMA_VERSION
    assert dict(config.model.parameters) == {}
    assert config.runtime.scheduler_id == "fixed_step"


def test_v3_model_parameter_catalogue_fails_closed_until_scientific_fields_are_approved():
    with pytest.raises(ValueError, match="no scientific V3 model parameters"):
        V3ModelConfig(parameters={"population": 100})


def test_v3_schema_versions_are_explicit_and_checked():
    with pytest.raises(ValueError, match="unsupported V3 configuration schema"):
        V3RunConfig(
            schema_version="2",
            model=V3ModelConfig(),
            runtime=V3RuntimeConfig(),
        )

    with pytest.raises(ValueError, match="unsupported V3 model schema"):
        V3ModelConfig(schema_version="2")


def test_runtime_scheduler_selection_is_optional_but_not_blank():
    assert V3RuntimeConfig().scheduler_id is None
    with pytest.raises(ValueError, match="non-empty string"):
        V3RuntimeConfig(scheduler_id="  ")


def test_canonical_config_json_is_stable_and_language_neutral():
    config = V3RunConfig(
        schema_version=V3_CONFIG_SCHEMA_VERSION,
        model=V3ModelConfig(),
        runtime=V3RuntimeConfig(scheduler_id="fixed_step"),
    )

    encoded = canonical_config_json(config)
    assert encoded == (
        '{"model":{"parameters":{},"schema_version":"1"},'
        '"runtime":{"scheduler_id":"fixed_step"},"schema_version":"1"}'
    )
    assert json.loads(encoded)["runtime"]["scheduler_id"] == "fixed_step"


def test_canonical_config_json_rejects_non_config_objects():
    with pytest.raises(TypeError, match="V3RunConfig"):
        canonical_config_json({})
