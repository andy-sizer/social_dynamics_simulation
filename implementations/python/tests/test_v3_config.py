"""Tests for the initial versioned V3 configuration schema and parser."""

# ruff: noqa: I001

import json
import math
from dataclasses import FrozenInstanceError

import hypothesis
import pytest

from social_dynamics_simulation.core.configuration.v3 import (
    V3_CONFIG_SCHEMA_VERSION,
    V3_MODEL_SCHEMA_VERSION,
    V3ConfigValidationError,
    V3ModelConfig,
    V3RunConfig,
    V3RuntimeConfig,
    ValidationIssue,
    ValidationReport,
    build_scheduler_run_config,
    canonical_config_json,
    parse_v3_config,
    preflight_v3_runtime_config,
    require_v3_integer,
    require_v3_number,
    validate_v3_config,
)


def valid_raw_config():
    return {
        "schema_version": V3_CONFIG_SCHEMA_VERSION,
        "model": {
            "schema_version": V3_MODEL_SCHEMA_VERSION,
            "parameters": {},
        },
        "runtime": {"rng_seed": "1234"},
    }


def test_v3_run_config_separates_model_and_runtime_settings():
    config = V3RunConfig(
        schema_version=V3_CONFIG_SCHEMA_VERSION,
        model=V3ModelConfig(),
        runtime=V3RuntimeConfig(scheduler_id="fixed_step", rng_seed=1234),
    )

    assert config.model.schema_version == V3_MODEL_SCHEMA_VERSION
    assert dict(config.model.parameters) == {}
    assert config.runtime.scheduler_id == "fixed_step"
    assert config.runtime.rng_seed == 1234


def test_v3_model_parameter_catalogue_fails_closed_until_scientific_fields_are_approved():
    with pytest.raises(ValueError, match="no scientific V3 model parameters"):
        V3ModelConfig(parameters={"population": 100})


def test_v3_schema_versions_are_explicit_and_checked():
    with pytest.raises(ValueError, match="unsupported V3 configuration schema"):
        V3RunConfig(
            schema_version="1",
            model=V3ModelConfig(),
            runtime=V3RuntimeConfig(),
        )

    with pytest.raises(ValueError, match="unsupported V3 model schema"):
        V3ModelConfig(schema_version="2")


def test_runtime_scheduler_selection_is_optional_but_not_blank():
    assert V3RuntimeConfig(rng_seed=1234).scheduler_id is None
    with pytest.raises(ValueError, match="non-empty string"):
        V3RuntimeConfig(scheduler_id="  ")


def test_canonical_config_json_is_stable_and_language_neutral():
    config = V3RunConfig(
        schema_version=V3_CONFIG_SCHEMA_VERSION,
        model=V3ModelConfig(),
        runtime=V3RuntimeConfig(scheduler_id="fixed_step", rng_seed=1234),
    )

    encoded = canonical_config_json(config)
    assert encoded == (
        '{"model":{"parameters":{},"schema_version":"1"},'
        '"runtime":{"rng_seed":"1234","rng_seed_source":"caller","scheduler_id":"fixed_step"},"schema_version":"2"}'
    )
    assert json.loads(encoded)["runtime"]["scheduler_id"] == "fixed_step"


def test_canonical_config_json_rejects_non_config_objects():
    with pytest.raises(TypeError, match="V3RunConfig"):
        canonical_config_json({})


def test_validate_v3_config_accepts_the_initial_empty_model_schema():
    report = validate_v3_config(valid_raw_config())

    assert report.is_valid
    assert report.issues == ()


def test_parse_v3_config_requires_seed_even_when_scheduler_uses_registry_default():
    raw = valid_raw_config()
    del raw["runtime"]

    with pytest.raises(V3ConfigValidationError) as captured:
        parse_v3_config(raw)

    assert [(issue.code, issue.path) for issue in captured.value.report.issues] == [
        ("RNG_SEED_REQUIRED", "runtime.rng_seed")
    ]


