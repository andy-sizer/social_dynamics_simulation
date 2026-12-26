"""Portable callback identity registry for scheduler continuation state.

Only registered callback factories cross the checkpoint boundary. Live Python
callables, closures, bound methods and generator frames are never serialised.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any


class CallbackRegistryError(ValueError):
    """Raised when callback identity or portable payload validation fails."""


@dataclass(frozen=True, slots=True)
class CallbackBinding:
    """Portable reference to a callback plus its JSON-compatible state."""

    callback_id: str
    schema_version: str
    payload: Mapping[str, Any]

    def to_record(self) -> dict[str, object]:
        return {
            "callback_id": self.callback_id,
            "schema_version": self.schema_version,
            "payload": dict(self.payload),
        }


CallbackFactory = Callable[[Mapping[str, Any]], Callable[..., Any]]


class CallbackRegistry:
    """Resolve stable callback IDs into executable callbacks for one runtime."""

    SCHEMA_VERSION = "callback-binding-v1"

    def __init__(self) -> None:
        self._factories: dict[str, tuple[str, CallbackFactory]] = {}

    def register(
        self, callback_id: str, schema_version: str, factory: CallbackFactory
    ) -> None:
        if not isinstance(callback_id, str) or not callback_id.strip():
            raise CallbackRegistryError("callback_id must be a non-empty string")
        if not isinstance(schema_version, str) or not schema_version.strip():
            raise CallbackRegistryError("schema_version must be a non-empty string")
        if not callable(factory):
            raise CallbackRegistryError("callback factory must be callable")
        if callback_id in self._factories:
            raise CallbackRegistryError(f"callback already registered: {callback_id}")
        self._factories[callback_id] = (schema_version, factory)

    @staticmethod
    def _validate_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(payload, Mapping):
            raise CallbackRegistryError("callback payload must be a mapping")
        copied = dict(payload)

        def validate(value: object, path: str = "$") -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    if not isinstance(key, str):
                        raise CallbackRegistryError(
                            f"callback payload object key at {path} must be a string"
                        )
                    validate(child, f"{path}.{key}")
            elif isinstance(value, (list, tuple)):
                for index, child in enumerate(value):
                    validate(child, f"{path}[{index}]")

        validate(copied)
        try:
            json.dumps(
                copied, sort_keys=True, separators=(",", ":"), allow_nan=False
            )
        except (TypeError, ValueError) as exc:
            raise CallbackRegistryError(
                f"callback payload is not portable JSON: {exc}"
            ) from exc
        return copied

    def bind(
        self, callback_id: str, payload: Mapping[str, Any] | None = None
    ) -> CallbackBinding:
        registered = self._factories.get(callback_id)
        if registered is None:
            raise CallbackRegistryError(f"unknown callback: {callback_id}")
        schema_version, _ = registered
        copied = self._validate_payload({} if payload is None else payload)
        return CallbackBinding(callback_id, schema_version, MappingProxyType(copied))

    def resolve(self, binding: CallbackBinding) -> Callable[..., Any]:
        if not isinstance(binding, CallbackBinding):
            raise CallbackRegistryError("binding must be a CallbackBinding")
        registered = self._factories.get(binding.callback_id)
        if registered is None:
            raise CallbackRegistryError(f"unknown callback: {binding.callback_id}")
        schema_version, factory = registered
        if binding.schema_version != schema_version:
            raise CallbackRegistryError(
                f"callback schema mismatch for {binding.callback_id}: "
                f"expected {schema_version}, got {binding.schema_version}"
            )
        payload = self._validate_payload(binding.payload)
        callback = factory(MappingProxyType(payload))
        if not callable(callback):
            raise CallbackRegistryError(
                f"callback factory {binding.callback_id} did not return a callable"
            )
        return callback

    def restore_binding(self, record: Mapping[str, object]) -> CallbackBinding:
        if not isinstance(record, Mapping):
            raise CallbackRegistryError("callback record must be a mapping")
        if set(record) != {"callback_id", "schema_version", "payload"}:
            raise CallbackRegistryError("callback record fields are invalid")
        callback_id = record["callback_id"]
        schema_version = record["schema_version"]
        if not isinstance(callback_id, str) or not isinstance(schema_version, str):
            raise CallbackRegistryError("callback identity fields must be strings")
        registered = self._factories.get(callback_id)
        if registered is None:
            raise CallbackRegistryError(f"unknown callback: {callback_id}")
        if registered[0] != schema_version:
            raise CallbackRegistryError(f"callback schema mismatch for {callback_id}")
        payload = record["payload"]
        if not isinstance(payload, Mapping):
            raise CallbackRegistryError("callback payload must be a mapping")
        return self.bind(callback_id, payload)
