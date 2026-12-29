# V3 River–Floodplain Storage Exchange — Implementation Note 001

**Document ID:** V3-RIVER-FLOOD-001  
**Version:** 0.11  
**Date:** 29 December 2026  
**Status:** IMPLEMENTED PROTOTYPE; SEASONAL SOIL-WATER LOSS AND SPATIAL SOIL-PROPERTY EXTENSIONS INTEGRATED AND POST-MERGE VERIFIED  
**Integration branch:** `v3.0.4`

## 1. Purpose

Add the first explicit bridge from river-channel storage to floodplain inundation. The existing river modules already route surface runoff through D8 terrain drainage, attribute catchment runoff to reaches, route volumes through a directed reach network, retain reach storage and derive channel stage. They deliberately stop before calculating flood extent. This increment introduces channel bankfull partitioning and a conservative floodplain storage approximation.

## 2. Implemented mechanism

### Channel partition

For a trapezoidal channel with reach length (L), bottom width (b), side-slope ratio (z) (horizontal per vertical), and bankfull depth (y_b), bankfull storage is:

[
V_b=L(by_b+zy_b^2)
]

Reach storage is partitioned into:
- in-channel storage: (min(V,V_b));
- overbank volume: (max(0,V-V_b)).

The partition is volume-conserving. It does not infer a discharge law, bank failure, travel time or the timing of bank crossing.

### Floodplain equal-level storage

A user-defined set of floodplain cells is treated as one hydraulically connected storage area. For cell area (A), ground elevation (z_i), and common water-surface elevation (h), cell depth is:

[
d_i=max(0,h-z_i)
]

The water-surface elevation is solved from:

[
V=Asum_i d_i
]

Incoming water and drainage are explicit interval inputs. The state is retained as a depth raster between calls, so successive calls can represent flood growth and recession. The implementation checks the volume balance and preserves no-data outside the mapped floodplain cells.

## 3. Scheduler use

The `RiverFloodplainStepProcess` adapter in `implementations/python/src/river_floodplain_process.py` runs as a fixed-step recurring process at stage 30. It consumes explicit per-tick channel inflow, channel outflow and floodplain drainage volumes, and advances exactly once for each consecutive integer tick beginning at zero. It creates no second clock or scheduler. Process checkpoint export/import preserves the channel storage, floodplain depth raster, last tick, step count and last overbank volume.

The adapter is scheduler-integrated and tested, but its inflow schedule is still an explicit scenario input. It does not yet derive per-reach inflow directly from the existing rainfall/D8 catchment pipeline, nor does it publish floodplain state through the common observation/history/UI layer. Those are the next integration gaps.

## 4. Scientific limits

This is a bathtub-style storage approximation, not a hydraulic inundation model. It assumes the mapped cells are mutually connected and share a horizontal water surface. It does not model:
- flood-wave travel time, velocity or momentum;
- barriers, levees, culverts, local connectivity or wetting fronts;
- channel conveyance/rating curves or discharge generation;
- sediment transport, erosion or channel migration;
- infiltration, evaporation or groundwater exchange;
- spatially variable cell area or non-square grids.

The floodplain cell set and cell size are explicit scenario inputs. The mechanism is suitable for controlled software and sensitivity experiments, not prediction or calibrated hazard assessment. Settlement exposure and social consequences remain deferred.

## 5. Tests and acceptance

Tests cover bankfull storage, channel/floodplain volume partition, equal-level inundation, elevation-controlled wetting, storage persistence, explicit drainage, minimum-depth extent thresholds, no-data preservation, invalid inputs, fixed-step dispatch, consecutive-tick enforcement and checkpoint round trips. The task-branch Python CI passed 1,351 tests (run `52415881854`), and task-branch Ruff passed (run `52415881858`). Integration Python CI passed 1,351 tests (run `52416100199`). The first integration-wide Ruff run exposed a formatting difference in this module; the correction was committed forward on branch `v3.0.4-river-floodplain-format-fix`, whose Python CI (run `52416300599`) and Ruff (run `52416300624`) passed. The final integration Ruff run `52416534389` passed on merge commit `d6bfcc03afb6e3c4d270270faf6c967c6600e903`. These are engineering checks, not empirical hydrological validation.


