# V3 First Integrated Geography–Environment Scenario — Implementation Plan 001

**Document ID:** V3-GEO-ENV-SCENARIO-001  
**Version:** 3.2  
**Date:** 29 December 2026  
**Status:** Active implementation plan; multi-terrain tests, provenance records and decoded-raster import boundary implemented and task-branch Python CI/Ruff verified  
**Current integration branch:** `v3.0.5`  
**Project:** Social Dynamics Simulation  
**Related designs:** `V3_GEOGRAPHY_CANONICAL_WORLD_SCHEMA_AND_STAGE_A_DESIGN_001.md`; `V3_GEOGRAPHY_ENVIRONMENT_ARCHITECTURE_DESIGN_001.md`  
**Related scheduler records:** `V3_PORTABLE_SCHEDULER_CONTINUATION_STATE_CONTRACT_001.md`; `V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md`; `V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md`

## 1. Delivery objective

Deliver an executable V3 experimental system focused initially on the interaction of:

1. a spatially heterogeneous geographical world;
2. dynamic environmental state and processes;
3. discrete environmental events;
4. event-based and step-based scheduler infrastructure;
5. reproducible scenario execution, observation and diagnostics; and
6. an early non-developer-facing interface for inspecting and controlling runs.

**Settlements, individuals, households, social exposure and social accessibility are explicitly deferred.** They should be introduced only after a substantially broader range of terrain types and environmental events/processes has been implemented and exercised. The first vertical slice is intended to build confidence and experience in the scheduler interacting with geography and environment, without introducing social-system complexity.

This is an experiment and implementation vertical slice, not a claim that environmental equations are empirically validated or that the selected scheduler pair is generally production-compatible. The purpose is to expose incorrect, inappropriate, unstable or poorly specified mechanisms early.

The system should be runnable, reproducible, inspectable and understandable without specialist GIS or software-development knowledge.

## 2. Scope of the first scenario

### 2.1 Geography

Use a small bounded world represented initially by an SDS-owned canonical model. The first procedural map should contain:

- a modest elevation raster with upland, low valley/floodplain and varied slope;
- river/drainage paths and one lake or other standing-water feature;
- stable world, layer, feature and location identifiers;
- eventually, multiple terrain types and scales to exercise different environmental mechanisms.

Do not add settlement sites or social geography in this phase. The initial implementation may use a regular in-memory grid and simple vector-like feature records. It must not require a production GIS dependency or make a final file-format/CRS decision. Imported data is a subsequent input adapter; it must produce the same canonical world representation as procedural generation.

### 2.2 Environmental state

Keep durable geography separate from dynamic state. The initial dynamic state should include, at minimum:

- air temperature;
- rainfall rate or rainfall accumulated per cell;
- soil-moisture store;
- surface-water depth;
- river/channel water level or a clearly documented simplified proxy;
- storm position, movement and intensity.

Every quantity must have explicit units, valid ranges, update semantics and a documented simplification. Missing/invalid cells must not be silently interpreted as zero.

### 2.3 Environmental processes

Implement a deliberately simple and transparent rainfall–runoff–inundation mechanism:

1. storm rainfall is distributed over affected cells according to a documented spatial intensity profile;
2. a bounded fraction infiltrates into available soil-moisture capacity;
3. excess water becomes surface runoff;
4. runoff is routed downslope using the first implementation's declared drainage rule;
5. channel/lowland water accumulation produces surface-water depth;
6. flood extent is derived from a declared depth threshold;
7. water recession/drainage is represented by a simple, explicit loss/routing rule.

This is a mechanism test, not a calibrated hydrological model. Do not describe it as a physically complete or predictive flood model. Keep equations and parameters isolated so they can be replaced and sensitivity-tested.

### 2.4 Deferred social layer

Settlements, individuals, households, social exposure, movement/accessibility, resource access and social consequences are explicitly out of scope for this workstream. Introduce them only after a substantially broader range of terrain and environmental events/processes has been implemented and exercised. When those layers are later added, preserve the distinct identifiers `Individual.location_id`, `Household.location_id` and `Camp.location_id`.

## 3. Scheduler experiment

### 3.1 Intended scenario sequence

The scenario is one logical run with a continuous model clock and continuous environmental/model state.

| Segment | Intended scheduler | Work |
|---|---|---|
| Initialisation and normal conditions | `mason_event` | Initialise world/state; schedule season/weather changes and storm arrival |
| Storm approach and onset | `mason_event` | Storm-position/intensity events; event-triggered diagnostics |
| Scheduler transition boundary | Explicit safe point | Capture state, pending work, RNG and history; attempt directed transfer |
| Rainfall and flood evolution | `fixed_step` | Advance environmental fields and water processes at fixed ticks |
| Threshold/recovery events | Step-based process plus portable event queue | Detect and record environmental threshold crossings; schedule discrete process transitions |
| Scenario completion | Step-based, then final observation | Record final state and comparison diagnostics |

The transition time must be a scenario parameter, not an incidental wall-clock or code-order effect. It must occur only after a completed runtime operation at a valid safe point.

### 3.2 Scheduler pair boundary — important restriction

The production scheduler-pair assessment currently leaves the directed `mason_event → fixed_step` pair `NOT_ASSESSED`. A fixed-step MASON event-pump candidate exists, but it is not production-enabled and must not be represented as approved general scheduler interoperability.

Therefore:

- implement the scenario transition as a restricted, evidence-producing candidate experiment;
- use the existing portable event-reference and scheduler-neutral recurring-process contracts;
- preserve MASON pending-event records in the fixed-step event-pump process only within the explicitly tested profile;
- do not change the production compatibility matrix, default scheduler, or pair status merely to make the scenario run;
- do not bypass the runtime's compatibility gate or call an unregistered translator;
- if the existing candidate cannot be exercised through an honest runtime-owned transfer path, stop and report the exact gap rather than silently substituting a restart or pretending a switch occurred.

The experiment must compare uninterrupted reference execution with execution split at the transition boundary. It must verify model state, scheduler clock, pending event identities/order, process state, RNG streams, run history and subsequent event/process trace. Any accepted differences must be specified as numerical discretisation differences, not hand-waved.

### 3.3 Time semantics

Use the existing integer model-time/tick contracts for the first slice. Declare the physical duration represented by one tick. Preserve half-open advancement intervals and exclusive horizons. Do not introduce a second clock inside the environmental model.

Event callbacks and step processes must not independently advance the authoritative clock. The runtime owns scheduler progression; environmental state updates consume the supplied tick/time context.

### 3.4 Determinism and random numbers

Use the run-scoped RNG streams already provided by the runtime. The scenario configuration and seed must be recorded in run provenance. Any stochastic storm or terrain generation must use named, reproducible streams and must not draw from global process RNG state.

The same seed/configuration should reproduce the same initial world, event ordering, and scheduler-independent portions of the trace. If the two scheduler modes consume random draws differently, identify and test the cause; do not silently accept shifted streams.

## 4. Implementation boundaries

Keep the first implementation modular and SDS-owned:

- `geography/`: canonical world, grid/layer metadata, feature records, sampling and validation;
- `environment/`: dynamic environmental state, storms, rainfall/runoff/water update rules, and later terrain-specific processes;
- `scenario/`: deterministic scenario configuration, world generator and orchestration, without settlements or social agents;
- existing scheduler adapters/runtime: scheduler integration, callback registration, process registration and transfer experiment;
- observation/history: structured event, state observation and diagnostic records;
- UI: presentation and user commands over stable observation/configuration contracts, never a second simulation runtime.

The exact package layout may follow existing repository conventions after inspection. Do not duplicate scheduler abstractions or create a parallel scheduler runtime.

Public interfaces must have explicit contracts and tests. Prefer small pure update functions over hidden mutation where practical. Keep numerical mechanisms independent of raster/GIS vendor libraries.

## 5. Minimum observable outputs

A run should provide a time-indexed record of:

- elevation/terrain;
- storm footprint, position and intensity;
- rainfall input;
- soil moisture;
- runoff;
- river/surface-water depth;
- flood extent and depth;
- settlement/individual exposure;
- accessibility/movement cost;
- scheduler segment, active scheduler and transition result;
- event and process execution trace;
- RNG/run provenance.

The first presentation may be a compact grid/ASCII or structured diagnostic output if no existing visualisation layer is suitable. In parallel, design and prototype an early non-developer UI: map/grid view, time controls, run/pause/step/reset, scenario and parameter selection, layer toggles, event timeline, key diagnostics, and plain-language explanations of what is happening. The UI must consume canonical model observations and must not become a second source of simulation state. State must remain exportable for later map views without changing model semantics.

## 6. Acceptance tests

### 6.1 Unit tests

