"""Tests for the initial versioned V3 configuration schema and parser."""

import json
from dataclasses import FrozenInstanceError

import pytest

from v3_config import (
    V3_CONFIG_SCHEMA_VERSION,
    V3_MODEL_SCHEMA_VERSION,
    V3ConfigValidationError,
    V3ModelConfig,
    V3RunConfig,
    V3RuntimeConfig,
    ValidationIssue,
    ValidationReport,
    canonical_config_json,
    parse_v3_config,
    validate_v3_config,
)


def valid_raw_config():
    return {
        "schema_version": V3_CONFIG_SCHEMA_VERSION,
        "model": {
            "schema_version": V3_MODEL_SCHEMA_VERSION,
            "parameters": {},
        },
        "runtime": {},
    }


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


def test_validate_v3_config_accepts_the_initial_empty_model_schema():
    report = validate_v3_config(valid_raw_config())

    assert report.is_valid
    assert report.issues == ()


def test_parse_v3_config_defaults_omitted_runtime_to_registry_default():
    raw = valid_raw_config()
    del raw["runtime"]

    config = parse_v3_config(raw)

    assert config.runtime.scheduler_id is None
    assert config.model.parameters == {}


def test_parse_v3_config_preserves_explicit_scheduler_selection():
    raw = valid_raw_config()
    raw["runtime"]["scheduler_id"] = "mesa_hybrid_abm"

    config = parse_v3_config(raw)

    assert config.runtime.scheduler_id == "mesa_hybrid_abm"


def test_unknown_fields_are_rejected_at_every_schema_level():
    raw = {
        "zeta": 1,
        "schema_version": "1",
        "model": {
            "z_model": 2,
            "schema_version": "1",
            "parameters": {"population": 100},
        },
        "runtime": {"z_runtime": 3},
    }

    report = validate_v3_config(raw)

    assert [issue.code for issue in report.issues] == [
        "FIELD_UNKNOWN",
        "FIELD_UNKNOWN",
        "FIELD_UNKNOWN",
        "FIELD_UNKNOWN",
    ]
    assert [issue.path for issue in report.issues] == [
        "zeta",
        "model.z_model",
        "model.parameters.population",
        "runtime.z_runtime",
    ]


def test_validation_issue_order_does_not_depend_on_mapping_insertion_order():
    first = {
        "unexpected_b": 1,
        "runtime": {"unexpected_d": 2},
        "model": {"schema_version": "1", "parameters": {}},
        "schema_version": "1",
        "unexpected_a": 3,
    }
    second = {
        "unexpected_a": 3,
        "schema_version": "1",
        "model": {"parameters": {}, "schema_version": "1"},
        "runtime": {"unexpected_d": 2},
        "unexpected_b": 1,
    }

    assert validate_v3_config(first) == validate_v3_config(second)


def test_whole_config_validation_aggregates_missing_required_fields():
    report = validate_v3_config({"runtime": {}})

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("FIELD_REQUIRED", "schema_version"),
        ("FIELD_REQUIRED", "model"),
    ]


def test_whole_config_validation_aggregates_independent_type_errors():
    report = validate_v3_config(
        {
            "schema_version": 1,
            "model": [],
            "runtime": {"scheduler_id": None},
        }
    )

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("TYPE_STRING_REQUIRED", "schema_version"),
        ("TYPE_MAPPING_REQUIRED", "model"),
        ("TYPE_STRING_REQUIRED", "runtime.scheduler_id"),
    ]


def test_unsupported_top_level_and_model_versions_are_reported():
    raw = valid_raw_config()
    raw["schema_version"] = "2"
    raw["model"]["schema_version"] = "2"

    report = validate_v3_config(raw)

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("SCHEMA_VERSION_UNSUPPORTED", "schema_version"),
        ("SCHEMA_VERSION_UNSUPPORTED", "model.schema_version"),
    ]


def test_empty_scheduler_id_is_reported():
    raw = valid_raw_config()
    raw["runtime"]["scheduler_id"] = " "

    report = validate_v3_config(raw)

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("VALUE_EMPTY", "runtime.scheduler_id")
    ]


def test_non_mapping_configuration_and_nested_objects_are_reported():
    assert validate_v3_config([]).issues[0].code == "TYPE_MAPPING_REQUIRED"

    report = validate_v3_config(
        {
            "schema_version": "1",
            "model": None,
            "runtime": [],
        }
    )
    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("TYPE_MAPPING_REQUIRED", "model"),
        ("TYPE_MAPPING_REQUIRED", "runtime"),
    ]


def test_non_string_mapping_keys_are_rejected():
    raw = valid_raw_config()
    raw[7] = "invalid key"

    report = validate_v3_config(raw)

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("KEY_TYPE_INVALID", "$")
    ]


def test_parse_failure_raises_exception_with_complete_report():
    raw = valid_raw_config()
    raw["unexpected"] = True

    with pytest.raises(V3ConfigValidationError) as captured:
        parse_v3_config(raw)

    assert captured.value.report == validate_v3_config(raw)
    assert captured.value.report.issues[0].code == "FIELD_UNKNOWN"


def test_validation_report_detaches_mutable_issue_sequences():
    issues = [ValidationIssue("FIELD_UNKNOWN", "extra", "unknown")]
    report = ValidationReport(issues)
    issues.clear()

    assert len(report.issues) == 1
    assert isinstance(report.issues, tuple)
    with pytest.raises(TypeError):
        ValidationReport([object()])



def test_parsed_configuration_is_detached_and_deeply_immutable():
    raw = valid_raw_config()
    raw["runtime"]["scheduler_id"] = "fixed_step"
    config = parse_v3_config(raw)

    raw["runtime"]["scheduler_id"] = "mesa_hybrid_abm"
    raw["model"]["parameters"]["later_field"] = 10

    assert config.runtime.scheduler_id == "fixed_step"
    assert dict(config.model.parameters) == {}
    with pytest.raises(TypeError):
        config.model.parameters["later_field"] = 10
    with pytest.raises(FrozenInstanceError):
        config.runtime.scheduler_id = "engine_hybrid"