## 8. Rainfall-to-river-to-floodplain scheduler coupling

The next increment connects the existing stage-20 environmental rainfall/runoff process to a stage-30 river/floodplain process. `RainfallRiverFloodplainStepProcess` consumes the environmental process's local runoff raster for the same integer tick and calls the existing D8 surface-runoff and river catchment accounting pipeline. Catchment inflow is therefore derived from the rainfall/runoff state and terrain routing rather than supplied as a precomputed per-reach inflow schedule.

The process supports multiple configured reaches and requires explicit per-reach outflow volumes and floodplain drainage volumes for each tick. It partitions each reach's bankfull exceedance into overbank volume, transfers that volume to the connected mapped floodplain cell set, and advances the existing elevation-based floodplain storage approximation. The built-in demonstration configures one short reach with zero outflow and zero drainage to isolate rainfall-driven accumulation; it does not claim to demonstrate a calibrated recession hydrograph.

The `river_floodplain` demo uses a synthetic valley fixture with deliberately lowered floodplain benches adjacent to the channel. Those elevations are deterministic integration-test inputs, not measured geography. The browser scenario selector exposes this built-in scenario. The common environment snapshot now includes `floodplain_water_depth` (metres) and `floodplain_inundation_extent` (0/1 dimensionless mask) rasters. Each tick's process-history observation records assigned and unassigned runoff volume, river and floodplain balance residuals, overbank volume, floodplain storage, maximum depth, inundated cell count and cell coordinates. Checkpoint export/import preserves river reach storage and floodplain depth; extent is deterministically derived from depth.

Implementation:
- `implementations/python/src/rainfall_river_floodplain_process.py`
- `implementations/python/src/geography_world.py` (`build_demo_river_floodplain_world`)
- `implementations/python/src/terrain_environment_simulation.py`
- `implementations/python/src/ui_observation_contracts.py`
- `implementations/python/src/ui_runtime_control.py`
- `implementations/python/src/ui_live_scenario.py`

Tests:
- `implementations/python/tests/test_terrain_environment_simulation.py`
- `implementations/python/tests/test_ui_runtime_control.py`

Engineering verification: task head `8a7e7967c58df3f8312fa6bb69feee0931f9def2`; Python CI `52438859093` passed **1,355 tests**, with 100.00% line and branch coverage; Ruff `52438853979` passed. Direct integration merge `240bb3cecac4df08534195c60c50587b6870dd5c` preserves first parent `8e240ba89d17ade8ad2ada8a62b68b2f550a5f3a` and second parent task head `8a7e7967c58df3f8312fa6bb69feee0931f9def2`. Integration Python CI `52439121662` passed 1,355 tests with 100.00% line and branch coverage; integration Ruff `52439121466` passed. PR #105 was associated with the direct merge because its head became an ancestor; the PR merge action was not used. No history was rewritten.

Scientific limits remain explicit: the model is a catchment-to-storage prototype, not a calibrated or predictive flood model. It does not calculate hydraulic water-surface profiles, velocity, wave travel time, dynamic channel discharge, infiltration into floodplain soils, barriers, sediment transport or channel migration. The demo's synthetic terrain and explicit zero outflow/drainage schedules are scenario assumptions, not empirical claims.


## 9. Multi-reach network and explicit recession forcing

The built-in river_floodplain scenario now exercises a three-reach directed network: north and south tributary reaches converge on a main reach. The same-tick local runoff raster is attributed through D8 catchments to the first declared reach encountered; upstream reach outflows enter the main reach once through the existing network accounting path.

The scenario's forcing schedule remains explicit rather than inferred. During the initial accumulation interval, reach outflows and floodplain drainage are zero. A short subsequent interval applies non-zero outflow at each reach and non-zero floodplain drainage; the schedule then returns to zero. This gives the demonstration a bounded recession exercise without introducing a discharge law or assuming that the schedule represents measured hydrology.

Per-tick process diagnostics now also include total channel storage, total reach outflow and the configured floodplain drainage volume. Integration tests check that the scenario exercises non-zero outflow and drainage, that floodplain storage declines during at least one post-peak interval, and that river and floodplain volume residuals remain within tolerance. Checkpoint continuation continues to compare uninterrupted and restored runs.