- world/grid dimensions, coordinates, bounds and no-data validation;
- stable feature/location identity and layer metadata;
- environmental variable units/ranges and state initialisation;
- storm footprint/intensity calculation;
- infiltration capacity and water conservation accounting;
- runoff routing and water-depth/flood-threshold calculations;
- exposure/accessibility response functions;
- event callbacks and step-process update functions.

### 6.2 API contract tests

- canonical world creation from procedural input;
- geography/environment query and update interfaces;
- scenario initialisation and deterministic configuration;
- environmental process invocation at an explicit tick;
- event provider and recurring-process contracts;
- observation/history output schemas.

### 6.3 Property-based tests

- water stores never become negative;
- infiltration never exceeds rainfall or available soil capacity;
- no-data cells are not treated as valid dry cells;
- mass-balance accounting closes within declared numerical tolerance;
- increasing rainfall cannot reduce local input water for an otherwise identical isolated cell;
- increasing elevation barrier/obstruction does not create uphill flow under the selected drainage rule;
- repeated identical seeds/configuration reproduce canonical initial state;
- boundary and threshold calculations behave consistently at exact limits.

### 6.4 Integration tests

- procedural world → environmental state → storm → rainfall/runoff/water response;
- event-based initial segment schedules and executes the storm events;
- fixed-step segment evolves environmental processes;
- scheduler transition retains the logical scenario identity and required state;
- pending events execute exactly once after transition;
- threshold and recovery events are reflected in observations/history.

### 6.5 Regression tests

- fixed scenario seed and reference outputs;
- uninterrupted versus split-at-transition trace comparison;
- no change to V1/V2 behaviour;
- no change to scheduler defaults or existing production compatibility statuses;
- existing scheduler conformance suites remain green.

### 6.6 Statistical/reproducibility tests

- repeat-run determinism for fixed seed/configuration;
- bounded sensitivity sweeps over rainfall, infiltration and drainage parameters;
- resolution/time-step sensitivity checks before making claims about quantitative flood predictions;
- record distributional outcomes only when multiple seeds are intentionally used.

## 7. Implementation sequence

1. Inspect existing Python package, test, scenario, run-history and scheduler integration conventions.
2. Add the canonical in-memory geography model and deterministic procedural terrain fixture.
3. Add environmental state structures and explicit unit/range validation.
4. Add deterministic storm state, movement and spatial rainfall forcing.
5. Integrate event-based storm lifecycle events with runtime-owned callback contracts.
6. Add repeated rainfall/infiltration/runoff processes and conservation/property tests.
7. Add downslope routing, channel/river response and water recession as separately testable mechanisms.
8. Add a broader terrain/environment event suite (for example, seasonal temperature and rainfall variation, drought, wind, snow/ice where justified, and other distinct terrain-process interactions).
9. Establish stable observation/configuration contracts and implement an early non-developer UI prototype in parallel with model work.
10. Exercise the restricted MASON-to-fixed-step candidate through the runtime transfer path; close gaps with tests without changing production compatibility status.
11. Expand the UI to show dynamic layers, event history, run controls and scheduler diagnostics.
12. Only after the terrain/environment suite is broad enough, design a separate social/settlement integration phase.
13. Run focused tests, full Python CI, quality checks and applicable scheduler workflows before requesting review.

Related work should be bundled into reviewable increments where practical. Do not merge without explicit owner approval.

## 8. Explicit non-goals and deferred decisions

- no production GIS binary/licensing audit work before the end-of-V3 checkpoint;
- no final GIS dependency pins, licence exceptions or production GIS stack decision;
- no requirement for imported geographic data in the first executable slice;
- no full meteorological or hydrological model;
- no global-scale realistic terrain generator;
- no elaborate social ontology, demography, trade or inequality mechanisms;
- no scheduler default/ranking changes;
- no promotion of the MASON-to-fixed-step pair to production-supported status without separate evidence and owner decision;
- no changes to V1 or V2.

## 9. Completion definition

The initial geography/environment entry phase is complete when a user can run and inspect a deterministic scenario that exercises multiple terrain/environment mechanisms and their event/step scheduling, with clear observations and diagnostics through an early non-developer UI. The scheduler transition experiment must use a runtime-owned, evidence-producing path; if the existing candidate cannot support it, report the exact gap rather than claiming success.

This phase does **not** require settlements, individuals, households or social consequences. Those form a later phase after broad terrain/environment experience has been gained. All relevant tests must pass and scientific simplifications must be visible to users.

## 10. Implementation progress

### Increment 1 — canonical geography foundation

Implemented on the active scenario branch:

- dependency-free regular-grid geometry in local model metres;
- typed elevation raster with explicit units and preserved no-data cells;
- stable-ID river and lake features;
- deterministic 9 × 12 valley fixture;
- focused contract tests for grid geometry, raster validity, feature identity and world bounds.

### Increment 2 — environmental state and conservative water accounting

Implemented as an initial, deliberately simplified mechanism:

- temperature, soil-moisture and surface-water rasters with explicit semantics and units;
- finite/non-negative validation for water stores and water-capacity parameters;
- pure per-cell update applying rainfall, infiltration limits, soil storage limits and surface overflow;
- explicit rainfall, infiltration and runoff output layers;
- per-step water-balance error diagnostic;
- no-data propagation rather than treating missing cells as dry terrain;
- unit and parameterised invariant tests covering zero input, saturation, overflow and boundary cases.

The current water mechanism is local to each cell. It does not yet route runoff downslope or calculate river stage/flood extent. Those are subsequent increments and must preserve explicit water accounting when introduced.

### Current validation state

The initial geography-only CI cycle reported Python tests passing and a Ruff formatting failure in one test file. That formatting issue was corrected. A new CI cycle was triggered after adding environmental state and tests; its final result must be confirmed against the latest branch head before the PR is marked ready for review.

The geography/environment, environmental-state and storm-forcing checks passed on commit `2fa1f0b682cc28ade8c8fb07476692df90edbe64` (Python CI and Ruff both successful). A subsequent increment adds portable storm lifecycle callbacks and runtime integration tests; the latest CI run must be confirmed on the new branch head before review readiness. The PR remains a draft. No scheduler compatibility status/default has changed, no production scheduler switch is claimed, and no merge has occurred.


## 11. Revised delivery direction — terrain, environment and UI first

Following project direction confirmed on 28 December 2026:

- Settlements and all social/agent consequences are deferred until a substantially broader terrain and environmental-event/process library exists.
- The immediate engineering learning objective is the scheduler infrastructure interacting with geography and environmental state, not social-system behaviour.
- Expand beyond the first valley/storm/water mechanism through distinct terrain forms and environmental events (for example, seasonal temperature/rainfall shifts, wind/storm movement, drought, snow/ice where appropriate, river response and erosion/deposition as separate later mechanisms).
- Treat the user interface as an early workstream. Non-developer usability is an architectural requirement, not a final presentation phase.
- Start with a simple inspectable interface and use it to discover the right interaction model. Keep the UI read/write boundary explicit: users edit validated scenario configuration and issue run controls; the simulation runtime remains the sole owner of model state.
- UI observations should include a map/grid layer view, simulation time, event timeline, active scheduler/segment, run controls, scenario parameters, and clear diagnostics/provenance. Avoid building a complex general-purpose visual editor prematurely.

## 12. Implementation progress — storm forcing

Added a deterministic moving-storm state and radial rainfall-field generator:

- storm position, velocity, radius, peak rainfall and intensity multiplier are explicit state;
- motion advances by an explicit number of integer model ticks;
- rainfall is spatially distributed using a transparent linear radial attenuation;
- no-data geography remains no-data in the rainfall field;
- the model is deterministic and independent of global RNG state.

This is a controlled forcing function for scheduler/environment experiments, not a meteorological model. It currently generates rainfall at a given storm state; scheduler-owned storm-arrival/intensity-change/departure events and repeated rainfall/water-process integration remain subsequent work.


## 13. Implementation progress — runtime-owned storm lifecycle events

Added a first event-scheduler integration increment:

- a typed storm lifecycle plan represents start, intensity-change and end as discrete events at absolute integer ticks;
- registered portable callback factories apply those transitions to the run-owned storm scenario state;
- events are registered through the existing portable MASON event queue and dispatched by the existing runtime adapter;
- integration tests exercise runtime-owned advancement and verify exclusive-horizon semantics: an event exactly at the requested target tick remains pending until a later advance;
- the event layer does not advance the authoritative clock, mutate geography, or perform rainfall/water updates;
- no scheduler compatibility matrix entry, default, transfer profile or production status is changed.

The next step is to broaden the environmental process suite (downslope routing and river response) while implementing the UI-0/UI-1 observation contract and static explorer. The event-based storm lifecycle test and fixed-step environmental process test currently exercise their respective runtime adapters separately; they do not yet demonstrate one continuous scenario or MASON-to-fixed-step transfer compatibility.


