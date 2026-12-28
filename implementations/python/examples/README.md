# V3 Prototype Examples

## Deterministic group/party representation probe

Run from this directory's parent, implementations/python:

    PYTHONPATH=src python examples/group_dynamics_probe.py

The script constructs two persistent communities, changes temporary party composition over time, and includes a visitor with no persistent-group membership. It prints JSON diagnostics for persistent group size, party affiliation profiles and membership episodes.

This is a synthetic engineering/scientific design probe. It demonstrates what the current representation can express; it is not calibrated to primate or human data and does not test mechanisms that cause groups to form, persist or dissolve.

## Terrain and environment explorer (UI-1)

Generate a self-contained HTML view of the deterministic 9 x 12 valley fixture:

    PYTHONPATH=src python examples/render_terrain_explorer.py

Optionally choose an output path:

    PYTHONPATH=src python examples/render_terrain_explorer.py /path/to/terrain-explorer.html

Open the resulting HTML file in a browser. Select elevation, temperature, soil-moisture or surface-water layers, then select cells to inspect their values, units, coordinates and geographic-feature membership.

This is a read-only snapshot at tick 0. It does not run a simulation, use external services or modify model state. It is the first accessible demonstration of the UI observation boundary, not yet a live run-control interface.

## Deterministic scenario timeline replay (UI-3 prototype)

Generate a self-contained HTML replay of the deterministic valley/storm scenario:

    PYTHONPATH=src python examples/render_scenario_timeline.py

Optionally choose an output path:

    PYTHONPATH=src python examples/render_scenario_timeline.py /path/to/scenario-timeline.html

The replay displays the captured terrain/environment frames, layer values, selected-cell readings, discrete storm events and process observations. Use the slider, previous/next buttons or play/pause to navigate the recorded frames.

This is playback of a completed deterministic scenario. It does not issue live run-control commands or advance the simulator; the runtime remains the sole authority for simulation execution and time.
