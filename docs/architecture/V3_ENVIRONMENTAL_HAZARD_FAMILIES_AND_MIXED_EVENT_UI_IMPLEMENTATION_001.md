# V3 Environmental Hazard Families and Mixed-Event UI — Implementation Plan 001

**Document ID:** V3-ENV-HAZ-FAMILIES-001  
**Version:** 0.1  
**Date:** 2 January 2027  
**Status:** Approved direction; implementation plan, not a claim of implemented capability  
**Integration target:** `v3.0.8`  
**Working branch:** `v3.0.8-development`

## 1. Purpose

Broaden the environmental event families supported by the simulator while developing the user interface and data workflows needed to author, import, combine, observe and investigate mixed-event scenarios. The UI is a substantive workstream, not cosmetic work deferred until after backend implementation.

The initial families are volcanic activity, drought, typhoons/tropical cyclones and twisters/tornadoes. Earthquakes and tsunamis remain in the wider hazard roadmap but are not silently added to this immediate implementation scope.

## 2. Delivery principles

1. Extend the existing environmental event runner and runtime; do not create a parallel scheduler, clock or environmental state owner.
2. Use a shared handler contract for validation, lifecycle, scheduling, spatial/temporal scope, process dependencies, observations, provenance, checkpoint/replay behaviour and declared limitations.
3. Support multiple events and mixed event types where their physical contracts permit. Define ordering and coupling explicitly; reject invalid or unsupported compositions rather than silently approximating them.
4. Distinguish event forcing, environmental process response and downstream social/ecological effects.
5. Keep deterministic execution, reproducibility, immutable run history and checkpoint lineage.
6. Do not prescribe universal high physical fidelity. Each handler may provide defensible effect-level, process-informed or detailed representations as justified by its intended use; all must expose assumptions and uncertainty.
7. Build UI and data-import workflows against representative mixed-event scenarios throughout implementation.

## 3. Initial hazard families

### 3.1 Typhoons / tropical cyclones

Represent a lifecycle and moving spatial footprint with time-varying track, intensity and wind field. Support rainfall, waves and coastal surge/inundation as distinct but composable forcing/process components where the underlying environmental runtime supports them. Preserve event identity, source data, units, time basis, interpolation and uncertainty. Couple rainfall to existing infiltration/runoff/river/floodplain processes; do not imply coastal or hydraulic validation without independent evidence.

### 3.2 Volcanic activity

Represent an eruption as a lifecycle with one or more spatially and temporally varying products: ashfall/deposition, lava, pyroclastic density currents and volcanic gas exposure. Treat these as distinct physical products with different footprints, transport/propagation assumptions, persistence and impact pathways. Allow rainfall remobilisation of deposited ash only through an explicit coupling with rainfall/runoff processes. Longer-term terrain, soil, water, climate and ecological consequences must be separately specified rather than bundled into generic damage.

### 3.3 Drought

Represent drought as a time-varying deficit and water-stress process, not simply a one-off event label. Distinguish meteorological precipitation deficit, soil-moisture/agricultural stress, hydrological water availability and ecological impacts. Specify accumulation windows, baseline/reference climate, spatial variability, persistence, thresholds, recovery and uncertainty. Avoid conflating a meteorological drought index with measured groundwater or river depletion.

### 3.4 Twisters / tornadoes

Represent formation/active lifecycle, track, time-varying intensity and a moving wind-damage footprint. Distinguish wind-field/footprint assumptions from exposure and vulnerability models. Effects on vegetation, buildings, infrastructure and settlements must be explicit downstream processes or effect estimates, not embedded untraceable damage constants.

## 4. Shared event-handler contract

Each handler must declare:
- stable handler and event type identifiers and semantic version;
- validated payload schema, units, coordinate reference requirements and time semantics;
- lifecycle states and valid transitions;
- spatial/temporal footprint and movement representation;
- forcing outputs and environmental process dependencies;
- compatibility and conflict rules for concurrent and sequential events;
- observation and diagnostic records;
- deterministic behaviour and random-number requirements, if any;
- checkpoint/restore and replay requirements;
- provenance for source datasets, transformations, parameters and model assumptions;
- uncertainty, calibration/validation status and known limitations.

The registry must fail closed for unknown handlers, malformed payloads and unsupported process compositions. Event plans must remain portable and serialisable.

## 5. UI and data workflows — first-class deliverables

The event-family work must be accompanied by UI design and implementation that supports:

- structured creation, editing, duplication and removal of events;
- event timelines showing lifecycle, overlap, dependencies and ordering;
- map-based spatial footprints, tracks, affected areas and terrain/settlement context;
- editing of event timing, intensity, parameters and spatial geometry with validation feedback;
- composition of multiple event families and visibility of unsupported combinations;
- importing suitable terrain/geographical, meteorological, hydrological, volcanic and other environmental datasets;
- inspection of coordinate systems, units, spatial/temporal resolution, coverage, missing values, quality flags and metadata before acceptance;
- explicit mapping/reprojection/resampling and unit conversion records rather than silent transformations;
- provenance, source licensing/attribution, uncertainty and limitations;
- live run observation, event/process history, diagnostics and replay navigation.