## 14. Implementation progress — recurring fixed-step environmental process

Added a scheduler-neutral recurring process and registered it through the existing fixed-step runtime adapter:

- each process activation consumes the supplied integer tick and represents one half-open interval `[tick, tick + 1)`;
- the process calculates the current storm rainfall field, applies the existing conservative cell-local infiltration/surface-water update, then advances storm position by one tick;
- it records step count, last processed tick and a cumulative sum of per-cell runoff depths (explicitly not a water volume);
- process-owned continuation state includes storm state and the dynamic soil-moisture/surface-water rasters, with explicit export/import methods for the fixed-step checkpoint contract;
- tests cover one-step water balance, consecutive-tick enforcement, process-state round-trip and dispatch through `SchedulerRuntime` and the fixed-step adapter.

This is a separate fixed-step runtime exercise from the MASON storm lifecycle event test. The two increments have not yet been joined into one scenario, and this does not establish scheduler-pair transfer compatibility or production support. The current water mechanism remains cell-local: no downslope routing, river stage or flood extent is claimed.


## 15. UI-0 implementation progress — immutable environment snapshots

Started the non-developer interface work before the environmental model is complete:

- added versioned immutable DTOs for world descriptors, layer descriptors, raster observations and consistent environment snapshots;
- snapshots carry run ID, world ID and one authoritative tick across all included layers;
- units and dimensions are explicit; no-data is preserved as null and invalid/non-finite raster values are rejected;
- the first snapshot builder exposes elevation, temperature, soil moisture and surface water, plus stable river/lake feature descriptors;
- contract tests cover schema identity, layer identity, dimensions, tick consistency, no-data preservation and invalid values;
- the new module and tests are included in the explicit Ruff allow-list.

This is the UI observation boundary, not a UI renderer or a second simulation runtime. The next UI increment is selected-cell inspection and a static terrain/layer explorer using these DTOs. Dynamic updates and run controls will be connected only through authoritative runtime snapshots/commands.

## 16. UI-1 implementation progress — selected-cell inspection and static explorer

Added the next UI increment on the active scenario branch:

- a versioned immutable selected-cell observation carries run/world identity, authoritative tick, row/column, cell-centre coordinates in metres, typed layer readings and matching geographic feature IDs;
- the builder accepts one immutable environment snapshot, rejects invalid/out-of-grid indices and preserves null/no-data readings;
- a dependency-free Python standard-library renderer produces a self-contained HTML terrain/layer explorer;
- the prototype supports layer switching, grid-cell selection and display of all layer readings and feature membership for the selected cell;
- the page is a read-only view of a supplied snapshot. It does not advance time, calculate environmental state, call external services or mutate the runtime;
- tests and the explicit Ruff allow-list have been extended for the renderer and its contract.

The UI-1 code and tests passed on PR head `dbe3faba9c7ff6f6599e2ecb8c5a7927fe9495d4`: Python CI run `52302959277` passed 1,191 tests and compilation; Python Code Quality run `52302959204` passed Ruff lint and formatting. The repository CI's 100% line/branch coverage figure applies only to its configured existing coverage targets, not as a dedicated coverage claim for the new V3 modules.

Next: inspect the prototype against real snapshots, then add hydrological routing with explicit downhill flow, sink/outlet handling, no-data boundaries and volume conservation before river-stage/flood-response mechanisms. Do not start settlements or social exposure work in this sequence.

## 17. Initial downslope runoff-routing increment

Added a dependency-free D8 routing function and focused tests:

- each valid cell selects the steepest strictly lower valid neighbour using distance-adjusted gradient across the eight adjacent cells;
- strict downhill routing makes the flow graph acyclic, with deterministic tie handling;
- runoff depth in millimetres is converted to cubic metres using the explicit regular-cell area;
- interior local minima retain accumulated water as a surface-water depth;
- a separately explicit boundary policy can classify boundary cells as domain outlets; the default is to retain at sinks rather than silently discard water;
- no-data remains null and acts as a routing barrier; non-null runoff over an elevation no-data cell is rejected;
- the result reports downstream links, accumulated cell volumes, sink/outlet cells and an explicit input = retained + outlet volume balance.

This is a standalone first routing mechanism, not yet connected to the recurring environmental process or the UI snapshot. It is not a calibrated hydrological model: no depression filling/breaching, multiple-flow direction, channel routing, river stage, flood extent, infiltration re-coupling or erosion is claimed. Validation passed on PR head `dbe3faba9c7ff6f6599e2ecb8c5a7927fe9495d4`: Python CI run `52302959277` passed 1,191 tests and compilation; Python Code Quality run `52302959204` passed Ruff lint and formatting. The configured 100% line/branch coverage report covers the repository's existing selected targets and is not a claim of dedicated coverage for this new module.

## 18. Optional routing integration into recurring environmental process

The standalone D8 mechanism is now available as an explicit opt-in in `EnvironmentalProcessConfig`:

- `route_runoff` defaults to `False`; enabling it routes the current step's runoff after the existing cell-local rainfall/infiltration/overflow calculation.
- `boundary_cells_are_outlets` defaults to `False`; when enabled, valid boundary cells are terminal outlets. Neither option is inferred silently.
- The process uses the world's elevation raster and metric cell size. Retained sink water is added to the process-owned surface-water raster before the step completes; that updated raster is included in the existing checkpoint continuation state.
- The routing result exposes per-step input, retained and outlet volumes, downstream links and the mass-balance residual. The most recent routing result is a diagnostic, not continuation state; it is cleared on checkpoint restore, while the resulting water state is preserved.
- When routing is enabled, environmental state must preserve the elevation no-data mask so that water is not routed through undefined terrain.
- Tests cover enabled routing, sink retention, explicit boundary outlets, checkpoint round-trip and invalid routing configuration. The existing default process path remains cell-local unless routing is explicitly enabled.

Validation on code head `e481fe57751d2df449b60432e7b35a21e9e57ecd`:
- Python CI run `52304176055`: **1,194 tests passed** in 30.69 seconds; compile checks passed.
- Python Code Quality run `52304176060`: Ruff lint and formatting passed.
- The configured coverage summary remains limited to the repository's existing selected targets; it is not a dedicated coverage claim for the new geography, routing or UI modules.

The integrated route is still an experimental single-flow approximation. It does not yet feed a river-stage model, flood-extent model or a distinct UI routing layer. The next hydrology increment is a separately tested river response, preceded by review of the route's accumulation and sink behaviour on multiple terrain fixtures.



### Increment 3 — UI-1 browser demonstration entry point

Implemented on the active scenario branch:

- Added `examples/render_terrain_explorer.py`, a standard-library command-line entry point that constructs the deterministic valley/environment snapshot and writes the self-contained explorer HTML to a user-selected path (default: `terrain-explorer.html`).
- Added a smoke test for the example snapshot and its four initial raster layers.
- Documented exact run commands and the read-only/tick-zero limitations in `implementations/python/examples/README.md`.
- Added the example and its test to the explicit Ruff allow-list.

This makes the first UI prototype directly runnable by a project user without a web framework, GIS installation or live simulation controls. It remains a static snapshot; live run creation, playback, pause/step/reset, dynamic refresh, event timeline and runtime-owned command handling are subsequent increments.

Validation is pending for the latest branch head. The previously validated PR head `d4ab86b1ad6824b2a534d24fede2c9851d69ae2a` passed Python CI, Python Code Quality and V3 Collective Action H0 CI; the new example increment must be validated independently before it is considered complete.


## 19. Explicit-input river-reach storage and stage response

Added a dependency-free, reach-local mechanism in `implementations/python/src/river_channel_response.py`, with focused tests in `implementations/python/tests/test_river_channel_response.py`.

- Each reach has an explicit stable ID, length, bottom width, symmetric side-slope ratio and bankfull depth.
- Continuation state is the reach's stored water volume in cubic metres.
- A step accepts explicit inflow and outflow volumes. It rejects negative/non-finite values, mismatched reach identity and outflow greater than available water.
- The resulting water depth is derived by inverting the prismatic trapezoidal cross-section volume relation; rectangular channels are supported as the zero-side-slope case.
- The result reports bankfull exceedance separately from water depth. Exceedance is a channel diagnostic only; it is not a floodplain extent or inundation claim.
- The continuity equation is initial storage + inflow = final storage + outflow, with an explicit residual.

**Scope limitation:** this is an explicit-input storage/stage response, not a calibrated hydraulic model. Outflow is supplied by the caller; no discharge rating curve, travel-time model, reach-network propagation, coupling from D8 accumulated runoff, channel erosion, floodplain exchange or spatial flood extent is implemented. The new module is standalone and is not yet registered in `EnvironmentalStepProcess` or exposed in the UI snapshot. The next engineering gate is independent test/quality validation, followed by review of reach-network topology and explicit hydrological coupling before adding inferred flow physics.

