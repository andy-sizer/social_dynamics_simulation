# V3 Python Test Inventory

**Inventory baseline:** V3.0.8 after merge of PR #141  
**Scope:** `implementations/python/tests/test_*.py`  
**Count:** 116 test modules  
**Method:** Repository tree and filename/module-purpose inspection. Categories below describe the dominant purpose, not an assertion that every test in a module has only one assurance level.

## 1. Executive findings

The suite is broad and contains substantial existing investment in contracts, deterministic runtime behaviour, environmental integration and scientific reference checks. The main weakness is not absence of tests; it is the lack of a visible architecture that explains assurance level, execution cost, external-data dependence and scientific meaning.

Observed characteristics:
- 116 test modules in one flat directory.
- Existing tests include unit-like checks, API and runtime contracts, property-based tests, component integrations, scenario tests, reference-data validation, UI tests and performance experiments.
- Some modules conditionally skip when optional dependencies are absent; others are tied to dedicated workflows or external data.
- The main Python CI currently runs most collected tests in one pytest invocation, excluding two scheduler adapter/experiment modules that are covered by a dedicated workflow.
- The main CI also enforces 100% line and branch coverage for a specific protected V2/shared-validation set. This is a scoped legacy safeguard, not a meaningful whole-project coverage measure.
- Ruff CI uses an explicit file allow-list. This creates a maintenance obligation when new modules are added.
- A number of scientific and benchmark workflows exist separately, but the suite does not yet provide a single documented map between test modules and those lanes.

No tests were moved or deleted during this inventory.

## 2. Inventory by domain

The following list is exhaustive for the 116 `test_*.py` modules at the stated baseline. Classification is based on dominant module purpose and should be refined as tests are marked and migrated.

### A. Core API, configuration, validation, state, history and reproducibility (15)

- `test_api_contracts.py`
- `test_core_v2_namespace_contracts.py`
- `test_frozen_baseline.py`
- `test_input_validation.py`
- `test_no_top_level_compatibility_modules.py`
- `test_observation_history.py`
- `test_run_history.py`
- `test_run_history_store.py`
- `test_run_rng.py`
- `test_time_contract.py`
- `test_v3_config.py`
- `test_v3_legacy_dependency_boundary.py`
- `test_v3_model_history.py`
- `test_v3_model_state_codec.py`
- `test_v3_model_state_continuity.py`

### B. Scheduler, execution engines, adapters and process composition (34)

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

### C. Geography, terrain and hydrology (22)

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
- `test_river_catchment_delineation.py`
- `test_river_channel_response.py`
- `test_river_floodplain_exchange.py`
- `test_river_floodplain_process.py`
- `test_river_floodplain_reference_sensitivity.py`
- `test_river_network_integration.py`
- `test_river_reach_network.py`
- `test_surface_runoff_routing.py`

### D. Environmental processes, hazards, storms and event integration (13)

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

### E. Observation adapters, source datasets and scientific comparison (12)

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
- `test_statistics.py`
- `test_targeted_interactions.py`

### F. Social dynamics and collective action (10)

- `test_collective_action_h0.py`
- `test_social_affiliation_experiments.py`
- `test_social_affiliation_scenarios.py`
- `test_social_group_diagnostics.py`
- `test_social_group_scenarios.py`
- `test_social_groups.py`
- `test_social_interaction_evidence.py`
- `test_social_observation_evidence.py`
- `test_social_relationship_episodes.py`
- `test_targeted_interactions.py`

### G. User interface and runtime-facing contracts (4)

- `test_render_terrain_explorer.py`
- `test_ui_observation_contracts.py`
- `test_ui_runtime_control.py`
- `test_ui_scenario_timeline.py`
- `test_ui_static_explorer.py`

## 3. Classification notes and corrections

The domain lists above intentionally describe dominant themes and may overlap where a module spans concerns. In particular, `test_targeted_interactions.py` concerns social interaction and should be counted in the social domain rather than the observation/scientific domain. The categories are therefore not mutually exclusive counts and must not be summed as though they were a partition.

The total authoritative count is the 116 modules found by the repository tree query. The list is intended as a navigation aid, not a substitute for examining individual test cases.

## 4. Cross-cutting observations and risks

### 4.1 Flat directory and mixed assurance

The flat directory is workable at the current scale but obscures which tests are fast PR gates, optional integrations, scientific validations or benchmarks. File names alone do not communicate those distinctions.

### 4.2 CI boundaries

The default Python CI invocation is broad and includes tests that may use optional packages or skip based on environment. Two scheduler experiment/adapter modules are excluded and handled by a dedicated workflow. This split should be made explicit in a future lane map, not removed without understanding the source-tree requirements.

### 4.3 Coverage

The current 100% line/branch threshold applies to a defined protected V2/shared-validation set. It should remain scoped unless and until meaningful coverage targets are defined for other components. Coverage is not a proxy for scientific validity or scenario completeness.

### 4.4 External data and scientific claims

Tests that download ERA5 or use IBTrACS/IMERG/HydroRIVERS references need explicit data availability, provenance, licensing, and offline/online execution classification. A network-dependent validation should never silently appear equivalent to an offline passing test.

### 4.5 Benchmarks

Scheduler and environmental benchmark modules should be treated as measurements, not ordinary correctness assertions. Benchmarks need workload metadata and comparable environments; unstable timing thresholds should not gate routine PRs.

### 4.6 Optional engines and dependencies

Adapters for Mesa, SimPy and Mason-like prototypes have different dependency and source-tree requirements. The test architecture must retain dedicated dependency-aware execution rather than assuming all optional adapters are available in the core environment.

## 5. Immediate priorities derived from inventory

1. Define and document assurance levels and pytest markers.
2. Map existing CI workflows to the assurance levels and execution lanes.
3. Identify the exact tests that need external data, credentials, optional dependencies or prototype source trees.
4. Add a deterministic scenario/fixture convention, building on the mixed-hazard scenario builder introduced in PR #141.
5. Pilot classification on scheduler, environmental, geography and UI areas.
6. Keep the existing flat structure during adoption; avoid a high-churn mass move.
7. Treat scientific validation and performance evidence as separate outputs from ordinary software CI.

## 6. Inventory maintenance

Update this document when test modules are added, removed, renamed or materially change purpose. Record the baseline ref/commit for each full inventory refresh. A future automation check may compare the tracked inventory with discovered test modules, but should not be introduced until the inventory format and ownership are stable.
