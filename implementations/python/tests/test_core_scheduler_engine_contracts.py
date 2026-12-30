"""Canonical process DES owners and legacy facade identity tests."""

# ruff: noqa: I001

import logical_process_des as legacy_logical
import process_des as legacy_process
import callback_registry as legacy_callbacks
import event_scheduler as legacy_events
from social_dynamics_simulation.scheduling.engines import (
    logical_process_des as canonical_logical,
    event_scheduler as canonical_events,
    process_des as canonical_process,
)


def test_legacy_process_des_facade_reexports_canonical_objects():
    for name in ("Environment", "Event", "Process", "Timeout"):
        assert getattr(legacy_process, name) is getattr(canonical_process, name)


def test_legacy_logical_process_des_facade_reexports_canonical_objects():
    for name in (
        "LogicalProcess",
        "LogicalProcessEnvironment",
        "LogicalProcessFactoryRegistry",
        "LogicalProcessHandle",
        "ProcessComplete",
    ):
        assert getattr(legacy_logical, name) is getattr(canonical_logical, name)


def test_legacy_callback_registry_facade_reexports_canonical_objects():
    from social_dynamics_simulation.scheduling import callback_registry as canonical

    for name in ("CallbackBinding", "CallbackRegistry", "CallbackRegistryError"):
        assert getattr(legacy_callbacks, name) is getattr(canonical, name)


def test_legacy_event_scheduler_facade_reexports_canonical_objects():
    for name in ("EventHandle", "EventScheduler", "_Event"):
        assert getattr(legacy_events, name) is getattr(canonical_events, name)
