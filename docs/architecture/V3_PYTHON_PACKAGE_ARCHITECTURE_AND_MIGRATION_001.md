# Python Package Architecture and Migration Plan

**Document ID:** V3-PY-PKG-001  
**Version:** 0.3  
**Date:** 30 December 2026  
**Status:** Canonical-only package migration implemented; final consistency audit and exact-head verification in progress

## 1. Purpose

The Python implementation has grown beyond the point where a flat `src/` directory is a maintainable default. The source tree contains more than 70 modules spanning foundational contracts, runtime and scheduling, geography, environmental processes, social modelling, data ingestion and the simulator interface.

This document establishes the direction for reorganising that source into a coherent Python package. The reorganisation is an engineering investment intended to improve discoverability, dependency control, onboarding, testing and future extension. It is not a scientific model change.

## 2. Decision

**V3-PY-PKG-001 — CONFIRMED, 30 December 2026.**

Adopt a logically organised Python package under:

```text
implementations/python/src/social_dynamics_simulation/
```

Do not continue expanding a flat source-module layout. Migrate the existing implementation into the package in bounded, reviewable stages. The migration must preserve behaviour and history; it must not rewrite Git history or silently change scientific semantics.

The exact package subdivisions and module destinations are subject to the dependency and responsibility audit in section 4. The outline below is an initial target, not permission to force every module into a premature taxonomy.

## 3. Target logical structure

Initial target:

```text
implementations/python/
├── src/
│   └── social_dynamics_simulation/
│       ├── __init__.py
│       ├── core/
│       │   ├── time/
│       │   ├── configuration/
│       │   ├── validation/
│       │   ├── history/
│       │   └── randomness/
│       ├── scheduling/
│       │   ├── adapters/
│       │   ├── engines/
│       │   ├── runtime/
│       │   └── experiments/
│       ├── geography/
│       │   ├── terrain/
│       │   ├── spatial_layers/
│       │   ├── importers/
│       │   ├── hydrology/
│       │   └── rivers/
│       ├── environment/
│       │   ├── climate/
│       │   ├── weather/
│       │   ├── storms/
│       │   ├── water/
│       │   ├── hazards/
│       │   └── ecology/
│       ├── social/
│       │   ├── groups/
│       │   ├── relationships/
│       │   ├── interactions/
│       │   └── evidence/
│       ├── data/
│       │   ├── tropical_cyclones/
│       │   ├── rainfall/
│       │   ├── hydrorivers/
│       │   └── provenance/
│       ├── experiments/
│       └── ui/
├── tests/
│   ├── core/
│   ├── scheduling/
│   ├── geography/
│   ├── environment/
│   ├── social/
│   ├── data/
│   └── ui/
├── examples/
└── benchmarks/
```

Subpackages should be created when there is a coherent responsibility and meaningful need, not merely to fill out this diagram. A package may remain flatter internally where that is clearer.

## 4. Required architecture audit before moving modules

Before the first bulk move, produce a module inventory and dependency map covering:

- current module path and primary responsibility;
- imports between project modules and external dependencies;
- public interfaces imported by tests, examples, benchmarks, workflows or downstream consumers;
- cycles, import-time side effects and implicit registration behaviour;
- state ownership and dependency direction;
- candidate destination and rationale;
- whether the module is implementation, data ingestion/adapter, UI, test support or another concern.

Classify by responsibility rather than filename. For example, IBTrACS parsing and source-record normalisation belong to data ingestion; the simulated physical storm process belongs to the environment domain. Stable foundational contracts should not depend on higher-level domain packages.

## 5. Dependency rules

1. Foundational contracts (time, validation, configuration primitives, reproducibility and shared interfaces) must remain independent of domain-specific implementation.
2. Domain packages may depend on foundational contracts and on explicitly defined lower-level interfaces; foundational packages must not import domain packages.
3. Data adapters translate external representations into canonical internal contracts. They must not become the owners of simulation physics.
4. UI code observes and controls the runtime through explicit contracts; it must not own or reconstruct model state.
5. Avoid circular imports and import-time work with hidden side effects. Prefer explicit construction and registration.
6. Shared types should live at the lowest stable layer that genuinely owns their meaning. Do not create a miscellaneous catch-all package to conceal unclear ownership.
7. Package boundaries must reflect scientific and software responsibilities, not merely current team or file-count convenience.

## 6. Migration sequence

1. **Baseline and inventory:** record the current tree, packaging/test configuration, public import surfaces and passing CI evidence for the exact starting commit.
2. **Design and mapping:** complete the dependency audit and agree module destinations, package APIs and import conventions.
3. **Package foundation:** establish the package root, initialisation policy, packaging metadata and test discovery/import configuration without changing model behaviour.
4. **Bounded migrations:** move coherent module groups, update imports and fixtures/examples/workflows in the same increment, and preserve clear Git rename/move evidence where possible.
5. **Verification after each increment:** run targeted tests, the full Python suite, compile checks, Ruff and relevant H0/workflow gates against the exact resulting integration commit.
6. **Consolidation:** remove obsolete flat modules and temporary compatibility imports once all internal callers and supported public import paths have migrated.
7. **Documentation and release:** update developer instructions, package layout, import examples and the implementation baseline. Do not present the migration as complete until the final tree and all gates are verified.

