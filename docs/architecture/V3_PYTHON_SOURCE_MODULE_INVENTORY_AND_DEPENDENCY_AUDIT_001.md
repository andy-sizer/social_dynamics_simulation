# V3 Python Source Module Inventory and First-Pass Dependency Audit

**Document ID:** V3-PY-PKG-AUDIT-001  
**Version:** 0.6  
**Date:** 30 December 2026  
**Status:** Canonical-only package migration implemented; final stale-reference, coverage-preservation and packaging verification in progress  
**Baseline:** Branch `v3.0.7-python-package-architecture`, source baseline commit `31ede18e4de5eda9510b089f5aead705d658efb5`

## 1. Scope and method

A recursive Git tree inventory and first-pass inspection of direct Python imports was performed against the exact branch baseline above. Source modules were inspected individually for top-level `import` and `from ... import ...` statements. The inventory also inspected the Python implementation's tests, examples, benchmarks, requirements and relevant CI workflows.

The scan is a static first pass. It does not yet prove absence of dynamic imports, runtime-only dependencies, plugin registration effects, reflection-based loading, subprocess entry points or cycles formed through conditional/local imports. Those require targeted follow-up.

## 2. Inventory summary

| Area | Count / observation |
|---|---:|
| Flat Python source modules under `implementations/python/src/` | 77 |
| Python test modules under `implementations/python/tests/` | 91 |
| Python example scripts | 5 |
| Python benchmark scripts | 7 |
| Test fixtures | Present under `tests/fixtures/` |
| Existing source package root / `__init__.py` | Not present |
| Implementation-local packaging metadata (`pyproject.toml` / `setup.py`) | Not found |
| Dependency declarations | `requirements.txt`, `requirements-dev.txt` |
| Python CI import setup | `PYTHONPATH: src` in the main Python CI workflow |
| Ruff configuration | Workflow-maintained explicit file allow-list |

The source modules cover several distinct architectural areas, so the flat layout is no longer a useful expression of the implementation's responsibilities.

## 3. Provisional module destination inventory

Destinations below are proposals for the next design pass, not completed moves or irrevocable assignments. Cross-cutting modules and integration modules need explicit ownership decisions.

