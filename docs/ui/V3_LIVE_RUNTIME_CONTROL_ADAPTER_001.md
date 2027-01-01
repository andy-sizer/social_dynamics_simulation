# V3 Live Runtime-Control Adapter 001

**Document ID:** V3-UI-LIVE-CONTROL-001  
**Version:** 0.9  
**Date:** 29 December 2026  
**Status:** IMPLEMENTED PROTOTYPE; LIVE STORM AND WATER CONDITIONS PANEL ADDED  
**Project:** Social Dynamics Simulation V3  
**Related:** V3-UI-CONTRACT-001; V3-UI-REQ-001; V3-UI-TIMELINE-001

## 1. Purpose

Add explicit live run controls to the early terrain/environment simulator interface. The browser submits commands to the existing `TerrainEnvironmentSimulation` facade and displays the resulting immutable runtime observation. The browser does not own simulation state, scheduler execution or time.

## 2. Implemented components

- `implementations/python/src/ui_runtime_control.py` provides `RuntimeControlService`, a local HTTP adapter and a loopback-only server.
- `implementations/python/src/ui_live_scenario.py` provides a self-contained browser client with run status, tick, layer display, selected-cell readings and separate event/process timelines.
- `implementations/python/examples/serve_live_scenario.py` starts the local browser UI.
- `implementations/python/tests/test_ui_runtime_control.py` exercises service lifecycle, stale-command rejection, idempotent retries, HTTP routes and local-origin protections.

The implementation uses only the Python standard library in addition to the existing simulator modules.

## 3. HTTP surface

| Method and path | Purpose |
|---|---|
| GET `/` | Serve the browser interface. |
| GET `/api/runs` | List up to the latest 50 run summaries held by this server process. |
| POST `/api/runs` | Create a deterministic valley/storm demo run; optional `rng_seed`, default 42. |
| GET `/api/runs/{run_id}` | Return a coherent run, environment and history observation. |
| POST `/api/runs/{run_id}/commands` | Submit one explicit lifecycle or advancement command. |

Command names are `start`, `pause`, `resume`, `advance_to_tick` and `stop`. A command request carries a unique `request_id`, `expected_tick` and `expected_revision`. An advancement also carries an integer `target_tick`, interpreted as an exclusive runtime boundary. The response uses `sds-command-result-v1` and includes the resulting runtime view; advancement responses include the typed `AdvanceResult` payload.

## 4. Correctness and concurrency

- The runtime remains the sole authority for run state, scheduler operations and integer simulation time.
- The service calls only the public `TerrainEnvironmentSimulation` facade. It does not reach into scheduler internals or mutate model state.
- Both tick and revision are checked before a command. This catches state-only changes such as pause/resume that do not advance the tick.
- The runtime validates legal lifecycle transitions and target ticks. Rejected commands return the actual runtime view and are never presented as accepted.
- A bounded in-memory idempotency cache retains the most recent 256 request IDs. A retry with the same ID and identical request returns the original result; reuse for a different request is rejected. This is a process-local retry guard, not durable exactly-once delivery.
- Each advance is explicit and bounded by a requested target tick. There is no background clock, auto-play loop, timer-driven simulation advancement or optimistic tick update in the browser.

## 5. Local security boundary

The server binds only to `127.0.0.1` or `localhost`; non-loopback bind addresses are rejected. It validates the Host header and any Origin header against the local origin, sends no CORS permission, limits request bodies to 16 KiB, accepts JSON only for commands, applies restrictive response headers and suppresses request logging. The server is intended for local interactive use only; it is not an authenticated network service and must not be exposed through a LAN interface, tunnel or public reverse proxy.

## 6. Run selection and history navigation

The run-list endpoint now exposes every run retained by the current server process, and the browser provides an explicit selector to switch between those runs. A run switch loads a fresh authoritative view; it does not mutate or stop the selected run. The latest run is still restored on page load.

History pagination uses the existing append-stable observation-history cursor. `GET /api/runs/{run_id}?cursor={cursor}` returns the next page (up to 500 records) from the same pinned history snapshot. The browser loads older records explicitly and merges them by stable sequence number. Refreshing the run or issuing a runtime command starts a fresh first-page view. Cursor values are treated as opaque by the client and validated by the history reader.

## 7. Prototype limitations