The code and tests have been committed to branch `v3.0.4-river-response-and-water-accounting`. A focused isolated execution of the exact module/test contents passed **24 tests**; Python compilation passed. Ruff is not installed in the isolated execution environment, and repository Python CI/Code Quality have not yet run for this branch. This is software-level evidence only, not scientific validation.


## 20. Directed river-reach network and unique catchment inputs

Added a dependency-free directed reach-network accounting primitive in `implementations/python/src/river_reach_network.py`, with focused tests in `implementations/python/tests/test_river_reach_network.py`.

- `RiverReachLink` defines a stable reach ID and at most one immediate downstream reach. Multiple upstream reaches may converge at a confluence; disconnected network components are allowed.
- `CatchmentRunoff` supplies one explicit runoff volume in cubic metres at one named reach outlet, together with the source-cell membership for that catchment.
- Catchment IDs must be unique, reach references must resolve, and source-cell memberships must be disjoint. This prevents the same source cell being assigned to overlapping catchment inputs.
- The network must be acyclic. A deterministic topological pass propagates each reach's complete inflow once to its downstream reach.
- Terminal reach outflows are exported from the model domain. The result reports per-reach inflow/outflow, terminal reaches, total catchment input, total terminal export and the network balance residual.
- Tests exercise a two-tributary confluence, local catchment contribution at the confluence, disconnected components, empty input, duplicate/overlapping catchments, unknown references, cycles and invalid volumes/cells.

**Important boundary:** this module does not derive catchment volumes from D8 accumulated-cell diagnostics, and it does not yet build catchments from the canonical terrain/drainage graph. Inputs are explicit and uniquely attributed. Routing is instantaneous and zero-storage within an accounting interval; it does not infer discharge, travel time, reach-local storage, stage, floodplain exchange or flood extent. It is not yet integrated into `EnvironmentalStepProcess`.

The new network test file contains 11 test cases including parametrised invalid-volume cases. Python CI and Code Quality were triggered on code head `299f23ce0b7f19c80010c1630381733b2e3651be`; their results must be confirmed before this increment is treated as validated. No scientific validation is claimed.


### Increment 20 verification update

- Python CI run `52373928984` on pre-format code head `299f23ce0b7f19c80010c1630381733b2e3651be`: **1,286 tests passed**; Python source/test compilation passed; configured line and branch coverage each reported 100.00%. The coverage figure is the repository's configured suite coverage and is not a dedicated coverage claim for the new module.
- The first Ruff quality run exposed two formatting differences in `river_reach_network.py`. Those were corrected in `e73693da6a9bccf375b8e2f7ee1c2fcef06642b9`.
- Ruff allow-list now explicitly includes both river modules and their tests, as well as the earlier reach-response module and tests.
- Python Code Quality run `52374173262` on commit `8cfbb72f9ebc2d76e020a4ca151554896c2b0e41`: **passed**, including Ruff lint of the four river files and formatting check for the changed Python source.
- Python CI run `52374076172` on formatted code head `e73693da6a9bccf375b8e2f7ee1c2fcef06642b9` was still in progress at this documentation update. Its final result must be confirmed before review readiness.

No PR has been opened. No scientific validation is claimed.


## 21. D8 runoff-to-river catchment delineation

Added `implementations/python/src/river_catchment_delineation.py` and focused tests in `implementations/python/tests/test_river_catchment_delineation.py`.

- The function consumes the **local runoff-depth raster** and the D8 downstream-cell links, plus explicit river-reach cell membership.
- Each valid source cell follows its downstream links and is assigned to the first declared river-reach cell it encounters. A cell on a reach is assigned to that reach before following its downstream link.
- Each source cell is assigned at most once. Reach-cell sets must not overlap, downstream links must be in bounds and target valid runoff cells, and traversed D8 paths must be acyclic.
- Local runoff depth (mm) is converted to volume (m³) using explicit regular-cell area. Per-reach catchment records use the unique source-cell membership contract from `river_reach_network.py`.
- Cells that reach no declared river cell are retained in an explicit unassigned-cell and unassigned-volume diagnostic; they are not silently discarded or attributed to an arbitrary reach.
- Tests exercise two tributary catchments and a downstream main reach, local reach-cell assignment, zero runoff, unassigned sinks, no-data barriers, overlapping reach cells, cycles, invalid geometry and negative runoff.

This closes the immediate attribution gap between local D8 runoff and explicit reach inputs without summing accumulated D8 volumes. It does **not** derive the river-reach topology itself, infer channel discharge or travel time, or connect the network router to the environmental process. The reach network remains a caller-supplied directed acyclic graph, and routing remains instantaneous/zero-storage.

Python CI and Ruff validation are running on the latest code head `e824c2e0240cf06b12026220357d52b1998782a3` (Python CI run `52374778925`; Code Quality run `52374778995`). Earlier quality failures identified formatting-only issues in the new source/test files; these were corrected and are being rechecked. No PR has been opened and no scientific validation is claimed.


## 22. Integrated terrain-to-river water accounting

Added a first integrated one-interval sequence in `implementations/python/src/river_network_integration.py`:

1. Route the local runoff-depth raster over the terrain using the existing D8 surface-runoff mechanism.
2. Attribute each valid source cell to the first declared river-reach cell encountered, using local runoff depth only; retain cells that do not reach a declared river as explicitly unassigned.
3. Validate the explicit directed reach network and process it in topological order.
4. At each reach, combine its uniquely attributed local catchment input with the actual outflow from upstream reaches, then update reach storage and derive channel stage using the existing reach-response function.
5. Pass each non-terminal reach's explicit outflow to its downstream reach exactly once; count only terminal reach outflow as domain export.
6. Report initial/final channel storage, assigned/unassigned runoff, terminal export and whole-network water-balance residual.

The caller must supply an outflow volume for every reach and every interval. This increment does not infer discharge, travel time, a rating curve, floodplain exchange, inundation extent, sediment transport or a hydraulic solution. Unassigned runoff remains separately reported; this pipeline does not silently route it into a river.

The sequence is not yet registered as an `EnvironmentalStepProcess`, does not persist its result as environmental continuation state, and is not yet exposed in the UI. Those are separate integration gates. Tests and repository CI/Code Quality must pass before this increment is treated as engineering-validated. No scientific validation is claimed; no PR has been opened or merged.


## 23. Successive-interval continuation

Added explicit restartable continuation records and an interval-advance wrapper to `river_network_integration.py`:

- `RiverNetworkContinuationState` contains a schema version, non-negative interval index and one immutable `RiverReachState` per reach.
- `RiverNetworkContinuationState.initial(...)` creates interval zero.
- `advance_river_network_interval(...)` consumes the prior continuation state, runs one complete interval using caller-supplied local runoff and per-reach outflow volumes, and returns both interval diagnostics and the next continuation state.
- The returned state is the only carry-over for channel storage; replaying the same state and inputs is deterministic.
- The interval wrapper introduces no independent clock, hidden scheduler, inferred time step or automatic discharge law.

Focused tests exercise two successive intervals, storage carry-over, dry second interval, exact water balance, deterministic replay and invalid continuation-state identity/index. This is still an explicit-input accounting layer, not an `EnvironmentalStepProcess` adapter. It does not yet define how a calibrated outflow law or time-step duration should be supplied. Validation of the latest code head remains the gate before PR preparation.


## 24. Tributary confluence verification

The integrated sequence's focused tests now include a two-tributary confluence. Two upstream reaches each pass their explicit outflow once into a shared downstream reach; the downstream inflow equals its local catchment contribution plus both tributary outflows. The test checks the resulting storage, terminal export and whole-network water-balance residual. This exercises confluence accounting in the integrated pipeline, not only in the standalone reach-network router.

The latest Python CI and Code Quality runs are being checked against the current implementation head before PR preparation. No scientific calibration or validation is claimed.


## 25. Engineering verification and review readiness

The integrated river-accounting branch passed the repository's Python CI and Python Code Quality workflows on code head `b81e888d5fa7b0b14a5849b214d7a2e6536f9f1f`:

- Python CI run `52379499879`: **1,307 tests passed**; source/test compilation passed; configured repository line and branch coverage each reported **100.00%**.
- Python Code Quality run `52379499813`: Ruff lint and formatting checks passed.
- The H0 documentation/governance workflow is being checked against the latest documentation commit before opening the PR.

The coverage percentage is the repository workflow's configured coverage scope; it is not a separate claim that every new river module has 100% individual line/branch coverage. The focused river tests cover storage continuity, directed network validation, unique catchment attribution, integrated whole-network conservation, successive-interval continuation, deterministic replay and tributary confluence.

