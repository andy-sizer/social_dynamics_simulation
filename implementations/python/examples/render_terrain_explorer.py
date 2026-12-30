"""Generate a browser-viewable HTML snapshot of the deterministic V3 valley."""

# ruff: noqa: I001

from __future__ import annotations

import argparse
from pathlib import Path

from social_dynamics_simulation.environment.state import EnvironmentalState
from social_dynamics_simulation.geography.world import RasterLayer, build_demo_world
from social_dynamics_simulation.ui.ui_observation_contracts import (
    build_environment_snapshot,
)
from social_dynamics_simulation.ui.ui_static_explorer import (
    render_static_terrain_explorer,
)


def build_demo_snapshot():
    """Construct a deterministic, non-running geography/environment snapshot."""
    world = build_demo_world()
    rows, columns = world.grid.rows, world.grid.columns
    state = EnvironmentalState(
        temperature_c=RasterLayer(
            "temperature",
            "temperature",
            "degC",
            tuple(tuple(18.0 for _ in range(columns)) for _ in range(rows)),
        ),
        soil_moisture_mm=RasterLayer(
            "soil_moisture",
            "soil_moisture",
            "mm",
            tuple(tuple(2.0 for _ in range(columns)) for _ in range(rows)),
        ),
        surface_water_mm=RasterLayer(
            "surface_water",
            "surface_water",
            "mm",
            tuple(tuple(0.0 for _ in range(columns)) for _ in range(rows)),
        ),
    )
    return build_environment_snapshot("demo-valley", 0, world, state)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write a self-contained HTML view of the V3 demo valley."
    )
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=Path("terrain-explorer.html"),
        help="HTML output path (default: terrain-explorer.html)",
    )
    args = parser.parse_args()
    page = render_static_terrain_explorer(build_demo_snapshot())
    args.output.write_text(page, encoding="utf-8")
    print(f"Terrain explorer written to: {args.output.resolve()}")
    print("Open that HTML file in a browser; it does not run or change a simulation.")


if __name__ == "__main__":
    main()