- Runs and the request cache exist only in server-process memory. A browser reload can recover the latest run while the server remains running; restarting the server loses its runs.
- The browser can select among all runs retained in the current server process. The run list itself is not paginated.
- Each history page contains at most 500 records. Pagination is explicit and tied to a stable history snapshot; refreshing or issuing a command restarts the displayed history from the newest first page.
- The UI offers explicit advance-to-boundary, not continuous play. A future play control may issue repeated bounded commands, but every advance must remain runtime-authoritative.
- Reset, editable scenario configuration, persistent run storage, checkpoint controls, scheduler switching and remote/multi-user access are not implemented.
- The deterministic demo still uses the existing fixed-step terrain/environment runtime. This UI increment makes no claim about `mason_event -> fixed_step` compatibility.

## 8. Verification and acceptance

The focused tests cover run creation and coherent serialization, start/pause/resume/advance/stop, stale revision and tick rejection, idempotent retry, invalid lifecycle transitions, HTTP create/list/read/command paths, loopback binding and Host-header rejection, multi-run listing and cursor-based history paging.

Run from `implementations/python` with `PYTHONPATH=src python examples/serve_live_scenario.py --port 8765`, then open `http://127.0.0.1:8765/` in a browser. The server is local to the machine running Python; it is not a hosted or remotely accessible UI.

Verification on task-branch head `7737f6e749321e3218b9fa7304a2a90c50649f6c`: Python CI run `52391582682` passed (1,326 tests; 100.00% line and branch coverage); Python Code Quality/Ruff `52391582628`, V3 Python Prototype CI `52391582656` and H0 CI `52391582785` passed. The work was integrated into `v3.0.4` by two-parent merge commit `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` (first parent `7c2b47a8226a5bb2b1a7710ec32a96e13baf4f56`, second parent task head `7737f6e749321e3218b9fa7304a2a90c50649f6c`). All four workflows on the integration commit passed: Python CI `52391875933` (1,326 tests; 100.00% line and branch coverage), Python Code Quality `52391876189`, V3 Python Prototype CI `52391875906` and H0 CI `52391875917`. GitHub reports PR #100 merged at the same merge commit because the task head is an ancestor of the integration branch; the actual integration was made by a direct, non-force two-parent merge. `main` remains unchanged.

No environmental equations, hazard behaviour, scheduler defaults/compatibility, scientific parameters, settlement model or social exposure layer are changed.


## 9. Run-selection and history-navigation increment — 29 December 2026

The browser now lists and selects every run retained in the server process. History pages are fetched through the existing append-stable cursor (`GET /api/runs/{run_id}?cursor=...`) and older records are appended by sequence without altering the current runtime snapshot. The first page remains capped at 500 records. This increment adds no persistence or remote access. Task-head validation: Python CI run 52409982558 passed (1,329 tests; 100.00% line coverage); Python Code Quality/Ruff 52409982668 and H0 CI 52409982733 passed. The task was integrated into v3.0.4 at two-parent merge commit f4babde7e936efde69a288624b9c96e9fbd7bf5f, with prior integration head 293f851b53929eb3ccf4eb1d4894f3ed22d8a699 as first parent and task head 8f542f6410c8c45445563b85ad4a6e2e1d712945 as second parent. All integration workflows passed: Python CI 52410189807 (1,329 tests; 100.00% line coverage), Python Code Quality 52410189699, and H0 CI 52410189783. GitHub reports PR #101 merged at the same merge commit because the task head is an ancestor; the actual integration was performed directly with a verified two-parent commit, not the PR merge action. main remains unchanged.


## 8. Built-in rainfall–river–floodplain scenario

The local UI's scenario selector now offers the original valley/storm demonstration and a rainfall-to-river-to-floodplain demonstration. The latter is created through the same `TerrainEnvironmentSimulation` runtime facade; it does not introduce a second clock, scheduler or browser-owned model state.

The environment view includes `floodplain_water_depth` and `floodplain_inundation_extent` raster layers. The process-history view records the per-tick catchment runoff attribution, overbank volume, floodplain storage and inundated-cell locations. The scenario's synthetic floodplain benches are deterministic demonstration terrain, not measured geography. Outflow and drainage are explicit scenario inputs; the built-in demonstration holds both at zero to isolate accumulation.

The implementation is in `rainfall_river_floodplain_process.py`, `terrain_environment_simulation.py`, `ui_observation_contracts.py`, `ui_runtime_control.py` and `ui_live_scenario.py`. Task CI passed 1,355 tests (100.00% line and branch coverage) and Ruff; integration Python CI and Ruff also passed on merge commit `240bb3cecac4df08534195c60c50587b6870dd5c`. See `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md` for scientific scope and limitations.


## 10. Spatial soil-property scenario and inspection — 29 December 2026

