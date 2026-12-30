"""Stable top-level module alias for the frozen V2 sensitivity runner implementation."""

import sys as _sys

from social_dynamics_simulation.legacy.v2 import sensitivity_runner as _canonical

_sys.modules[__name__] = _canonical

if __name__ == "__main__":
    _canonical.main()
