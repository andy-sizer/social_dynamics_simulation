"""Start the loopback-only browser UI for a live V3 terrain scenario."""

from __future__ import annotations

import argparse

from social_dynamics_simulation.ui.ui_runtime_control import serve_local_ui


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Serve the local SDS simulator UI on loopback."
    )
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    serve_local_ui(port=args.port)


if __name__ == "__main__":
    main()