The existing JSON event-plan editor may remain as an advanced/testing interface, but it is not the complete intended scenario-authoring experience.

## 6. Demonstration scenarios and acceptance evidence

At minimum, build reproducible scenarios/tests for:
- typhoon lifecycle + spatial rainfall + river/floodplain response;
- typhoon + coastal surge/wave components, with coastal response kept distinct from river discharge validation;
- volcanic ash deposition followed by rainfall/runoff remobilisation;
- drought persistence, spatially variable water stress and recovery;
- moving tornado footprint intersecting terrain, vegetation and settlement exposure;
- at least one mixed-event scenario with concurrent and sequential events, visible and editable through the UI.

Tests must cover validation, deterministic ordering, overlap, process composition, checkpoint/restore, replay lineage, event provenance, malformed input rejection and clear UI feedback. Synthetic tests establish software behaviour, not empirical physical validity.

## 7. Sequencing

1. Inspect and reconcile the existing event runner, runtime UI, spatial world model, data import pipeline and test architecture.
2. Implement/refine the common event-handler contract and mixed-event composition rules.
3. Implement the initial hazard families in this dependency-led order, reusing existing storm/rainfall capabilities rather than duplicating them:
   1. **Typhoons / tropical cyclones:** extend the existing storm lifecycle and rainfall foundation first; add moving tracks and time-varying wind, then waves and coastal surge/inundation as distinct coupled components. This validates complex evolving-event composition against existing runtime capabilities.
   2. **Drought:** introduce persistent, cumulative water-stress processes, reference-climate baselines, accumulation windows and recovery. This tests long-duration state and cross-links between meteorology, soil moisture, hydrology and ecology.
   3. **Twisters / tornadoes:** add fast-moving, localised tracks and damage footprints, testing spatially varying intensity and the separation of hazard from exposure/vulnerability.
   4. **Volcanic activity:** add the most diverse multi-product hazard after the shared composition and spatial-footprint foundations have been exercised; ash, lava, pyroclastic flows and gases require distinct transport, persistence and coupling contracts.

   The shared handler contract is developed incrementally with the first typhoon extension, not as a prolonged isolated design phase. UI authoring, timeline/map presentation and data-import/inspection work proceed alongside the hazard implementations; they are not deferred until all four handlers exist.
4. Build structured UI editing and event timeline/map presentation in parallel with handlers.
5. Add dataset import/inspection/mapping workflows and provenance.
6. Demonstrate mixed-event scenarios and run focused plus full verification.
7. Revisit the detailed remaining storm backlog in issue #131 after the broader hazard-family work, except where an existing gap blocks the new families or UI.

## 8. Explicit non-goals and decision boundaries

- No claim that all four families are empirically validated.
- No universal requirement for detailed physical resolution.
- No automatic conversion of imported data into validated forcing.
- No silent replacement of original run history by replay or model switching.
- No implementation commitment for earthquakes or tsunamis in this immediate increment.
- No premature closure of the independent Haiyan, second-storm, observed-discharge or coastal-validation workstreams.
- No assertion that all UI/data-import items fit one release until the repository and runtime constraints have been inspected.

## 9. Relationship to other records

This plan is governed by:
- [Scientific Fidelity and Simulation Scale](../scientific/V3_SCIENTIFIC_FIDELITY_AND_SCALE_001.md)
- [Environmental Event Handler and Runner Implementation](../architecture/V3_ENVIRONMENTAL_EVENT_RUNNER_IMPLEMENTATION_001.md)
- [Environmental Hazards and Extreme Events Review](../scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md)
- [Environmental Event Dataset Catalogue](../scientific/V3_ENVIRONMENTAL_EVENT_DATASET_CATALOGUE_001.md)
- [Storm and Environmental Data Research](../scientific/V3_STORM_AND_ENVIRONMENTAL_DATA_RESEARCH_001.md)

The detailed outstanding storm items in issue #131 remain tracked but are not the immediate organising priority for this broader hazard-family increment.


## 10. Initial typhoon track-event increment — 2 January 2027

The existing storm package already contains immutable, agency-attributed tropical-cyclone observations/tracks, a v04r01 IBTrACS CSV reader, bounded great-circle interpolation and a small Haiyan excerpt fixture. These are input/data-contract capabilities; they do not by themselves drive the environmental event runner.

The current event-runner increment adds a `storm_track_update` event for an explicit position/motion fix in **model-grid cell coordinates**:

- `centre_row` and `centre_column`: storm centre in the current world grid's cell-index coordinate space;
- `velocity_rows_per_tick` and `velocity_columns_per_tick`: motion in grid cells per model tick;
- updates are valid only strictly between one storm start and one storm end, with at most one update per tick;
- updates change the spatial rainfall footprint from the specified tick and are recorded in run history with their coordinate-space declaration;
- checkpoint continuation restores which track-update events have already been recorded.

This event payload is deliberately **not** geographic latitude/longitude. IBTrACS observations remain in geographic degrees; a georeferenced-world/projection adapter must explicitly transform them into a world grid and record the CRS, transformation and interpolation/resampling choices before they can be used as forcing. No implicit coordinate mapping is permitted.

The current Haiyan fixture is a two-observation parser test excerpt, not a complete event track. The full Western Pacific IBTrACS CSV remains the first real-data acquisition target. Its 114,745,451-byte source file must be preserved as an immutable source snapshot outside ordinary Git if necessary; curated storm-specific derivatives and their source-to-derivative manifest can then be committed.


## 11. Implementation progress — 2 January 2027

This section records actual repository state; it does not imply completion of the full plan.

### 11.1 Structured environmental event authoring — implemented increment

The live scenario UI now provides a structured event builder for the currently registered handlers:

- storm lifecycle start, intensity change and end;
- storm track updates in model-grid cell coordinates;
- uniform rainfall pulses;
- spatial rainfall pulses on the selected demo-world grid.

The builder supports adding, editing and removing events, assigns unique event IDs by default, orders the displayed plan by tick while preserving same-tick insertion order, and serialises the plan to the runtime's existing portable JSON event-plan contract. The advanced JSON editor remains available for inspection and specialist editing. UI copy explicitly identifies current limitations: one storm lifecycle per run, grid-cell track coordinates rather than geographic coordinates, and exact demo-world spatial rainfall grid alignment.

This is an initial authoring workflow, not yet the complete scenario editor described in section 5. It does not yet provide geographic drawing/reprojection, import and metadata inspection, multiple independent storm tracks, arbitrary event duplication, or a dependency graph.

### 11.2 Runtime and backend state at this checkpoint

The existing event backend registers `storm_lifecycle`, `storm_track_update`, `rainfall_pulse` and `spatial_rainfall_pulse`. The storm lifecycle still enforces exactly one start and one end per run. Spatial rainfall pulses are validated against the demo-world raster dimensions and no-data mask. The track update payload uses explicit model-grid cell coordinates; it must not be populated directly with longitude/latitude.

The event-plan fingerprint and handler-version-sensitive backend fingerprint are already part of the event-runner implementation. Structured, human-readable handler-version maps in run manifests remain outstanding.

### 11.3 Verification

New UI tests assert the structured authoring controls, available handler fields, advanced JSON fallback and explicit disclosure of current lifecycle/coordinate limitations. GitHub Actions Python CI and Python quality workflows were triggered by the development-branch commits; their final results must be checked before PR readiness. No claim of a passing test suite is made in this progress entry.

### 11.4 Remaining UI work

1. Add a true event timeline with visible lifecycle spans, overlap, ordering and process dependencies.
2. Add map overlays for event tracks, spatial footprints, affected cells and event-specific layers.
3. Add safe duplication/copying and richer per-event parameter summaries.
4. Add imported-world and geographic-coordinate workflows, including explicit CRS selection/transformation and validation.
5. Add dataset import and preflight inspection for metadata, units, coverage, time resolution, missing data, quality flags and licensing.
6. Add runtime overlays and replay navigation that distinguish live state from historical snapshots.
7. Exercise the UI with mixed-event scenarios, checkpoint continuation and read-only replay.

### 11.5 Remaining backend work that affects the UI

The structured builder currently reflects backend capabilities rather than promising future handlers. The next implementation steps remain multiple independent storm lifecycles, explicit process composition/dependency ordering, structured provenance, imported-world spatial forcing, and then the additional initial hazard families in the dependency order in section 7. Coastal surge/wave processes and drought must retain distinct physical semantics and validation boundaries. Tornado and volcanic processes must expose their distinct spatial/temporal products and downstream effects rather than being represented as generic damage events.


### 11.6 Event timeline and spatial preview — implemented increment

The structured event authoring panel now also renders a tick-grouped event timeline. Events at the same tick are grouped together and shown in their preserved dispatch order. Planned storm-track update points are previewed on the terrain grid using the event's model-grid coordinates; the overlay is explicitly a plan preview, not an observed storm position or a geographic map projection. Editing the plan refreshes the preview.

This is an initial visual aid. It does not yet render continuous tracks between fixes, storm wind/rainfall footprints, affected-area polygons, coastal/volcanic footprints, or imported-world map layers.

### 11.7 Prescribed drought forcing — initial handler implemented

The event runner now registers `drought_lifecycle` with start, intensity-change and end transitions. Each active phase specifies:

- a precipitation multiplier constrained to [0, 1], applied to the current storm-rainfall field and concurrent rainfall pulses;
- a non-negative uniform evapotranspiration demand in mm per model tick, passed into the existing soil-water process.