| Current module | Primary responsibility indicated by source | Provisional package destination |
|---|---|---|
| `callback_registry.py` | Callback identity and registration | `scheduling/adapters` or `scheduling/contracts` |
| `checkpointing.py` | Checkpoint envelopes and restore support | `core/history` or `core/persistence` |
| `coastal_outlet_mask.py` | Coastal outlet masks | `geography/hydrology` |
| `collective_action_h0.py` | Collective-action H0 model | `social/collective_action` |
| `d8_hydrological_conditioning.py` | D8 terrain conditioning | `geography/hydrology` |
| `d8_network_comparison.py` | D8 network comparison | `geography/hydrology/validation` |
| `engine_hybrid.py` | Hybrid event/continuous engine | `scheduling/engines` |
| `engine_hybrid_scheduler_adapter.py` | Engine scheduler adapter | `scheduling/adapters` |
| `environment_state.py` | Environmental state and layers | `environment/state` |
| `environment_step_process.py` | Environmental interval process | `environment/processes` |
| `event_scheduler.py` | Event scheduler | `scheduling/engines` |
| `fixed_step_abm.py` | Fixed-step agent-based scheduler | `scheduling/engines` |
| `fixed_step_mason_event_pump.py` | Fixed-step/MASON event integration | `scheduling/adapters` |
| `fixed_step_scheduler_adapter.py` | Fixed-step scheduler adapter | `scheduling/adapters` |
| `geographic_data_provenance.py` | Geographic source provenance | `data/provenance` |
| `geographic_geotiff_reader.py` | GeoTIFF ingestion | `geography/importers` |
| `geographic_layer_import.py` | Geographic layer import contract | `geography/importers` |
| `geography_world.py` | Grid, raster layers and world representation | `geography/spatial_layers` |
| `hybrid_abm.py` | Hybrid ABM scheduler | `scheduling/engines` |
| `hydrorivers_d8_validation.py` | HydroRIVERS/D8 comparison validation | `geography/hydrology/validation` |
| `hydrorivers_reference.py` | HydroRIVERS reference data adapter | `data/hydrorivers` |
| `input_validation.py` | General input validation | `core/validation` |
| `logical_process_des.py` | Logical-process discrete-event engine | `scheduling/engines` |
| `mason_event_scheduler_adapter.py` | MASON event scheduler adapter | `scheduling/adapters` |
| `mesa_hybrid_scheduler_adapter.py` | Mesa hybrid scheduler adapter | `scheduling/adapters` |
| `model_time.py` | Integer-tick time contract | `core/time` |
| `observation_history.py` | Typed observation history | `core/history` or `core/observability` |
| `portable_engine_hybrid.py` | Portable engine implementation | `scheduling/engines/portable` |
| `portable_hybrid_abm.py` | Portable hybrid ABM implementation | `scheduling/engines/portable` |
| `portable_mason_scheduler.py` | Portable MASON scheduler | `scheduling/engines/portable` |
| `portable_scheduler_contracts.py` | Portable scheduler contracts | `scheduling/contracts` |
| `process_des.py` | Discrete-event process environment | `scheduling/engines` |
| `rainfall_river_floodplain_process.py` | Coupled rainfall/runoff/river/floodplain process | `environment/water` or explicit coupling package |
| `real_terrain_hydrology_validation.py` | Multi-terrain hydrology validation | `geography/hydrology/validation` |
| `registry_event_adapters.py` | Registry-to-event adapters | `social/evidence` or `scheduling/adapters` (ownership to resolve) |
| `river_catchment_delineation.py` | River catchment delineation | `geography/rivers` |
| `river_channel_response.py` | River channel response | `geography/rivers` |
| `river_floodplain_exchange.py` | River/floodplain exchange | `geography/rivers` |
| `river_floodplain_process.py` | River/floodplain process | `geography/rivers` |
| `river_network_integration.py` | River network integration | `geography/rivers` |
| `river_reach_network.py` | River reach network | `geography/rivers` |
| `run_history.py` | Run history records | `core/history` |
| `run_history_store.py` | Run history persistence | `core/history` or `core/persistence` |
| `run_rng.py` | Reproducible run randomness | `core/randomness` |
| `scheduler_adapters.py` | Comparative scheduler adapter composition | `scheduling/adapters` |
| `scheduler_experiment.py` | Scheduler experiment definitions | `scheduling/experiments` |
| `scheduler_pair_translators.py` | Scheduler pair translation | `scheduling/adapters` |
| `scheduler_registry_factory.py` | Scheduler registry/factory | `scheduling/runtime` |
| `scheduler_runtime.py` | Runtime lifecycle, switching and execution | `scheduling/runtime` |
| `scheduler_switch_compatibility.py` | Scheduler switch compatibility | `scheduling/runtime` |
| `scheduler_transfer.py` | Scheduler state/history transfer | `scheduling/runtime` or `core/history` |
| `sensitivity_runner.py` | V2 sensitivity experiment runner | `legacy/v2/experiments` |
| `simpy_process_scheduler_adapter.py` | SimPy process scheduler adapter | `scheduling/adapters` |
| `social_affiliation_experiments.py` | Social affiliation experiments | `social/experiments` |
| `social_affiliation_scenarios.py` | Social affiliation scenarios | `social/scenarios` |
| `social_dynamics.py` | V2 social-dynamics model and CLI | `legacy/v2` |
| `social_group_diagnostics.py` | Group diagnostics | `social/groups/diagnostics` |
| `social_group_scenarios.py` | Group scenarios | `social/groups/scenarios` |
| `social_group_schedule_diagnostics.py` | Group schedule diagnostics | `social/groups/diagnostics` |
| `social_groups.py` | Group model | `social/groups` |
| `social_interaction_evidence.py` | Interaction evidence | `social/evidence` |
| `social_observation_evidence.py` | Observation evidence | `social/evidence` |
| `social_relationship_episodes.py` | Relationship episodes | `social/relationships` |
| `storm_model.py` | Storm state and forcing model | `environment/storms` |
| `storm_scheduler_events.py` | Storm lifecycle scheduler events | `environment/storms` or explicit scheduling integration |
| `surface_runoff_routing.py` | Surface runoff routing | `geography/hydrology` |
| `targeted_interactions.py` | V2 targeted-interaction experiment runner | `legacy/v2/experiments` |
| `terrain_environment_scenario_runner.py` | Terrain/environment scenario entry point | `experiments/scenarios` |
| `terrain_environment_simulation.py` | Terrain/environment runtime composition | `experiments/runtime` or application composition root |
| `ui_live_scenario.py` | Live scenario UI presentation | `ui` |
| `ui_observation_contracts.py` | UI observation/snapshot contracts | `ui` only if not shared; otherwise extract shared types to `core/observability` |
| `ui_runtime_control.py` | Local UI runtime controls | `ui/runtime` |
| `ui_scenario_timeline.py` | Scenario timeline presentation | `ui` |
| `ui_static_explorer.py` | Static terrain explorer | `ui` |
| `v3_config.py` | V3 configuration model | `core/configuration` |
| `v3_model_history.py` | V3 model history integration | `core/history` or model-level history |
| `v3_model_state_codec.py` | V3 model-state serialization | `core/history` or `core/persistence` |

## 4. First-pass dependency findings

The following direct project-module imports are visible in source and materially affect package design:

- `scheduler_runtime` imports `checkpointing`, `run_history`, `run_history_store`, `run_rng`, `scheduler_transfer` and `scheduler_switch_compatibility`. These should be treated as a coherent runtime/history dependency cluster, with lower-level contracts extracted only where justified.
- Scheduler adapters depend on their engine implementations, callback registry, model time and scheduler runtime. The package should distinguish engine implementations from integration adapters and avoid adapters becoming foundational dependencies.
- `scheduler_registry_factory` assembles the scheduler adapter family. It belongs at the composition/registry edge, not in a foundational core package.
- Geography modules form a comparatively coherent lower-level cluster: `geography_world` is used by terrain import, provenance, hydrology, river and environment modules; importers and reference adapters should depend on its canonical layer contracts.
- `rainfall_river_floodplain_process` composes environment-step, fixed-step process, geography, channel response, floodplain exchange, river network and reach network modules. It is a cross-domain coupling component; placing it wholly inside a narrow hydrology or weather package may obscure its role.
- `terrain_environment_simulation` is a composition root: it imports environmental state/process, scheduler adapter/runtime, geography, river/water processes, storm lifecycle, checkpointing and observation contracts. It should remain an explicit application/runtime orchestration layer rather than become a dependency of lower-level packages.
- `ui_runtime_control` depends on scheduler runtime and terrain/environment simulation. UI should remain above those layers and communicate through explicit observation/control contracts.
- `observation_history` imports `EventObservation` and `ProcessObservation` from `ui_observation_contracts`. Inspection confirms those are versioned event/process record contracts, while the same module also defines UI-oriented layer/world/raster descriptors, environment snapshots and selected-cell inspection payloads. Split the shared event/process record contracts into `core/observability` (or a similarly stable core package), and keep UI-specific snapshot/presentation contracts in `ui`; update observation history to depend on the core types.
- `environment_step_process`, `river_floodplain_process` and `rainfall_river_floodplain_process` import `StepContext` through `fixed_step_abm`. Inspection shows `fixed_step_abm.StepContext` is already only an alias for `SchedulerNeutralProcessContext`, which is defined in `portable_scheduler_contracts.py` and carries the integer `tick` and `step_index` contract (plus the legacy `time` alias). The domain processes therefore do not need the fixed-step engine; they need the scheduler-neutral process context. Move the canonical context contract to a lower-level `core/process_contracts` module and retain re-exports from the existing scheduler modules during compatibility migration. This is a concrete dependency inversion, not a new process abstraction invented for the reorganisation.
- `v3_model_history` imports both scheduler runtime and social model/evidence modules. Its ownership is cross-cutting and should be resolved from its semantics, not file naming.
- `registry_event_adapters` imports social group and relationship models. Its exact direction/ownership needs review before assigning it to a generic scheduling adapter package.
- V2 model/experiment modules (`social_dynamics.py`, `sensitivity_runner.py`, `targeted_interactions.py`) should not be blended into the V3 social-domain package. A clearly marked `legacy/v2` area is a better candidate, subject to frozen V2 import compatibility.

No claim of zero import cycles is made by this first pass. Dynamic imports, local imports, type-checking-only imports and import-time registration still need targeted analysis.

## 5. Tests, examples, benchmarks and compatibility surface

The test tree has 91 Python test modules and is currently predominantly flat. A direct-import scan of all 91 test files confirms they import source modules by existing top-level names. The test set spans V2 public API/frozen-baseline tests, scheduler/runtime/adapter contracts, geography/hydrology, environment/storm/river coupling, social models/evidence, configuration/history/state codecs and UI contracts. Representative high-coupling tests include `test_time_contract.py`, `test_scheduler_pair_runtime_contracts.py`, `test_terrain_environment_simulation.py`, `test_v3_model_history.py` and `test_v3_model_state_continuity.py`. Tests also cross package boundaries directly, so moving a source file requires updating all affected tests in the same migration increment. Test relocation must preserve the test's meaning and coverage; it must not be used to hide or weaken failures.

Examples and benchmarks also import flat module names. Examples include the live UI launcher and terrain explorer; benchmarks include V2 and V3 workloads. Their entry points and invocation instructions must be migrated and verified.

The main Python CI workflow currently sets `PYTHONPATH: src` and invokes pytest from `implementations/python`. It also has a V2-specific coverage command naming legacy modules and excludes two scheduler experiment test files for dedicated workflow handling. The package migration must replace this path setup with a deliberate editable-install or package import strategy and preserve the existing coverage intent.

The Python Code Quality workflow maintains a long explicit Ruff allow-list of source and test paths. Every moved file must be reflected in that list, or the workflow should be deliberately redesigned to lint the intended complete V3 scope. Do not let relocation accidentally remove lint coverage.

Dedicated workflows use explicit source/test paths. The H0 workflow, for example, names `collective_action_h0.py` and its test/benchmark paths. All such workflow path filters, commands and coverage targets must be audited as part of migration. A moved module must not silently stop triggering its required CI.