Do not combine unrelated scientific feature work with structural moves unless a dependency makes separation impractical. Corrections discovered during migration must be committed transparently and tested; do not conceal them in file-move commits.

## 7. Compatibility and behaviour preservation

- Identify existing import paths before deciding whether any public compatibility period is needed.
- Do not retain permanent duplicate modules or two competing implementations.
- No top-level compatibility facades are required or permitted as a permanent package surface. All project-owned callers (V2 included) must migrate to canonical `social_dynamics_simulation.*` imports. Temporary shims, if needed during the migration, must be removed before this package migration is accepted. There is no external compatibility commitment: all current consumers are project-controlled.
- Preserve runtime behaviour, deterministic results, checkpoint semantics, public contracts and scientific assumptions unless separately approved.
- Preserve existing tests and their meaning. Test relocation is not an excuse to weaken or delete coverage.
- Preserve Git history honestly. Do not rewrite, squash, rebase or force-push to make moves appear cleaner.

## 8. Acceptance criteria

The reorganisation is complete only when:

- every maintained source module has one documented package location and responsibility;
- imports follow the dependency rules and no unintended circular dependency remains;
- packaging and installation work from the documented project workflow;
- test discovery works consistently in local and CI environments;
- examples, benchmarks, UI launch paths and workflows use canonical package imports;
- the full test suite, compile checks, Ruff and applicable H0 gates pass on the exact final integration SHA;
- no flat top-level source modules, compatibility facades, or stale import paths remain;
- developer documentation accurately describes the final structure.

## 9. Current scope and status

This decision approves the package-organisation direction and the staged migration method. It does not claim that the module audit, packaging foundation, file moves or import changes have been completed. No production source files are moved by this decision record.

The initial package outline must be refined against the actual dependency graph before file moves begin. The first implementation task is therefore the baseline/inventory and dependency audit, not a blind bulk relocation.

## 10. Change history

| Version | Date | Change |
|---|---|---|
| 0.1 | 30 Dec 2026 | Initial approved direction and staged migration plan. |


## 11. First-pass source audit findings

The initial inventory and direct-import inspection are recorded in [V3 Python source module inventory and dependency audit](V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md) (V3-PY-PKG-AUDIT-001).

The baseline contains 77 flat source modules and 91 Python test modules, plus examples, benchmarks and workflow path dependencies. The audit confirms that the proposed direction is appropriate but identifies refinements to the initial outline:

- include a distinct `legacy/v2` area for the V2 model and experiment entry points rather than blending them into V3 social modelling;
- assess a shared `core/observability` contract boundary because `observation_history` currently imports UI observation contracts;
- assess a minimal stable process protocol boundary because environmental and river processes currently import `fixed_step_abm`;
- keep terrain/environment runtime composition distinct from domain packages;
- make cross-domain rainfall/river/floodplain coupling explicit;
- preserve the distinction between external reference-data adapters and simulation physics.

The main CI and quality workflows rely on explicit import paths, coverage targets and file allow-lists; dedicated workflows also name individual source/test paths. Targeted dynamic-loading review found that the V2 sensitivity and targeted-interaction runners load the sibling V2 model by file path, while V2 public API tests and benchmarks import legacy module names directly. Preserve these as one coherent V2 migration unit with canonical package implementations and stable top-level facades if moved. These are migration dependencies and must be updated alongside each source move. The audit is static first-pass evidence, not a claim that dynamic imports or all runtime dependency cycles have been resolved.

The next step is to complete dynamic/public-import/side-effect review and finalise the module map and packaging strategy before the first source relocation.


## 12. Test and baseline verification evidence

The first-pass audit inspected direct imports in all 91 Python test modules. Tests currently use flat top-level module names and cross package boundaries directly. The migration must update test imports with each coherent source move and preserve the test's semantics.

Baseline GitHub Actions verification is recorded in V3-PY-PKG-AUDIT-001: Python CI run 52610561098 passed 1,496 tests with one non-failing warning and 100.00% configured line and branch coverage; Python Code Quality run 52610561116 passed Ruff lint and formatting; V3 Collective Action H0 run 52611876159 passed its test, lint, benchmark and compile steps. These runs apply to the pre-migration source state. No source relocation has yet occurred.


## 13. Confirmed contract extraction targets

Direct inspection has confirmed two concrete dependency inversions to address as explicit migration increments:

- `fixed_step_abm.StepContext` is only an alias for `SchedulerNeutralProcessContext`, currently defined in `portable_scheduler_contracts.py`. Environmental and river processes use only this neutral tick/step-index context. Establish `core/process_contracts` as the canonical owner and preserve scheduler-module re-exports while callers migrate.
- `EventObservation` and `ProcessObservation` are shared versioned runtime observation records currently defined in `ui_observation_contracts.py` alongside UI-specific snapshot and selected-cell contracts. Establish `core/observability` as the canonical owner for shared records; keep UI presentation/snapshot contracts in `ui`.

These moves must preserve dataclass construction, equality, JSON serialization, schema versions and all public import compatibility. They should be completed and tested as small, isolated changes rather than hidden inside bulk file moves.


## 14. Package foundation and first bounded extraction