The runner composes per-tick rainfall and evapotranspiration schedules, records drought transitions in event history, and preserves the forcing schedule through the existing process checkpoint state. The live UI exposes structured controls for start, intensity change and end, and the environmental diagnostics now show rainfall input alongside actual evapotranspiration.

This is deliberately an initial **prescribed meteorological drought-forcing scenario**. It is not a drought-index calculation, climate-normal baseline, observed drought reconstruction, groundwater depletion model, agricultural drought model or empirical validation. It currently permits one drought interval per run, with intensity changes inside that interval. Spatially variable drought, baseline climate selection, cumulative indices, hydrological/ecological drought and recovery dynamics remain outstanding.

Focused tests cover handler validation, start/intensity/end event history, precipitation reduction, actual soil-water evapotranspiration, checkpoint continuation without duplicate event history, and UI controls. Python CI run [53250562702](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53250562702) passed 1,775 tests with 100.00% line and branch coverage, including drought checkpoint continuation. Python Code Quality run [53250562757](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53250562757) passed. A later Python CI run [53250845672](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53250845672) also passed 1,775 tests with 100.00% line and branch coverage after adding explicit ET-demand diagnostics. The current branch-head workflows must still be checked before PR readiness is claimed.
## 12. Deferred decisions — not blockers for ongoing implementation

The following agreements can be made later and must be surfaced together at the end of the implementation increment unless an item becomes a genuine blocker:

1. **Drought reference forcing:** whether drought scenarios use a selected climate-normal baseline, observed precipitation anomalies, prescribed multipliers, or multiple selectable methods; and which drought indices and recovery dynamics are scientifically in scope.
2. **Multiple-storm composition:** how independent storm identities, tracks, intensities, rainfall fields and overlaps compose, including whether simultaneous storm precipitation is additive, capped or governed by a selected physical interaction model.
3. **Imported-world spatial reference:** which target CRS/grid defaults and supported file formats the scenario editor should expose, and how users confirm reprojection/resampling choices. No CRS or resampling choice should be silently assumed.
4. **Tornado process contract:** wind-field footprint, track and intensity semantics, exposure layers, and the physical meaning of damage or ecological effects.
5. **Volcanic process contract:** separation of eruption source, plume transport, ashfall deposition, lava/pyroclastic flows, gas exposure and their distinct spatial/time scales.
6. **Coastal process contract:** tide, wave, surge and nearshore inundation inputs, coupling boundaries and separate observational validation.
7. **Process composition model:** whether process dependencies are declarative graphs, named phases/stages, or a hybrid, and which causal constraints must be enforced by the runtime.
8. **Replay data contract:** the minimum state/snapshot data to retain for read-only historical replay and multi-resolution investigation, without implying that a replay is an empirical reconstruction.
9. **Structured run-manifest provenance:** the readable handler-version map and event-plan representation to persist alongside the existing stable digest.

These decisions are recorded rather than used to interrupt implementation. Where a provisional implementation is made, its assumptions and limitations must be explicit and reversible.
## 13. Implementation design notes for the next backend increments

### 13.1 Multiple independent storm instances

The current backend and `StormScenarioState` represent one storm lifecycle per run. Do not extend this by simply allowing a second start/end pair to mutate the same `StormState`.

Proposed structure:

- `StormInstancePlan`: stable `storm_id`, initial storm parameters, ordered lifecycle transitions and track fixes.
- `StormInstanceState`: the current `StormState`, active flag, current intensity, next event index and event trace for one storm.
- `StormCollectionState`: a stable-ID mapping of storm instances, with strict checkpoint validation and deterministic iteration order.
- `storm_lifecycle` and `storm_track_update` payloads carry an explicit `storm_id`. For backward compatibility, legacy single-storm plans without an ID are normalised to a documented default ID.
- Validate exactly one start and one end per storm ID, intensity/track changes strictly inside that storm's active interval, and unique track fixes per storm/tick. Different storms may overlap.
- A single environmental forcing process composes the per-storm rainfall fields for each tick and passes one canonical rainfall raster to the existing soil-water process. It must not register one competing simulation clock per storm.
- Event and process diagnostics retain per-storm identity and per-run aggregate rainfall summaries. Checkpoints preserve every storm's independent state and event cursor.
- The UI presents one timeline lane per storm, allows independent track editing, and overlays each storm's planned track without conflating model-grid coordinates with geographic coordinates.

The precipitation composition policy for overlapping storm fields remains a deferred scientific decision. The implementation must make it explicit and test additive, maximum-envelope or other approved policies rather than silently choosing a cap or interaction rule.

### 13.2 Explicit process composition

Introduce a process-composition contract above the existing recurring-process protocol:

- stable process-instance ID and process implementation/version;
- declared input/output state layers and units;
- required and optional dependencies;
- activation interval or event-driven activation rule;
- causal ordering constraints and a validated deterministic execution order;
- explicit checkpoint/export schema per process instance.