**Engineering verification:** task branch v3.0.4-river-floodplain-recession-network, head 9e1a33d3fdb51e5f4c7ed5ce8ff1454cc741cbd3. Python CI run 52459498804 passed; Python Code Quality/Ruff run 52459498800 passed. An earlier formatting check on the preceding task commit failed; the formatting was corrected forward and the final Ruff check passed. Integration into v3.0.4 remains pending. No PR merge or integration merge is claimed.

The scenario remains a software-level accounting/storage experiment. Its synthetic terrain, reach geometry and short forcing schedule are illustrative inputs, not empirical calibration or a predictive flood forecast.


### Integration verification update

The multi-reach/recession task branch's final corrected head was 32131a6b4d4656384c0eba11b39553b68a7551af. Task Python CI run 52460036083 and Python Code Quality/Ruff run 52460036059 both passed.

The first integration merge commit was e5a5a7f48b32586482f593f32c21e4384c9f4ffd (parents: prior integration 3adcd40be1808562a26dd641d85f0273876596cb and task head c8af0686dd51cb790ea801f597ddf1c764a27958). Integration Python CI 52459882637 passed. Integration Ruff 52459882624 identified two formatting-only lines in the test file; these were corrected forward in task commit 32131a6b4d4656384c0eba11b39553b68a7551af. The correction was integrated by a second genuine two-parent merge, 676004887964226306aa57f56832c00a745a7dc3 (parents: e5a5a7f48b32586482f593f32c21e4384c9f4ffd and 32131a6b4d4656384c0eba11b39553b68a7551af). Final integration Python CI 52460282961 and Ruff 52460282968 both passed.

PR #106 closed and is marked merged because the task head became an ancestor after the first direct merge; the PR merge action was not used. The formatting correction was made and merged forward after PR closure. No history was rewritten. H0 documentation workflow 52459882621 passed for the first integrated documentation tree; this versioned documentation follow-up requires its own H0 verification. Main remains unchanged.


H0 documentation/governance verification for the integrated record passed on commit 1bd1202250d00fca47c736bb1bcb7e5c154baec8 (workflow run 52460492587).

## 10. Deterministic reference cases and sensitivity coverage

A dedicated test module now exercises the current explicit-input river/floodplain accounting mechanisms across bounded reference cases:

- rainfall magnitude and spatial pattern on a simple monotonic terrain profile, checking runoff-volume attribution and whole-network balance;
- a two-tributary network converging on a main reach, checking separate tributary inputs, single-pass downstream transfer, explicit outflow and whole-network balance;
- channel-width sensitivity, checking the effect of bankfull storage capacity on overbank partitioning;
- explicit channel-outflow sensitivity, checking the corresponding change in reach storage and terminal export;
- floodplain-drainage sensitivity, checking monotonic reduction in retained storage while the floodplain volume balance closes.

The tests are in `implementations/python/tests/test_river_floodplain_reference_sensitivity.py`. They add reference and mechanism-sensitivity checks without changing the model equations, scenario forcing, runtime, or UI.

**Verification:** task branch `v3.0.4-river-floodplain-sensitivity-reference-tests`, final head `029b78ec21a19ed7b272669dc2a595899133655b`: Python CI run `52462441197` passed **1,366 tests**, with **100.00% line and branch coverage**; Ruff run `52462441260` passed. The integration merge is `7119af75123db41255df376fcad587f9ae46c9b8`, with first parent `b9d5c3fb6643f661ddfba570f758f8b57d11bf2b` and second parent task head `029b78ec21a19ed7b272669dc2a595899133655b`. Integration Python CI run `52462734406` passed **1,366 tests**, with **100.00% line and branch coverage**; integration Ruff run `52462734409` passed. The test run emitted one non-failing coverage warning that the pre-existing `social_dynamics` module had been imported but was not measured.

The first Ruff check on the initial task commit found formatting-only differences. These were corrected in a separate forward commit; the final task and integration Ruff checks passed. No history was rewritten. PR #107 was closed/marked merged after the task head became an ancestor through the direct merge; the PR merge action was not used. Main remains unchanged.

