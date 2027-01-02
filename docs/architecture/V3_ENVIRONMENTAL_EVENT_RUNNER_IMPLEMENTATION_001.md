# V3 Environmental Event Handler and Runner — Implementation Record 001

**Document ID:** V3-ENV-EVENT-RUNNER-001  
**Version:** 1.0  
**Date:** 2 January 2027  
**Status:** PRs #134–#148 are merged into `v3.0.8`. The seven-family environmental event contracts and unified authoring UI, mixed-hazard stress scenario, live run provenance, and user-authored recurring-process registration are implemented. PR #149 adds integration coverage for half-open activation windows and checkpoint restoration of user-authored process state. Live process-graph mutation remains deferred. The geographic IBTrACS-to-model-grid adapter and area-aware ERA5 source-grid precipitation diagnostics are verified.  
**Integration branch:** `v3.0.8`  
**Development branch:** `v3.0.11-development`

## 1. Purpose

Deliver the event-handler work in the context of the existing deterministic scenario runner and live runtime controls. The work is not a replacement scheduler or a second simulation clock. It must make discrete environmental events controllable, observable and reproducible while leaving time advancement, process execution and state ownership with `SchedulerRuntime` and `TerrainEnvironmentSimulation`.

The longer-term environmental-event capability must support:

- individual environmental processes/events;
- simultaneous events and genuinely coupled process interactions;
- sequential events operating on the state left by earlier events;
- event-specific handlers with validated payloads and declared process dependencies;
- deterministic replay, live observation, diagnostics, checkpoint/restart and provenance;
- running environmental scenarios without requiring a full social/demographic simulation.

## 2. Existing event-handler work carried forward

The following work was already implemented before this increment and remains part of the acceptance baseline:

1. **Deterministic multi-boundary scenario execution** through `terrain_environment_scenario_runner.py`, with immutable observations at requested exclusive tick boundaries.
2. **Ordered event/process timeline** based on the authoritative append-only runtime history, including explicit event-before-process ordering.
3. **Replay navigation** through `ui_scenario_timeline.py`. Playback and frame navigation are presentation-only and do not mutate or advance the simulator.
4. **Live runtime control** through `ui_runtime_control.py` and `ui_live_scenario.py`, including create/start/pause/resume/advance/stop, run selection, refresh, stale-command rejection, idempotent requests and paginated history.
5. **Scheduler compatibility**: SW-D15 restricted MASON/fixed-step event-only compatibility was assessed and promoted in PR #97. It is not reopened by this work.

The remaining gap was that the live runtime command facade created only the predefined storm lifecycle plan. Users could not supply their own storm event-handler schedule through the application interface, and there was no common event-plan/backend boundary for environmental orchestration.

## 3. New implementation

### 3.1 Generic orchestration contract

Added `experiments/environment_event_runner.py`:

- `EnvironmentalEvent`: stable event ID/type, absolute non-negative integer tick and canonical JSON payload;
- `EnvironmentalEventPlan`: unique IDs, exclusive run horizon and single/concurrent/sequential plan modes;
- `EnvironmentalEventBackend`: protocol for schedule, start, advance and observe;
- `EnvironmentalEventRunner`: schedules before start, advances through event boundaries and returns immutable observation frames.

Events are sorted by tick using a stable sort. Same-tick event order is therefore the order supplied in the plan, preserving explicit insertion/causal ordering rather than sorting by event ID.

### 3.2 Event-handler registry and runtime adapter

Added `experiments/terrain_environment_event_backend.py`:

- `EnvironmentalEventHandler` protocol;
- `EnvironmentalEventHandlerRegistry`, which rejects duplicate registrations and fails closed for unknown event types;
- `StormLifecycleEventHandler`, which validates and translates portable storm lifecycle payloads into the existing `StormLifecycleEvent` contract;
- `RainfallPulseEventHandler`, which validates a finite, non-negative uniform rainfall pulse in millimetres per model tick;\n- `SpatialRainfallPulseEventHandler`, which validates a rectangular per-cell rainfall grid, finite non-negative values and explicit no-data cells;\n- `DroughtLifecycleEventHandler`, which validates a prescribed precipitation multiplier and evapotranspiration demand across start/intensity-change/end transitions;
- `TerrainEnvironmentEventBackend`, which composes the event handlers with `TerrainEnvironmentSimulation`, prepares a run for live control, and can reattach handler bookkeeping to a checkpoint-restored run.