The scenario selector now includes **Spatial soil properties**. It creates a deterministic valley/storm run through the existing TerrainEnvironmentSimulation facade, with two illustrative soil zones represented by optional cell-wise capacity rasters. The west half of the demonstration grid uses infiltration capacity 0.5 mm per model tick interval and soil-water storage capacity 3 mm; the east half uses 4 mm per interval and 12 mm respectively. These are pedagogical scenario inputs, not measured soil data or calibrated hydraulic properties.

The same immutable environment snapshot includes infiltration_capacity and soil_water_capacity as raster observations. The existing layer selector and selected-cell panel expose their values, units and spatial differences alongside actual soil moisture and surface water. The UI remains presentation-only; all rainfall/infiltration/storage updates continue to run through the existing environmental process and runtime. The scenario identifier is included in the checkpoint model configuration so restore reconstructs the same spatial property rasters and preserves deterministic continuation.

This is a built-in illustrative scenario, not an arbitrary raster editor or soil-data import workflow. It does not add soil taxonomy, hydraulic conductivity, groundwater, climate-derived ET, a soil-property inference model, settlements or social exposure. Task Python CI 52477731414 passed 1,378 tests with 100.00% line and branch coverage; Python Code Quality/Ruff 52477731508 passed. H0 CI 52477880122 passed on the documentation commit. The implementation was integrated into v3.0.4 by two-parent merge 7b9a22a0135dd8afa044123404c54d745bd5e7a5 (first parent a4318f4991f5fc8a7990005b502f168e2eadf82d; second parent task head ff18191e27135ad741cf0f59b3b053605abf4dd2). Post-integration Python CI 52478162138 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52478162083 and H0 52478162299 passed. main remains unchanged.


## 11. Live storm and water conditions observability — 30 December 2026

The browser client now renders a **Storm and water conditions** panel from the latest `environmental-water-step` process observation in the runtime-returned history page.

Displayed fields are:
- storm active/inactive status and configured intensity multiplier;
- storm centre before and after the completed process interval, in grid row/column coordinates;
- runoff cell-depth sum;
- actual evapotranspiration and deep-percolation cell-depth sums;
- the process-reported water-balance error; and
- whether D8 runoff routing is enabled.

The panel explicitly identifies the completed interval `[tick, tick + 1)` and the current exclusive run boundary. Cell-depth sums are labelled as such and are not represented as volumes. Missing records or malformed optional diagnostic JSON produce an unavailable state rather than fabricated zeroes.

The client parses and displays runtime-owned diagnostics only. It does not calculate rainfall, water fluxes or storm movement, nor does it advance simulation time. The panel is refreshed whenever the UI receives a new runtime view. The existing event timeline remains separate from recurring process observations.

The focused test advances a deterministic run, checks the runtime-emitted storm diagnostics and verifies that the client includes the panel and rendering path. The HTTP test suite still verifies local runtime commands and observations. No automated real-browser interaction suite is claimed here.

This remains a local, loopback-only prototype. It does not add a rainfall raster to the snapshot, a scenario editor, continuous play, remote access, new environmental equations, or scheduler switching.


## 12. Custom environmental event-handler plans — 2 January 2027

The live runtime-control interface now accepts custom event plans containing two concrete handler types:

- `storm_lifecycle`: `start`, `intensity_change` and `end`, with one storm lifecycle per run;
- `rainfall_pulse`: a finite, non-negative, spatially uniform rainfall amount in millimetres for the specified model tick.

The event-plan editor accepts entries with `event_id`, `event_type`, `tick` and `payload`. Event IDs must be unique and ticks must be non-decreasing and within the configured 500-tick demo horizon. Unsupported handler types and malformed payloads are rejected before a run is created.

Rainfall pulses are additive to storm rainfall. The concrete backend prepares the rainfall forcing schedule using the same storm lifecycle and movement used by the runtime process. The selected scenario then routes that rainfall through the existing environmental water process and, for the river/floodplain scenario, the existing catchment/river/floodplain coupling. No external discharge is inferred, and the uniform pulse is a synthetic forcing input rather than a meteorological observation.

The runtime facade remains authoritative: creating a custom plan prepares a run; the normal start/pause/resume/advance/stop commands still control it. Rainfall pulse observations are recorded at their actual model tick before the corresponding process interval. The backend also supports reattachment after checkpoint restoration when supplied with the original event plan; demo checkpoint model state now preserves custom storm lifecycle event IDs and plan entries.

Focused tests cover custom storm plans, rainfall-only plans, concurrent storm/rainfall forcing, rainfall through river/floodplain coupling, live API control, event-before-process ordering and checkpoint continuation. GitHub Python CI passed (1,756 tests; 23 warnings, plus package/compile/smoke checks) and Python Code Quality passed on implementation commit `b6cf408b2436cde9cb4538068f4bc0aea6e71838`.
