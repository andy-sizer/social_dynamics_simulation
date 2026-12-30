"""Compatibility facade for frozen V2 social dynamics implementation."""

# ruff: noqa: F403,I001

from social_dynamics_simulation.legacy.v2.social_dynamics import *

__all__ = [name for name in globals() if not name.startswith("_")]

if __name__ == "__main__":
    main()