Build the active process graph at run creation, reject missing dependencies and cycles before creating the run, and derive execution order from domain constraints. Keep `SchedulerRuntime` as the only owner of time and dispatch. Event handlers request validated process-state transitions; they do not create an independent clock. Existing fixed-stage rainfall/river/floodplain coupling remains the reference case and must continue to satisfy its water-balance tests.

### 13.3 Imported-world and observational-data UI

The existing GeoTIFF reader already performs explicit horizontal CRS reprojection and resampling onto a caller-defined metric `GridSpec`, and the canonical `RasterLayer` can retain `GeographicSourceMetadata`. The UI import workflow should therefore be an adapter over that contract, not a second geography representation.

Preflight must display source checksum, CRS, bounds, resolution, dimensions, band, no-data metadata and units before import. The user must explicitly confirm target CRS, target cell size/resampling method, semantic/unit interpretation, vertical reference, source identity, licence and attribution. The imported layer must use the same `World`/`RasterLayer` representation as procedural terrain. Observational time series (ERA5, IMERG, IBTrACS and hydrological/coastal records) need separate temporal adapters; they must not be flattened into static terrain rasters.

### 13.4 Live state and replay

Keep three distinct concepts in the UI and data model: current live runtime state, immutable observations/history recorded during the run, and a replay cursor over retained historical frames. Replay navigation is read-only and cannot send runtime mutation commands. A detailed replay is a new investigation/re-execution only when its initial conditions, forcing, model versions and assumptions are explicitly defined; it is not automatically an accurate reconstruction of the historical event.

### 13.5 Verification strategy

Every mixed-event feature must have: handler payload/contract tests; event-before-process ordering tests; mixed and overlapping-event integration tests; conservation or domain-balance checks where applicable; checkpoint/restore continuation tests; UI authoring and map/timeline interaction tests; and explicit negative tests for unsupported combinations. Synthetic scenarios validate software behaviour only. Empirical validation requires independent observations and must be documented separately.
### 11.8 Advanced event-plan editing and verification

The advanced JSON editor now synchronises its parsed event plan back into the structured event list, timeline and planned storm-track map preview when the user leaves the editor. Invalid JSON is reported in the builder status without silently replacing the text. The embedded browser script was syntax-compiled successfully.

Python CI run [53250982030](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53250982030) passed **1,775 tests**, with **100.00% line and branch coverage**, on the advanced-editor synchronisation test increment. Python Code Quality run [53250982025](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53250982025) passed. An earlier CI run exposed an incorrect static assertion string in the new test; the assertion was corrected, and the subsequent full CI run passed.

### 11.9 Drought and vegetation response boundary — clarified 2 January 2027

The currently implemented `drought_lifecycle` is a prescribed forcing on the water-balance pathway. Its precipitation multiplier reduces the composed rainfall input, and its evapotranspiration-demand parameter is passed to the soil-water process. Diagnostics expose rainfall input, ET demand and actual ET.

**Vegetation response is not currently implemented by this drought handler or its associated process path.** In particular, the current increment does not calculate plant-available water by vegetation/rooting type, vegetation water stress, stomatal closure, reduced photosynthesis, phenological change, growth suppression, biomass loss, wilting, mortality or post-drought recovery. Soil-moisture change must not be reported as simulated vegetation impact.

Vegetation consequences require an explicit ecological response process coupled to relevant environmental state layers. A scientifically defensible next increment should distinguish at least:
- vegetation functional type/species or parameter class and rooting-depth/access-to-water assumptions;
- plant-available water and stress response, including threshold/response curves and time persistence;
- effects on transpiration/ET, photosynthesis or productivity, growth and biomass, with the selected level of model fidelity declared;
- delayed damage, mortality and recovery/resprouting where supported;
- spatial heterogeneity, season/phenology and uncertainty;
- checkpoint/replay state, diagnostics and provenance for ecological parameters.

The coupling must avoid double-counting evapotranspiration: atmospheric demand, actual soil-water-limited ET and vegetation transpiration are related quantities, not interchangeable independent losses. The current uniform ET demand remains a prescribed soil-water forcing and is not a vegetation physiology model. The vegetation response extension is outstanding work, not a claim that the above processes are already available.


## 14. Independent storm collection foundation — 2 January 2027

The `environment/storms/collection.py` module introduces a deterministic, pure planning/evaluation boundary for multiple independently identified storm instances. It provides:

- `StormInstancePlan`: one storm identity, initial `StormState`, lifecycle transitions and ordered model-grid track fixes;
- strict per-storm validation: exactly one start/end, positive active interval, intensity and track changes strictly inside that interval, and no duplicate same-tick fixes;
- `StormCollectionPlan`: unique storm identities, an exclusive horizon and an explicit overlap policy;
- `additive` and `maximum` cell-wise rainfall composition, with stable storm-ID iteration;
- per-storm peak-rainfall diagnostics and a canonical SHA-256 plan fingerprint that is independent of storm tuple ordering but sensitive to policy and input changes.