**Engineering status:** implementation and independent repository checks complete; ready for PR once the latest documentation workflow is green. No PR has yet been opened. No merge or scientific validation is claimed.


## 26. Review submission

**PR #98 opened:** [Integrate conservative terrain-to-river water accounting](https://github.com/andy-sizer/social_dynamics_simulation/pull/98). The PR targets `main`, from `v3.0.4-river-response-and-water-accounting`, with head `30ef1fddbb154d7e2796b49b870fce2917833703` at opening. It is open and unmerged. The pre-PR Python CI, Ruff and latest H0 documentation workflow passed as recorded above. PR-specific checks/review remain pending. No merge has been performed.


## 27. PR #98 verification update

PR #98 remains open and unmerged. Following PR-wide formatting corrections, the latest code-bearing commit is `b57c0c8a2e2aad4ff4ddbe2c7eb07740d889648a`; subsequent branch commits update only project documentation. PR-triggered checks on the final documentation-bearing head at that verification point all passed:

- Python CI run `52380214473`: 1,307 tests passed; source/test compilation passed; configured repository line and branch coverage each 100.00%.
- Python Code Quality run `52380214565`: Ruff lint and full changed-file formatting passed.
- V3 Collective Action H0 CI run `52380214579`: API/property tests, non-gating scale benchmark and compilation passed.

The PR remains ready for review. No merge has been performed; no scientific validation is claimed.


## 28. River-channel and floodplain storage evolution

The next environmental increment adds a conservative bridge from channel bankfull response to floodplain water storage. The implementation is in:

- `implementations/python/src/river_floodplain_exchange.py` — bankfull storage calculation, channel/overbank volume partition and elevation-based floodplain equal-level storage;
- `implementations/python/src/river_floodplain_process.py` — fixed-step recurring process at stage 30, with explicit per-tick inflow/outflow/drainage schedules and checkpoint export/import;
- `implementations/python/tests/test_river_floodplain_exchange.py`;
- `implementations/python/tests/test_river_floodplain_process.py`;
- `docs/geography/V3_RIVER_FLOODPLAIN_STORAGE_EXCHANGE_001.md`.

The floodplain approximation treats a declared cell set as one connected storage area and solves a common horizontal water-surface elevation from total water volume and cell elevations. It preserves no-data outside the mapped cells and reports explicit volume-balance residuals. Channel storage above the trapezoidal bankfull volume is transferred to floodplain storage; drainage is an explicit interval input.

The process is scheduler-owned and uses the supplied integer tick. It requires consecutive ticks beginning at zero and preserves channel/floodplain state through export/import. No independent clock, automatic discharge law or inferred travel time is introduced.

**Engineering verification:** task head `62e68869e73f4a348ff5aa40a49d3ff28537a09c`; Python CI run `52415881854` passed **1,351 tests**; Python Code Quality/Ruff run `52415881858` passed. Integration merge commit `30bdfab17ff16e8d397678e947a3dc59b5662061` has first parent `c13c5fb905de822c46beae0bdaed30d52bcfa473` and second parent `62e68869e73f4a348ff5aa40a49d3ff28537a09c`. PR #103 was associated with the merge because the task head became an ancestor; the integration itself was a direct two-parent merge, not the PR merge action. PR #102 was a superseded validation harness and was closed unmerged. No history was rewritten.

**Remaining work:** connect channel inflow schedules to the existing rainfall/runoff/catchment pipeline; expose floodplain depth and extent through the common observation/history/UI contracts; add broader terrain and multi-reach scenario exercises; and review scientific parameterisation against suitable hydrological evidence. This prototype is not a calibrated or predictive flood model. Settlements, individuals, households, social exposure and social accessibility remain deferred.


## 29. Integration-wide formatting correction and final verification

The first direct integration merge `30bdfab17ff16e8d397678e947a3dc59b5662061` preserved the task branch tree and passed Python CI (run `52416100199`: 1,351 tests). Its integration-wide Python Code Quality run `52416100227` correctly identified one Ruff formatting difference in `river_floodplain_exchange.py` that had not been included in the task branch's final push-diff formatting check.

The issue was corrected forward in `v3.0.4-river-floodplain-format-fix` at task head `cdc782023405c7a45aa5229d36bdfbdea2ee9ba7`. On that correction head, Python CI `52416300599` passed 1,351 tests and Python Code Quality/Ruff `52416300624` passed. It was integrated with a second genuine two-parent merge commit `d6bfcc03afb6e3c4d270270faf6c967c6600e903`, whose first parent is `a9d979302939802304c157654f28ed54a554e040` and second parent is `cdc782023405c7a45aa5229d36bdfbdea2ee9ba7`. Final integration-wide Ruff run `52416534389` passed. PR #104 is associated with that direct merge because its head is an ancestor; the PR merge action was not used. No history was rewritten.

The implementation remains a simplified storage experiment. The outstanding next step is to derive channel inflow from the rainfall/D8 catchment pipeline and expose floodplain state through observation/history/UI. No calibrated hydrological or predictive claim is made.


## 30. Rainfall-to-river-to-floodplain coupling and observation integration

The initial channel-to-floodplain storage increment is now connected to the existing environmental runoff pipeline. The stage-20 environmental process owns rainfall, infiltration, soil moisture and local runoff. A stage-30 `RainfallRiverFloodplainStepProcess` consumes that same-tick runoff raster, applies D8 routing and catchment attribution through `integrate_river_accounting`, updates the configured river network with explicit per-reach outflow volumes, partitions bankfull exceedance, and advances floodplain storage with explicit drainage volumes.

The common environment observation contract accepts additional scenario rasters. The river/floodplain scenario publishes both floodplain depth and an inundation-extent mask. Process history records per-tick runoff attribution, volume-balance residuals, overbank volume, floodplain storage, maximum depth and inundated cell coordinates. The UI has a built-in scenario selector. Checkpoint continuation includes the channel continuation state and floodplain depth; extent is reconstructed from the depth raster.

The demo terrain builder adds synthetic low benches next to the river so the storage process can be exercised against an explicit terrain surface. It is a deterministic integration fixture and not a measured terrain source. The built-in scenario currently uses one configured reach and zero outflow/drainage schedules to isolate accumulation; the process API accepts multiple reaches and explicit per-tick outflow/drainage forcing.

**Verification:** task head `8a7e7967c58df3f8312fa6bb69feee0931f9def2`, Python CI `52438859093` (1,355 tests, 100.00% line and branch coverage), Ruff `52438853979`; direct two-parent integration merge `240bb3cecac4df08534195c60c50587b6870dd5c`; integration Python CI `52439121662` (1,355 tests, 100.00% line and branch coverage) and Ruff `52439121466` passed. PR #105 was closed/associated with the direct merge by task-head ancestry, not merged using the PR action. No history rewrite.

**Next environmental work:** broaden multi-reach and terrain scenarios; exercise explicit outflow and drainage schedules, including recession; compare the simplified storage response against suitable hydrological reference cases; and continue to keep model limitations and units explicit. The immediate rainfall/D8-to-floodplain data path and common observation/history/UI exposure are implemented. Settlement and social exposure remain deferred.


## 31. Multi-reach and recession exercise

The built-in rainfall–river–floodplain scenario has been extended from one reach to a three-reach directed network. North and south tributaries converge on a main reach. The existing D8 catchment attribution and network integration remain responsible for local runoff assignment and single-pass downstream transfer.

The demonstration now uses a staged, explicit forcing schedule: accumulation with zero outflow/drainage, a short interval with non-zero outflow at each reach and non-zero floodplain drainage, then zero scheduled outflow/drainage. This is a controlled software exercise of channel/floodplain recession, not an inferred hydrograph or calibrated forcing. Process-history diagnostics include total channel storage, total reach outflow and configured floodplain drainage volume.

The integration test exercises non-zero outflow and drainage, a decline in floodplain storage during the post-peak interval, volume-balance residuals and checkpoint continuation. Task branch v3.0.4-river-floodplain-recession-network at 9e1a33d3fdb51e5f4c7ed5ce8ff1454cc741cbd3 passed Python CI run 52459498804 and Python Code Quality/Ruff run 52459498800. Integration into v3.0.4 remains pending. The preceding formatting-only Ruff failure was corrected in a forward commit before the final successful run.

The next scientific gate is broader sensitivity and reference-case testing of reach geometry, forcing magnitude, timing, network topology and floodplain storage/drainage. No hydrological calibration or predictive validity is claimed.


### Integration verification update

