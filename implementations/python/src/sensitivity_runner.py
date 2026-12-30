"""Compatibility facade for frozen V2 sensitivity runner implementation."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.legacy.v2.sensitivity_runner import *

__all__ = [name for name in globals() if not name.startswith("_")]

if __name__ == "__main__":
    main()
