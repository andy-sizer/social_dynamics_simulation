# V3 Python Test Architecture

**Status:** Proposed architecture and incremental migration baseline  
**Version:** 0.9  
**Baseline:** V3.0.8, including merged PR #146  
**Scope:** Python implementation test strategy; designed to remain implementation-language-neutral where practical.

## 1. Purpose

This document defines how SDS establishes confidence in software correctness, subsystem integration, scientific validity, reproducibility, user-visible behaviour and operational scale. It is an architecture for evolving the existing suite, not a mandate to rewrite or relocate all tests immediately.

The test suite is a product-quality and scientific-evidence system. A passing software test must not be interpreted as evidence that a model is empirically accurate unless the test explicitly performs and reports that validation.

## 2. Assurance model

Tests are classified by the assurance they provide. A test may have one primary level and additional tags where appropriate.

| Level | Name | Question answered | Examples |
|---|---|---|---|
| T1 | Unit | Does a small unit behave correctly in isolation? | Pure calculations, validation branches, state transitions |
| T2 | Contract and invariant | Does a component honour a stable interface or invariant? | Tick semantics, event schema, scheduler protocol, RNG contract |
| T3 | Component integration | Do cooperating components work together correctly? | Terrain plus hydrology, scheduler plus runtime, handler plus history |
| T4 | Scenario acceptance | Can a complete supported workflow be configured, run and inspected? | Mixed hazards, imported terrain, UI create/start/advance/observe |
| T5 | Scientific validation | Does model output agree with independent observations, reference data or a stated scientific benchmark? | ERA5/IBTrACS comparison, HydroRIVERS reference comparison |
| T6 | Performance and scale | What resource and latency behaviour occurs under a defined workload? | Long horizons, large grids, many events, memory and throughput |

**Important distinction:** T1–T4 primarily establish software behaviour. T5 establishes evidence against external scientific references. T6 characterises operational cost and does not, by itself, establish correctness.

## 3. Orthogonal test dimensions

Assurance level is not the only useful classification. Tests should also be tagged by execution characteristics:

- `fast`: deterministic, local, suitable for the default PR suite.
- `integration`: crosses a meaningful subsystem boundary.
- `slow`: materially longer than the fast suite.
- `scientific`: compares against an external or independently established scientific reference.
- `external_data`: requires a downloaded, licensed, credentialed or otherwise non-repository dataset/service.
- `benchmark`: measures time, memory, throughput or scale; ordinarily non-gating.
- `optional_dependency`: requires an optional Python extra or third-party engine.
- `nondeterministic`: uses stochastic behaviour without a fully fixed reproducibility contract; should be rare and justified.

The eight marker names are registered in `implementations/python/pyproject.toml`. Registration makes the vocabulary available to pytest but does not classify existing tests, alter test selection, or change CI behaviour. Apply markers incrementally when the execution characteristics of a test are known. A test should carry only markers that materially describe its execution. The default fast lane should be deterministic and offline.

## 4. CI execution lanes

The architecture deliberately separates routine confidence from expensive or externally dependent evidence.

### Lane A — Pull-request gate

Run on every relevant PR:
- Ruff lint and format checks for the maintained V3 source and test scope.
- Import/package/build checks.
- T1 unit and T2 contract tests.
- Fast T3 integration tests that use repository fixtures and no external network.
- Fast T4 scenario acceptance tests using compact deterministic worlds.
- Warnings treated as errors where currently supported.
- Coverage gates only for explicitly protected modules with a documented reason.

This lane must be predictable, repeatable and economical. It should not silently download large scientific datasets.

### Lane B — Extended regression

Run on demand, on a schedule, or before significant integration milestones:
- Broader T3 and T4 integration suites.
- Optional scheduler/engine adapters and dependency-specific checks.
- Longer deterministic runs and multi-component regression.
- Tests excluded from Lane A only for documented reasons.

### Lane C — Scientific validation

Run independently from the routine PR gate:
- T5 tests with pinned dataset identity, provenance, licensing/availability notes and processing instructions.
- Reference-data comparisons with explicit spatial/temporal coverage and metrics.
- Clear distinction between an executable validation, a partial comparison and a scientifically calibrated model.