The final corrected task head 32131a6b4d4656384c0eba11b39553b68a7551af passed Python CI 52460036083 and Ruff 52460036059. The first integration merge e5a5a7f48b32586482f593f32c21e4384c9f4ffd passed Python CI 52459882637 but integration Ruff 52459882624 identified two formatting-only lines in the changed test. Those lines were corrected forward and the correction was integrated in second two-parent merge 676004887964226306aa57f56832c00a745a7dc3. Final integration Python CI 52460282961 and Ruff 52460282968 passed. The first merge's H0 run 52459882621 passed; the final documentation update passed H0 run 52460492587 on commit 1bd1202250d00fca47c736bb1bcb7e5c154baec8. PR #106 was associated with the first direct merge by task-head ancestry; no PR merge action was used. Main remains unchanged.


## 32. Deterministic river/floodplain reference and sensitivity gate

A focused reference/sensitivity test module has been integrated into `v3.0.4`:

- vary rainfall magnitude and spatial allocation on a simple sloping reference terrain and check catchment inflow and water balance;
- exercise two tributaries converging on a main reach with explicit reach outflow and check that downstream transfer is counted once;
- vary channel bottom width while holding stored channel volume fixed and check bankfull/overbank partitioning;
- vary explicit reach outflow and check reach storage and terminal export;
- vary floodplain drainage and check retained floodplain storage and balance closure.

The tests live in `implementations/python/tests/test_river_floodplain_reference_sensitivity.py`. They exercise analytical accounting invariants and monotonic responses of the existing simplified mechanisms. They do not add a discharge law, change the built-in forcing, or calibrate against empirical hydrology.

Task head `029b78ec21a19ed7b272669dc2a595899133655b` passed Python CI `52462441197` (1,366 tests; 100.00% line and branch coverage) and Ruff `52462441260`. Direct two-parent integration merge `7119af75123db41255df376fcad587f9ae46c9b8` preserves the prior integration head as first parent and the task head as second parent. Integration Python CI `52462734406` passed 1,366 tests with 100.00% line and branch coverage; Ruff `52462734409` passed. One non-failing coverage warning was emitted for the pre-existing `social_dynamics` module. PR #107 is closed through task-head ancestry; its merge action was not used. No history was rewritten; `main` remains unchanged.

**Next scientific step:** expand the reference matrix to additional terrain and network geometries, storm timing and spatial patterns, and compare against suitable externally documented hydrological reference cases where input data and units are defensible. Keep empirical calibration and predictive claims out of scope until that evidence exists.


## 33. Landscape erosion, sediment connectivity and coastal-change readiness

A separate readiness note has been added: `docs/geography/V3_LANDSCAPE_EROSION_SEDIMENT_AND_COASTAL_CHANGE_READINESS_001.md` (V3-SCI-LAND-EROSION-001, v0.1).

This records, without authorising current implementation, the potential chain from terrestrial soil detachment and sediment delivery through river/floodplain storage and transport, coastal sediment budgets and shoreline change, nearshore turbidity/sedimentation, habitat response (including coral reefs), and possible fisheries/livelihood consequences.

Coastal vegetation loss is recorded as a distinct driver and process pathway. Mangroves, saltmarsh, seagrass and dune vegetation can have different context-dependent roles in sediment retention, substrate stability, wave/current attenuation and habitat; they must not be collapsed into a generic soil-erosion parameter.

The architectural direction is additive and modular: shared spatial representation; separate typed water, sediment, soil, vegetation, geomorphic and ecological states; explicit source/destination/time/unit flux contracts; sediment conservation budgets; optional process activation; versioned terrain changes with provenance; and explicit downstream exposure interfaces. River, coastal, reef and fishery processes should not be tightly coupled to the existing rainfall–runoff–river–floodplain water-accounting prototype.

**Scope boundary:** no soil erosion, sediment transport, coastal erosion, shoreline evolution, coastal vegetation dynamics, coral-reef response or fisheries response is being implemented in this increment. The note exists to reduce future architectural disturbance, not to expand the current V3 work scope.

## 34. Soil-water antecedent state and seasonal wetting/drying

The environmental state already contains a cell-wise soil-water storage raster in millimetres and uses its remaining capacity to constrain rainfall infiltration. The identified gap was not absence of a soil-moisture state, but absence of continuing losses that let the store dry between rainfall events.

The soil-water update has been extended with optional per-tick evapotranspiration-demand and deep-percolation-demand rasters. Actual fluxes are bounded by water present in the soil store, applied in a deterministic order after rainfall infiltration and surface runoff, and included in the per-cell conservation equation. The environmental recurring process accepts tick-indexed schedules and preserves them in its checkpoint state. Observation diagnostics expose actual ET and deep-percolation totals.

This supports controlled comparisons of initially dry, wet and near-capacity ground, followed by different rainfall and drying sequences. It does not yet calculate ET from weather/vegetation, infer percolation from soil hydraulic properties, represent groundwater, or distinguish spatial soil textures/capacities. The built-in demo UI does not expose a seasonal forcing editor; forcing schedules are currently an explicit process-construction input. Spatial soil capacity and infiltration-capacity rasters have since been added as optional process configuration, with scalar defaults retained.

Implementation: implementations/python/src/environment_state.py, implementations/python/src/environment_step_process.py, and implementations/python/src/terrain_environment_simulation.py. Tests: implementations/python/tests/test_environment_state.py.

Task branch v3.0.4-soil-moisture-seasonal-water-balance was integrated into v3.0.4 by PR #108's merge commit 137aad1dc0b24bf9f7d40c49ad41df1bbe766713. Task Python CI 52467363640 passed 1,369 tests and Ruff 52467363584 passed. Post-integration Python CI 52473432817, Python Code Quality 52473432785 and H0 52473432788 all completed successfully on the integration candidate. The earlier task failures and forward corrections remain in history; no history rewrite.

**Current extension:** optional spatial soil-water capacity and per-tick infiltration-capacity rasters have been added, retaining scalar defaults. The corrected source is merged into v3.0.4 and post-merge Python CI, Ruff and H0 verification have passed. This does not yet derive ET or percolation from climate or soil hydraulic properties. Keep climate inputs, units and interval interpretation explicit; do not imply that the current demand schedules are climate-derived.


## 35. Spatial soil-property scenario and non-developer inspection

The existing cell-wise soil-water capacity and infiltration-capacity properties are now exercised by a third built-in UI scenario, spatial_soil. It uses the existing valley/storm world and environmental process, supplying two illustrative zones through optional property rasters: infiltration capacity 0.5 versus 4.0 mm per model tick interval, and soil-water storage capacity 3.0 versus 12.0 mm. The split is a deliberately simple demonstration input, not a measured or inferred soil distribution.

The two property rasters are included in the same runtime-owned environment snapshot as elevation, temperature, actual soil moisture and surface water. The existing layer selector and selected-cell inspection expose their spatial values and units; the model process consumes the same rasters to constrain infiltration and soil storage. A test checks that symmetric rainfall locations with contrasting capacities produce different soil-water accumulation. Checkpoint restoration reconstructs the deterministic property rasters from the versioned scenario identifier and tests continuation against an uninterrupted run.

This increment makes the spatial soil properties inspectable and exercisable by non-developers without adding an independent model, clock or UI-side calculation. It does not yet permit arbitrary editing/import of soil-property rasters, and the two-zone values are not empirically calibrated. No soil taxonomy, pedotransfer functions, hydraulic conductivity, groundwater, climate-derived ET/percolation, erosion, sediment, coastal or social-exposure processes are added. Task Python CI 52477731414 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52477731508 and H0 52477880122 passed. The implementation was integrated into v3.0.4 at two-parent merge 7b9a22a0135dd8afa044123404c54d745bd5e7a5 (first parent a4318f4991f5fc8a7990005b502f168e2eadf82d; second parent ff18191e27135ad741cf0f59b3b053605abf4dd2). Post-integration Python CI 52478162138 passed 1,378 tests with 100.00% line and branch coverage; Ruff 52478162083 and H0 52478162299 passed. main remains unchanged.


## 15. V3.0.5 continuation — geographic data and multi-terrain validation

V3.0.5 begins with two linked but separable engineering concerns:

1. Broaden the existing deterministic synthetic terrain/hydrology validation across contrasting upland, valley/floodplain and low-gradient terrain, including tributary connectivity, no-data boundaries and water-balance diagnostics.
2. Establish a provider-neutral geographic-data import and provenance contract before selecting or bundling any real-world dataset.

The initial source assessment and proposed sequence are recorded in `V3.0.5_GEOGRAPHIC_DATA_SOURCES_AND_IMPORT_PROVENANCE_001.md`. The candidate evaluation set is Copernicus DEM GLO-30, HydroSHEDS, SoilGrids, GEBCO where marine context is needed, and USGS 3DEP for a regional high-detail comparison. These are not yet production approvals. Dataset rights, product version, vertical reference, resolution, no-data and uncertainty must be assessed at exact product level.