The current requirements files are dependency lists, not a complete installable package definition. Packaging metadata, package discovery, supported Python versions, optional geospatial dependencies and source distribution behaviour need an explicit decision before relying on `pip install -e .`. The implementation directory has no `pyproject.toml` or `setup.py` at the audited baseline. The root Python Code Quality workflow references a root `pyproject.toml` path, but that does not itself define an installable implementation package.

## 6. Architecture refinements recommended by the audit

1. Add an explicit `legacy/v2` package area to preserve the distinction between frozen V2 model/experiments and evolving V3 domains.
2. Add a small `core/observability` or equivalent shared-contract boundary if the observation-history/UI dependency confirms shared record types.
3. Consider a minimal `core/process_contracts` boundary if scheduler process protocols are currently leaking concrete engine dependencies into environment and river modules.
4. Keep application composition (terrain/environment simulation and scenario runner) distinct from domain packages.
5. Represent cross-domain water/river coupling explicitly rather than forcing it into a single narrow package.
6. Keep external reference-data adapters under `data`; keep simulation processes and physical state under `environment` / `geography`.
7. Preserve a single canonical public import surface. Any compatibility shims must be temporary, tested and have explicit removal conditions.

## 7. Next audit work before source moves

- Inspect all local and dynamic imports, including conditional imports and `importlib` use.
- Build and review a complete dependency graph, including tests, examples, benchmarks and workflow invocations.
- Identify externally used public APIs and the V2 frozen compatibility surface.
- Inspect module-level side effects, plugin registration and import-order assumptions.
- Resolve the observation-contract and fixed-step process-protocol boundary questions.
- Finalise package destinations and package initialisation policy.
- Decide and implement package metadata and installation strategy.
- Establish an exact baseline test/CI record for this branch before the first source move.

## 8. Dynamic loading and frozen V2 compatibility findings

A targeted inspection of dynamic loading and V2 entry points found two explicit path-based loads:

- `sensitivity_runner.py` loads the sibling `social_dynamics.py` using `importlib.util.spec_from_file_location` and `Path(__file__).with_name(...)`.
- `targeted_interactions.py` loads the sibling V2 model using `importlib.util.spec_from_file_location` and a path derived from its own directory. It also imports `sensitivity_runner` by its current top-level module name.

The V2 public API contract test imports `social_dynamics`, `sensitivity_runner` and `targeted_interactions` by those top-level names and checks public constructor/function signatures. The V2 baseline benchmark also imports `social_dynamics` and resolves its source path for checksum reporting. These are concrete compatibility surfaces, not incidental internal imports.

**Migration implication:** treat `social_dynamics.py`, `sensitivity_runner.py` and `targeted_interactions.py` as one V2 legacy unit. If their canonical implementation is moved under `legacy/v2`, update their internal path/import relationships as a coherent unit and retain tested top-level import facades for the existing V2 public names. The facades should delegate to one canonical implementation; they must not fork or duplicate V2 logic. Keep the V2 model source content and scientific behaviour unchanged, and preserve checksum semantics by hashing the canonical source file. The shared `input_validation.py` module requires separate ownership analysis because both legacy V2 and V3 code use it.

The import scan also identified `importlib` usage in the V2 experiment modules and in `sensitivity_runner`; the latter additionally uses `__import__("datetime")` for timestamp creation. No general plugin entry-point framework was identified in the inspected scheduler registry factory; it explicitly constructs and registers scheduler registrations. This targeted review does not establish that no other dynamic import or import-time side effect exists elsewhere.

## 9. Baseline verification evidence

The source baseline was exercised by GitHub Actions after the Python implementation guidance files were updated (the source tree itself was unchanged):

- Python CI run `52610561098`, commit `42716aeac2f91eb401b527aff3933b3858540c98`: 1,496 tests passed, one non-failing warning; configured line coverage 100.00% and branch coverage 100.00%; compile step passed.
- Python Code Quality run `52610561116`, same commit: Ruff lint and formatting checks passed.
- V3 Collective Action H0 run `52611876159`, commit `ad6dffa467d1812075d2145b83a0b4101281104c`: H0 API/property tests, Ruff checks, benchmark step and compile step passed (75 tests in the H0 test step).

These runs validate the pre-migration source state and the H0 workflow at the recorded commits. They do not validate any source relocation, because none has occurred.

## 10. Confirmed dependency-boundary refinements

Two initial concerns are now confirmed by direct type inspection:

1. **Scheduler-neutral process context:** `fixed_step_abm.StepContext` is only an alias to `SchedulerNeutralProcessContext` from `portable_scheduler_contracts`. Environmental and river processes need the neutral `tick`/`step_index` context, not the fixed-step scheduler. Move the canonical context type to `core/process_contracts`, then re-export it from legacy scheduler modules during migration.
2. **Shared observation records:** `EventObservation` and `ProcessObservation` are versioned event/process contracts used by observation history, but currently live beside UI snapshot and selected-cell presentation contracts. Move the shared records to `core/observability`; keep UI descriptors and snapshot payloads in `ui`.

These are the first concrete dependency-inversion targets for the migration. Their API and serialization compatibility must be tested before/after relocation.

## 11. Status

The 77-module source inventory, 91-test direct-import inventory, first-pass source dependency scan, targeted dynamic-loading/V2 public-import findings, two confirmed dependency-boundary refinements and baseline CI evidence are recorded. The destination mapping remains provisional; complete dynamic dependency and side-effect audit, broader public API audit, packaging decision and source migration remain pending. No production source files or tests were moved or changed by this audit.


## 12. First source migration increment — 30 December 2026

The first bounded source migration has now been implemented on `v3.0.7-python-package-architecture`:

- Added the package root `social_dynamics_simulation` and `core` package foundations.
- Added `social_dynamics_simulation.core.process_contracts` as the canonical owner of `SchedulerNeutralProcessContext` and `SchedulerNeutralRecurringProcess`.
- Changed `portable_scheduler_contracts` to re-export those exact canonical types, preserving existing imports and identity. `fixed_step_abm.StepContext` continues to resolve through its existing import path.
- Added `test_core_process_contracts.py` for canonical/legacy type identity, integer tick semantics, legacy `time` compatibility, conflicting values and invalid values.
- Added the new source and test files to the explicit Ruff allow-list and expanded the formatting pathspec to include nested source packages.

Commits in this increment include `53ad1f5465a0b5e35ee4dd044583ef88c6c1c8a3`, `12225c5af5f07559edbebaaf4918e91d97269de6`, `9ea9d39842f65c852dbeda25dbdbec79e86ed7da`, `f859c610349837bd495944ffd0c4c14dcd391a92`, `0cfc03e3a76235723b60b56cd8fd55eaabab5ad7`, `099ca17391344b0e3514331d95849c7780263e31`, `00040b2e7ae8e15481d465eedb1e5d72a97e48e9` and `e84d08a6b2d650eec5edb082f4b7bfc8b539f3e8`.

This is a source change, unlike the earlier documentation-only audit. Automated workflow results for this increment have not yet been returned by GitHub Actions; no passing result is claimed. The next verification step is to obtain CI and Code Quality evidence, correct any failures, then proceed to the shared observation-contract extraction.

## 13. Audit status

The initial dependency inversion has been implemented with a compatibility re-export. The broader dynamic-import, import-time side-effect, full dependency graph, public API, workflow/path, packaging metadata and remaining module-destination audit is still in progress. The package foundation is not yet a completed distributable installation: no implementation-local packaging metadata or editable-install workflow has been introduced.


## 14. Core package foundation and contract extractions — 30 December 2026

The package root and `core` package now exist under `implementations/python/src/social_dynamics_simulation/`. The canonical process contracts are in `core/process_contracts.py`; the shared event/process observation records and JSON payload helpers are in `core/observability.py`.

Compatibility is preserved through `portable_scheduler_contracts` and `ui_observation_contracts`. `fixed_step_abm.StepContext` remains available as an alias, while `fixed_step_abm`, `environment_step_process`, `river_floodplain_process` and `rainfall_river_floodplain_process` now depend directly on the core context type. `observation_history` now depends directly on core observation records. Dedicated tests verify canonical/legacy identity, tick/time semantics and observation-history JSON round trips.

The current tree contains 77 remaining flat source modules, four package Python files and 93 test modules. The root Ruff configuration remains in place; the explicit workflow allow-list and nested-source formatting pathspec have been extended. Transitional mixed-import files carry narrow `I001` suppressions where the legacy/canonical import boundary is intentional.

Python CI run `52615060396` on commit `94962f8e020112972d5d991e8098a27172f87f4d` passed 1,508 tests, compileall and 100.00% configured line/branch coverage (one non-failing warning). Python Code Quality run `52615060434` passed Ruff lint and formatting on the same commit. These results verify the two contract extractions and compatibility changes at that SHA. Subsequent direct-import cleanup of the environmental process context is being verified separately on the newer branch head.

## 15. Targeted dynamic-loading and side-effect review

Repository searches identified active path-based V2 model loading in `sensitivity_runner.py` and `targeted_interactions.py`; historical-source V2.0.1 runners contain their own path-based loaders and are archival rather than current package modules. The current V2 sensitivity runner also uses `__import__("datetime")` for timestamp creation. Existing tests use `importlib`/`__import__` for isolated baseline loading and JSON test helpers.

