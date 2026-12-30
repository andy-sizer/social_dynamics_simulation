"""Stable top-level module alias for the frozen V2 social dynamics implementation."""

import sys as _sys

from social_dynamics_simulation.legacy.v2 import social_dynamics as _canonical

_sys.modules[__name__] = _canonical

if __name__ == "__main__":
    _canonical.main()
