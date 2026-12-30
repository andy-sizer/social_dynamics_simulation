import pytest

from social_dynamics_simulation.scheduling.callback_registry import (
    CallbackRegistry,
    CallbackRegistryError,
)


def test_registered_callback_round_trips_by_stable_identity():
    registry = CallbackRegistry()
    registry.register(
        "population.birth.v1",
        "birth-payload-v1",
        lambda payload: lambda population: population.append(payload["individual_id"]),
    )
    binding = registry.bind("population.birth.v1", {"individual_id": "person-17"})
    restored = registry.restore_binding(binding.to_record())
    callback = registry.resolve(restored)
    population = []
    callback(population)
    assert population == ["person-17"]


def test_registry_rejects_unknown_callback_and_duplicate_identity():
    registry = CallbackRegistry()
    registry.register("event.fire.v1", "event-v1", lambda payload: lambda: None)
    with pytest.raises(CallbackRegistryError, match="already registered"):
        registry.register("event.fire.v1", "event-v1", lambda payload: lambda: None)
    with pytest.raises(CallbackRegistryError, match="unknown callback"):
        registry.bind("missing.callback")


def test_registry_rejects_callback_schema_mismatch():
    registry = CallbackRegistry()
    registry.register("event.fire.v1", "event-v1", lambda payload: lambda: None)
    with pytest.raises(CallbackRegistryError, match="schema mismatch"):
        registry.restore_binding(
            {
                "callback_id": "event.fire.v1",
                "schema_version": "event-v2",
                "payload": {},
            }
        )


@pytest.mark.parametrize(
    "payload",
    [
        {1: "integer key"},
        {"nested": {False: "boolean key"}},
        {"items": [{"nested": {2: "deep key"}}]},
        {"value": float("nan")},
        {"value": object()},
    ],
)
def test_registry_rejects_nonportable_payload(payload):
    registry = CallbackRegistry()
    registry.register("event.fire.v1", "event-v1", lambda state: lambda: None)
    with pytest.raises(CallbackRegistryError):
        registry.bind("event.fire.v1", payload)


def test_registry_rejects_non_callable_factory_result():
    registry = CallbackRegistry()
    registry.register("broken.v1", "broken-v1", lambda payload: None)
    binding = registry.bind("broken.v1")
    with pytest.raises(CallbackRegistryError, match="did not return a callable"):
        registry.resolve(binding)


def test_registry_rejects_malformed_callback_record():
    registry = CallbackRegistry()
    registry.register("event.fire.v1", "event-v1", lambda payload: lambda: None)
    with pytest.raises(CallbackRegistryError, match="fields are invalid"):
        registry.restore_binding({"callback_id": "event.fire.v1", "payload": {}})