This is a tested planning/forcing foundation, **not yet end-to-end multi-storm support in the terrain event backend**. The current runtime-facing event adapter and its event-history/checkpoint wiring still use the legacy single-storm state contract. The next integration work must migrate that state and event provenance coherently, including checkpoint continuation and the live editor, before issue #131 can be marked complete. The two overlap policies are available as explicit choices; neither represents a physical storm-storm interaction model. Additive composition is the compatibility default in the collection plan, while maximum is an alternative envelope rule. No cap or interaction physics is implied.

The new tests cover independent active intervals and track changes, additive versus maximum overlap, storm-scoped intensity changes, lifecycle/track validation, no-data preservation and canonical plan fingerprints. Full Python CI and Code Quality are required on the consolidated increment before PR readiness is claimed.


## 15. Multi-storm runtime integration checkpoint — 2 January 2027

The independent storm-collection foundation described in section 14 has now been wired into the terrain environmental event path:

- `storm_lifecycle` and `storm_track_update` accept an explicit `storm_id`; events with the same ID contribute to one independent storm instance.
- Each storm start may specify its own initial model-grid centre, radius, peak rainfall, row/column velocity and initial intensity. Omitted values retain the documented demo defaults.
- Lifecycle and track validation is performed per storm. Each storm must have one start and one later end; intensity changes follow start and precede end (a same-tick intensity change is allowed only when ordered after start); track fixes are within that storm's active interval and unique per tick.
- The backend composes per-tick rainfall from all active storm instances using an explicit `additive` or `maximum` policy. The UI and local API expose the policy. Additive is the compatibility default; maximum is an alternative cell-wise envelope. Neither is a physical storm interaction model.
- Storm lifecycle and track observations preserve storm identity and event IDs. Lifecycle records are emitted by the backend in stable plan order rather than being duplicated by the primary-storm process wrapper.
- Checkpoint process state retains the storm-history recording mode and initial intensity needed to validate resumed lifecycle state. The event backend can reattach the original plan and avoid duplicate past lifecycle/track records.
- The structured scenario editor exposes storm identity and initial conditions, while retaining advanced JSON editing.

Focused tests now exercise separate initial conditions, independent lifecycle intervals, per-storm track updates, overlap policies, event-history order and multi-storm checkpoint continuation. The integrated code passed Python CI (1,824 tests; 100% line and branch coverage for the configured coverage set) and Python Code Quality on commit `fec3c69cd05b17d527fe47e956d0e41060437188`.

**Scientific boundary:** this remains a deterministic radial rainfall-forcing model in grid-cell coordinates. It does not model storm-storm meteorological interaction, atmospheric dynamics, wind-pressure fields, ocean response, or empirical storm validation. The two overlap policies are numerical forcing composition choices, not claims about real cyclone interaction. The storm model's initial parameters are prescribed scenario inputs, not inferred observations.


## 16. Recurring process composition foundation — 2 January 2027

The new `core/process_composition.py` provides a deterministic recurring-process DAG:

- stable process component IDs and explicit versions;
- declared dependencies, validated for missing IDs, duplicate/self-dependencies and cycles;
- deterministic topological order, with stage then component ID as the stable priority among ready components;
- half-open activation windows, with active dependencies required whenever a dependent process is active;
- a canonical SHA-256 plan fingerprint;
- `WindowedRecurringProcess`, which applies activation windows and validates dependency activation at each tick while preserving delegate state export/import.

The terrain application now builds its process list through this plan. The environmental water process is the foundational component; the river/floodplain coupling declares an explicit dependency on it. Both are wrapped with activation/checkpoint metadata. The process-composition fingerprint is included in normal terrain run source provenance and in environmental-event backend fingerprints; checkpoint restore validates the wrapper's plan identity.

This establishes the dependency/ordering/activation contract without introducing a second clock. `SchedulerRuntime` remains the sole clock owner. The current terrain process set is still small and fixed by scenario; general user-authored process registration and live graph mutation are not yet exposed in the UI. Those are separate follow-on capabilities.


## 17. Imported-world spatial forcing path — 2 January 2027

The environmental event backend now accepts a caller-supplied `World` and routes the composed storm/rainfall schedule through the existing `TerrainEnvironmentSimulation.create_world_run` path. It does not construct a second geography representation.

- The supplied world's dimensions, grid geometry, CRS, elevation values/no-data and feature identities contribute to a deterministic world fingerprint included in the event-run configuration fingerprint.
- If no initial `EnvironmentalState` is supplied, neutral temperature/soil-water/surface-water layers are constructed with the exact world no-data mask. A caller may instead supply a matching environmental state and process configuration.
- Spatial rainfall pulses must match the supplied world's exact row/column dimensions and no-data mask; the forcing is applied to that same grid.
- Optional caller-supplied river/floodplain topology uses the existing world-run coupling path; the process composition plan declares the dependency.
- Drought ET demand schedules are passed through the imported-world run path as well.