The package root and `core` package now exist under `implementations/python/src/social_dynamics_simulation/`. The first canonical contract is `core/process_contracts.py`, which owns `SchedulerNeutralProcessContext` and `SchedulerNeutralRecurringProcess`. `portable_scheduler_contracts.py` re-exports these exact objects to preserve existing top-level imports; no second implementation is retained. A dedicated test module checks object identity and compatibility semantics.

The Ruff workflow now explicitly includes the nested core module and its test, and its changed-file formatting pathspec includes nested source packages. CI evidence is pending; the change must not be treated as verified until the relevant workflows pass. The next extraction should be shared event/process observation records into `core/observability`, preserving `ui_observation_contracts` compatibility re-exports and history JSON behaviour.


## 15. Package foundation and first core contract extractions

The package root and `core` package now exist under `implementations/python/src/social_dynamics_simulation/`. `core/process_contracts.py` owns `SchedulerNeutralProcessContext` and `SchedulerNeutralRecurringProcess`; `core/observability.py` owns `EventObservation`, `ProcessObservation` and their JSON payload helpers. The former flat modules retain tested compatibility re-exports where their existing public names remain in use.

The environmental and river process modules now import the scheduler-neutral context directly from core rather than importing it through the fixed-step scheduler module. Observation history likewise imports its record types directly from core rather than through the UI contract module. UI-specific snapshot and selected-cell contracts remain in the UI module.

The migration currently adds four package Python files while retaining 77 existing flat source modules. The test tree contains 93 modules. Python CI and Code Quality passed on commit `94962f8e020112972d5d991e8098a27172f87f4d` (1,508 tests, compileall, 100.00% configured line/branch coverage, one non-failing warning; Ruff lint and formatting passed). A subsequent direct-import cleanup is under verification on the newer branch head. The implementation-local packaging metadata and broad module moves remain outstanding.


## 16. Canonical package migration — 30 December 2026

The staged source relocation is now implemented on branch `v3.0.7-python-package-architecture`. The package tree contains **77 canonical non-`__init__` Python modules** and 33 package initialisers under `social_dynamics_simulation/`. The original 77 flat top-level module names remain as compatibility facades or shared compatibility exports; they are not intended as new canonical implementation locations. The test tree now contains 112 Python test modules.

The canonical package areas now include:

- `core`: process and observation contracts, configuration, validation, history, persistence, randomness and time;
- `scheduling`: runtime, transfer/compatibility contracts, callback registry, scheduler engines, portable scheduler state, adapters and pair translators;
- `geography`: canonical world/provenance, raster and GeoTIFF importers, hydrology/D8/Priority-Flood/outlet tools, river networks and catchment integration;
- `environment`: state, storms and scheduler events, environmental steps, river/floodplain exchange and rainfall-to-river coupling;
- `social`: groups, relationships, interaction/observation evidence, affiliation experiments and collective-action H0 records;
- `application`, `experiments`, `data`, `ui` and `legacy/v2`: application composition/state/history, validation experiments, HydroRIVERS reference data, simulator UI and frozen V2 implementations.

Each moved module retains its old top-level import path through a tested re-export facade. V2.0.4's `social_dynamics`, `sensitivity_runner` and `targeted_interactions` implementations now live together under `legacy/v2`; their top-level facades preserve the existing public names and command-line `main()` entry points. Path-based model loading in the V2 runners now resolves the canonical sibling model within that package. The V2 baseline benchmark hashes the canonical model source rather than the compatibility facade.

Examples and scheduler/collective-action benchmarks have been updated to import canonical package modules. Dedicated workflow path filters and the Python quality allow-list have been extended for nested modules. The shared `input_validation` API is canonically owned by `core/validation`; V3 configuration is under `core/configuration`; model-state codec and registry-event adapters are under `application`.

**Git-history note:** most moves were made as a distinct delete/add rename commit followed by a separate compatibility-facade commit, allowing GitHub rename detection to retain the canonical file's history. The three coupled water-process files (`river_floodplain_exchange.py`, `river_floodplain_process.py`, `rainfall_river_floodplain_process.py`) were instead moved and replaced with facades in the same tree commit. That sequence does not provide the same rename-detection continuity for those three canonical paths. This deviation is recorded rather than cosmetically rewritten; no destructive history manipulation has been performed.

At the time of this update, Python CI was still running on source/test candidate `525392c1801ff5f8c2bb31eb52c7db1a05365ed2`; Python Code Quality was queued on the later head `64d74b12bf9d3ec98287dbf17a374007111dbe72` after the Ruff exclusion was adjusted to keep frozen V2 implementation files unchanged. Scheduler comparative benchmark CI passed on `e9f9d420a249b9d0b73ed46614de5ca78b1f7302`; V3 Python Prototype CI passed on an earlier candidate. A single-SHA full-verification claim is still pending. Therefore the full 112-module test tree and all dedicated workflows are **not yet claimed verified on one exact final SHA**. No PR has been opened and no merge to `v3.0.7` or `main` has occurred.

Implementation-local packaging metadata and editable-install verification are still outstanding. The current root `pyproject.toml` remains Ruff tooling configuration only; a packaging backend and dependency-extra layout must be agreed before adding `implementations/python/pyproject.toml`.


## 17. V2 compatibility verification correction — 30 December 2026

