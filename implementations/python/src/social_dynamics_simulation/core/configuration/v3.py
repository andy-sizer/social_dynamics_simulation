"""Versioned V3 run configuration records and strict raw-input parsing.

Scientific model parameters are deliberately not invented here. The initial
model parameter catalogue is empty until the scientific specification
authorises concrete fields. Runtime settings are kept in a separate object.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Real
from types import MappingProxyType
from typing import Any

V3_CONFIG_SCHEMA_VERSION = "2"
V3_MODEL_SCHEMA_VERSION = "1"
_MAX_RNG_SEED_TEXT = str((1 << 128) - 1)


def _thaw_json_value(value: Any) -> Any:
    """Convert frozen configuration values to JSON-compatible containers."""
    if isinstance(value, Mapping):
        return {key: _thaw_json_value(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json_value(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class V3ModelConfig:
    """Versioned scientific configuration envelope.

    The parameter catalogue is intentionally empty in this structural
    foundation. Concrete scientific parameters require an approved model
    specification and a corresponding schema update.
    """

    schema_version: str = V3_MODEL_SCHEMA_VERSION
    parameters: Mapping[str, object] | None = None

    def __post_init__(self) -> None:
        if self.schema_version != V3_MODEL_SCHEMA_VERSION:
            raise ValueError("unsupported V3 model schema version")
        raw = {} if self.parameters is None else self.parameters
        if not isinstance(raw, Mapping):
            raise TypeError("model parameters must be a mapping")
        if raw:
            raise ValueError("no scientific V3 model parameters are registered yet")
        object.__setattr__(self, "parameters", MappingProxyType({}))


@dataclass(frozen=True, slots=True)
class V3RuntimeConfig:
    """Operational settings kept separate from scientific model parameters."""

    scheduler_id: str | None = None
    rng_seed: int | None = None
    rng_seed_source: str = "caller"

    def __post_init__(self) -> None:
        if self.scheduler_id is not None and (
            not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip()
        ):
            raise ValueError("scheduler_id must be a non-empty string or None")
        if not isinstance(self.rng_seed_source, str) or self.rng_seed_source not in {
            "caller",
            "os_entropy",
        }:
            raise ValueError("rng_seed_source must be 'caller' or 'os_entropy'")
        if self.rng_seed is not None and (
            type(self.rng_seed) is not int or not 0 <= self.rng_seed < (1 << 128)
        ):
            raise ValueError("rng_seed must be an unsigned 128-bit integer")
        if self.rng_seed_source == "os_entropy" and self.rng_seed is not None:
            raise ValueError("rng_seed must be omitted when using OS entropy")


@dataclass(frozen=True, slots=True)
class V3RunConfig:
    """Top-level, versioned V3 configuration record."""

    schema_version: str
    model: V3ModelConfig
    runtime: V3RuntimeConfig

    def __post_init__(self) -> None:
        if self.schema_version != V3_CONFIG_SCHEMA_VERSION:
            raise ValueError("unsupported V3 configuration schema version")
        if not isinstance(self.model, V3ModelConfig):
            raise TypeError("model must be a V3ModelConfig")
        if not isinstance(self.runtime, V3RuntimeConfig):
            raise TypeError("runtime must be a V3RuntimeConfig")
        if self.runtime.rng_seed_source == "caller" and self.runtime.rng_seed is None:
            raise ValueError("caller RNG policy requires an explicit V3 root seed")


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    """One stable, machine-readable configuration validation issue."""

    code: str
    path: str
    message: str


@dataclass(frozen=True, slots=True)
class ValidationReport:
    """Immutable, deterministically ordered whole-configuration result."""

    issues: tuple[ValidationIssue, ...]

    def __post_init__(self) -> None:
        issues = tuple(self.issues)
        if not all(isinstance(issue, ValidationIssue) for issue in issues):
            raise TypeError("issues must contain only ValidationIssue records")
        object.__setattr__(self, "issues", issues)

    @property
    def is_valid(self) -> bool:
        """Whether validation found no issues."""
        return not self.issues


class V3ValueValidationError(ValueError):
    """Fail-fast error for one V3 scalar boundary, with a stable issue."""

    def __init__(self, issue: ValidationIssue) -> None:
        self.issue = issue
        super().__init__(f"{issue.code} at {issue.path}: {issue.message}")


def require_v3_integer(
    value: object,
    *,
    path: str,
    minimum: int = 0,
    maximum: int | None = None,
) -> int:
    """Validate an exact integer without bool or float coercion."""
    if type(value) is not int:
        raise V3ValueValidationError(
            ValidationIssue(
                "TYPE_INTEGER_REQUIRED", path, "value must be an exact integer"
            )
        )
    if value < minimum:
        raise V3ValueValidationError(
            ValidationIssue("VALUE_BELOW_MINIMUM", path, f"value must be >= {minimum}")
        )
    if maximum is not None and value > maximum:
        raise V3ValueValidationError(
            ValidationIssue("VALUE_ABOVE_MAXIMUM", path, f"value must be <= {maximum}")
        )
    return value


def require_v3_number(
    value: object,
    *,
    path: str,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float:
    """Validate a finite real number, rejecting bool and implicit string parsing."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise V3ValueValidationError(
            ValidationIssue("TYPE_NUMBER_REQUIRED", path, "value must be a real number")
        )
    try:
        result = float(value)
    except OverflowError:
        result = math.inf if value > 0 else -math.inf
    if not math.isfinite(result):
        raise V3ValueValidationError(
            ValidationIssue("VALUE_NOT_FINITE", path, "value must be finite")
        )
    if minimum is not None and result < minimum:
        raise V3ValueValidationError(
            ValidationIssue("VALUE_BELOW_MINIMUM", path, f"value must be >= {minimum}")
        )
    if maximum is not None and result > maximum:
        raise V3ValueValidationError(
            ValidationIssue("VALUE_ABOVE_MAXIMUM", path, f"value must be <= {maximum}")
        )
    return result