External data should be cached or acquired by a deliberate workflow. Missing credentials or unavailable external services must be reported as an unavailable validation, not silently counted as a pass.

### Lane D — Performance and scale

Run as non-gating benchmark workflows unless a stable, low-noise threshold is justified:
- T6 workload definitions must record grid size, horizon, event count, scheduler, seed and relevant environment.
- Report separate phases (setup, execution, observation/history capture) where useful.
- Record memory measurement semantics and limitations.
- Compare results only across sufficiently comparable environments.
- Introduce regression thresholds only after a baseline and variance are understood.

## 5. Test data and fixtures

1. **Small fixtures in Git:** Keep compact, redistributable and deterministic fixtures in `tests/fixtures`. Every fixture should have a short description, origin/provenance, licence or redistribution status, and the test(s) that use it.
2. **Generated fixtures:** Prefer builders for synthetic worlds, event plans, model states and observations. Builders should accept explicit seeds and dimensions and should avoid hidden global state.
3. **External datasets:** Do not commit large source datasets merely to make tests convenient. Use documented acquisition/cache workflows and small, legally distributable excerpts where possible.
4. **Golden outputs:** Store expected outputs only where they are stable, explainable and versioned. Avoid opaque snapshots that make scientific changes difficult to review.
5. **Independent references:** Scientific validation fixtures must not be generated by the implementation under test. Record the independent source and any transformation.
6. **Fixture scope:** Use function-scoped mutable state by default. Broader-scoped fixtures must be immutable or explicitly reset and justified.

## 6. Determinism and reproducibility

- Every stochastic test must use an explicit seed or an explicitly documented deterministic RNG stream.
- Tests must not depend on test order, wall-clock timing, network state or ambient machine configuration unless that is the behaviour under test.
- Assertions should prefer domain invariants and tolerances justified by the method over brittle exact floating-point snapshots.
- Repeated-run tests should state what must be identical (plan fingerprint, event order, RNG stream, state, observations, or all of these).
- Failures must expose enough context to reproduce the case: seed, scenario/config identity, tick, event identity and relevant dimensions.
- Property-based tests should bound generated examples and use reproducible failure examples; do not replace meaningful deterministic edge cases with broad random generation.

## 7. Scenario and contract architecture

Reusable scenario builders should be treated as test assets with stable, explicit inputs and inspectable outputs. They should:
- Build valid configurations through public construction paths.
- Declare seed, dimensions, horizon, event density and execution mode.
- Return structured plans or configurations rather than hiding assertions inside builders.
- Support small CI variants and larger stress variants from the same scenario definition.
- Preserve event identity and ordering where these are contractual.

Contracts should be tested at the narrowest meaningful boundary. A scheduler contract should not need a complete UI scenario; a UI acceptance test should exercise the supported runtime path rather than mock every layer beneath it.

## 8. Test naming and organisation

Keep the existing `tests/test_*.py` layout during the initial adoption. Do not move all files as part of this increment. New tests should use domain-oriented names and explicit markers. A later move into subdirectories may be considered only if collection, import behaviour, CI commands and ownership become clearer.

Each test module should:
- State its primary purpose in its module docstring.
- Test one coherent concern or closely related contract.
- Avoid testing unrelated domains merely to share fixtures.
- Keep reusable scenario builders in an intentional helper/module location, not in arbitrary test modules.
- Avoid duplicating assertions already covered at a lower level unless the higher-level test verifies a meaningful integration outcome.

## 9. Migration plan

Adopt incrementally:

1. Publish the inventory and this architecture as the baseline. **Completed in PR #142.**
2. Register marker definitions and document their semantics without bulk-marking every existing test. **Completed in this increment.**
3. Establish a small set of shared deterministic scenario/fixture helpers where duplication is demonstrated.
4. Pilot classification on representative scheduler, environmental, geography and UI tests. **Completed in PR #144.** CI selection remains unchanged pending runtime and dependency/skip evidence.
5. Instrument Lane A to report suite duration, slowest tests and optional-dependency skip outcomes. **Completed in PR #145; first measured PR run supplies the baseline.**
6. Review the measured Lane A baseline and split workflows only where the evidence shows a meaningful improvement in clarity, reliability or cost. **Reviewed in PR #145; no split is justified at the current scale.**
7. Apply the conventions to all new tests and update touched legacy tests opportunistically.
8. Revisit the inventory after each significant V3 increment; remove obsolete tests only with evidence that their contract is superseded.


## 9A. Initial classification pilot

The first representative pilot is deliberately narrow. It validates marker semantics across scheduler, environmental, geography, UI and optional-data-adapter tests without changing test selection.

| Test module | Markers | Classification rationale |
|---|---|---|
| `test_scheduler_runtime.py` | `fast` | Deterministic runtime lifecycle and scheduler contracts using local fake backends. |
| `test_terrain_environment_event_backend.py` | `fast`, `integration` | Event plans cross the terrain runtime boundary and produce process/event history. |
| `test_mixed_hazard_stress_scenario.py` | `fast`, `integration` | Small deterministic seven-family acceptance scenario; not a scale benchmark. |
| `test_hydrorivers_reference.py` | `fast` | Synthetic in-memory reach mapping; no HydroRIVERS source dataset is loaded. |
| `test_ui_runtime_control.py` | `fast`, `integration` | Local runtime-control service and HTTP adapter integration; no external service. |
| `test_era5_netcdf_adapter.py` | `fast`, `optional_dependency` | Creates temporary NetCDF fixtures; NetCDF4 is optional and no ERA5 source data is needed. |
| `test_scheduler_scaling_benchmark.py` | `fast` at module level; `benchmark` on measurement/RSS tests | Workload-catalogue correctness remains fast; tests actually measuring time or memory are marked separately. |

No `scientific`, `external_data`, `slow` or `nondeterministic` markers are applied in this pilot. The inspected geography and hazard tests are synthetic software tests, not independent empirical validation. Elapsed-time evidence has not yet justified a `slow` classification. The marker `benchmark` is function-level where only selected tests measure performance.

This pilot does not change pytest selection, workflow triggers, or coverage gates. In particular, benchmark-marked tests remain in the existing main suite until an explicit execution path and measured lane boundary are established. The next step is to capture Lane A duration and skip/dependency outcomes before excluding any tests or creating another workflow.

## 9B. Lane A measurement instrumentation

PR #145 adds measurement without changing the Lane A test selection or coverage gates:

- Pytest emits its normal top-25 slowest-test report and a JUnit XML report for every main Python CI run.
- A post-test summary records the reported test count, aggregate pytest suite time, skip count and skip reasons, plus the 15 slowest individual tests.
- The JUnit XML and compact JSON summary are retained with the existing 90-day Python CI artifact.
- The GitHub Actions step summary exposes the measurements directly alongside the run.

Four instrumented PR-head runs on GitHub-hosted Ubuntu latest / Python 3.13.18 produced:

| Workflow run | Tests | Skipped | Pytest suite time | Slowest test |
|---|---:|---:|---:|---:|
| [53302137709](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53302137709) | 1,869 passed | 0 | 59.108 s | 20.133 s |
| [53302507127](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53302507127) | 1,869 passed | 0 | 49.564 s | 15.473 s |
| [53302732813](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53302732813) | 1,869 passed | 0 | 37.829 s | 11.299 s |
| [53302927019](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53302927019) | 1,869 passed | 0 | 63.102 s | 21.335 s |

The slowest test in all four runs was `tests.test_statistics.test_runner_completes_and_rebuilds_outputs_from_checkpoints`. It exercises the V2 sensitivity runner's 54-run checkpoint/recovery path. The next slowest test took 3.508, 2.591, 2.014 and 3.460 seconds respectively.