def test_parse_v3_config_preserves_explicit_scheduler_selection():
    raw = valid_raw_config()
    raw["runtime"]["scheduler_id"] = "mesa_hybrid_abm"

    config = parse_v3_config(raw)

    assert config.runtime.scheduler_id == "mesa_hybrid_abm"


def test_unknown_fields_are_rejected_at_every_schema_level():
    raw = {
        "zeta": 1,
        "schema_version": "2",
        "model": {
            "z_model": 2,
            "schema_version": "1",
            "parameters": {"population": 100},
        },
        "runtime": {"z_runtime": 3, "rng_seed": "12"},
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
        ("RNG_SEED_REQUIRED", "runtime.rng_seed"),
    ]


def test_whole_config_validation_aggregates_independent_type_errors():
    report = validate_v3_config(
        {
            "schema_version": 1,
            "model": [],
            "runtime": {"scheduler_id": None, "rng_seed": "12"},
        }
    )

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("TYPE_STRING_REQUIRED", "schema_version"),
        ("TYPE_MAPPING_REQUIRED", "model"),
        ("TYPE_STRING_REQUIRED", "runtime.scheduler_id"),
    ]


def test_unsupported_top_level_and_model_versions_are_reported():
    raw = valid_raw_config()
    raw["schema_version"] = "3"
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
            "schema_version": "2",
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


@pytest.mark.parametrize("value", [True, 1.0, 1.5, "1", None])
def test_v3_integer_boundary_rejects_coercion(value):
    from social_dynamics_simulation.core.configuration.v3 import V3ValueValidationError

    with pytest.raises(V3ValueValidationError) as captured:
        require_v3_integer(value, path="model.example_count")
    assert captured.value.issue.code == "TYPE_INTEGER_REQUIRED"
    assert captured.value.issue.path == "model.example_count"


def test_v3_integer_boundary_enforces_exact_inclusive_ranges():
    assert require_v3_integer(2, path="count", minimum=2, maximum=3) == 2
    assert require_v3_integer(3, path="count", minimum=2, maximum=3) == 3
    with pytest.raises(ValueError, match="VALUE_BELOW_MINIMUM"):
        require_v3_integer(1, path="count", minimum=2)
    with pytest.raises(ValueError, match="VALUE_ABOVE_MAXIMUM"):
        require_v3_integer(4, path="count", maximum=3)


@pytest.mark.parametrize("value", [True, "1.2", None])
def test_v3_number_boundary_rejects_bool_and_implicit_coercion(value):
    from social_dynamics_simulation.core.configuration.v3 import V3ValueValidationError

    with pytest.raises(V3ValueValidationError) as captured:
        require_v3_number(value, path="model.example_rate")
    assert captured.value.issue.code == "TYPE_NUMBER_REQUIRED"


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_v3_number_boundary_rejects_non_finite_values(value):
    from social_dynamics_simulation.core.configuration.v3 import V3ValueValidationError

    with pytest.raises(V3ValueValidationError) as captured:
        require_v3_number(value, path="model.example_rate")
    assert captured.value.issue.code == "VALUE_NOT_FINITE"


def test_v3_number_boundary_rejects_integer_overflow():
    from social_dynamics_simulation.core.configuration.v3 import V3ValueValidationError

    with pytest.raises(V3ValueValidationError) as captured:
        require_v3_number(10**10000, path="model.example_rate")
    assert captured.value.issue.code == "VALUE_NOT_FINITE"


def test_v3_number_boundary_enforces_ranges_and_returns_canonical_float():
    assert require_v3_number(1, path="rate", minimum=0, maximum=1) == 1.0
    assert require_v3_number(0.5, path="rate", minimum=0, maximum=1) == 0.5
    with pytest.raises(ValueError, match="VALUE_BELOW_MINIMUM"):
        require_v3_number(-0.1, path="rate", minimum=0)
    with pytest.raises(ValueError, match="VALUE_ABOVE_MAXIMUM"):
        require_v3_number(1.1, path="rate", maximum=1)


