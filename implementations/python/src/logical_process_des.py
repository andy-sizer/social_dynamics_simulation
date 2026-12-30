"""Compatibility facade for canonical logical-process DES engine."""

# ruff: noqa: I001

from social_dynamics_simulation.scheduling.engines.logical_process_des import (
    LogicalProcess,
    LogicalProcessEnvironment,
    LogicalProcessFactoryRegistry,
    LogicalProcessHandle,
    ProcessComplete,
)

__all__ = [
    "LogicalProcess",
    "LogicalProcessEnvironment",
    "LogicalProcessFactoryRegistry",
    "LogicalProcessHandle",
    "ProcessComplete",
]