A Python CI run on intermediate source candidate `3afe85f387476c0677e3049ddecfa271b7fb8ac3` failed: 1,549 tests passed and 19 failed. The failures exposed two migration-test issues around the frozen V2 package:

- `tests/test_statistics.py` loaded canonical package modules by file path under artificial top-level names. This bypassed the package import contract and caused the loaded modules to be observed without their expected public attributes.
- The targeted-interaction CLI smoke test executed the canonical package file directly with `runpy.run_path`, which is not a package-context invocation. The intermediate canonical module also used a relative import in that execution path.

The test suite was corrected in commit `a0bfce4d97ecaa314ee5bc0b2734282b68c75054`: the statistics tests now import the frozen V2 model and sensitivity runner through their canonical package paths. The current canonical targeted-interaction module uses an absolute package import for its sensitivity-runner dependency, avoiding the relative-import failure when the CLI smoke test executes the file.

This correction preserves the tests and their behavioural assertions; it does not exclude V2 tests or weaken coverage. The commit is present on `v3.0.7-python-package-architecture`. No workflow run was returned for that commit when checked, so the correction is **not yet verified by CI**. The complete Python suite and quality checks must pass on one exact later SHA before the package migration is review-ready.


## 18. Coverage-target and formatting follow-up — 30 December 2026

The first rerun after the V2 test-import correction completed all **1,568 tests successfully**, but the Python CI job still failed its coverage threshold. The report showed 96.91% line and 83.33% branch coverage because the workflow continued measuring the old top-level compatibility facades (`social_dynamics`, `input_validation`, `sensitivity_runner` and `targeted_interactions`) rather than the canonical relocated modules.

The Python CI coverage command was updated in commit `a87a93368ebf422f082e950a0a0ca03014d9a907` to measure the corresponding canonical package modules under `social_dynamics_simulation`. The 100% line and branch coverage threshold is retained.

The Code Quality workflow also identified formatting differences in the updated `test_statistics.py`. Those were corrected in commit `d66db1456d6dca1978878e739b099c890c53b4a4`. Python CI and Python Code Quality runs for that candidate were in progress at the time of this record. No passing result is claimed yet; the acceptance gate remains both workflows passing on the same exact SHA.


## 19. Single-SHA CI verification and packaging gate — 30 December 2026

The package branch source candidate `331c3485cd8fcf1c0913b87431d4c5a51ef7e8fc` has now passed both required GitHub Actions workflows:

- Python CI run `52672149232`: **1,568 passed**, one non-failing warning; **100.00% line coverage and 100.00% branch coverage**; Python source and tests compiled successfully. The run used Python 3.13.18.
- Python Code Quality run `52672149230`: Ruff lint and changed-file formatting checks both passed.

Both runs refer to the same exact source SHA. This closes the previously recorded test-import, canonical coverage-target and formatting failures without reducing the test suite or lowering the 100% coverage thresholds. The later architecture-document update is documentation-only; it does not change the verified source candidate.

Packaging metadata has deliberately not yet been added. The current requirements file combines numerical/data/plotting libraries, geospatial libraries and test tools. The geospatial set (GeoPandas, pyogrio, pyproj, rasterio and Shapely) requires the already-deferred licensing and optional-dependency review; test tools belong in development extras rather than runtime requirements. The current static dependency evidence is not yet sufficient to assign every numerical/data/plotting library to mandatory runtime dependencies versus optional extras without checking import paths and entry-point behaviour. Do not create a misleading editable-install configuration with guessed dependency declarations.

Next packaging work is therefore a focused dependency/entry-point audit: map third-party imports to canonical modules and executable workflows, separate mandatory runtime dependencies from optional geospatial/analysis extras and development/test tools, then add implementation-local PEP 517/621 metadata and test editable installation in a clean Python 3.12–3.14 matrix (3.13 primary). The geospatial licensing audit remains deferred as previously decided; optional geospatial packaging must not imply that licensing review has been completed.

No PR has been opened, no branch has been merged, and no Git history has been rewritten.


## 20. Initial installable package metadata — 30 December 2026

Implementation-local packaging metadata has been added at `implementations/python/pyproject.toml`. It uses the setuptools PEP 517 backend, declares Python `>=3.12,<3.15`, and sets the development version to `3.0.7.dev0`. The V3 canonical package is discovered under `src/social_dynamics_simulation`.

The distribution explicitly includes all **77 historical top-level compatibility modules** as `py-modules`, as well as the canonical package. This is currently necessary: some canonical application composition modules still import through those compatibility names. Omitting them from the wheel would create an incomplete install despite successful package discovery. The wheel therefore preserves these import paths while new code is directed to canonical package imports.

The V3 core has no mandatory third-party runtime dependency in the inspected modules. Optional groups have been declared for `legacy-v2` (NumPy, pandas, Matplotlib, SciPy), `geotiff` (NumPy, Rasterio), `geospatial-validation` (the candidate raster/vector/CRS stack, with GeoPandas only for validation convenience), and `test`/`quality` tooling. The Apache-2.0 licence file is included in the implementation directory for wheel/sdist metadata. GeoPandas is not made a core dependency. The optional dependency lists are not yet version-pinned; matrix testing and licence review remain release gates.

