# V3 Simulator Observation and Control Contract 001

**Document ID:** V3-UI-CONTRACT-001  
**Version:** 0.6  
**Date:** 28 December 2026  
**Status:** UI-0/UI-1 observation and UI-2 control prototype implemented; spatial soil capacity rasters added to observation contract; task CI verified  
**Project:** Social Dynamics Simulation  
**Related:** `V3_NON_DEVELOPER_SIMULATOR_INTERFACE_EARLY_REQUIREMENTS_001.md`

## 1. Purpose and authority

This contract defines the first stable boundary between the V3 simulation runtime and a non-developer-facing interface.

The runtime is the sole authority for simulation time, model state, scheduler execution, event/process dispatch, RNG state and run history. The UI submits commands and renders observations returned by the runtime. It must not implement environmental equations, infer unreported model state, or advance a second clock.

The contract is intentionally independent of a specific UI framework or transport. It can initially be implemented as in-process Python data-transfer objects and later exposed through a local API without changing model semantics.

## 2. Contract principles

1. **Read models, not internals.** UI consumers receive immutable snapshots and typed observation records, not direct references to mutable simulation objects.
2. **Explicit time.** Every time-varying observation carries the authoritative integer tick and, where applicable, interval semantics.
3. **Explicit units.** Every numeric layer/value identifies its semantic and unit.
4. **No-data is not zero.** Missing cells are represented as null/no-data and visibly distinguished.
5. **Versioned schemas.** Every externally consumed record carries a schema identifier/version.
6. **Commands are requests.** The UI displays the runtime's returned state/result; it never assumes a command succeeded.
7. **Diagnostics are separate.** Technical scheduler/process details may be hidden by default but remain available for inspection.
8. **Reproducibility is first-class.** A run snapshot links to scenario configuration, seed, runtime version and provenance.

## 3. Initial record types

### 3.1 Run summary

Required fields:

- `schema_version`: `sds-run-summary-v1`;
- `run_id`: stable identifier assigned by the runtime;
- `scenario_id` and `scenario_label`;
- `status`: created, running, paused, completed, failed or stopped;
- `tick`: current authoritative integer tick;
- `scheduler_id`: active scheduler identifier;
- `configuration_digest`: digest of validated configuration;
- `seed_summary`: reproducible seed/provenance reference;
- `model_version` and `runtime_version`.

The summary must not expose secret material or internal RNG state. A separate privileged checkpoint mechanism remains responsible for continuation state.

### 3.2 World descriptor

Required fields:

- `schema_version`: `sds-world-descriptor-v1`;
- `world_id`;
- grid rows and columns;
- cell size and coordinate units;
- origin and coordinate reference description (local model coordinates until a CRS is selected);
- ordered feature descriptors with stable IDs and feature types;
- layer descriptors with stable IDs, semantics, units, dimensions and no-data policy.

Do not imply that local model coordinates are a production geographic CRS.

### 3.3 Raster observation

Required fields:

- `schema_version`: `sds-raster-observation-v1`;
- `run_id`, `world_id`, `layer_id`;
- `semantic`, `unit`;
- `tick` and interval label where applicable;
- rows/columns;
- row-major values, with null representing no-data;
- optional display range only when derived by a documented display rule.

The UI may rescale colours for readability but must not rewrite underlying values. A legend must state the unit and whether its range is fixed, scenario-wide or per-frame.

### 3.4 Event observation

Required fields:

- `schema_version`: `sds-event-observation-v1`;
- `event_id` stable within a run;
- `run_id`, `tick`, event type and plain-language label;
- structured event data with a versioned schema;
- source subsystem;
- optional related feature/layer IDs.

Event records represent discrete transitions. They must not be used as substitutes for recurring process observations.

### 3.5 Process observation

Required fields:

- `schema_version`: `sds-process-observation-v1`;
- `run_id`, `tick`, process ID/name and protocol version;
- concise human-readable activity label;
- optional structured diagnostics (for example rainfall input, infiltration, runoff and water-balance error);
- explicit units for numeric diagnostics.

A process observation is an audit/display record, not an executable callback.

### 3.6 Selected-cell inspection

Required fields:

- `schema_version`: `sds-selected-cell-v1`;
- `run_id`, `world_id`, `tick`;
- row/column cell identity;
- cell-centre model coordinates and coordinate units;
- elevation and any available environmental values, each with semantic/unit;
- explicit no-data flags.

The inspection response must be generated from one consistent runtime snapshot; it must not combine layers from different ticks.

## 4. Initial commands

All commands carry a request ID, run ID and expected current tick where stale-command protection is required. The runtime validates state transitions and returns a typed command result.

Initial command set:

- `create_run(configuration, seed)`;
- `start_run(run_id)`;
- `pause_run(run_id)`;
- `resume_run(run_id)`;
- `advance_to_tick(run_id, target_tick)`;
- `stop_run(run_id)`;
- `reset_run(run_id, configuration, seed)`;
- `inspect_cell(run_id, row, column, tick)`;
- `get_snapshot(run_id)`;
- `get_history(run_id, cursor)`.