`storm_lifecycle`, `storm_track_update`, `rainfall_pulse`, `spatial_rainfall_pulse` and `drought_lifecycle` are registered by default. The rainfall schedule is precomputed against the same storm trajectory and lifecycle so a pulse is additive to storm rainfall, not a replacement. Event input observations are recorded at their actual model tick before the recurring process interval. Unknown event types fail closed. Uniform rainfall pulses remain supported. Spatial rainfall pulses accept a per-cell millimetre grid, require exact demo-world grid dimensions and matching no-data masks, and combine additively with uniform pulses and storm rainfall at the same tick. This handler currently targets the demo valley/floodplain worlds; explicit/imported-world event-backend alignment and observational dataset adapters remain future work.

### 3.3 Runtime-facade and live UI integration

The live run-creation API now accepts an optional `event_plan` JSON array. Each entry contains `event_id`, `event_type`, `tick` and `payload`. The service validates unique IDs, non-decreasing integer ticks and each handler payload before creating the runtime run. Invalid or unregistered event types are rejected before a run is created.

The live UI includes structured authoring for storm lifecycle, storm-track, uniform/spatial rainfall and prescribed drought-forcing events, with an advanced JSON editor retained. Events can be added, edited, duplicated and removed; the plan is shown in a tick-grouped timeline and planned storm-track fixes are previewed on the model grid. The UI also accepts direct `storm_lifecycle`, `storm_track_update`, `rainfall_pulse`, `spatial_rainfall_pulse` and `drought_lifecycle` JSON entries; the selected scenario determines whether rainfall proceeds through the valley water process or the existing rainfall/river/floodplain coupling. The service prepares the run through the concrete backend, while start/pause/resume/advance/stop remain commands to the existing runtime. Rainfall events are recorded at their model tick before the process interval, and the complete history remains available through the existing paginated runtime view.

The generic runner can also execute the same backend directly. It configures the backend with the plan's exclusive horizon, advances at event boundaries, and rejects truncated history or observations at incorrect ticks.

Example custom plan for the live UI editor, combining a storm intensity change and an additional rainfall pulse:

```json
[
  {
    "event_id": "storm-start",
    "event_type": "storm_lifecycle",
    "tick": 0,
    "payload": {"action": "start"}
  },
  {
    "event_id": "storm-intensify",
    "event_type": "storm_lifecycle",
    "tick": 3,
    "payload": {"action": "intensity_change", "intensity_multiplier": 1.5}
  },
  {
    "event_id": "rain-pulse",
    "event_type": "rainfall_pulse",
    "tick": 4,
    "payload": {"rainfall_mm": 8.0}
  },
  {
    "event_id": "storm-end",
    "event_type": "storm_lifecycle",
    "tick": 7,
    "payload": {"action": "end"}
  }
]
```

### 3.4 Replay integration

`EnvironmentalEventResult` now exposes its runtime run ID and event-boundary ticks to the existing `ui_scenario_timeline.py` renderer. Both the original deterministic scenario result and a generic event-runner result can therefore use the same immutable replay timeline. Replay remains read-only; live start/pause/resume/advance/stop commands remain in the separate runtime-control interface. The event runner captures frames at event boundaries and the final exclusive horizon, while the complete ordered event/process history is available to the timeline.

## 4. Tick, ordering and state contract

All event times are absolute integer model ticks. The run horizon is exclusive. An event at tick `t` is observed after advancement to at least `t + 1`. Same-tick events preserve the input plan order. The runtime remains authoritative for dispatch and process ordering. `single` means one handler/event type may have multiple lifecycle transitions; `concurrent` requires different handler types at the same tick; `sequential` requires distinct event ticks.

The storm handler translates to the existing storm lifecycle model. That model currently requires exactly one start and one end event in a run. A custom plan may include intensity changes between them. This is a single storm lifecycle, not support for multiple independent simultaneous storms. Uniform and spatial rainfall pulses add to the storm rainfall field for their tick and then use the existing infiltration, runoff and (when selected) river/floodplain processes. The rainfall event retains its supplied event ID and source tick in history. The storm lifecycle observation contract still generates its own lifecycle observation IDs.

## 5. Verification

Focused tests now cover:

- event identity/time and portable payload validation;
- unique IDs, exclusive horizon and plan mode validation;
- stable same-tick ordering;
- event-handler registration, duplicate registration and unknown handler rejection;
- concrete runtime execution for a custom storm lifecycle and a rainfall-only run;
- additive same-tick storm/rainfall execution and sequential rainfall pulses with state carried between events;
- rainfall pulses coupled through the existing river/floodplain process;
- live runtime API/UI creation, start and advance of rainfall-pulse event plans;
- event-before-process observation ordering for rainfall pulses;
- checkpoint restoration and continuation of a multi-pulse event plan;
- storm execution with the existing rainfall/river/floodplain process and its water-balance diagnostic;
- live runtime-facade creation from a custom event plan;
- rejection of malformed plans and unsupported event types;
- live UI exposure of the custom event-plan editor;\n- spatial rainfall grid shape, finite-value and no-data-mask validation;\n- additive same-tick uniform and spatial rainfall forcing, including composition with an active storm;\n- spatial rainfall event history with a grid digest and aggregate diagnostics.

The earlier storm-only integration baseline passed GitHub Actions on commit `17e2ebf97d205ce06e04b68694f9e2cf87b7342f` (1,745 Python tests; 23 warnings) and Python Code Quality. The current branch adds rainfall handlers, live API integration, event-before-process history ordering and checkpoint continuation after that baseline. Fresh GitHub Actions passed on implementation commit `b6cf408b2436cde9cb4538068f4bc0aea6e71838`: 1,756 Python tests passed with 23 warnings, package build/editable install/compile/smoke checks passed, and Python Code Quality passed. No empirical storm calibration or independent flood validation is implied by software tests.

## 6. Remaining implementation increments

1. **User-authored process composition:** PR #148 exposes versioned process factories and deterministic dependency-DAG registration for newly created runs. Each run receives separate process instances; the process DAG fingerprint is bound into run provenance. PR #149 verifies half-open activation windows at the application/runtime boundary and confirms registered process state survives checkpoint/restore when the same versioned registration is supplied to the restoring facade. Live process-graph mutation remains deferred until safe-point registration/removal, dependency revalidation, checkpoint compatibility and replay semantics are specified.
2. **Additional physical process models:** the seven agreed hazard families now have typed event contracts and unified structured authoring/inspection through PRs #140 and #141. These are prescribed/observed event records, not full coupled physical models. Wave propagation, coastal hydraulics, volcanic transport, seismic propagation and wildfire spread remain explicitly bounded/deferred.
3. **Handler provenance:** PR #138 adds a readable handler-version map to the run manifest; deterministic event-plan/backend identity remains represented by the source-config fingerprint. Original event IDs and declared handler versions are preserved.
4. **Replay/live UX:** PR #139 exposes run provenance in the live runtime UI, and PR #141 exercises the mixed-hazard plan through runtime history and replay frames. Continue to keep replay read-only and distinguish current runtime state from historical frames.
5. **Independent physical validation:** remain deferred from the current event-breadth work. Keep synthetic software-invariant tests separate from Haiyan, Mangkhut, observed discharge and coastal inundation validation.

## 7. Acceptance criteria

This work is ready for review when users can create a run through the supported runtime facade, supply and validate a custom event-handler plan, execute it with deterministic runtime ordering, inspect event and process history, navigate recorded replay frames, and obtain a live runtime view without confusing the two. The initial storm/rainfall increment met its original review criteria. The current expanded increment adds structured UI authoring and a prescribed drought-forcing lifecycle; multiple independent storms, imported-world alignment, richer process composition and additional hazard families remain incomplete. Fresh GitHub CI and quality checks have passed. Broader environmental-event capability remains incomplete until additional process families, complete handler provenance and independent physical validation are added. Broader environmental-event capability remains incomplete until additional process families, complete handler provenance and independent physical validation are added.

## 8. Scope control

This work does not claim complete physical models for every hazard family. Storms, rainfall, river/floodplain, waves/coastal processes, drought, volcanic processes and other hazards require explicit handlers backed by appropriate model processes and validation. No physical interaction is to be represented as simple additive effects where the underlying processes are coupled.


## Regression-test execution policy — 2 January 2027

A failed test is a defect to investigate and fix, not a reason to impose test-order dependencies. Tests should be independently runnable and should establish their own fixtures/preconditions; a test must not rely on side effects from a preceding test or on a particular suite order.

After a failure, the efficient verification sequence is:

1. Reproduce and diagnose the failure; run the narrow failing test or relevant focused subset while iterating on the fix.
2. Once the fix is complete, run the full applicable test suite against the final code, including tests that passed before the fix, to detect regressions introduced elsewhere.
3. Run the applicable lint, formatting, build and smoke checks before declaring the change review-ready.

Previously passing results remain useful diagnostic evidence but do not replace a full regression run after code changes. Test execution may be grouped or parallelised for efficiency, but correctness must not depend on execution order. If order dependence is discovered, fix test isolation rather than encoding a dependency order in the runner.

This policy records the project's agreed approach; it does not require a change to the test runner's ordering behaviour.


## Explicit outstanding event-code backlog — 2 January 2027

This section makes the unfinished implementation work visible as a checklist. It is a technical backlog record, not a declaration that every item is approved for the V3.0.8 release. Release allocation and priority remain subject to the V3.0.8 scope decisions. Items below are not implemented merely because they are documented here.

### Event-runner and storm-specific gaps

- [ ] **Multiple independent storm instances:** remove the current one-start/one-end-per-run limitation and support separately identified storm lifecycles in one run, including overlapping storms where the physical/process contract permits them.
- [ ] **General explicit-world spatial rainfall forcing:** `spatial_rainfall_pulse` is implemented for the current demo valley/floodplain grids with millimetre-per-tick values, exact grid alignment, no-data-mask validation, additive same-tick composition and event-history digest/summary. Extend the contract to imported/explicit worlds and observational dataset adapters before marking this item complete.
- [ ] **Richer storm/process composition:** support explicit activation and deactivation of independent process instances, declared dependencies and domain-specific causal ordering; do not assume all processes can be combined by simple additive forcing.
- [ ] **Additional event families:** implement wave/coastal event handlers and drought handlers only alongside explicit physical forcing semantics and process contracts. Volcanic and other hazard families remain separate future extensions unless specifically brought into scope.
- [ ] **Handler and plan provenance:** include handler identity/version and stable event-plan fingerprints in run manifests, alongside the preserved user event IDs.
- [ ] **Live/replay observability hardening:** ensure live views clearly distinguish current runtime observations from historical replay frames, while preserving read-only replay behaviour.

### Separate scientific/data validation work (not event-runner implementation)

- [ ] **Haiyan storm/rainfall evaluation:** obtain the missing time-varying pressure-level wind series and event-wide independent precipitation evidence; evaluate storm-relative shear/rainfall behaviour without treating the existing one-time shear snapshot or one IMERG granule as event-wide validation.
- [ ] **Independent second-storm evaluation:** select and assemble a second event dataset (Mangkhut is a candidate only) before claiming out-of-sample storm/rainfall validation.
- [ ] **Observed hydrology and flood evidence:** establish suitable observed discharge/stage and inundation evidence, with station/time-resolution/quality checks, before making calibrated river-flow or hydraulic flood-validation claims.
- [ ] **Coastal validation separation:** keep surge, tide, waves and nearshore inundation evidence distinct from river discharge and rainfall-runoff validation.

### Tracking and scope rules

