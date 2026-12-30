"""Canonical process DES owners and legacy facade identity tests."""

# ruff: noqa: I001

import logical_process_des as legacy_logical
import process_des as legacy_process
from social_dynamics_simulation.scheduling.engines import (
    logical_process_des as canonical_logical,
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