Synthetic worlds remain necessary as reproducible controlled experiments. Imported and procedural inputs must converge on the same canonical world representation. Hydrology reference layers must not replace SDS's own simulated water processes. No settlements, social exposure or accessibility are introduced in this increment.

**Current implementation status:** first multi-terrain runoff validation test module added and verified. Python CI and Python Code Quality passed at task-branch commit `38a68df87042c1a187f29fbdf9022e5e71cdae2f` (workflow runs `52484176142` and `52484176416`). No hydrology source implementation, provider adapter, dataset download or dependency addition has yet been made.


## 16. First V3.0.5 validation increment — verified

A new deterministic test module, `implementations/python/tests/test_multi_terrain_hydrology_validation.py`, covers convergent valley drainage, no-data-separated terrain components, low-gradient local-minimum retention, explicit boundary outlets and repeat-run determinism. It exercises the existing conservative D8 router without introducing new hydrological assumptions.

The first test run found an incorrect expected sink-cell position in the new no-data case; the test expectation was corrected. Ruff then identified one formatting difference, also corrected. Both failures were fixed forward without rewriting history.

At task-branch commit `38a68df87042c1a187f29fbdf9022e5e71cdae2f`:
- Python CI run `52484176142`: passed, including full Python tests and compileall.
- Python Code Quality run `52484176416`: passed, including Ruff lint and changed-file format check.

**Next step:** exercise the coupled rainfall → runoff → river → floodplain process on contrasting terrain and verify whole-system water accounting and checkpoint determinism. Then implement the provider-neutral source/provenance record and validation contract. No real-data importer or dataset dependency should be introduced until those contracts are explicit.


## 17. Provider-neutral provenance contract — implemented and verified

The initial source metadata contract is now implemented as immutable, provider-neutral records:

- `GeographicSourceMetadata`: source/product identity, reference, licence identifier and attribution, SHA-256 checksum, CRS, extent, source resolution, no-data encoding, semantic and representation kind, acquisition timestamp, vertical-reference status and ordered transformation history.
- `GeographicTransformation`: named operation, software/version and unique explicit parameters.
- `RasterLayer.provenance`: optional typed provenance attachment, preserving the existing lightweight canonical raster model and allowing procedural layers to omit imported-source metadata.

The contract deliberately records source metadata without claiming that it verifies the legal compatibility of a licence, parses CRS definitions, performs reprojection or resolves vertical datums. These remain separate future responsibilities.

Task-branch verification at `5c660eb5b8104ce20f168eb9c23e5b1e8bc57cbd`:
- Python CI run `52484642092`: passed, 1,420 tests, compileall passed.
- Python Code Quality run `52484642070`: passed, Ruff lint and changed-file formatting passed.

**Next technical increment:** add a small canonical import-boundary adapter that accepts already-decoded raster values plus explicit source metadata, validates their grid/shape/semantic alignment, and constructs a provenance-bearing `RasterLayer`. Keep format-specific file readers and external GIS dependencies out of this first boundary. After that, exercise the coupled rainfall/runoff/river/floodplain process across terrain fixtures and verify continuation behaviour.


## 18. Canonical raster import boundary — initial spike

The first format-neutral import boundary is implemented in `geographic_layer_import.py`. It accepts decoded values plus a canonical `GridSpec` and typed source metadata, checks semantic and shape alignment, and returns a provenance-bearing `RasterLayer`. The boundary is intentionally independent of external GIS libraries and file formats.

Verification:
- Python CI run `52484940718` passed at commit `67ca11984d890703bce274ed585ec00f55ff3042`: 1,425 tests passed and compileall passed.
- Python Code Quality run `52485047041` passed at commit `61eae67aeefc948f0ea869e4c82eac21b70c7ab2`, including Ruff lint and formatting.
- Python CI run `52485047075` subsequently passed at that exact code commit.

The boundary does not yet read files, transform coordinate systems, resample, map source no-data sentinels or convert vertical datums. Those operations remain explicit responsibilities for later format-specific adapters.

**Next:** after the exact-commit Python CI result is confirmed, expand the test matrix to cover the full rainfall/runoff/river/floodplain process on more than one terrain form. Only then select a small real elevation sample and a concrete reader/dependency strategy.


## 19. Coupled multi-terrain rainfall/runoff/river/floodplain validation — verified

A focused test module, `implementations/python/tests/test_multi_terrain_river_floodplain_coupling.py`, now exercises the existing stage-20 environmental water process and stage-30 river/floodplain coupling together on three controlled synthetic terrain profiles: the existing valley, a steeper upland variant and a compressed low-gradient variant.

The tests check:
- D8 routing input volume is partitioned into assigned and explicitly unassigned runoff;
- river-network accounting closes;
- overbank volume transferred from channel storage is exactly the floodplain incoming volume;
- channel storage, overbank transfer and terminal export reconcile, including the channel and floodplain storage already present at the start of the interval;
- floodplain storage accounting closes and depths remain non-negative;
- the end-to-end water budget reconciles across unassigned runoff, channel storage/export and floodplain storage; and
- JSON-compatible export/import continuation produces the same environmental and river/floodplain state as uninterrupted execution for each terrain profile.

The tests use synthetic terrain and explicit process forcing. They do not calibrate hydrological behaviour or validate flood predictions. No new hydrological equation or runtime process was introduced.

The Python Code Quality workflow allow-list includes the new test module. Ruff lint and changed-file formatting passed at task code commit `e26ecbc3b8846a778491cf26283452a9b52dece4` (workflow run `52503101424`). Python CI passed at the same exact code commit (workflow run `52503101416`): 1,431 tests passed, compileall passed, and the workflow's configured coverage targets reported 100.00% line and branch coverage. One existing warning was emitted by the geospatial runtime-version test; it did not fail the run. The initial test assertion incorrectly compared one interval's runoff against cumulative storage without including pre-interval channel/floodplain stores; that test-only accounting error was corrected forward. Ruff import and formatting findings were also corrected forward. No source hydrology implementation was changed.

The temporary Ruff diagnostic step used to identify the formatting issue was removed from the quality workflow in a subsequent forward commit. The task branch is ready for the next implementation increment, subject to the normal independent review and integration checks.


## 20. Concrete GeoTIFF import adapter and Copernicus source selection — integrated and verified; real tile pending

The first format-specific reader is implemented in `implementations/python/src/geographic_geotiff_reader.py`. It uses the existing Rasterio/GDAL dependencies and adapts a single GeoTIFF band to a caller-defined metric `GridSpec`. It validates source CRS, extent and resolution against provenance; requires a projected metre-based target CRS; performs explicit horizontal reprojection/resampling; maps no-data to `None`; converts raster north-up row order to the SDS south-to-north grid convention; and appends a transformation record. It deliberately does not convert vertical datums. The source checksum is supplied by the caller and is not computed or verified by this reader.

The selected first source candidate is Copernicus DEM GLO-30 Public. The public AWS tile index contains `Copernicus_DSM_COG_10_N16_00_E108_00_DEM`, corresponding to the existing project geospatial compatibility-test area. The AWS Open Data copy is identified as the 2021 release and has limited global coverage; it is not the latest Copernicus Data Space release. Copernicus GLO-30 is a DSM, not bare-earth terrain. Its horizontal source CRS is WGS84/EPSG:4326 and its vertical datum is EGM2008/EPSG:3855. The reader preserves the vertical datum and does not silently interpret the DSM as DTM.

The source's attribution and adaptation notices are recorded in the geographic data sources document. No source raster has been added to the repository. The real tile bytes have not been downloaded in this execution environment; therefore the current tests use an in-memory synthetic GeoTIFF fixture with matching format characteristics. A real-data import, checksum and metadata verification remain outstanding.

The first integration merge commit, `49018fbe55ad731eb489961c0a22d52594a58264`, passed Python CI but exposed formatting in two earlier files during the full-branch formatting gate. The corrections were made forward on the task branch, without rewriting history. The final integration commit is `7c48dbd1c80ef8423424b792195454dd88ed3b95`, a genuine two-parent merge with parents `49018fbe55ad731eb489961c0a22d52594a58264` and `b94624fbca73829409221facfeb33ba5620267d7`.

**Exact final integration verification:**
- Python CI run `52505427265`: 1,436 tests passed, compileall passed, configured coverage targets 100.00% line and branch coverage.
- Python Code Quality run `52505427258`: Ruff lint and full-branch changed-file formatting passed.

The integrated V3.0.5 increment is verified and ready for continued work on the integration branch. No PR has been opened and `main` remains unchanged. The real Copernicus tile is still pending. The reader is an initial concrete adapter, not a complete source ingestion workflow: tile discovery, automated download, multi-tile mosaicking, quality-mask handling, checksum calculation/verification, vertical datum conversion and source-specific licence automation remain out of scope.