`sys.path` manipulation is present in benchmark scripts and several inline geospatial workflow scripts; benchmark and workflow entry points therefore need coordinated updates when source imports and installation strategy change. Searches found no `importlib.import_module`, Python entry-point discovery, `atexit` registration or signal-handler registration in the reviewed active implementation. Inspection of `scheduler_registry_factory`, `callback_registry` and `storm_scheduler_events` found registration performed through explicit factory/runtime calls rather than a module-global scheduler registry. This is targeted search/inspection evidence, not proof that every possible import-time side effect is absent.

## 16. Remaining audit and packaging work

The complete source dependency graph and all public import surfaces still need a final pass, including tests, examples, benchmarks and dedicated workflows. The V2 public facade strategy and `input_validation.py` ownership remain to be resolved before the V2 migration unit moves. Packaging metadata is not yet present under `implementations/python`; the root `pyproject.toml` remains tooling configuration only. The implementation-local packaging decision must account for Python 3.12–3.14 support, 3.15 experimental status, the V2/V3 dependency set and optional geospatial dependencies before an editable-install workflow is introduced.


## 17. Package migration and updated inventory — 30 December 2026

The canonical package tree now contains 77 non-initialiser Python modules and 33 package initialisers. The original 77 flat source-module paths remain as compatibility facades/re-exports (including the shared validation API and composite portable-scheduler compatibility exports). There are 112 Python test modules, four example scripts and eight benchmark scripts.

The package migration has established canonical owners for core contracts/configuration/validation/history/persistence/randomness/time; scheduler runtime, engines, adapters and translators; geography, terrain importers, hydrology and rivers; environmental state, storms, water and floodplain processes; social group/relationship/evidence/affiliation/collective-action domains; application composition and model-state/history adapters; experiments, data and UI. Frozen V2.0.4 modules are grouped under `legacy/v2`, with top-level facades preserving public imports and CLI entry points.

All examples and scheduler/collective-action benchmarks now use canonical package imports where they exercise V3 package functionality. The V2 baseline benchmark explicitly uses the canonical frozen model source for its source checksum. Dedicated workflow path filters and the Ruff explicit file allow-list have been extended for nested package paths. Compatibility identity tests have been added for migrated modules and V2 facades.

Most module moves use separate rename and facade commits. Three coupled water-process modules were copied into their canonical package paths while the old paths were replaced with facades in the same tree commit; their rename-detection history is therefore not equivalent to the other moves. This is an acknowledged historical deviation and will not be hidden or rewritten.

The latest source candidate before this documentation update was `3afe85f387476c0677e3049ddecfa271b7fb8ac3`. Python Code Quality passed on that SHA and Python CI was still in progress on it. The scheduler comparative benchmark workflow passed on `e9f9d420a249b9d0b73ed46614de5ca78b1f7302`; the V3 Python Prototype workflow had passed on an earlier candidate. No single-SHA full-verification claim is made. No single-SHA full-verification claim is made. Implementation-local packaging metadata and editable-install verification remain open; the root `pyproject.toml` is still tooling configuration, not package metadata.


## 18. Verification and dependency classification follow-up — 30 December 2026

The latest package source candidate `331c3485cd8fcf1c0913b87431d4c5a51ef7e8fc` passed Python CI run `52672149232` (1,568 tests, 100.00% configured line and branch coverage, compileall; one non-failing warning) and Python Code Quality run `52672149230` (Ruff lint and formatting). Both workflows passed on the same source SHA.

The requirements files still combine runtime, geospatial and development/test dependencies. Do not copy this combined list directly into mandatory project dependencies. Before adding implementation-local package metadata, classify third-party imports by canonical module and execution path, distinguish core runtime requirements from optional analysis/visualisation and geospatial extras, and move pytest/pytest-cov/Hypothesis/Ruff into development/test tooling. GeoPandas, pyogrio, pyproj, rasterio and Shapely remain subject to the separately deferred geospatial licensing review; optional packaging may be prepared without claiming that review complete.

The root `pyproject.toml` remains tooling configuration. Editable-install packaging is still outstanding pending this dependency classification and entry-point audit. Preserve Python 3.12–3.14 support, Python 3.13 as the primary CI target and Python 3.15 as experimental.


## 19. Third-party dependency classification and initial packaging metadata — 30 December 2026

A targeted import review of the canonical V3 core, scheduling, environment, social and application modules found no direct third-party runtime imports in the inspected files; these layers use standard-library facilities and SDS-owned contracts. The main direct third-party import clusters confirmed are:

- Frozen V2 model and experiment modules: NumPy, pandas, Matplotlib and SciPy.
- Canonical GeoTIFF importer: NumPy and Rasterio.
- Geospatial compatibility validation: NumPy, Rasterio, Shapely, pyproj, Pyogrio and GeoPandas. GeoPandas is used for the validation convenience API and is not required by the canonical V3 runtime.
- Test and quality tooling: pytest, pytest-cov, Hypothesis and Ruff.