The caller remains responsible for using the existing geography importer/reprojection workflow to construct a suitable `World` and target `GridSpec`. The event backend does not silently reproject or resample incoming event grids, and the live UI does not yet provide a file-import wizard for external worlds. This is a programmatic integration path with focused exact-grid/no-data tests, not a claim that all external formats or observational adapters are complete.

## 18. Mixed-event benchmark harness — 2 January 2027

A repeatable benchmark workload and measurement harness has been added at
`implementations/python/benchmarks/benchmark_mixed_event_scenarios.py`.

The standard suite compares five controlled workloads on the river/floodplain runtime:

1. one-storm control;
2. two overlapping storms with additive rainfall composition;
3. the same two-storm plan with cell-wise maximum composition;
4. two storms plus a prescribed drought interval and an additional rainfall pulse, additive;
5. the same mixed plan with cell-wise maximum storm composition.

The workloads use fixed event plans, model ticks and initial parameters, including an independent moving track update for the second storm. Each workload is executed three times by default; the report uses median wall time and maximum traced Python allocation, and verifies that event/process counts and scientific diagnostics are repeatable. It also records accumulated rainfall cell-depth sums, actual evapotranspiration cell-depth sums and maximum absolute reported water-balance error. The JSON report includes the Python and platform identifiers, the portable event-plan fingerprint and the runtime configuration fingerprint (which distinguishes composition policies and handler/runtime configuration). Run it with:

```bash
PYTHONPATH=implementations/python/src python implementations/python/benchmarks/benchmark_mixed_event_scenarios.py
```

Interpretation boundaries:

- wall time and traced allocation are machine/runtime measurements; compare them only under documented equivalent environments;
- rainfall and evapotranspiration metrics are sums of per-cell depths, not catchment water volumes;
- additive versus maximum is a forcing-composition sensitivity experiment, not a physical model of storm-storm atmospheric interaction;
- the drought case tests prescribed rainfall reduction and soil-water ET demand, not vegetation response or empirical drought reconstruction;
- passing these benchmark checks establishes repeatable software behaviour and balance diagnostics, not empirical physical validity.

The benchmark suite is an initial foundation. It should grow to include larger grids, longer horizons, imported worlds, process-graph complexity, checkpoint/restart overhead, observation/history costs and controlled parameter sweeps. Performance reports should retain hardware, Python/runtime versions, workload fingerprints and repetition statistics before comparisons are interpreted.

## 19. Editable mixed-event example in the live UI — 2 January 2027

The live scenario authoring panel now includes a **Load mixed-event example** action. It loads an editable plan with events spanning ticks 0–13 containing:

- two separately identified storm lifecycles with different initial positions, motion and intensities;
- an overlapping prescribed drought interval with an intensity change;
- an additional rainfall pulse during the drought;
- separate storm termination and drought recovery/end transitions.

The example selects the river/floodplain scenario and additive storm-field composition explicitly. It populates the existing structured event list, timeline and advanced JSON editor; the user can inspect, edit, duplicate or remove events before creating a run. Loading the example does not create or start a run.

This provides a practical first interaction experiment: multiple moving rainfall sources, a prescribed precipitation reduction and additional rainfall are composed through the existing soil-water and river/floodplain process path. It does not represent meteorological interaction between storms, ecological drought impacts, or a calibrated physical forecast.

The event editor also offers four scenario templates: a single-storm control, two overlapping storms, two sequential storms, and the compound two-storm/drought/rainfall case. Templates load into the editable plan only; they do not create or start a run. This gives users a straightforward way to compare isolated, overlapping and sequential forcing before introducing the compound case. The UI and benchmark suite now share the same broad experimental pattern. The live UI now also provides a read-only comparison panel for two retained runs. It compares the latest recorded rainfall, runoff, actual evapotranspiration and water-balance diagnostics, displays B − A differences, and labels cell-depth sums explicitly as non-volumetric. The comparison is observational only and does not mutate or advance either run; it also avoids presenting diagnostic differences as causal attribution. Further UI work should expose process dependency/activation information without leaking runtime internals and provide richer replay/comparison views across retained runs. The next benchmark improvements should quantify scaling and parameter sensitivity across those same mixed scenarios.

## 20. Verification status for the mixed-event UI/benchmark increment — 2 January 2027

The mixed-event example, storm-identity timeline labels, plan-composition summary, read-only retained-run comparison panel, repeated benchmark script and focused tests are committed on branch `v3.0.13-mixed-events-ui`, based on `v3.0.12-development`. The branch is ahead of that base with no divergence or commits behind it.