## 21. Storm spatial and temporal validation matrix — task-branch verified

A focused test module, `implementations/python/tests/test_storm_spatial_temporal_validation.py`, exercises directional storm tracks, radial rainfall reference points, intensity scaling, moving rainfall maxima, translated local profiles and zero-intensity forcing. The test increment checks deterministic software invariants only; it does not claim meteorological realism, terrain-dependent/orographic rainfall, calibration or forecast skill. No environmental equation or runtime process was changed.

At task code commit `5478c1928b27ebc984364ef22fda0eebe9ed763d`, Python CI run `52592438093` passed 1,495 tests, compileall and 100.00% configured line/branch coverage; Python Code Quality run `52592438011` passed Ruff lint and formatting. The one warning in Python CI was non-failing.

**Next validation gate:** exercise storm timing and spatial forcing in coupled rainfall/runoff/river/floodplain scenarios over additional controlled terrain and drainage geometries, with externally documented reference cases clearly distinguished from synthetic invariant tests.



## 22. Environmental hazard-family scope clarification — 30 December 2026

This section clarifies the relationship between the broad V3 environmental ambition, the scientific hazard review and the current implementation sequence. It does not promote every candidate hazard to an immediate V3 implementation commitment.

### 22.1 Storms and tropical cyclones

“Storm” is a broad category. Tropical cyclones are included within it, with regional names including typhoon and hurricane. The intended hazard family includes the possibility of distinct wind, rainfall, storm-surge and wave effects, with track, intensity, duration and spatial footprint represented as appropriate to the chosen modelling level.

The current SDS storm implementation is materially narrower: a deterministic moving storm centre and simplified radial rainfall forcing. It does not currently model a complete tropical cyclone, wind fields, storm surge, waves, or calibrated/orographic rainfall. Those capabilities must not be implied by the generic storm label.

### 22.2 V3 hazard-family coverage and staging

The V3 environmental workstream is intended to broaden beyond the initial storm-and-water vertical slice. The following scope distinctions apply:

- **Storms and tropical cyclones:** in the current implementation/validation line, but only simplified rainfall forcing exists today. A fuller tropical-cyclone representation is a later staged capability, not already implemented.
- **Floods and river/floodplain response:** part of the current V3 terrain/environment implementation line. Current mechanisms remain simplified and are not calibrated hydraulic flood prediction.
- **Drought:** explicitly identified as a candidate in the V3 broader environmental-event/process expansion. It requires persistent rainfall/soil-moisture deficits, duration and recovery semantics, rather than simply reversing a storm parameter.
- **Volcanic activity:** included in the V3 environmental-hazards scientific review as a priority hazard family for process specification. Eruption products must remain distinct (for example ash fall, lava, pyroclastic flows and lahars) because their footprints and terrain interactions differ. This review status is not evidence that these processes are implemented.
- **Earthquakes:** recognised here as a relevant geophysical hazard candidate for the wider V3 environmental event catalogue. The current implementation plan and hazard review do not establish an earthquake simulation implementation or a committed delivery increment.
- **Tsunamis:** included in the V3 hazard review as a distinct coastal hazard family. It requires source, propagation and coastal inundation treatment and must not be represented as an ordinary storm or flood parameter.

Accordingly, V3 schedules a broadening and scientific investigation of environmental processes and hazards, but it does **not** promise that every hazard family above will receive a complete physical model before V3 is complete. The implementation order, minimum process fidelity, validation evidence and release gates remain to be decided incrementally as the terrain/environment vertical slice is exercised.

### 22.3 Delivery principle

Prioritise reusable environmental foundations and coupled, testable process chains over a superficial checklist of hazard labels. Each hazard family should have an explicit description of its trigger/occurrence, spatial footprint, duration, intensity, physical pathway, terrain dependencies, cascading effects, uncertainty and validation evidence. Simplified or externally supplied footprints are acceptable candidates where their assumptions and provenance are explicit.

Settlements, social exposure and social response remain deferred until a substantially broader range of terrain and environmental events/processes has been implemented and exercised. The early non-developer UI should expose the distinction between implemented mechanisms, experimental mechanisms and planned/review-only hazard families.


## 23. Multi-scale environmental and social simulation capability — scientific direction

The environmental programme is not limited to a list of hazard labels. It must ultimately support the temporal and spatial scales on which environmental processes occur and the coupled consequences those processes can produce. This is a cross-version scientific direction; this section does not assert that every capability is scheduled for the current V3 release. The phrase “V7” in the discussion is retained as a possible longer-horizon programme label, not treated here as an approved release boundary.

### 23.1 Scale is a first-class modelling concern

The architecture should not impose one universal spatial cell size or one universal simulation time step. It should support explicit, process-appropriate resolutions and coupling between nested or overlapping domains. Candidate spatial scales include local terrain/catchments, regional landscapes and coastlines, continental atmospheric/ecological regions, and global climate/ocean forcing. Candidate temporal scales range from event dynamics over seconds/minutes/hours through weather and hydrological intervals, seasonal and annual variability, multi-year ecological recovery, generational demographic/social change, and millennial or longer environmental change.

These are scientific requirements to investigate, not a decision to implement a full global climate or tectonic solver. Each process must declare its state variables, units, spatial support, time basis, update cadence, coupling interval, aggregation/disaggregation method, boundary conditions and uncertainty.

### 23.2 Multi-rate and event-driven execution

Investigate a multi-rate architecture in which fast processes can run at finer resolution while slow processes advance on appropriate intervals or in response to events. The scheduler must preserve causal ordering and reproducibility across process boundaries. Coupling must define how sub-interval effects are accumulated, how slower processes receive them, and how discontinuities or threshold crossings trigger updates. A single coarse tick must not erase short-lived but consequential events; a single fine tick must not make millennial simulations computationally infeasible.

### 23.3 Coupled environmental and social causal chains

The longer-term capability should represent interactions among geological/geophysical, atmospheric, hydrological/oceanographic, ecological, resource and social-demographic processes. Environmental hazards and background variability can alter habitat, water, food and other resources; those changes can affect exposure, mobility, health, mortality, fertility, exchange, cooperation, conflict, group membership and institutional organisation. These effects must be modelled through explicit mechanisms and differentiated by population and place, not imposed as a direct disaster-to-collapse multiplier.

### 23.4 Tambora (1815)-scale benchmark

A Mount Tambora (1815) / Youngest Tambora (1815) Tuff scenario is adopted as a candidate architectural benchmark, not a current V3 delivery commitment. It should eventually test an eruption source and plume, ash/aerosol dispersal and deposition, climate forcing and regional heterogeneity, water/vegetation/ecological response, resource changes, human exposure and mobility, and multi-generational demographic/social consequences. The benchmark must support alternative forcing estimates and uncertainty ensembles. It must not assume a universal volcanic winter, a human population bottleneck, or inevitable collapse: published climate modelling and proxy/archaeological evidence remain contested and regionally uneven.

### 23.5 Staged delivery principle

Near-term V3 remains focused on a credible, testable terrain/environment vertical slice and a broader range of environmental processes and hazards. Multi-scale design constraints should inform its interfaces now, but full global-scale process models and palaeodemographic scenarios belong to later staged work. Settlements and social exposure remain deferred until broader terrain and environmental processes have been implemented and exercised; their eventual introduction should preserve the causal separation between hazard, physical impact, exposure, vulnerability, response and recovery.

## 24. Tambora 1815 benchmark clarification — 30 December 2026

The earlier Lake Toba example was a mistaken reference. The intended historical benchmark is the 1815 eruption of Mount Tambora. This correction does not narrow the general multi-scale design principles recorded in section 23: Tambora and a much older supereruption such as Toba raise related questions about nested spatial domains, multi-rate processes, long-lived environmental forcing and coupled social consequences, but Tambora is the selected recorded-history case for this discussion.

For V3, use Tambora as a staged reference scenario to test architectural requirements rather than as an immediate requirement for a full Earth-system or global climate model. The scenario should be decomposable into independently testable layers: volcanic event/source; stratospheric aerosol forcing and transport; regional climate response; hydrology and ecology; resource and agricultural effects; and historically grounded social consequences. Each layer needs its own temporal resolution, spatial domain, uncertainty representation, provenance and validation evidence, with explicit coupling intervals and causal ordering.

The historical record is unusually valuable but incomplete and uneven. Model experiments must not assume homogeneous global cooling, identical regional impacts, or a single inevitable social outcome. They should distinguish local destruction around the volcano from delayed and geographically distant effects, and use counterfactual/ensemble comparisons to separate volcanic forcing from internal climate variability and other background influences.

This benchmark does not change the current V3 implementation priority: continue the terrain/environment/scheduler vertical slice and broaden process coverage incrementally before adding settlement exposure and complex social consequence modelling.