This is a targeted classification of the inspected modules and compatibility tests, not a claim that every dynamic or optional import in the repository has been exhaustively enumerated. The existing `requirements.txt` remains the full environment manifest for the current complete CI suite; it should not be copied wholesale into mandatory package dependencies.

Initial implementation-local metadata is now present in `implementations/python/pyproject.toml`. The base package declares no mandatory third-party dependencies; optional groups separate V2 analysis, GeoTIFF import, geospatial compatibility validation and development tooling. All 77 top-level compatibility facade modules are explicitly included alongside the canonical package because application composition still imports some of those names. The wheel and source distribution build/install smoke test has been added to Python CI. That CI result is pending on the packaging candidate; no successful build/install claim is made yet.

The metadata currently uses unpinned dependency names. This is an initial packaging structure, not the final resolved environment. Before release, test the declared extras on Python 3.12, 3.13 and 3.14, select compatible version ranges and a reproducible resolved CI/release environment, and complete the deferred native/transitive geospatial licence review. Python 3.15 remains experimental and is excluded from the declared official package range.


## 20. V3/V2 dependency boundary guard — 30 December 2026

V3 independence from the frozen V2 implementation is a mandatory architecture invariant. Canonical V3 source must not import `social_dynamics_simulation.legacy.v2` or its three implementation modules (`social_dynamics`, `sensitivity_runner`, `targeted_interactions`). The explicit V2 namespace remains available only for V2 compatibility and optional V2 execution.

The targeted cleanup replaced V3-to-V3 imports through top-level compatibility facades with direct canonical imports in the V3 application composition, model-history composition, storm scheduler event integration, scheduler adapters and scheduler runtime. This removes unnecessary reliance on legacy import aliases without deleting or breaking the aliases for existing users.

A new AST-based regression test, `tests/test_v3_legacy_dependency_boundary.py`, checks all canonical package Python sources outside the V2 subtree for direct imports and literal dynamic imports of the prohibited V2 modules. The test is designed to run as part of the existing complete Python suite. CI and Code Quality are pending on the latest source candidate; until they pass, this is an implemented guard awaiting verification, not a verified release gate. Static import checks do not alone prove absence of all indirect behavioural coupling, so runtime integration and entry-point review remain part of the audit.


## 21. V3/V2 dependency boundary — exact-SHA verification — 30 December 2026

The package-level import boundary and distribution checks passed on branch head candidate `dbfa18afa299f4f56744aaff67e19efba826cc4f`:

- Python CI `52674742630`: 1,570 tests passed; 100.00% configured line and branch coverage; compileall passed; wheel and sdist built; installed-wheel smoke tests passed for canonical package and compatibility imports.
- Python Code Quality `52674742641`: Ruff lint and formatting passed.

The boundary test scans canonical package sources outside `social_dynamics_simulation/legacy/v2`, rejects imports of the legacy namespace and historical V2 module roots, and detects relative imports and literal dynamic import calls (including recognised aliases). V2 source remains isolated under the explicit `legacy/v2` package. Canonical V3 modules changed in this branch now import V3-owned canonical package modules directly rather than using historical top-level compatibility facades.

The evidence supports the following scoped conclusion: no prohibited V2 import edge was found in the scanned canonical V3 source, and the package's CI test/import checks pass with this guard active. It does not establish absence of every possible indirect behavioural dependency (for example dynamically assembled import names, subprocesses, plugin/entry-point loading or data/API coupling). Those remain audit considerations. Python 3.13 is the tested CI target for this candidate; the full optional-dependency matrix for 3.12–3.14 and the deferred geospatial licensing audit are not complete. Do not describe those remaining items as verified.

The implementation branch is review-ready; no PR has yet been opened or merged at the time of this documentation update. Git history is preserved.


## 22. Canonical-only cleanup reconciliation — 30 December 2026

Earlier sections in this inventory document the migration baseline and intermediate compatibility strategy. Their references to retained top-level facades, top-level V2 compatibility imports, and a wheel containing 77 `py-modules` are historical snapshots and are superseded by the canonical-only decision in V3-PY-PKG-001 section 25 and the current implementation state. They must not be read as current requirements.

A recursive tree inspection of branch head `3e0c9d694490c53b05573457ca633e6dd501e96b` found 110 Python source files under `implementations/python/src`, no top-level Python modules in that source root, and 95 Python test modules. The Ruff explicit target list contained no missing paths, but had eight duplicates and omitted the newly added negative compatibility-import test. Those configuration defects have since been corrected by an additive commit. The correction has not yet been validated by a successful Ruff run.