The Python CI workflow now builds both wheel and source distributions, installs the wheel without dependency resolution into the existing full test environment, and smoke-tests canonical core, GeoTIFF and V2 imports plus legacy top-level compatibility imports. The workflow was triggered on packaging candidate `882012a3edf5ee537cba5e9b92ac8f2e45c88bce`; its result is pending at the time of this record. Packaging must not be described as verified until that build/install step and the complete Python CI pass.

This is an initial packaging increment, not a release or PR. No branch merge or history rewrite has occurred.


## 21. First distribution-build correction — 30 December 2026

The first packaging CI attempt (`52672848933`, source candidate `882012a3edf5ee537cba5e9b92ac8f2e45c88bce`) stopped before the build because setuptools 77 rejects the legacy Trove licence classifier when a PEP 639 SPDX `license` expression is present. This was a metadata configuration error, not a source/test failure; the test and compile steps were consequently skipped.

The obsolete `License :: OSI Approved :: Apache Software License` classifier has been removed in commit `adc664b7110ac6cd69d2e21fa26d4df1d7b26b98`. The SPDX `Apache-2.0` expression and packaged `LICENSE` file remain. A new Python CI run is required to verify wheel/sdist creation and installed import compatibility; no packaging pass is claimed yet.


## 22. V3-to-V2 runtime dependency prohibition — 30 December 2026

The architectural boundary is now explicit: **V3 runtime code must not import, call into, or otherwise require the frozen V2 implementation.** V2 is a legacy compatibility capability, not a foundation or dependency of V3. This is a critical invariant, not merely a packaging preference.

A targeted source inspection found that the canonical V3 application and scheduler modules still imported several V3 components through historical top-level compatibility facades. Those imports did not by themselves establish a V2 dependency, because the facades re-export V3-owned implementations, but they obscured the boundary and unnecessarily tied canonical code to the compatibility layer. The affected imports were changed to direct canonical package imports in the terrain/environment application, model-history composition, storm scheduler events, scheduler adapters and scheduler runtime. The top-level compatibility facades remain available for existing callers.

An automated AST-based test has been added at `implementations/python/tests/test_v3_legacy_dependency_boundary.py`. It scans all canonical package Python sources outside `legacy/`, and rejects imports of `social_dynamics_simulation.legacy.v2`, the V2 implementation modules (`social_dynamics`, `sensitivity_runner`, `targeted_interactions`), and literal dynamic imports of those names. It also asserts that the three frozen V2 implementation files remain inside the explicit legacy namespace. This test is intended to make a future V3-to-V2 import regression fail CI.

The test and refactoring are committed, but the latest Python CI and Code Quality runs are still pending. The preceding quality run identified only import ordering in two touched scheduler adapters; that ordering has been corrected. Do not treat the boundary as CI-verified until the latest exact-SHA test and quality runs complete successfully. The AST guard covers source-level import edges; subsequent review must still consider runtime plugin registration, subprocess/entry-point loading and any indirect behavioural coupling that cannot be established by imports alone.

The package's `legacy-v2` optional dependency group remains available for users who explicitly choose V2 functionality. It must never become a required dependency of the V3 core or its default runtime installation.


## 23. Dependency guard hardening and current verification state — 30 December 2026

The AST guard was strengthened to reject imports of the whole `social_dynamics_simulation.legacy` namespace (not only the `legacy.v2` leaf), relative imports traversing a legacy namespace, and `from social_dynamics_simulation import legacy` forms. This prevents a V3 module from reaching V2 through a package-level namespace alias and makes the prohibition more robust against import spelling changes.

The strengthened guard is committed as `5f8ba38db6131347dbf6fb41b46468b0cbbaf327`. Its Python CI run was queued at the time of this update; no passing test result is claimed. The latest preceding quality run exposed import sorting in one adapter, which was corrected in `9af791de01725e1a7604ea2a7d1b7352e16893ef`; its quality rerun was still in progress when this record was written. Verification must be confirmed on the latest source SHA before this boundary is marked CI-passing.


## 24. V3/V2 boundary and package verification — 30 December 2026

The current branch head is `dbfa18afa299f4f56744aaff67e19efba826cc4f`. Both required workflows passed on this exact SHA:

- Python CI run `52674742630`: wheel and source distribution built successfully; the wheel installed with `--no-deps`; canonical-package and compatibility-import smoke tests passed; the complete test suite passed (1,570 tests); source/test compilation passed; configured line and branch coverage were both 100.00%. One non-failing warning was reported by pytest.
- Python Code Quality run `52674742641`: Ruff lint and formatting checks passed.

The V3/V2 AST guard is included in the successful suite. It now scans all canonical package Python sources except the deliberately isolated `legacy/v2` implementation subtree. It rejects absolute and relative imports into the legacy namespace, the historical V2 module roots, and literal dynamic imports through recognised `importlib.import_module` and `__import__` aliases. The V2 implementation remains under `social_dynamics_simulation/legacy/v2`; compatibility facade modules remain distributable for existing callers.

This establishes a CI-enforced source-import boundary and successful import/build behaviour on the Python 3.13 CI target. It is not a mathematical proof that no non-import behavioural coupling exists: dynamically constructed names, plugin/entry-point registration, subprocess invocation and indirect data/API coupling still require review. Nor does this run complete the optional-extra version matrix for Python 3.12–3.14 or the deferred geospatial native/transitive licence review. The V3 core still declares no mandatory third-party runtime dependencies; V2 and geospatial capabilities remain optional.