class V3ConfigValidationError(ValueError):
    """Raised when raw V3 configuration cannot be parsed."""

    def __init__(self, report: ValidationReport) -> None:
        self.report = report
        summary = "; ".join(
            f"{issue.code} at {issue.path}: {issue.message}" for issue in report.issues
        )
        super().__init__(summary or "invalid V3 configuration")


def _unknown_key_issues(
    mapping: Mapping[object, object],
    *,
    allowed: tuple[str, ...],
    path: str,
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    allowed_set = set(allowed)
    for key in sorted(
        (item for item in mapping if isinstance(item, str) and item not in allowed_set)
    ):
        issues.append(
            ValidationIssue(
                "FIELD_UNKNOWN",
                f"{path}.{key}" if path else key,
                "unknown configuration field",
            )
        )
    invalid_keys = sorted(
        (item for item in mapping if not isinstance(item, str)),
        key=lambda item: type(item).__name__,
    )
    for _ in invalid_keys:
        issues.append(
            ValidationIssue(
                "KEY_TYPE_INVALID",
                path or "$",
                "configuration mapping keys must be strings",
            )
        )
    return issues


def validate_v3_config(raw: object) -> ValidationReport:
    """Validate a complete raw configuration and report independent issues.

    The report order follows the schema's field order. Unknown string keys are
    reported lexically within each object so mapping insertion order cannot
    change the result.
    """
    if not isinstance(raw, Mapping):
        return ValidationReport(
            (
                ValidationIssue(
                    "TYPE_MAPPING_REQUIRED",
                    "$",
                    "configuration must be a mapping",
                ),
            )
        )

    issues = _unknown_key_issues(
        raw,
        allowed=("schema_version", "model", "runtime"),
        path="",
    )
    schema_version = raw.get("schema_version")
    if "schema_version" not in raw:
        issues.append(
            ValidationIssue(
                "FIELD_REQUIRED", "schema_version", "required field is missing"
            )
        )
    elif not isinstance(schema_version, str):
        issues.append(
            ValidationIssue(
                "TYPE_STRING_REQUIRED",
                "schema_version",
                "schema version must be a string",
            )
        )
    elif schema_version != V3_CONFIG_SCHEMA_VERSION:
        issues.append(
            ValidationIssue(
                "SCHEMA_VERSION_UNSUPPORTED",
                "schema_version",
                f"unsupported V3 configuration schema version: {schema_version}",
            )
        )

    model = raw.get("model")
    if "model" not in raw:
        issues.append(
            ValidationIssue("FIELD_REQUIRED", "model", "required field is missing")
        )
    elif not isinstance(model, Mapping):
        issues.append(
            ValidationIssue("TYPE_MAPPING_REQUIRED", "model", "model must be a mapping")
        )
    else:
        issues.extend(
            _unknown_key_issues(
                model,
                allowed=("schema_version", "parameters"),
                path="model",
            )
        )
        model_version = model.get("schema_version")
        if "schema_version" not in model:
            issues.append(
                ValidationIssue(
                    "FIELD_REQUIRED",
                    "model.schema_version",
                    "required field is missing",
                )
            )
        elif not isinstance(model_version, str):
            issues.append(
                ValidationIssue(
                    "TYPE_STRING_REQUIRED",
                    "model.schema_version",
                    "model schema version must be a string",
                )
            )
        elif model_version != V3_MODEL_SCHEMA_VERSION:
            issues.append(
                ValidationIssue(
                    "SCHEMA_VERSION_UNSUPPORTED",
                    "model.schema_version",
                    f"unsupported V3 model schema version: {model_version}",
                )
            )

        parameters = model.get("parameters", {})
        if not isinstance(parameters, Mapping):
            issues.append(
                ValidationIssue(
                    "TYPE_MAPPING_REQUIRED",
                    "model.parameters",
                    "model parameters must be a mapping",
                )
            )
        else:
            issues.extend(
                _unknown_key_issues(
                    parameters,
                    allowed=(),
                    path="model.parameters",
                )
            )

    runtime = raw.get("runtime", {})
    if not isinstance(runtime, Mapping):
        issues.append(
            ValidationIssue(
                "TYPE_MAPPING_REQUIRED", "runtime", "runtime must be a mapping"
            )
        )
    else:
        issues.extend(
            _unknown_key_issues(
                runtime,
                allowed=("scheduler_id", "rng_seed", "rng_seed_source"),
                path="runtime",
            )
        )
        if "scheduler_id" in runtime:
            scheduler_id = runtime["scheduler_id"]
            if not isinstance(scheduler_id, str):
                issues.append(
                    ValidationIssue(
                        "TYPE_STRING_REQUIRED",
                        "runtime.scheduler_id",
                        "scheduler_id must be a string; omit it to use the registry default",
                    )
                )
            elif not scheduler_id.strip():
                issues.append(
                    ValidationIssue(
                        "VALUE_EMPTY",
                        "runtime.scheduler_id",
                        "scheduler_id must not be empty",
                    )
                )
        seed_source = runtime.get("rng_seed_source", "caller")
        if not isinstance(seed_source, str) or seed_source not in {
            "caller",
            "os_entropy",
        }:
            issues.append(
                ValidationIssue(
                    "RNG_SEED_SOURCE_INVALID",
                    "runtime.rng_seed_source",
                    "rng_seed_source must be 'caller' or 'os_entropy'",
                )
            )
        seed = runtime.get("rng_seed")
        if seed_source == "caller":
            if "rng_seed" not in runtime:
                issues.append(
                    ValidationIssue(
                        "RNG_SEED_REQUIRED",
                        "runtime.rng_seed",
                        "caller seed policy requires an unsigned 128-bit root seed",
                    )
                )
            elif (
                not isinstance(seed, str)
                or re.fullmatch(r"0|[1-9][0-9]*", seed) is None
            ):
                issues.append(
                    ValidationIssue(
                        "RNG_SEED_TYPE_INVALID",
                        "runtime.rng_seed",
                        "rng_seed must be a canonical unsigned decimal string",
                    )
                )
            elif len(seed) > len(_MAX_RNG_SEED_TEXT) or (
                len(seed) == len(_MAX_RNG_SEED_TEXT) and seed > _MAX_RNG_SEED_TEXT
            ):
                issues.append(
                    ValidationIssue(
                        "RNG_SEED_RANGE_INVALID",
                        "runtime.rng_seed",
                        "rng_seed must be an unsigned 128-bit integer",
                    )
                )
        elif "rng_seed" in runtime:
            issues.append(
                ValidationIssue(
                    "RNG_SEED_CONFLICT",
                    "runtime.rng_seed",
                    "omit rng_seed when rng_seed_source is 'os_entropy'",
                )
            )

    return ValidationReport(tuple(issues))


def parse_v3_config(raw: object) -> V3RunConfig:
    """Parse raw input into a canonical immutable V3 configuration record."""
    report = validate_v3_config(raw)
    if not report.is_valid:
        raise V3ConfigValidationError(report)

    assert isinstance(raw, Mapping)
    model = raw["model"]
    assert isinstance(model, Mapping)
    runtime = raw.get("runtime", {})
    assert isinstance(runtime, Mapping)
    return V3RunConfig(
        schema_version=raw["schema_version"],
        model=V3ModelConfig(
            schema_version=model["schema_version"],
            parameters=model.get("parameters", {}),
        ),
        runtime=V3RuntimeConfig(
            scheduler_id=runtime.get("scheduler_id"),
            rng_seed=(int(runtime["rng_seed"]) if "rng_seed" in runtime else None),
            rng_seed_source=runtime.get("rng_seed_source", "caller"),
        ),
    )


def preflight_v3_runtime_config(
    config: V3RunConfig, registry: object
) -> ValidationReport:
    """Check scheduler resolution without constructing or initialising a backend.

    Capability checks are intentionally absent until runtime configuration
    declares capability requirements. The current schema requests only a
    scheduler identifier.
    """
    from social_dynamics_simulation.scheduling.runtime import SchedulerRegistry

    if not isinstance(config, V3RunConfig):
        raise TypeError("config must be a V3RunConfig")
    if not isinstance(registry, SchedulerRegistry):
        raise TypeError("registry must be a SchedulerRegistry")

    available = {item.scheduler_id for item in registry.available_schedulers()}
    selected = config.runtime.scheduler_id
    if selected is None:
        selected = registry.default_scheduler_id
        if selected is None:
            return ValidationReport(
                (
                    ValidationIssue(
                        "RUNTIME_SCHEDULER_UNRESOLVED",
                        "runtime.scheduler_id",
                        "no scheduler was selected and the registry has no default",
                    ),
                )
            )
    issues: list[ValidationIssue] = []
    if selected not in available:
        issues.append(
            ValidationIssue(
                "RUNTIME_SCHEDULER_UNKNOWN",
                "runtime.scheduler_id",
                f"scheduler is not registered: {selected}",
            )
        )
    if config.runtime.rng_seed_source == "caller" and config.runtime.rng_seed is None:
        issues.append(
            ValidationIssue(
                "RNG_SEED_REQUIRED",
                "runtime.rng_seed",
                "caller seed policy requires an unsigned 128-bit root seed",
            )
        )
    return ValidationReport(tuple(issues))


def canonical_config_json(config: V3RunConfig) -> str:
    """Return deterministic JSON for a validated structural V3 config record."""
    if not isinstance(config, V3RunConfig):
        raise TypeError("config must be a V3RunConfig")
    runtime_payload: dict[str, str] = {}
    if config.runtime.scheduler_id is not None:
        runtime_payload["scheduler_id"] = config.runtime.scheduler_id
    if config.runtime.rng_seed is not None:
        runtime_payload["rng_seed"] = str(config.runtime.rng_seed)
    runtime_payload["rng_seed_source"] = config.runtime.rng_seed_source
    payload = {
        "schema_version": config.schema_version,
        "model": {
            "schema_version": config.model.schema_version,
            "parameters": _thaw_json_value(config.model.parameters),
        },
        "runtime": runtime_payload,
    }
    return json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )


def build_scheduler_run_config(config: V3RunConfig):
    """Translate validated V3 runtime settings into the scheduler runtime API."""
    from social_dynamics_simulation.scheduling.runtime import RunConfig

    if not isinstance(config, V3RunConfig):
        raise TypeError("config must be a V3RunConfig")
    return RunConfig(
        scheduler_id=config.runtime.scheduler_id,
        rng_seed=config.runtime.rng_seed,
        rng_seed_source=config.runtime.rng_seed_source,
        source_config_fingerprint=hashlib.sha256(
            canonical_config_json(config).encode("utf-8")
        ).hexdigest(),
    )