These observations are an initial range, not a statistically characterised timing distribution. The suite takes approximately 38–63 seconds of pytest execution, with no skips in any run. Moving a single 11–21-second test to a separate workflow would add another dependency-installation and runner lifecycle. The current evidence therefore does not justify another workflow or making this regression non-gating. Keep it in Lane A; revisit if repeated measurements show material growth or a broader cluster of long-running tests emerges.

The aggregate suite time is pytest-reported test execution time, not total workflow wall-clock time; dependency installation, wheel builds, package checks, compilation and the V2.0.6 compatibility smoke test were separate workflow costs at that historical baseline. PR #146 subsequently removed the V2.0.6 smoke test along with the retired V2 runtime. Individual test timings include fixture/setup costs and should be used to locate candidates, not treated as isolated production-performance benchmarks.

No test is excluded, no marker-based selection is introduced, and no workflow is split. Optional-dependency skips remain visible rather than being treated as successful execution of skipped behaviour.

## 10. Rust readiness

The architecture should preserve language-neutral test intent:
- Scenario/configuration data should be serialisable where practical.
- Expected invariants and reference datasets should not be coupled to Python internals.
- Cross-language conformance tests should eventually run equivalent scenarios against Python and Rust implementations and compare declared contracts, event histories and scientific outputs.
- Python-specific unit tests remain appropriate for Python implementation details; they are not expected to be portable.

## 11. Non-goals and safeguards

This increment does not:
- Reorganise or rewrite the remaining 109 maintained V3 test modules.
- Change runtime or scientific model behaviour.
- Claim that all scientific validation is complete.
- Add expensive datasets or dependencies to the default test environment.
- Set arbitrary global coverage targets.
- Turn performance benchmarks into noisy mandatory PR gates.
- Create a parallel test framework that duplicates pytest.

## 12. Acceptance criteria for the architecture

The architecture is considered adopted when:
- The inventory is versioned and its limitations are explicit.
- Test levels and execution markers have unambiguous meanings.
- CI lanes have documented responsibilities and inclusion/exclusion rules.
- Fixture/data provenance and reproducibility expectations are documented.
- New tests can be classified without ambiguity.
- A pilot demonstrates the approach without breaking existing test collection or changing runtime behaviour.


## 11. Legacy test retirement — 2 January 2027

The historical Lane A measurements above included a slow V2 sensitivity-runner checkpoint/recovery test. The project owner subsequently approved retiring V1/V2 from the maintained source tree. Seven legacy-only test modules were removed, and V2-only coverage targets and smoke checks were removed from Python CI. The current inventory records 109 test modules. The former V2 test's timing remains historical measurement evidence only; it is no longer a maintained V3 regression or a reason to preserve a separate execution lane. Python CI now reports coverage for the maintained V3 package without carrying forward the V2-specific 100% coverage gate.


## 12. Post-retirement Lane A measurement — 2 January 2027

PR #146 removed the seven V1/V2-only test modules and their associated package/runtime coverage targets. The first instrumented Python CI run on the merged PR head (`e21099910c2c1780a67b2e4e7617410758f98243`, workflow run [53305621941](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53305621941)) provides the post-retirement Lane A baseline:

- **1,639 tests reported; 0 skipped.**
- **26.438 seconds** pytest-reported suite execution time on Ubuntu latest / Python 3.13.18.
- Slowest test: `tests.test_collective_action_h0.test_property_actor_id_permutations_have_canonical_order` at 2.388 seconds.
- Next slowest: long-run environmental event-backend history pagination at 1.698 seconds.
- The former V2 sensitivity-runner checkpoint test is absent, as expected after V1/V2 retirement.

Compared with the four pre-retirement measurements (1,869 tests, 37.829–63.102 seconds), this single post-retirement observation is lower in test count and reported execution time. It is one run, not a variance estimate or a controlled before/after benchmark: test inventory and test content changed, and runner conditions may differ. It does not justify creating a separate Lane A/Lane B workflow or changing test selection. Continue collecting measurements and classify tests based on their actual execution characteristics.

The Python CI run also completed package build, installed-wheel/editable-install checks, compilation and coverage artifact upload. The workflow is a post-retirement baseline only; this documentation update does not alter test execution or coverage policy.