No PR has been opened or merged as part of this verification record. The branch is ready for review against the current integration base; no history has been rewritten.


## 25. Removal of top-level compatibility modules — 30 December 2026

The project owner has confirmed that all current consumers are project-controlled. There is no external codebase or published downstream compatibility obligation that requires the historical flat import paths. The previous exception for frozen V2 top-level names was therefore unjustified and is withdrawn.

The required package surface is the canonical `social_dynamics_simulation.*` namespace only. Remove all 77 historical top-level source facades and their `py-modules` packaging declarations, including the V2 aliases (`social_dynamics`, `sensitivity_runner`, and `targeted_interactions`). Update all project-owned imports, tests, examples, benchmarks, workflow commands, coverage targets and CLI invocations to canonical package paths before deleting the facades. Preserve the frozen V2 implementations under `social_dynamics_simulation.legacy.v2`; preserving V2 implementation and behaviour does not require preserving old import names.

Do not weaken tests or reduce coverage to complete this cleanup. Add explicit negative packaging/import checks proving that the distribution contains the canonical package and no historical top-level modules. This is an internal structural cleanup, not a scientific model change. Git history must remain intact; record ordinary commits and any sequencing deviations honestly.

The cleanup is in progress and is not complete until all flat modules are removed, all project-owned references are migrated, wheel/sdist installation succeeds, and the full Python CI and quality gates pass on the same exact SHA.


### 25.1 Initial removal work — 30 December 2026

The canonical-only decision has been applied to the architecture record, Python source README, implementation README and package-root documentation. The PR description now marks top-level compatibility removal as a pre-merge requirement. The V2 facade-identity test has been replaced with canonical-namespace import checks, and the three frozen V2 implementation modules now import shared validation and one another through canonical package paths.

This is only the first bounded cleanup increment. The 77 top-level facade files, `py-modules` packaging list, remaining tests and any workflow/benchmark/CLI references have not yet all been removed or migrated. The cleanup is therefore **incomplete and not verified**. No compatibility-removal completion claim is made; continue by migrating all project-owned callers, then delete the flat modules and packaging declarations and run the full verification gates.


## 26. Early-stage codebase hygiene principle — 30 December 2026

The project owner has established the following general engineering principle for the current early stages of Social Dynamics Simulation: **remove redundant code, dead code, obsolete compatibility layers, and dead development branches as soon as they are safely identified and verified.** The project may grow substantially; avoid allowing temporary scaffolding, duplicate implementations, stale paths or abandoned branches to accumulate into permanent maintenance costs.

Apply this principle systematically:

- Prefer one canonical implementation and one canonical import/API path. Do not retain duplicate facades, aliases, re-exports or parallel implementations solely for tidiness, historical symmetry, or hypothetical compatibility with consumers that do not exist.
- Migrate all project-controlled callers, tests, examples, benchmarks, workflows and documentation before removing obsolete code. Preserve required behaviour and scientific capability, not obsolete internal names or accidental structure.
- Remove dead branches after verifying that their unique work is integrated or otherwise deliberately preserved. Protect active development, release/integration branches and branches containing unreconciled unique material. Never delete based on age or appearance alone.
- Preserve Git history honestly. Cleanup means ordinary transparent commits and safe branch deletion, not rewriting, hiding or cosmetically tidying history.
- Do not weaken tests, coverage, validation or scientific checks to make cleanup easier. Replace obsolete tests with tests for the intended canonical contract, and add checks that prevent removed structures from silently returning where useful.
- Record genuine exceptions explicitly, with a concrete current consumer or requirement, an owner and a removal condition. Hypothetical future compatibility is not sufficient.

This is a maintainability principle, not permission for indiscriminate refactoring. Each removal must be evidence-based, scoped, tested and documented. For PR #113, the immediate application is complete removal of all historical top-level Python compatibility modules and their packaging declarations, while preserving frozen V2 implementation behaviour under the canonical social_dynamics_simulation.legacy.v2 namespace.


### 25.2 Compatibility removal implemented — 30 December 2026

The source migration and deletion work is now implemented on the PR branch:

- All 77 top-level `src/*.py` compatibility facades have been deleted. The source root contains no top-level Python modules; the 77 canonical package modules and 33 package initialisers remain.
- The setuptools `py-modules` declaration has been removed. Package discovery is restricted to `social_dynamics_simulation*`.
- Project-owned V2/V3 tests, benchmarks, examples and the V2.0.6 study have been migrated to canonical import paths. Frozen V2 code remains under `social_dynamics_simulation.legacy.v2`.
- The obsolete facade-identity test modules were removed; the V2 namespace test was renamed to reflect its canonical contract. A new negative test enumerates all 77 removed names, checks they are not importable, asserts there are no top-level source modules, and scans project-owned Python files for obsolete import statements.
- Python CI's installed-wheel smoke test now checks canonical V2/V3 imports and representative absent top-level aliases. Ruff's explicit source/test targets have been reconciled with deleted modules and obsolete facade tests.

