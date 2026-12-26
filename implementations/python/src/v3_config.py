"""Versioned structural types for the initial V3 run configuration.

Scientific model parameters are deliberately not invented here. The initial
model parameter catalogue is empty until the scientific specification
authorises concrete fields. Runtime settings are kept in a separate object.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

V3_CONFIG_SCHEMA_VERSION = "1"
V3_MODEL_SCHEMA_VERSION = "1"


def _freeze_json_value(value: Any, path: str) -> Any:
    """Detach and recursively freeze a JSON-compatible configuration value."""
    if isinstance(value, Mapping):
        frozen: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"{path} mapping keys must be strings")
            frozen[key] = _freeze_json_value(item, f"{path}.{key}")
        return MappingProxyType(frozen)
    if isinstance(value, (list, tuple)):
        return tuple(
            _freeze_json_value(item, f"{path}[{index}]")
            for index, item in enumerate(value)
        )
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"{path} must not contain NaN or infinity")
        return value
    raise TypeError(f"{path} contains unsupported value type: {type(value).__name__}")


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

    def __post_init__(self) -> None:
        if self.scheduler_id is not None and (
            not isinstance(self.scheduler_id, str) or not self.scheduler_id.strip()
        ):
            raise ValueError("scheduler_id must be a non-empty string or None")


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


def canonical_config_json(config: V3RunConfig) -> str:
    """Return deterministic JSON for a validated structural V3 config record."""
    if not isinstance(config, V3RunConfig):
        raise TypeError("config must be a V3RunConfig")
    payload = {
        "schema_version": config.schema_version,
        "model": {
            "schema_version": config.model.schema_version,
            "parameters": _thaw_json_value(config.model.parameters),
        },
        "runtime": {"scheduler_id": config.runtime.scheduler_id},
    }
    return json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )
