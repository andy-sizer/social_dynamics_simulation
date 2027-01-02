# V3 Python Test Inventory

**Inventory baseline:** V3.0.8 after merge of PR #146 (commit `e07e6ad4383230aee038a60e2c430f17b6a8cea9`)  
**Scope:** `implementations/python/tests/test_*.py`  
**Current count after legacy retirement:** 109 test modules  
**Classification:** One primary domain per module, based on filename and module-purpose inspection. This is a navigation inventory, not a claim that every test in a module has the same assurance level. The exact current tree was enumerated and reconciled with the category lists for this refresh.

## 1. Executive findings

The suite is broad and contains substantial investment in contracts, deterministic runtime behaviour, environmental integration and scientific reference checks. The main weakness is not absence of tests; it is the lack of a visible architecture explaining assurance level, execution cost, external-data dependence and scientific meaning.

Observed characteristics:

- The current 109-module inventory excludes seven V1/V2-specific modules retired by PR #146.
- The suite includes unit-like checks, API/runtime contracts, property-based tests, component integrations, scenario tests, scientific/reference comparisons, UI tests and performance experiments.
- Some modules conditionally skip when optional dependencies are absent; others are tied to dedicated workflows or external data.
- Main Python CI runs most collected tests in one pytest invocation, excluding `test_scheduler_experiment.py` and `test_scheduler_adapters.py`, which are handled by a dedicated workflow.
- Main CI reports coverage for the maintained V3 package; no V1/V2 coverage gate remains.
- Ruff CI uses an explicit file allow-list, creating a maintenance obligation when new modules are added.
- Scientific and benchmark workflows exist separately, but there is no single documented map from test modules to assurance levels and execution lanes.

This is a documentation-only inventory refresh. No tests were moved, deleted or modified by this change.

## 2. Inventory by primary domain

The lists below are the exact current 109-module partition at the baseline commit recorded above.

### A. Core contracts, configuration, state and reproducibility (11)

- `test_input_validation.py`
- `test_no_top_level_compatibility_modules.py`
- `test_observation_history.py`
- `test_run_history.py`
- `test_run_history_store.py`
- `test_run_rng.py`
- `test_time_contract.py`
- `test_v3_config.py`
- `test_v3_model_history.py`
- `test_v3_model_state_codec.py`
- `test_v3_model_state_continuity.py`

### B. Scheduling, engines and process execution (36)

- `test_benchmark_run_rng.py`
- `test_callback_registry.py`
- `test_checkpoint_scheduler_capabilities.py`
- `test_checkpointing.py`
- `test_engine_hybrid.py`
- `test_engine_hybrid_scheduler_adapter.py`
- `test_event_scheduler.py`
- `test_fixed_step_abm.py`
- `test_fixed_step_mesa_pair_semantics.py`
- `test_fixed_step_scheduler_adapter.py`
- `test_hybrid_abm.py`
- `test_hybrid_scheduler_pair_semantics.py`
- `test_mason_engine_event_pair_semantics.py`
- `test_mason_event_scheduler_adapter.py`
- `test_mason_fixed_step_event_pair_semantics.py`
- `test_mason_mesa_event_pair_semantics.py`
- `test_mesa_hybrid_scheduler_adapter.py`
- `test_portable_engine_hybrid.py`
- `test_portable_mason_scheduler.py`
- `test_process_composition.py`
- `test_process_des.py`
- `test_registry_event_adapters.py`
- `test_scheduler_adapters.py`
- `test_scheduler_comparison_benchmark.py`
- `test_scheduler_experiment.py`
- `test_scheduler_pair_runtime_contracts.py`
- `test_scheduler_registry_factory.py`
- `test_scheduler_runtime.py`
- `test_scheduler_runtime_history.py`
- `test_scheduler_scaling_benchmark.py`
- `test_scheduler_stress_benchmark.py`
- `test_scheduler_switch_compatibility.py`
- `test_scheduler_transfer.py`
- `test_scheduling_contracts.py`
- `test_simpy_logical_process_checkpoint.py`
- `test_simpy_process_scheduler_adapter.py`

### C. Geography, terrain and hydrology (23)

- `test_coastal_outlet_mask.py`
- `test_d8_hydrological_conditioning.py`
- `test_d8_network_comparison.py`
- `test_geographic_data_provenance.py`
- `test_geographic_geotiff_reader.py`
- `test_geographic_layer_import.py`
- `test_geography_world.py`
- `test_geospatial_compatibility_spike.py`
- `test_geotiff_world_runtime_integration.py`
- `test_hydrology_breaching.py`
- `test_hydrorivers_d8_validation.py`
- `test_hydrorivers_reference.py`
- `test_multi_terrain_hydrology_validation.py`
- `test_multi_terrain_river_floodplain_coupling.py`
- `test_real_terrain_hydrology_validation.py`
- `test_river_catchment_delineation.py`
- `test_river_channel_response.py`
- `test_river_floodplain_exchange.py`
- `test_river_floodplain_process.py`
- `test_river_floodplain_reference_sensitivity.py`
- `test_river_network_integration.py`
- `test_river_reach_network.py`
- `test_surface_runoff_routing.py`

### D. Environmental processes and hazard scenarios (15)

- `test_environment_event_runner.py`
- `test_environment_state.py`
- `test_environment_step_process.py`
- `test_environmental_hazard_event_handlers.py`
- `test_mixed_hazard_stress_scenario.py`
- `test_storm_collection.py`
- `test_storm_georeferencing.py`
- `test_storm_model.py`
- `test_storm_scheduler_events.py`
- `test_storm_shear.py`
- `test_storm_spatial_temporal_validation.py`
- `test_terrain_environment_event_backend.py`
- `test_terrain_environment_scenario_runner.py`
- `test_terrain_environment_simulation.py`
- `test_tropical_cyclone_track.py`

### E. Observation adapters and scientific data validation (10)

- `test_era5_download.py`
- `test_era5_multihour_run.py`
- `test_era5_netcdf_adapter.py`
- `test_era5_observation_adapter.py`
- `test_era5_precipitation.py`
- `test_haiyan_ibtracs_source_validation_script.py`
- `test_haiyan_imerg_remapping_script.py`
- `test_haiyan_model_imerg_comparison.py`
- `test_ibtracs.py`
- `test_imerg_observation_adapter.py`

### F. Social dynamics and collective action (9)

- `test_collective_action_h0.py`
- `test_social_affiliation_experiments.py`
- `test_social_affiliation_scenarios.py`
- `test_social_group_diagnostics.py`
- `test_social_group_scenarios.py`
- `test_social_groups.py`
- `test_social_interaction_evidence.py`
- `test_social_observation_evidence.py`
- `test_social_relationship_episodes.py`

### G. UI and presentation (5)

- `test_render_terrain_explorer.py`
- `test_ui_observation_contracts.py`
- `test_ui_runtime_control.py`
- `test_ui_scenario_timeline.py`
- `test_ui_static_explorer.py`

**Count check:** 11 + 36 + 23 + 15 + 10 + 9 + 5 = 109.

## 3. Cross-cutting observations and risks

### 3.1 Flat directory and mixed assurance

The flat directory is workable at the current scale but obscures which tests are fast PR gates, optional integrations, scientific validations or benchmarks. File names alone do not communicate those distinctions.

### 3.2 CI boundaries

The default Python CI invocation is broad and includes tests that may use optional packages or skip based on environment. Two scheduler experiment/adapter modules are excluded and handled by a dedicated workflow. This split should be made explicit in a future lane map, not removed without understanding the prototype source-tree requirements.

### 3.3 Coverage

Main Python CI reports line and branch coverage for the maintained `social_dynamics_simulation` package. The former V2-specific 100% coverage gate was removed by PR #146; coverage remains a software-maintenance signal, not a proxy for scientific validity or scenario completeness.

### 3.4 External data and scientific claims

ERA5, IBTrACS, IMERG and HydroRIVERS-related tests need explicit data availability, provenance, licensing and offline/online execution classification. A network-dependent validation should never silently appear equivalent to an offline passing test.

### 3.5 Benchmarks

Scheduler and environmental benchmark modules should be treated as measurements, not ordinary correctness assertions. Benchmarks need workload metadata and comparable environments; unstable timing thresholds should not gate routine PRs.

### 3.6 Optional engines and dependencies

Adapters for Mesa, SimPy and Mason-like prototypes have different dependency and source-tree requirements. The architecture must retain dependency-aware execution rather than assuming all optional adapters are available in the core environment.

## 4. Immediate priorities derived from inventory

1. Complete primary-domain inventory reconciliation after removals and additions; this refresh completes that task.
2. Continue applying assurance/execution markers incrementally where module behaviour has been inspected; marker registration alone is not classification.
3. Map optional-engine, external-data and scientific-reference tests to explicit execution paths before changing workflow selection.
4. Retain deterministic scenario/fixture conventions, including the mixed-hazard builder introduced in PR #141.
5. Keep the existing flat structure; avoid a high-churn mass move.
6. Keep scientific validation and performance evidence separate from ordinary software CI.

## 5. Inventory maintenance

Update this document when test modules are added, removed, renamed or materially change purpose. Record the baseline ref/commit for each full refresh. A future automation check may compare the tracked inventory with discovered test modules, but should not be introduced until the inventory format and ownership are stable.


## Current-tree reconciliation — 2 January 2027

The exact current tree contains 109 Python test modules, partitioned above by primary domain. The seven retired V1/V2-specific modules are absent; shared validation in `test_input_validation.py` and V3 configuration coverage in `test_v3_config.py` remain. The inventory was checked against the repository tree at `v3.0.8` commit `e07e6ad4383230aee038a60e2c430f17b6a8cea9`.

This is a filename/module-purpose classification, not an exhaustive per-test assurance map. Marker application and lane selection remain incremental; no marker-based selection or CI split is introduced by this inventory refresh.
