"""Compatibility facade for the canonical UI runtime-control service."""

# ruff: noqa: I001

from social_dynamics_simulation.ui.ui_runtime_control import (
    RuntimeControlService,
    create_local_server,
    serve_local_ui,
)

__all__ = ["RuntimeControlService", "create_local_server", "serve_local_ui"]