The focused and full Python test suite has now been executed on the final branch head. GitHub Actions Python CI and Python Code Quality both pass on commit `3bb3679bba4e7f36187941f9aaaa6fa042c2f966`. The full Python test command reports **1,849 passed**; package build/distribution verification, editable installation, source/test compilation and the migrated V2.0.6 entry-point smoke test also pass. Ruff lint and formatting checks pass on the same commit. The benchmark regression tests are included in the passing suite; a separate performance report has not been generated as part of this verification.

## 21. Scenario interaction diagnostics and process-history inspection — 2 January 2027

The event editor now performs a client-side, non-authoritative preflight analysis of lifecycle composition. It reports closed storm and drought intervals, overlapping storm windows, storm–drought overlap, and additional rainfall pulses scheduled during drought. It flags likely authoring errors including repeated starts, unmatched ends, intensity changes outside an active lifecycle, track updates outside an active storm and unclosed lifecycles. These are review prompts rather than server-side validation; the event backend remains authoritative and rejects invalid plans.

The UI labels concurrent storm intervals as overlapping forcing windows, not atmospheric interaction. It explains that the current drought schedule applies a precipitation multiplier and prescribed evapotranspiration demand, not a coupled ecological/hydrological drought feedback model. It also surfaces the present one-drought-interval-per-run limitation before submission.

A process-activity summary now groups the currently loaded history window by process identity, showing observation counts and tick spans. It is explicitly labelled as observed activity, not a declaration of all available or enabled processes. Runtime process-history entries are now expandable. Each entry identifies the process and observation sequence and, where present, renders its structured diagnostic JSON in a bounded, readable disclosure panel. This makes it easier to inspect which process observations were recorded during a mixed run without exposing internal runtime objects or making process execution order claims beyond the recorded history.

These additions are UI-level inspection and preflight support. They do not alter the underlying process equations or introduce new physical coupling. The next substantive capability work should extend process composition and dependencies, make process activation/inputs/outputs observable in a user-oriented process graph, and add controlled multi-process experiments that can distinguish interaction effects from simple superposition.

## 22. Scenario templates and process observability follow-up — 2 January 2027

The live event editor now offers four one-click starting templates: single-storm control, overlapping storms, sequential storms, and the compound storm–drought–rainfall case. The sequential template moves the second storm's start, track update and end events after the first storm's end, enabling a controlled comparison against overlapping storms. All templates remain editable and require the user to create/start the run explicitly.

The process-history panel now groups observations by process identity and reports observation count and tick span for the loaded history window. Individual process records can be expanded to inspect their structured diagnostic payloads. The runtime view also exposes the selected scenario's declared process composition fingerprint, ordered components, dependency IDs, stage and activation windows. The UI displays this as a process-dependency list, alongside observed process activity; declared composition and observed execution are kept distinct. The UI also marks each component active or inactive at the current run tick, using the declared half-open activation window. The scenario preflight also flags a second drought interval, whether overlapping or sequential, because the current backend supports one prescribed drought interval per run.

The work remains confined to scenario composition, process observability, benchmark tooling and UI/quality coverage. The live scenario controls also expose D8 surface-runoff routing and boundary-outlet selection for the valley and spatial-soil scenarios. These controls are hidden for the river/floodplain scenario, whose channel/floodplain coupling is the alternative routing process; the runtime API validates incompatible combinations and boundary-outlet dependencies. No storm-parameter calibration or additional storm-data acquisition is part of this increment.


## 23. Mixed-event runtime and hydrology regression corrections — 3 January 2027

The mixed-event runtime defect fixes have been verified on branch `v3.0.13-mixed-events-ui` at commit `3bb3679bba4e7f36187941f9aaaa6fa042c2f966`.

- Event-backend due ticks are derived from the canonical event plan for rainfall pulses, spatial rainfall pulses, storm track updates, storm lifecycles and drought lifecycles. Recorded event IDs are checked across the event categories to preserve idempotency. The mixed-runtime regression now verifies that both storm and drought end transitions, track updates, intensity changes and rainfall pulses are present in the retained event history.
- The river/floodplain demonstration now uses a closed channel boundary and zero prescribed floodplain drainage. Fixed absolute withdrawals were not a valid discharge law: under drought-reduced inflow they could exceed the water actually available, causing a runtime balance failure. The correction does not clamp withdrawals or weaken the balance invariant. Tests now check the closed-boundary contract and nonnegative channel/floodplain storage; separately configured hydrology continues to exercise caller-supplied outflow/drainage schedules.
- The mixed-event API regression checks rainfall input and actual evapotranspiration across the run's water-process observations, rather than inspecting only the final process step after all storm rainfall has ended.
- The stale UI diagnostic assertion was aligned with the current event-plan JSON validation message.

Validation on the exact commit above: Python CI passed with 1,849 tests; package build, editable installation, compilation and V2.0.6 smoke test passed; Python Code Quality passed, including Ruff lint and formatting. No PR has been merged.