The first prototype may omit asynchronous play/continuous playback and implement explicit advances. A play control can repeatedly request bounded advances later, but the runtime still owns each authoritative advancement.

## 5. Command result

Every command returns:

- `schema_version`: `sds-command-result-v1`;
- `request_id`;
- `run_id`;
- `accepted`;
- resulting run status and tick;
- result code and plain-language message;
- optional typed payload (for example the runtime's existing advance result);
- optional structured error details suitable for an expandable diagnostics panel.

Rejected or failed commands must leave the UI showing the actual runtime state. The UI must not optimistically move the clock or show an unconfirmed scheduler transition.

## 6. History and timeline

History is append-only and cursor-addressable. The UI should receive a stable ordered stream of event observations, process observations and periodic state observations. Each record is anchored to the authoritative run tick.

The initial timeline can group events by tick and display process activity as a separate expandable layer. A later implementation may add filtering by subsystem/type without changing stored records.

## 7. Initial screen mapping

| UI area | Contract data |
|---|---|
| World/map | World descriptor, raster observations, feature descriptors |
| Layer selector | Layer descriptors and available raster observations |
| Time controls | Run summary and command results |
| Event timeline | Event observations and history cursor |
| Selected cell | Cell inspection response |
| Conditions/diagnostics | Process observations and typed diagnostics |
| Run provenance | Run summary and configuration digest |
| Advanced scheduler panel | Scheduler ID, runtime status, transition records and diagnostics |

## 8. First implementation slice

Implement UI-0/UI-1 in this order:

1. Define immutable Python DTOs and validators for run summary, world descriptor, raster observation and cell inspection.
2. Add schema/contract tests, including no-data, unit, shape, tick-consistency and version validation.
3. Add a snapshot builder that reads one completed runtime/model safe point and emits a consistent descriptor plus observations.
4. Render the deterministic valley elevation and feature layers in a simple static explorer.
5. Add selected-cell inspection and a clear no-data/units legend.
6. Only then add run controls and dynamic refresh.

The first UI may be a local browser application or lightweight desktop shell; choose after inspecting the repository's current dependencies and packaging. Avoid introducing a heavyweight GIS dependency solely for the first regular-grid renderer.

## 9. Explicit non-goals

- The UI is not a simulation engine.
- The DTO layer is not a new model ontology.
- The first contract does not define settlements, individuals, households or social exposure.
- The first contract does not commit to a production CRS, raster file format or GIS stack.
- The first contract does not imply that MASON-to-fixed-step transfer is supported.
- Checkpoint/restore internals are not exposed as ordinary UI-editable fields.

## 10. Acceptance

The contract is ready for a first implementation when a test can construct a consistent run/world snapshot from a deterministic scenario, serialize it without Python-specific object leakage, and verify that every raster observation is tied to the same run/world/tick and preserves no-data and units.

## 11. UI-1 selected-cell inspection and static explorer

The first selected-cell observation is identified by schema `sds-selected-cell-v1` and contains:

- run ID, world ID and authoritative tick copied from one environment snapshot;
- zero-based row and column indices;
- cell-centre X/Y coordinates in local model metres;
- one typed reading per observed raster, including semantic, unit and nullable value;
- stable IDs for geographic features occupying that cell.

The selected-cell builder accepts only an immutable `EnvironmentSnapshot`, so values cannot be assembled from different ticks by the UI. Out-of-grid indices are rejected; no-data remains null.

A first static explorer is implemented with the Python standard library. It renders a self-contained HTML page from one snapshot, offers layer selection and grid-cell selection, and shows the selected cell's readings and feature membership. It is deliberately read-only and contains no simulation equations, scheduler, external network dependency or model mutation path. It is a prototype for usability learning, not yet a production UI shell.

The UI-1 selected-cell contract and static explorer are included in draft PR #94. On PR code head `d4ab86b1ad6824b2a534d24fede2c9851d69ae2a`, Python CI run `52304508164`, Python Code Quality run `52304508260`, and V3 Collective Action H0 run `52304508125` all completed successfully. The Python CI and Code Quality workflows therefore validate the selected-cell implementation and the static explorer on that head. Run controls, dynamic refresh, editable scenario configuration, and runtime-owned run controls, dynamic refresh and editable scenario configuration remain later increments.

The current Python implementation uses the selected-cell schema identifier `sds-selected-cell-v1` (not the earlier generic `sds-cell-inspection-v1` label). The immutable DTOs are Python dataclasses. `environment_snapshot_payload` and `selected_cell_inspection_payload` now expose plain nested payloads via dataclass conversion, and tests exercise JSON encoding/decoding with `allow_nan=False`, including preservation of null/no-data values. These additions are present in the current PR branch but their CI result has not yet been confirmed. The payload helpers are transport-neutral; no HTTP/API transport has been selected.



## 12. Implemented event and process observation records

The Python observation boundary now includes immutable DTOs for the two distinct history categories:

- `EventObservation`, schema `sds-event-observation-v1`, records a discrete event with stable event ID, run ID, authoritative tick, event type, plain-language label, source subsystem, event-data schema version and a JSON-object payload string. Optional related feature and layer IDs are tuples of unique non-empty identifiers.
- `ProcessObservation`, schema `sds-process-observation-v1`, records recurring process activity with run ID, tick, process ID/name, protocol version, plain-language label and optional JSON-object diagnostics.

Both JSON payload fields are validated as finite JSON objects; malformed values, non-object JSON and non-finite numeric constants are rejected. Event and process observations have separate JSON-compatible payload builders. Event records represent discrete transitions; process records describe recurring activity and are not executable callbacks.

These DTOs and their tests are implemented in `implementations/python/src/ui_observation_contracts.py` and `implementations/python/tests/test_ui_observation_contracts.py`. On PR code head `701c7dae57e3477def25be7bdaeb7ec1f1d4224b`, Python CI passed 1,201 tests and compilation; Python Code Quality, V3 Python Prototype CI and V3 Collective Action H0 CI also passed. Append-only typed history and timeline assembly are implemented. The loopback live-control prototype is recorded in `V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md`; it uses tick plus runtime revision for stale-command protection. The run selector and cursor-based history pagination are implemented; the built-in scenario selector now also offers the rainfall-to-river-to-floodplain demonstration.


## 13. UI-2 live runtime command boundary

The initial local browser prototype exposes create, start, pause, resume, explicit advance-to-exclusive-tick and stop through a same-origin loopback HTTP adapter. The adapter delegates every mutation to `TerrainEnvironmentSimulation`, returns a coherent immutable environment/history view, and includes the runtime's typed `AdvanceResult` on advancement. Each command carries `request_id`, `expected_tick` and `expected_revision`; the revision guard covers lifecycle changes that leave the tick unchanged. Rejected commands return the actual runtime view. A bounded process-local idempotency cache handles recent retries but is not durable exactly-once delivery.

The server binds only to loopback and applies Host/Origin checks, JSON-only command bodies, a 16 KiB request limit, no CORS permission and restrictive response headers. Runs are process-memory-only; the first page restores the latest run. Continuous play, reset, persistent storage, arbitrary scenario editing and remote access remain out of scope; the UI offers two built-in scenarios. See `V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md` for the detailed endpoint and security contract. Task-branch head `7737f6e749321e3218b9fa7304a2a90c50649f6c` passed Python CI (1,326 tests; 100.00% line/branch coverage), Code Quality/Ruff, V3 Python Prototype and H0. The direct integration merge `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` also passed all four workflows: Python CI `52391875933`, Code Quality `52391876189`, V3 Python Prototype `52391875906` and H0 `52391875917`.


## 14. Rainfall–river–floodplain observation extension

The built-in `river_floodplain` scenario uses the same runtime and scheduler as the valley/storm scenario. The environmental process publishes local runoff at stage 20; a stage-30 process routes that runoff through D8 catchment attribution and the configured river network, then updates floodplain storage. The UI does not calculate any of these values.

The environment snapshot may include the additional `floodplain_water_depth` raster (metres) and `floodplain_inundation_extent` mask (0/1, no-data outside mapped floodplain cells). The common process-history contract records per-tick assigned/unassigned runoff, channel/floodplain balance residuals, overbank volume, storage, maximum depth and inundated cell coordinates. Checkpoint continuation preserves river reach storage and floodplain depth; extent is derived from the restored depth layer.

The built-in demo uses synthetic floodplain benches and explicit outflow/drainage schedules. These are scenario inputs, not measured geography or a calibrated flood model. Hydraulic water-surface profiles, velocity, travel time and predictive flood claims are not part of this contract.


## 15. Spatial soil-property observations

The built-in spatial_soil scenario publishes two additional typed raster observations in the same immutable environment snapshot:

- infiltration_capacity, semantic infiltration_capacity, unit mm per model tick interval [tick, tick + 1);
- soil_water_capacity, semantic soil_water_capacity, unit mm of cell-local soil-water storage depth.

These are static scenario properties for the run, but they carry the same run/world/tick identity as the dynamic state layers in each snapshot. They must not be confused with soil_moisture, which is the actual evolving water stored in the soil. The selected-cell panel displays all three independently and preserves null/no-data values.

The current demonstration uses two synthetic zones and deterministic capacities. It is an inspection and process-interaction example, not a user-authored spatial raster editor, soil classification, empirical soil map or hydraulic calibration. The UI continues to render only values supplied by the runtime; it does not derive infiltration or soil storage itself. Task Python CI 52477731414 passed 1,378 tests with 100.00% line and branch coverage, and Ruff 52477731508 passed. The feature was integrated at merge commit 7b9a22a0135dd8afa044123404c54d745bd5e7a5. Post-integration Python CI 52478162138 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52478162083 and H0 52478162299 passed.