The current test tree contains 95 Python test modules. At commit `a56df9e9b869358532527dd9e6ad92237fea4caa`, Python CI and Python Code Quality were queued by GitHub Actions. Implementation is complete, but the migration is **not yet verified**: both workflows, the coverage gate, compileall, wheel/sdist build and installed-wheel smoke test must pass on one exact final head before this PR is called review-ready.


### 25.3 Post-removal consistency audit and PR readiness correction — 30 December 2026

The historical sections above record decisions and intermediate states at the time they occurred. Statements in earlier sections that top-level compatibility facades remain required, are packaged, or are still present are superseded by sections 25.2–25.3 and the current source tree. They are retained as historical evidence, not current architecture requirements.

The project owner correctly identified that PR #113 was opened before the migration's final cleanup and consistency audit had been completed. Opening the PR at that stage was premature. The PR is an existing review container only; its existence does not mean the branch was review-ready. No merge is authorised or implied.

A static tree/configuration audit on branch head `3e0c9d694490c53b05573457ca633e6dd501e96b` confirmed:
- 110 Python source files under the implementation source tree, with no top-level `.py` files in `src/`;
- 95 Python test modules;
- all 169 unique paths in the Ruff explicit target list existed, but eight entries were duplicated and the new top-level compatibility regression test was not in that list.

The Ruff allow-list was then corrected in an additive commit: duplicate entries were removed and `test_no_top_level_compatibility_modules.py` was added. This is configuration cleanup only; it is not a test or lint pass. The AST guard's repository-root calculation was inspected and is correct for its location under `implementations/python/tests`.

Remaining readiness work includes a broader repository-wide stale-reference audit (including documentation, dedicated workflows, packaging metadata, scripts and non-Python references), review that removed facade tests' behavioural coverage remains represented by canonical tests, verification of wheel and sdist contents (not only successful build), and full exact-head workflow results. The queued GitHub Actions runs are not verification evidence. PR #113 must not be called review-ready until these checks are completed and the relevant required workflows pass on the same final head.


### 25.4 Dedicated workflow and distribution-contents audit — 30 December 2026

All 27 workflow YAML files in `.github/workflows` were inspected for Python source-path references and embedded Python imports. The audit found stale references left by package relocation, including geography/hydrology imports and source paths, scheduler prototype lint/compile paths, V2 study path filters, and social-model path filters. These were corrected to canonical package paths in ordinary additive commits. A second pass confirmed that every literal `implementations/python/src/*.py` path referenced by the workflows now exists in the current tree, and no embedded workflow Python import statement remains on the removed top-level module names.

The main Python CI workflow now performs explicit archive-content checks after building the wheel and source distribution. It rejects top-level Python modules in the wheel and source root, and requires the canonical package to be present in both distributions. This check is implemented but has not yet run successfully on the current head.

The branch comparison against `v3.0.7` reports 77 source-file renames, 41 added files and 126 modified files, with no files removed relative to the integration baseline. This confirms the canonical source relocations are represented as renames in the comparison and the intermediate facade-only files are not part of the baseline's net source state. The current source tree has 110 Python files, no flat top-level source modules, and 95 Python test modules.

Still outstanding: inspect the complete current PR diff and source/test changes for any remaining stale references outside workflow YAML; verify the removed facade-only test work did not omit a canonical behavioural assertion; review packaging metadata and the actual archive checks once CI runs; and obtain successful required workflow results on one exact final head. At the time of this record, the current-head Python CI and Python Code Quality runs remain queued. No full verification or review-ready status is claimed.


## 21. Workflow and import audit correction — 30 December 2026

A deeper review of the workflow commands and the final source diff identified residual flat-module references that the earlier path-only audit had not caught. The affected focused workflows used obsolete `--cov` module targets and `compileall` source paths for social evidence, relationships, affiliation and group modules, and collective-action H0. These targets have now been changed to the canonical package modules. The scheduler-transfer test's imports of `RunHistory` and scheduler transfer contracts have been migrated to `core.history` and `scheduling.transfer`; a remaining flat `scheduler_runtime` import in the fixed-step MASON event pump has also been corrected. Repeated source entries within workflow path-filter lists have been removed where present.

This correction supersedes the earlier statement that the workflow audit had found no remaining embedded import issues. The latest source/configuration candidate is `ad36a0ba5cb0ca12c98ad344c5971d2e1cdb308a`. Python CI and Python Code Quality have been triggered for this candidate but are queued, not passed. The focused workflow set is also queued on the current PR head. No review-readiness claim is made until these checks complete successfully on one exact final head and any failures are corrected and rerun.

## 22. Full source/test import scan and CI failure remediation — 30 December 2026

A full-file scan of all 110 canonical package Python files and the 100 changed Python files across tests, examples, benchmarks and experiments found additional stale top-level imports that a changed-lines-only scan did not reveal. These included imports in `core/configuration/v3.py`, the scheduler scenario harness, the fixed-step MASON event pump, group schedule diagnostics, UI observation contracts, the scheduler stress benchmark, and a set of geography, environment, collective-action, scheduler and V3 configuration tests. All identified imports were migrated to their canonical package owners. The canonical-only AST guard remains in place to catch any residual direct or literal dynamic import of the removed module roots.