def test_runtime_preflight_checks_all_five_scheduler_options_without_factories():
    from social_dynamics_simulation.application.scheduler_registry import (
        SUPPORTED_SCHEDULER_IDS,
    )
    from social_dynamics_simulation.scheduling.runtime import (
        SchedulerRegistration,
        SchedulerRegistry,
    )

    factory_calls = []
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    for scheduler_id in SUPPORTED_SCHEDULER_IDS:

        def factory(config, selected=scheduler_id):
            factory_calls.append(selected)
            raise AssertionError("preflight must not construct a backend")

        registry.register(
            SchedulerRegistration(
                scheduler_id=scheduler_id,
                factory=factory,
                description=f"{scheduler_id} preflight test",
            )
        )

    for scheduler_id in SUPPORTED_SCHEDULER_IDS:
        raw = valid_raw_config()
        raw["runtime"]["scheduler_id"] = scheduler_id
        report = preflight_v3_runtime_config(parse_v3_config(raw), registry)
        assert report.is_valid

    assert factory_calls == []


def test_runtime_preflight_reports_unknown_and_unresolved_scheduler():
    from social_dynamics_simulation.scheduling.runtime import (
        SchedulerRegistration,
        SchedulerRegistry,
    )

    registry = SchedulerRegistry()
    registry.register(
        SchedulerRegistration(
            scheduler_id="known",
            factory=lambda config: object(),
            description="Known scheduler",
        )
    )
    raw = valid_raw_config()
    raw["runtime"]["scheduler_id"] = "missing"
    unknown = preflight_v3_runtime_config(parse_v3_config(raw), registry)
    assert [(item.code, item.path) for item in unknown.issues] == [
        ("RUNTIME_SCHEDULER_UNKNOWN", "runtime.scheduler_id")
    ]

    raw["runtime"] = {"rng_seed": "1234"}
    unresolved = preflight_v3_runtime_config(parse_v3_config(raw), registry)
    assert [(item.code, item.path) for item in unresolved.issues] == [
        ("RUNTIME_SCHEDULER_UNRESOLVED", "runtime.scheduler_id")
    ]


def test_v2_configuration_validation_compatibility_remains_intact():
    from social_dynamics_simulation.core.validation.input_validation import (
        validate_config,
    )
    from social_dynamics_simulation.legacy.v2.social_dynamics import Config

    config = Config(population=20, households=4, camps=2, years=1, target_population=20)
    assert validate_config(config) is None
    with pytest.raises(ValueError):
        Config(population=True)