This reconciliation does not close the broader audit. Remaining work is to scan all repository-owned text/code/configuration for stale top-level imports and obsolete packaging claims; review each removed facade-identity test against canonical behavioural coverage; inspect all dedicated workflows and executable scripts; and verify actual wheel/sdist contents and installed behaviour. No full verification claim is made until the relevant checks pass on one exact final commit.


### 22.1 Dedicated workflow and distribution audit — 30 December 2026

All 27 GitHub Actions workflow YAML files were inspected. Stale source paths and embedded imports from the removed flat namespace were found in geography/hydrology validation workflows, scheduler prototype workflows, social-model workflows and the V2.0.6 study workflow. They have been migrated to canonical package paths. A second pass found no remaining missing literal source paths in workflow YAML and no remaining embedded Python import statements using the removed top-level module names.

Python CI now checks the built wheel and source distribution for the absence of top-level Python modules and the presence of the canonical package. These archive assertions are newly implemented and remain unverified until the current-head CI run completes successfully.

The repository's recursive tree currently contains 110 Python source files under `implementations/python/src`, zero top-level source modules, and 95 test modules. The comparison with `v3.0.7` reports 77 source renames, 41 additions and 126 modifications, with no net deleted files. The remaining audit must cover non-workflow documentation and executable references, and map the removed facade-only intermediate tests against canonical behavioural coverage. Full exact-head verification remains outstanding.


## 4. Follow-up audit correction — 30 December 2026

The later canonical-only migration review found additional stale workflow command targets that were not exposed by checking path filters alone. Focused CI workflows for social interaction evidence, observation evidence, relationship episodes, affiliation experiments/scenarios, collective-action H0 and group modelling were updated so coverage and compile checks target canonical package module paths. The scheduler transfer test and fixed-step MASON event-pump imports were also corrected. The Python quality allow-list includes the canonical-only import guard and the scheduler transfer test; this test was separately corrected to import canonical `RunHistory` and transfer types. These corrections are recorded in the package migration document. Exact-head CI remains pending; this inventory is not a claim of runtime verification.

## 5. Full-file canonical import audit — 30 December 2026

A subsequent full-file scan covered all 110 canonical source Python files and 100 changed Python files across tests, examples, benchmarks and experiments. It found residual top-level imports in several modules and tests that were not visible in the earlier changed-lines audit. The affected source, benchmark and test imports have been corrected to canonical `social_dynamics_simulation.*` paths. The scheduler comparative benchmark workflow also exposed an `engine_hybrid` import failure in the scenario harness; that was corrected. The canonical-only AST test is intended to enforce the boundary at runtime, but its success on the final candidate remains pending until Python CI completes.

The exact candidate `f2acc93909169231d43f7736c2bca1292b83bf83` has Python CI and Python Code Quality runs queued. No all-green claim is made.


### 22.2 Full-file stale-import audit and CI correction — 30 December 2026

The follow-up audit inspected all 110 canonical package source files and all 100 changed Python test/example/benchmark/experiment files, not only changed lines. It found stale flat-module imports in V3 configuration, scheduler scenarios/adapters, group diagnostics, UI observation contracts, scheduler stress benchmarking and associated tests. These were migrated to canonical package imports. A Scheduler Comparative Benchmark CI test-collection failure caused by a stale `engine_hybrid` import was traced to the scheduler scenario harness and corrected. The V2.0.6 study's model path was also corrected to the canonical V2 package path.

These corrections are ordinary forward commits. Python CI, Python Code Quality and applicable V3 workflows were queued on candidate `6e973cff263a2ee642d6227859b48337d03c9f22`; the branch advanced after that candidate. Therefore no successful exact-final-head verification is claimed. The PR remains open and unmerged.


## 6. Final audit scope and action status — 30 December 2026

The canonical-only guard now also scans repository-level `scripts` and `tools` directories when present. The V2.0.6 study path was corrected to the packaged frozen-V2 implementation; Python CI now compiles the study directory and runs a lightweight entry-point smoke test. The Python CI path filters cover `experiments/v2_0_6/**` for both pushes and pull requests.

The Scheduler Comparative Benchmark CI Ubuntu 24.04 matrix job passed lint, correctness/repeatability, repeated comparative/scaling/RSS benchmark execution, medium stress run, compile, report and artifact-upload steps. Its `ubuntu-latest` matrix job remains queued. Latest Python CI and Python Code Quality runs (`52683310845`, `52683310850`) remain queued. Full automated verification is still pending; no release/review readiness claim is made.

## 7. Packaging verification expansion — 30 December 2026

Python CI now verifies both installed-wheel imports and editable installation resolution to the canonical source package. It also compiles and smoke-runs the V2.0.6 study entry point after the canonical model path migration. These gates are implemented but their latest run (`52683667136`) remains queued; Python Code Quality (`52683310850`) is queued as well. The comparative benchmark Ubuntu 24.04 job passed; the ubuntu-latest matrix job remains queued. Runtime verification is incomplete.