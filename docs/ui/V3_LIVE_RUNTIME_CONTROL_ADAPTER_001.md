# V3 Live Runtime-Control Adapter 001

**Document ID:** V3-UI-LIVE-CONTROL-001  
**Version:** 0.2  
**Date:** 29 December 2026  
**Status:** IMPLEMENTED PROTOTYPE; MERGED AND CI VERIFIED  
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

## 6. Prototype limitations

- Runs and the request cache exist only in server-process memory. A browser reload can recover the latest run while the server remains running; restarting the server loses its runs.
- The browser restores the latest run automatically. Selecting among multiple retained runs is not yet exposed in the interface.
- History responses include at most the first 500 records and report `has_more`/`next_cursor`; a browser pagination control is not yet implemented.
- The UI offers explicit advance-to-boundary, not continuous play. A future play control may issue repeated bounded commands, but every advance must remain runtime-authoritative.
- Reset, editable scenario configuration, persistent run storage, checkpoint controls, scheduler switching and remote/multi-user access are not implemented.
- The deterministic demo still uses the existing fixed-step terrain/environment runtime. This UI increment makes no claim about `mason_event -> fixed_step` compatibility.

## 7. Verification and acceptance

The focused tests cover run creation and coherent serialization, start/pause/resume/advance/stop, stale revision and tick rejection, idempotent retry, invalid lifecycle transitions, HTTP create/list/read/command paths, loopback binding and Host-header rejection.

Run from `implementations/python` with `PYTHONPATH=src python examples/serve_live_scenario.py --port 8765`, then open `http://127.0.0.1:8765/` in a browser. The server is local to the machine running Python; it is not a hosted or remotely accessible UI.

Verification on task-branch head `7737f6e749321e3218b9fa7304a2a90c50649f6c`: Python CI run `52391582682` passed (1,326 tests; 100.00% line and branch coverage); Python Code Quality/Ruff `52391582628`, V3 Python Prototype CI `52391582656` and H0 CI `52391582785` passed. The work was integrated into `v3.0.4` by two-parent merge commit `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` (first parent `7c2b47a8226a5bb2b1a7710ec32a96e13baf4f56`, second parent task head `7737f6e749321e3218b9fa7304a2a90c50649f6c`). All four workflows on the integration commit passed: Python CI `52391875933` (1,326 tests; 100.00% line and branch coverage), Python Code Quality `52391876189`, V3 Python Prototype CI `52391875906` and H0 CI `52391875917`. GitHub reports PR #100 merged at the same merge commit because the task head is an ancestor of the integration branch; the actual integration was made by a direct, non-force two-parent merge. `main` remains unchanged.

No environmental equations, hazard behaviour, scheduler defaults/compatibility, scientific parameters, settlement model or social exposure layer are changed.