These are analytical/software reference cases, not observed catchment datasets or external hydrological validation. They do not establish calibration, predictive accuracy, hydraulic water-surface profiles, velocity, travel time, or a physically inferred discharge law. Further work should expand terrain and network shapes, rainfall timing/distribution, and reference datasets before quantitative claims are considered.


## 11. Soil-water storage, evapotranspiration and deep percolation

The existing environmental state already carries a spatial soil_moisture_mm raster and the rainfall update limits infiltration by remaining soil-storage capacity. This increment extends that existing store; it does not introduce a parallel soil model.

advance_water_step now accepts optional per-interval rasters for:
- evapotranspiration_demand (mm): potential water demand from the soil store for the interval;
- deep_percolation_demand (mm): requested transfer below the modelled soil store.

Actual evapotranspiration and actual deep percolation are each capped by the soil water available at their point in the update. The deterministic operator order is rainfall infiltration, surface overflow/runoff, actual evapotranspiration, then actual deep percolation. The per-cell balance is:

initial soil + initial surface + rainfall = final soil + final surface + runoff + actual evapotranspiration + actual deep percolation

The recurring environmental process can receive explicit tick-indexed forcing-raster schedules for both losses. Schedules are validated, have to cover every tick for which they are used, and are preserved through process checkpoint export/import. Per-tick observation diagnostics report total actual evapotranspiration and deep percolation.

**Scientific interpretation and limits:** these are explicit scenario forcing inputs, not a meteorological, vegetation or soil-physics calculation. The simulator does not yet derive evapotranspiration from temperature, radiation, humidity, wind or vegetation; does not derive percolation from soil hydraulic properties; and does not track the receiving groundwater store. Soil capacity and infiltration capacity remain scalar process parameters rather than spatial soil-property rasters. Soil moisture is stored as water depth (mm), not volumetric water content. This increment therefore enables antecedent wetting/drying and seasonal forcing experiments, but does not constitute a calibrated soil-moisture or groundwater model.

Tests were added to implementations/python/tests/test_environment_state.py for bounded ET/percolation, multi-interval wetting/drying and checkpoint restoration of forcing schedules. Task branch v3.0.4-soil-moisture-seasonal-water-balance, final code head 2d497a4198ac2d7ed3a0762011a7637c6e7dc982, passed Python CI run 52467363640: **1,369 tests passed**, with the workflow's configured coverage report at 100.00% line and branch coverage; Ruff run 52467363584 passed. It was integrated by PR #108 merge commit 137aad1dc0b24bf9f7d40c49ad41df1bbe766713. Post-integration Python CI 52473432817, Ruff 52473432785 and H0 52473432788 all passed. Earlier task failures were corrected forward; no history was rewritten.


## 12. Spatial soil capacity and infiltration properties — implementation

The next additive extension introduces optional per-cell rasters for soil-water storage capacity and infiltration capacity per model interval. Existing scalar process settings remain the fallback, preserving existing scenarios and callers. Raster values use millimetres per cell-local interval; no-data in a required property raster leaves that cell no-data in the water update. This is a spatial heterogeneity mechanism, not a soil classification, pedotransfer function or calibrated soil-hydraulic model. The implementation branch is `v3.0.4-spatial-soil-properties`. Task Python CI 52475546014 and Ruff 52475545958 passed; task H0 52475254691 passed. The first integration Ruff failure was caused by excess top-level blank-line spacing in the added test module. It was corrected forward in task commit 3f6cda7abab90412a79e7cd75e4fb17eeb1543cc and integrated with a second two-parent merge commit 62ecf041188749b937b9074b1c338c8c6af4f040. Integration Ruff 52475669413 passed. Integration Python CI 52475669493 passed **1,375 tests**, with **100.00% line and branch coverage**; one pre-existing `social_dynamics` module-not-measured coverage warning and one geospatial-version warning were non-failing. Initial integration H0 52475349072 passed; final documentation H0 52475916301 also passed on documentation commit d661ac5d39c42734c752efd92dcbef24ea1b68f0. No PR has been opened and `main` remains unchanged.