The first current PR workflow failure inspected was Scheduler Comparative Benchmark CI run `52682144596` on an earlier candidate. Ruff passed; benchmark correctness/test collection failed with `ModuleNotFoundError: No module named 'engine_hybrid'`, traced to stale imports in `experiments/scheduling/scenarios.py`. Those imports were migrated to `scheduling.engines.*`. The remaining full-file import scan and the targeted workflow command audit were then completed and corrected. Python CI and Python Code Quality have been triggered again on candidate `f2acc93909169231d43f7736c2bca1292b83bf83`; the latest available records remain queued. The earlier failure is not treated as resolved until the rerun completes successfully.

The current status is therefore: static import/configuration corrections implemented; runtime verification pending; PR #113 still open and unmerged; not yet review-ready.


### 25.5 Full-file import audit and scheduler CI failure correction — 30 December 2026

The subsequent full-file audit extended beyond changed lines and workflow path filters. It inspected all 110 canonical package source files and all 100 changed Python test/example/benchmark/experiment files. It found additional stale flat-module imports in V3 configuration, scheduler scenarios/adapters, group diagnostics, UI observation contracts, scheduler stress benchmarking and affected tests. These were migrated to canonical package imports. A dedicated Scheduler Comparative Benchmark CI run had failed during test collection with `ModuleNotFoundError: No module named 'engine_hybrid'`; the stale scheduler scenario-harness imports were corrected. Further stale imports found by the full-file scan were corrected as well.

The follow-up also corrected the V2.0.6 study's canonical model path and removed redundant path/compile/lint targets in affected workflows. These are forward commits; no history was rewritten.

At candidate `6e973cff263a2ee642d6227859b48337d03c9f22`, the full Python CI, Python Code Quality and applicable V3 workflows were queued. The branch subsequently advanced, most recently with the V2.0.6 study path correction. The current latest head must receive fresh full-suite and quality checks before verification can be claimed. PR #113 remains open and unmerged; it is not yet review-ready.


## 23. Final audit scope and current action state — 30 December 2026

The canonical-only import guard has been extended to scan repository-level `scripts` and `tools` directories when present, in addition to package source, tests, examples, benchmarks and experiments. The V2.0.6 study's remaining model-file path was corrected to `implementations/python/src/social_dynamics_simulation/legacy/v2/social_dynamics.py`. Python CI now compiles the V2.0.6 study directory and includes a lightweight two-run/one-year entry-point smoke test; the workflow path filters include `experiments/v2_0_6/**` for push and pull-request runs.

Scheduler Comparative Benchmark CI run `52682761533` completed its `ubuntu-24.04` matrix job successfully: lint, correctness/repeatability tests, comparative/scaling/RSS benchmark commands, medium stress run, compile checks, report generation and artifact upload all passed. The `ubuntu-latest` matrix job remains queued. Python CI run `52683310845` and Python Code Quality run `52683310850` are queued on the latest import-guard candidate `cd7c29f540cf2095d5dadcb51d6915529665895b`. Other dedicated V3 workflow jobs are also queued. Therefore the static migration audit is complete, but the full automated verification gate is not yet green and PR #113 must remain unreviewed/unmerged.

## 24. Packaging gate expansion — 30 December 2026

The Python CI packaging gate has been extended beyond wheel/sdist inspection and installed-wheel smoke imports. It now also performs an editable install from `implementations/python` and verifies that `social_dynamics_simulation.__file__` resolves inside the canonical `src/social_dynamics_simulation` tree. The V2.0.6 study path is compiled and its entry point receives a small two-run/one-year smoke execution. The Python CI run containing these checks is `52683667136`; it remains queued. Python Code Quality run `52683310850` also remains queued. The comparative benchmark Ubuntu 24.04 matrix job has passed, while its `ubuntu-latest` matrix job remains queued. No review-readiness claim is made until all applicable checks complete successfully.

## 25. PR #113 merged and development branch retained — 30 December 2026

PR #113 was merged into `v3.0.7` on 30 December 2026. The recorded merge commit is `4aa5497e3bc2a978b58acb8765f8c1e923f81e19`. This supersedes earlier statements in this document that PR #113 remained open, unmerged, or was not review-ready. The development branch `v3.0.7-python-package-architecture` still exists and has deliberately not been deleted. Do not treat branch deletion as part of the merge; retain it until a separate cleanup decision is made. This administrative status update does not retroactively convert queued or action-required workflow runs into passing verification evidence.


## 26. Retirement of V1/V2 from the maintained package — 2 January 2027

The project owner approved removing earlier implementations from the maintained source tree. The Python distribution no longer contains the legacy namespace or a legacy-only optional dependency group. V1/V2 executable source, source snapshots, experiment scripts, benchmark entry points, dedicated CI workflows and release-specific documents are removed from the current integration tree. V2-only tests have been retired; shared validation tests and V3 configuration tests remain focused on V3 contracts.

Earlier Git history remains intact and can be used to recover historical source when necessary. This is not a supported runtime or test interface. Scientific value is retained in the version-neutral record at docs/scientific-model/HISTORICAL_EXPLORATORY_RESEARCH_AND_DATASETS.md, including methods, limitations and provenance/checksums for the original Library-held datasets. No original data archive is copied into Git or deleted by this change.