The complete storm/event implementation and scientific-validation backlog is also tracked in open GitHub issue [#131 — Track remaining storm event, forcing and validation work](https://github.com/andy-sizer/social_dynamics_simulation/issues/131). This issue is the durable cross-session reminder; this document remains the detailed technical checklist and the storm research document remains the evidence inventory. Update both the issue and the relevant document when status changes.

Before starting further V3.0.8 work, review this checklist against the release scope and mark items as: implemented, explicitly deferred, or selected for the current increment. Do not silently treat a documented V3.0.8+ continuation item as a V3.0.8 release commitment.

## Event-plan provenance fingerprint — 2 January 2027

The event runner now exposes a deterministic SHA-256 fingerprint over the canonical event-plan schema, execution mode, exclusive horizon, ordered event identities/types/ticks and canonical payloads. The concrete terrain backend adds its scenario identifier, RNG seed, runoff options and sorted handler-version declarations to its own canonical provenance input. That backend fingerprint is passed through `TerrainEnvironmentSimulation.create_event_run` as `RunConfig.source_config_fingerprint`, where it is captured in the runtime run manifest and consequently retained in checkpoints.

Built-in storm lifecycle and rainfall pulse handlers declare version `1`. Custom handlers without an explicit version are marked `unversioned` in the fingerprint input rather than silently receiving an assumed version. Tests cover stable fingerprints for equivalent plans, sensitivity to changed plan content, inclusion of execution mode in the backend provenance digest, and persistence of the backend fingerprint through checkpoint creation and restoration.

The manifest stores the SHA-256 digest, not the full event plan or handler-version map. The original event plan remains a caller-supplied checkpoint continuation input; a future manifest-schema enhancement may store structured provenance fields directly if the project chooses to extend the core run-manifest contract.


## Provenance increment verification — 2 January 2027

The event-plan fingerprint, backend/handler-aware fingerprint, run-manifest persistence and checkpoint restoration tests passed on commit `8feebd9d26697baa3206ad3449dc961cf703e8de`.

- Python CI: **1,761 passed, 23 warnings**; build, wheel install, editable install, compile and V2.0.6 smoke checks passed. Workflow run [53189662974](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53189662974).
- Python Code Quality (Ruff lint and formatting): passed. Workflow run [53189662929](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53189662929).

This is a software provenance/reproducibility improvement. It does not add new physical hazard models or claim empirical storm/flood validation. The run manifest currently stores the backend provenance digest in `source_config_fingerprint`; the human-readable handler-version map is not yet a structured manifest field and remains tracked in issue [#131](https://github.com/andy-sizer/social_dynamics_simulation/issues/131).


## Spatial rainfall pulse verification — 2 January 2027

The demo-world spatial rainfall handler, active-storm additive composition and their tests passed on code commit `2be83b9cfb3554d3d30e1bee934946cb69ab25eb`:

- Python CI: **1,767 passed, 23 warnings**; package build/install, editable install, compile and V2.0.6 smoke checks passed. Workflow run [53191036749](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53191036749).
- Python Code Quality (Ruff lint and formatting): passed. Workflow run [53191042437](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53191042437).

The handler accepts a rectangular per-cell rainfall grid in millimetres per model tick, validates finite non-negative values, requires exact dimensions and no-data-mask agreement with the selected demo valley/floodplain grid, and combines same-tick spatial pulses additively with uniform pulses and storm rainfall. Event history stores a SHA-256 digest and aggregate rainfall diagnostics rather than duplicating the full grid.

Scope limitation: the concrete event backend still builds the demo valley/floodplain worlds. Mapping spatial rainfall forcing to arbitrary imported/explicit worlds and adapting observational rainfall datasets remain open work in issue [#131](https://github.com/andy-sizer/social_dynamics_simulation/issues/131). The spatial pulse implementation is synthetic forcing, not an ERA5/IMERG ingestion or empirical rainfall validation result.


## 9. Expanded product and scientific workflow requirements — 2 January 2027

The environmental event system is being broadened not only to increase backend process coverage, but also to expose the UI requirements of realistic multiple-event and mixed-event scenarios. UI design and implementation, together with environmental data editing and import, are significant workstreams and must be planned and evaluated as such.

### 9.1 Multiple and mixed-event UI

The UI must be evaluated against scenarios containing multiple events, simultaneous events, sequential events and interactions between different hazard families. It should make event timing, duration, location/footprint, intensity, dependencies, overlap and causal relationships understandable. It must distinguish independent co-occurrence from genuinely coupled physical processes and must not imply that arbitrary combinations are scientifically valid.

The current JSON event-plan editor is an engineering capability, not a sufficient final UI. The broader user workflow should support structured event creation and editing, spatial and temporal context, validation feedback, scenario inspection, and clear presentation of live state and replay history. Representative mixed-event scenarios should be used to guide UI design rather than postponing UI consideration until after backend handlers are complete.

### 9.2 Editing and importing data

Data workflows are a significant part of this effort. The UI and supporting services should enable users to import and work with appropriate datasets, including where relevant:

- terrain, elevation, bathymetry and other geographic/spatial data;
- meteorological observations and gridded/reanalysis data;
- rainfall, river, groundwater, wave, tide and coastal observations or model products;
- hazard-specific event tracks, footprints and time series;
- ecological or other environmental datasets as supported by the simulator's evolving scope.

Import must not be treated as merely reading a file. The workflow needs to expose and validate format, coordinate reference system, spatial extent and resolution, temporal coverage and calendar, units, missing/no-data conventions, variable meaning and any transformations or interpolation. The original source and processing lineage must be retained in provenance. Unsupported or ambiguous data should fail clearly or require an explicit user decision, rather than being silently coerced.

Users should be able to inspect and, where appropriate, edit the resulting scenario inputs and derived representations. Editing must preserve a clear distinction between source observations, transformed data, synthetic forcing and user-authored assumptions.

### 9.3 Replay and drill-down workflow

Replay, stopping, scheduling and model switching should support later focused investigations of consequential events identified in larger runs. A follow-up run may start from a preserved checkpoint or otherwise reproducible state and use more detailed models, alternative assumptions or additional datasets. It must be linked to the parent run and must not overwrite the original history. The UI should make this lineage and the differences between the original and follow-up runs inspectable.

### 9.4 Work planning

These requirements should be treated as a major UI and data-workflow workstream alongside environmental event-family expansion. The event-family implementations should provide representative scenarios for UI design and testing. Detailed implementation sequencing, UI architecture and supported import formats should be scoped as concrete engineering work; they are not fully specified by this record.

## Prescribed drought forcing and structured event UI — 2 January 2027

The active `v3.0.8-development` branch adds `drought_lifecycle` with start, intensity-change and end events. Each active phase specifies a precipitation multiplier in [0, 1] and uniform evapotranspiration demand in mm per tick. The multiplier scales the composed storm and rainfall-pulse field; ET demand is supplied to the existing soil-water process. Drought transition observations are recorded at their event ticks. The per-tick forcing schedules are included in the existing process checkpoint state, and checkpoint continuation tests ensure transitions are not duplicated.

This is prescribed meteorological drought forcing only. It is not an observed drought reconstruction, drought-index calculation, climate-normal baseline, groundwater model or agricultural/ecological drought model. One drought interval per run is supported at present.

The structured live UI supports all currently registered handlers, including drought start/intensity/end, event duplication, a tick-grouped event timeline and planned storm-track map markers. Runtime conditions now expose rainfall input, evapotranspiration demand and actual evapotranspiration separately. Python Code Quality passed on code commit `8401a501d4a761237a97bb737d2bfef05ef17251`; Python CI passed on `39db1abdc345d8d2b0c99bd48fda2cd5160571ae` (including drought checkpoint continuation). The latest diagnostic/UI assertions are undergoing CI on the current branch head.

Broader UI/data-import, imported-world spatial forcing, multiple independent storm lifecycles, explicit process composition, wave/coastal, tornado and volcanic process handlers, complete manifest provenance, and live/replay separation remain outstanding. No empirical drought, storm, flood or coastal validation is claimed.

### v3.0.9 process composition and multi-storm integration — 2 January 2027

The v3.0.9 development branch adds independent storm IDs, per-storm initial conditions/lifecycle/track, explicit additive or maximum rainfall composition, ordered event-history recording, and multi-storm checkpoint reattachment. The live scenario editor exposes storm IDs, initial conditions and overlap policy. See `V3_ENVIRONMENTAL_HAZARD_FAMILIES_AND_MIXED_EVENT_UI_IMPLEMENTATION_001.md`, sections 14–16.

Recurring process composition is now represented by a deterministic dependency DAG with component IDs/versions, stable topological order, activation windows and checkpoint identity. Terrain water and river/floodplain processes are registered through this plan; the river/floodplain process explicitly depends on the water process. The plan fingerprint contributes to run provenance. General user-authored process registration and live graph changes remain future work.

Final integrated verification passed on commit `fec3c69cd05b17d527fe47e956d0e41060437188`: Python CI (1,824 tests; configured line/branch coverage 100%), Python Code Quality, compileall and V2.0.6 smoke test.


### Consolidated delivery — PR #134

The v3.0.9 multi-storm/process-composition/imported-world increment was merged through [PR #134](https://github.com/andy-sizer/social_dynamics_simulation/pull/134) into `v3.0.8` on 2 January 2027. Merge commit: `dd37ed89f61b84696b27ff6a0cc06583a55ee274`. The development branch `v3.0.9-development` was deleted after merge. The merged code had 1,824 passing Python tests, 100% line/branch coverage for the configured coverage set, and passing Python Code Quality, compileall and V2.0.6 smoke checks.

### v3.0.10 geographic IBTrACS track adapter — 2 January 2027

The new `environment/storms/georeferencing.py` adapter converts agency-specific geographic `TropicalCycloneTrack` observations into fractional `StormTrackFix` positions on a caller-supplied `GridSpec`. It requires an explicit projected CRS and caller-supplied UTC model times/tick indices; it uses bounded great-circle interpolation, pyproj transformation with explicit axis order, and derives grid-cell velocity between successive fixes. Source track identity, agency, source/target CRS, pyproj version and transformation method are retained in `GeoreferencedStormTrack`.

The adapter deliberately does not infer simulation timing, lifecycle transitions, storm radius/intensity, rainfall, wind fields or source checksums. It rejects temporal extrapolation and out-of-grid positions. The detailed contract is in [V3.0.10 IBTrACS Geographic Track to World Adapter 001](../geography/V3.0.10_IBTRACS_GEOGRAPHIC_TRACK_TO_WORLD_ADAPTER_001.md).

Tests cover coordinate projection, fractional cell positions, multi-tick velocity, UTC normalization, invalid mappings, CRS mismatch, out-of-grid positions, extrapolation, parsing/projecting the curated Haiyan IBTrACS fixture, and construction of a storm-instance plan from explicit lifecycle/initial conditions.

Verification passed on code commit `aa23624f4fcabf02da0e410b32ce19ce1d8a9090`:

- Python CI: **1,836 passed**; configured line and branch coverage both **100.00%**; package build, wheel install, editable install, compileall and V2.0.6 smoke test passed. Workflow run [53262359328](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53262359328).
- Python Code Quality: Ruff lint and changed-file formatting passed. Workflow run [53262359356](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53262359356).

No empirical physical validation is claimed.


## 12. V3.0.11 source-grid precipitation diagnostics

The existing provider-specific ERA5 `tp` adapter remains interval-aware: each HRES `oper` hourly forecast accumulation at valid time T represents the preceding hour and is applied to the matching model half-open interval. The source data is not differenced between records or interpreted as a cumulative forecast total.

V3.0.11 adds source-grid hourly diagnostics before model-grid remapping:

- valid-cell count and valid geographic area;
- area-weighted mean precipitation depth and approximate area-integrated volume;
- peak cell depth and source coordinate;
- wet-area fraction at a caller-selected threshold;
- precipitation-volume-weighted spherical centroid; and
- displacement of that centroid between consecutive hourly intervals.

Cell areas are approximated using spherical geometry (Earth radius 6,371,000 m), with latitude cell boundaries inferred from the regular coordinate centres. The diagnostics are source-grid summaries. They do not make nearest-neighbour model-grid remapping conservative, and precipitation-centroid movement is not a cyclone track. A dry interval has no precipitation centroid; a fully missing interval reports missing statistics rather than zero rainfall.

The 97-hour real-data forcing smoke test exports a CSV of hourly source-grid diagnostics alongside its runtime integration summary. Final verification passed: Python CI run [53267042757](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53267042757) completed with 1,842 tests and 100.00% configured line/branch coverage; Python Code Quality run [53267042836](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53267042836) passed; ERA5 Haiyan real-data replay run [53267042778](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53267042778) passed including the 2,230,639-byte precipitation input checksum. The smoke test remains a plumbing/mass-balance check on flat synthetic terrain with zero storage capacities; it is not catchment runoff, discharge or inundation validation.



## 13. Readable environmental handler provenance in run manifests

PR #137 exposed a detached, sorted snapshot of the versions of environmental
handlers that have translated scheduled events. The snapshot was initially
available only from the event backend; the run manifest still contained only
the source-configuration fingerprint.

The consolidated follow-on implementation adds
`handler_versions_used` to the runtime configuration and canonical run
manifest. New manifests use `sds-run-manifest-v3`; the map is sorted and
contains only handler types actually used by the scheduled plan, not every
handler registered in the registry. Empty maps are omitted from the runtime
configuration fingerprint so pre-existing v1/v2 checkpoint fingerprints remain
compatible.

The manifest map is carried forward when a scheduler is switched and is
restored from v3 checkpoints. The terrain/environment facade exposes the
immutable manifest, and a reattached event backend compares the versions
required by the supplied original event plan with those recorded by a v3
checkpoint. A mismatch fails closed rather than silently replaying the plan
with different handler implementations. Legacy v1/v2 manifests remain
restorable with their original schema semantics; because they predate the
readable map, reattachment cannot perform this additional version comparison
for those checkpoints.

Regression coverage includes deterministic ordering, detached/immutable
configuration, manifest serialization, checkpoint restore, and the event
backend's used-handler selection. Validation is pending for the consolidated
PR; no compatibility or CI claim should be inferred until its checks pass.


## 15. Seven-family environmental hazard breadth increment — 2 January 2027

The active implementation increment is governed by
[V3 Seven Environmental Hazard Event Families and Unified UI — Implementation
Record 001](V3_SEVEN_ENVIRONMENTAL_HAZARD_EVENT_FAMILIES_AND_UI_IMPLEMENTATION_001.md).
It supersedes the narrower initial family selection recorded in the historical
hazard-family plan.

The target event families are typhoons/tropical cyclones, river flooding,
tsunamis, storm surge/coastal inundation, volcanic eruptions, earthquakes and
wildfires. Existing storm lifecycle/track handlers are reused for the first
family. The additional families have family-specific payload validation,
spatial affected-cell footprints, units/source attributes, handler-version
provenance and runtime event-history records. The live scenario UI exposes
structured event authoring controls, event phase selection, footprint entry,
timeline editing/duplication/removal, advanced JSON and world-grid footprint
preview.

**Representation boundary:** the first breadth handlers preserve prescribed or
observed hazard occurrences and their spatial/temporal metadata as event
records. This is not a claim that tsunami propagation, coastal hydrodynamics,
volcanic transport, seismic wave propagation, wildfire spread or observed
river-flood hydraulics have been physically implemented or empirically
validated. Existing runoff/river/floodplain processes remain distinct from an
imported/prescribed flood-event record. Event records are deliberately explicit
about this boundary so process models can be coupled later without confusing
observations, forcing and simulated response.

Storm scientific-accuracy, calibration and validation work is deferred during
this increment. No pressure-level wind/shear, second-storm validation or
cyclone-equation deepening is part of the active scope unless a narrowly scoped
dependency is demonstrated.

### Validation record

- Functional implementation head `812363e1c2e11319aba870485b6196c4e1ab9414`: **1,864 tests passed**; configured line coverage **100.00%** and branch coverage **100.00%**.
- The same CI run completed package build, editable-install verification, compileall and the V2.0.6 compatibility smoke test successfully.
- Final consolidated PR head `0d954af2cf0c38bce996f00f4de5206998cf8e24`: Python Code Quality / Ruff lint and format checks passed; Python CI passed, including the full suite, package build/install, compileall and V2.0.6 smoke test.
- Final PR-head checks: [Python CI](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53284889738) and [Python Code Quality](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53284889704) both succeeded.

The consolidated review is [PR #140](https://github.com/andy-sizer/social_dynamics_simulation/pull/140). No merge has been performed.


## 14. Live UI run-manifest observability — 2 January 2027

The live runtime observation now includes the canonical run manifest returned by
`TerrainEnvironmentSimulation.run_manifest(run_id)`. The browser renders a
dedicated **Run provenance** panel from that runtime-owned immutable manifest.
It displays:

- manifest schema and run identity;
- initial and current scheduler identities;
- runtime configuration version and configuration fingerprint;
- source-configuration fingerprint;
- RNG algorithm/version, seed origin and root seed; and
- the sorted environmental handler-version map for handlers actually used by
  the scheduled event plan.

The panel is explicitly distinguished from live environmental diagnostics:
manifest values describe the run's reproducibility inputs and implementation
identity, while the environment and process panels describe the current
runtime observation and completed process intervals. Values are rendered as
text, not interpreted as HTML. Missing optional values are displayed as
unavailable; an empty handler map is displayed as no handlers recorded.

The live view schema remains `sds-live-run-view-v1` with an additive
`manifest` field. This is a local UI/API observation enhancement; it does not
change runtime state, checkpoint formats, event semantics, or replay data.
Regression tests cover ordinary runs, event plans with a used rainfall handler,
JSON serializability and presence of the provenance panel.

Validation passed on code commit `373ef09bada26794cd042e5ae66b63fa79887ddc`:
Python CI run [53280103457](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53280103457)
passed **1,848 tests** with **100.00% line and branch coverage**, package build,
wheel/editable installation, compileall and the V2.0.6 smoke test. Python Code
Quality run [53280103429](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53280103429)
passed Ruff lint and changed-file formatting. The final documentation-only
commit does not change the validated Python code.
