# V3 Non-Developer Simulator Interface — Early Requirements 001

**Document ID:** V3-UI-REQ-001  
**Version:** 0.6  
**Date:** 28 December 2026  
**Status:** Initial requirements; UI-3 environmental observability prototype implemented  
**Project:** Social Dynamics Simulation  
**Related work:** V3 first integrated geography-environment scenario; `V3_SIMULATOR_OBSERVATION_AND_CONTROL_CONTRACT_001.md`

## 1. Purpose

The simulator must become usable by people who are not Python developers or GIS specialists. The interface is therefore an early product and architecture concern, not a final visualisation task.

The first UI should make the geography/environment experiments understandable and controllable while the underlying scientific model remains deliberately small. It should also expose scheduler behaviour sufficiently for engineering inspection without forcing ordinary users to understand scheduler internals.

## 2. Initial user needs

A non-developer should be able to:

- open a prepared scenario and understand what world it represents;
- see terrain and selected environmental layers on a map/grid;
- start, pause, resume, advance one step and reset a run;
- change a small set of validated scenario parameters before running;
- see simulation time and the current environmental conditions;
- inspect a storm's position/intensity and observe rainfall/water changes;
- move through a time/event history and understand why a visible change occurred;
- compare runs using different parameter values or seeds;
- export a run summary and reproducibility information.

An engineering/scientific user should additionally be able to inspect active scheduler/segment, event trace, step/process trace, transition boundary, diagnostics, water-balance errors and run provenance.

## 3. Initial screen composition

The first prototype should test a simple arrangement:

1. **Main world view:** grid/map with elevation as the base layer and a selectable overlay (storm footprint, rainfall, soil moisture, surface water, runoff, river proxy or flood depth as these become available).
2. **Time and run controls:** simulation time, play/pause, single-step, reset and run-to-time.
3. **Scenario panel:** scenario name, seed and a small number of validated editable parameters.
4. **Event timeline:** discrete events with timestamps and concise plain-language labels.
5. **Conditions/diagnostics panel:** selected-cell values, current storm state, water-accounting diagnostics and scheduler segment.
6. **Explanation panel:** short descriptions of the active process and relevant simplifications/limitations.

Avoid a dense GIS-style layer manager or general-purpose node editor in the first version.

## 4. Interaction principles

- Default presentation is explanatory and uncluttered; technical detail can be expanded.
- Every displayed quantity has a label, unit and clear time reference.
- No-data is visually and textually distinct from zero.
- A selected cell can show its terrain and environmental values over time.
- Layer toggles alter presentation only; they must not alter simulation state.
- Parameter changes apply to a new run or explicit checkpoint/restart operation, never silently mutate a running model.
- Run, pause, step and reset are explicit commands to the runtime.
- Users can inspect why a value changed through event/process history.
- The interface must communicate when a mechanism is experimental or simplified.

## 5. Architecture boundary

The simulation runtime is the sole authority for model state, time, scheduler state, RNG state and event/process execution.

The UI should:

- submit validated scenario configuration and run-control commands;
- receive structured observations, snapshots and history records;
- render canonical geography and typed environmental layers;
- never implement environmental equations or independently advance model time;
- never infer scheduler success from a visual transition;
- retain a clear separation between model data, observation DTOs and presentation.

The first prototype may be local and single-user. Keep the interface transport and rendering choices replaceable until the first user-tested prototype demonstrates what is needed. Do not introduce a heavyweight GIS stack merely to draw the initial regular grid.

## 6. Minimum prototype acceptance

A first non-developer prototype is useful when a user can:

- load the deterministic valley scenario;
- view elevation and a storm/rainfall layer;
- start, pause, advance and reset a deterministic run;
- inspect a cell's values and simulation time;
- see an event timeline and understand storm movement/intensity changes;
- see whether the run is using event-based or step-based execution, without being allowed to bypass runtime compatibility gates;
- export a reproducible run record containing scenario configuration and seed.

## 7. Staged UI delivery

**UI-0 — Observation contract:** define stable, serialisable world/layer metadata, time-indexed observations, event records, diagnostics and run provenance.

**UI-1 — Static explorer:** render the deterministic world, elevation, features and typed layer legend; inspect selected cells.

**UI-2 — Run controls:** connect to a single deterministic scenario runner; support play/pause/step/reset and simulation time.

**UI-3 — Dynamic environment:** display storm movement, rainfall, water stores and event timeline.

**UI-4 — Scheduler observability:** show active scheduler segment, safe-point/transfer outcomes and event/process traces. This is diagnostic display only; compatibility remains runtime-owned.

**UI-5 — Scenario comparison:** compare seeds/parameters and export run records.

## 8. Explicit non-goals for the first UI

- Full GIS editing or cartographic production.
- Arbitrary user-authored simulation code.
- General-purpose scenario scripting.
- Settlement, household or individual interfaces before those model layers are scientifically ready.
- Editing live model state directly.
- Claiming physical forecast accuracy from the simplified environmental mechanisms.