def test_v3_validation_and_preflight_have_no_execution_rng_or_filesystem_side_effects(
    tmp_path, monkeypatch
):
    import numpy as np

    from social_dynamics_simulation.scheduling.runtime import (
        SchedulerRegistration,
        SchedulerRegistry,
        SchedulerRuntime,
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("validation must not execute or consume runtime resources")

    monkeypatch.setattr(SchedulerRuntime, "create_run", forbidden)
    monkeypatch.setattr(np.random, "default_rng", forbidden)
    factory_calls = []
    registry = SchedulerRegistry(default_scheduler_id="fixed_step")
    registry.register(
        SchedulerRegistration(
            scheduler_id="fixed_step",
            factory=lambda config: factory_calls.append(config) or forbidden(),
            description="Side-effect test scheduler",
        )
    )
    before = registry.available_schedulers()
    invalid = valid_raw_config()
    invalid["schema_version"] = "unsupported"

    report = validate_v3_config(invalid)
    assert not report.is_valid
    with pytest.raises(V3ConfigValidationError):
        parse_v3_config(invalid)

    valid = parse_v3_config(valid_raw_config())
    assert preflight_v3_runtime_config(valid, registry).is_valid
    assert registry.available_schedulers() == before
    assert factory_calls == []
    assert not (tmp_path / "unexpected-output").exists()


def test_versioned_json_fixtures_define_canonical_round_trip_and_rejection():
    from pathlib import Path

    fixture_dir = Path(__file__).parent / "fixtures"
    valid_text = (fixture_dir / "v3_config_v2_minimal.json").read_text(encoding="utf-8")
    valid_raw = json.loads(valid_text)
    parsed = parse_v3_config(valid_raw)
    assert canonical_config_json(parsed) + "\n" == valid_text
    assert parse_v3_config(json.loads(canonical_config_json(parsed))) == parsed

    unsupported_text = (fixture_dir / "v3_config_v3_unsupported.json").read_text(
        encoding="utf-8"
    )
    unsupported = validate_v3_config(json.loads(unsupported_text))
    assert [(issue.code, issue.path) for issue in unsupported.issues] == [
        ("SCHEMA_VERSION_UNSUPPORTED", "schema_version")
    ]


def test_v3_integer_validator_property_accepts_exact_non_negative_integers():
    @hypothesis.given(hypothesis.strategies.integers(min_value=0, max_value=10**9))
    def property_check(value):
        assert require_v3_integer(value, path="count") == value

    property_check()


def test_v3_number_validator_property_accepts_finite_real_values():
    @hypothesis.given(
        hypothesis.strategies.floats(allow_nan=False, allow_infinity=False, width=64)
    )
    def property_check(value):
        assert require_v3_number(value, path="measurement") == value

    property_check()


def test_v3_config_requires_caller_seed_or_explicit_entropy_policy():
    raw = valid_raw_config()
    raw["runtime"] = {}

    report = validate_v3_config(raw)
    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("RNG_SEED_REQUIRED", "runtime.rng_seed")
    ]

    raw["runtime"] = {"rng_seed_source": "os_entropy"}
    assert validate_v3_config(raw).is_valid

    raw["runtime"] = {"rng_seed_source": "os_entropy", "rng_seed": 4}
    assert [(issue.code, issue.path) for issue in validate_v3_config(raw).issues] == [
        ("RNG_SEED_CONFLICT", "runtime.rng_seed")
    ]


@pytest.mark.parametrize(
    "seed", [True, -1, 1 << 128, 1.0, "+42", "042", "١", "9" * 10000]
)
def test_v3_config_rejects_invalid_root_seed_values(seed):
    raw = valid_raw_config()
    raw["runtime"]["rng_seed"] = seed
    assert any(
        issue.code in {"RNG_SEED_TYPE_INVALID", "RNG_SEED_RANGE_INVALID"}
        for issue in validate_v3_config(raw).issues
    )


def test_validated_v3_config_builds_runtime_config_with_explicit_rng_policy():
    config = parse_v3_config(valid_raw_config())
    runtime_config = build_scheduler_run_config(config)

    assert runtime_config.rng_seed == 1234
    assert runtime_config.rng_seed_source == "caller"
    assert runtime_config.scheduler_id is None


def test_v3_config_can_select_explicit_os_entropy_policy():
    raw = valid_raw_config()
    raw["runtime"] = {"rng_seed_source": "os_entropy"}
    parsed = parse_v3_config(raw)
    runtime_config = build_scheduler_run_config(parsed)

    assert runtime_config.rng_seed is None
    assert runtime_config.rng_seed_source == "os_entropy"


def test_legacy_v3_config_schema_v1_is_rejected_without_implicit_seed_migration():
    from pathlib import Path

    legacy = json.loads(
        (Path(__file__).parent / "fixtures" / "v3_config_v1_minimal.json").read_text(
            encoding="utf-8"
        )
    )
    report = validate_v3_config(legacy)

    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("SCHEMA_VERSION_UNSUPPORTED", "schema_version"),
        ("RNG_SEED_REQUIRED", "runtime.rng_seed"),
    ]


def test_scheduler_run_config_carries_canonical_v3_config_fingerprint():
    import hashlib

    config = parse_v3_config(valid_raw_config())
    runtime_config = build_scheduler_run_config(config)

    assert (
        runtime_config.source_config_fingerprint
        == hashlib.sha256(canonical_config_json(config).encode("utf-8")).hexdigest()
    )