## 9. Open implementation questions

Resolve these through a working prototype rather than premature architecture debate:

- local desktop versus browser-based delivery;
- the lightest suitable rendering technology;
- observation transport and update frequency;
- whether run execution is synchronous initially or uses a background worker;
- the minimum export format for reproducible runs.

The first prototype should favour low setup burden, portability and accessibility for non-developers.

## 10. Observation/control contract

The initial UI boundary is specified in `V3_SIMULATOR_OBSERVATION_AND_CONTROL_CONTRACT_001.md`. Treat that document as the implementation reference for versioned run summaries, world/layer descriptors, raster observations, event/process records, selected-cell inspection and explicit runtime commands.

The first implementation should begin with UI-0/UI-1: immutable snapshot DTOs, contract tests, a consistent snapshot builder and a static terrain/layer explorer. Do not wait for the full environmental model before testing the interaction design. Dynamic water/storm observations and runtime controls can then be added incrementally as the corresponding model interfaces stabilise.


## 11. Current UI-1 prototype boundary

The first runnable UI-1 prototype is now available as `implementations/python/examples/render_terrain_explorer.py`. It writes a self-contained, read-only HTML snapshot of the deterministic valley. The current explorer supports elevation, temperature, soil-moisture and surface-water layers, layer selection, selected-cell readings with units/no-data, and geographic feature membership. It does not yet display a storm-footprint or rainfall layer, run a live storm, or provide play/pause/step/reset controls. Those capabilities remain staged work and must be driven by runtime-owned observations and commands; the static demo fixture must not be mistaken for a live simulation.

JSON-compatible payload builders and round-trip tests for environment snapshots and selected-cell DTOs are implemented. Typed event/process observation DTOs are also implemented and validated: discrete events and recurring process activity are represented separately, with finite JSON-object payload validation. The next UI increment should add append-only history/timeline records, then connect a deterministic runtime-backed scenario runner to supply changing snapshots. After that, a deterministic runtime-backed scenario runner can supply changing snapshots to a dynamic interface. Keep the current static explorer as a usability prototype, not a production UI commitment.

## 12. Deterministic scenario timeline replay prototype — 29 December 2026

A first timeline/replay implementation is available in `implementations/python/src/ui_scenario_timeline.py` with the example `implementations/python/examples/render_scenario_timeline.py`.

It renders the scenario runner's captured immutable frames, supports previous/next, slider and play/pause navigation, displays discrete event observations as clickable timeline entries, and presents process observations separately. Layer selection and selected-cell inspection remain available across frames.

This is explicitly recorded-frame playback, not live run control. The controls do not send start/pause/resume/advance/reset commands and do not advance simulation time. The UI-2 local runtime-control prototype is now implemented in `ui_runtime_control.py` and `ui_live_scenario.py`, with a loopback server example. It exposes create/start/pause/resume/advance-to-exclusive-tick/stop and refresh; every command includes expected tick and runtime revision and the browser renders the returned state. It does not introduce a second clock or mutate model state in the browser. See `V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md`. The task branch and integration commit both passed Python CI (1,326 tests; 100.00% line and branch coverage), Python Code Quality/Ruff, V3 Python Prototype CI and H0 CI. Integration merge commit: `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d`. The replay prototype and deterministic runner passed the full Python CI suite (1,317 tests; 100.00% line and branch coverage reported) and Python Code Quality/Ruff on task-branch commit `051bc3be501627e8324ef3c6794a038f673d096a`. They were merged into `v3.0.4` by two-parent merge commit `22f5d9ee808ba169b64c433de91e2d6bb8431a7c`; all four integration-commit workflows passed. The timeline payload includes both world origins so selected-cell coordinates remain correct for non-zero origins. The live runtime-control prototype is implemented and CI verified; its run/transport/security boundaries are documented in `V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md`.


## 13. Runtime-backed storm and water conditions panel — 30 December 2026

The live browser prototype now includes a concise **Storm and water conditions** panel. It reads the latest `environmental-water-step` process observation already returned by the runtime-backed history endpoint. It displays storm active/inactive state, configured intensity multiplier, storm centre before and after the completed interval, runoff cell-depth sum, actual evapotranspiration and deep-percolation cell-depth sums, reported water-balance error, and whether D8 runoff routing is enabled.

The panel labels the process interval `[tick, tick + 1)` separately from the current exclusive runtime boundary. It does not present cell-depth sums as water volumes. Missing or malformed optional diagnostics are displayed as unavailable. The browser performs no model-state reconstruction, environmental calculations, clock advancement or optimistic command updates.

This is a UI-3 observability increment over existing runtime observations, not a new environmental mechanism or a claim of physical calibration. The existing raster selector continues to display only the layers supplied by the runtime snapshot; a rainfall raster is not newly claimed by this increment. Automated tests cover the runtime observation payload and the presence of the panel/client rendering path. They do not constitute full browser-interaction automation.
