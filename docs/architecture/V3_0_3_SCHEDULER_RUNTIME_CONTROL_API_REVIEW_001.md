# V3.0.3 Scheduler Runtime-Control API Review

**Status:** Initial architecture review; design baseline proposed, not yet approved  
**Review branch:** `v3.0.3-api-contract-review`  
**Integration branch:** `v3.0.3`  
**Baseline:** `main` at merge commit `4203fe205a015481a2dbde89ed86df55aa3ba27f`  
**Date:** 25 December 2026

## 1. Purpose

Review the V3.0.2 scheduler runtime and adapter boundary before implementing V3.0.3 runtime controls. The objective is to provide a stable application-facing API for selecting a scheduler at run creation, controlling an individual run, inspecting and checkpointing state, and—where the relevant adapters can prove safe state transfer—switching the scheduler of a live run.

This work must preserve all five scheduler implementations as supported alternatives. Benchmark results characterise trade-offs; they do not select a winner or silently change the configured default.

## 2. Current implementation findings

The review inspected:

- `implementations/python/src/scheduler_runtime.py`
- `implementations/python/src/scheduler_adapters.py`
- `implementations/python/src/process_des.py`
- `implementations/python/tests/test_scheduler_runtime.py`
- `docs/architecture/V3_0_2_SIMPY_PROCESS_DES_PROTOTYPE_001.md`
- `docs/architecture/V3_0_2_SCHEDULER_BENCHMARK_PROTOCOL_001.md`

Findings:

1. **Selection at run creation already exists.** `RunConfig.scheduler_id` selects an explicit scheduler; omission resolves to the registry-configured default. Each run receives a separately constructed backend.
2. **The backend protocol is intentionally minimal.** It currently requires only `initialize(simulation_state)` and `advance_to(horizon)`. It has no standard pause, resume, stop, restart, snapshot, checkpoint, restore, state-edit or transfer operations.
3. **Runtime objects are directly exposed.** `SimulationRun` is mutable and contains the backend and authoritative state references. `get_run` returns that live object, and `active_runs` returns a tuple containing live run objects. A future read-only inspection API must not simply expose these objects.
4. **State-transfer support is metadata only.** Registrations advertise export/import booleans, defaulting to false. The five current adapters have not established a common state-export/import contract; no universal live-switch operation is safe to assume.
5. **Process-based execution has a material portability constraint.** The SimPy-style prototype uses Python generators. Suspended generator frames are not a portable, versioned checkpoint format and must not be assumed serializable or reconstructible in another scheduler.
6. **The existing benchmark protocol explicitly separates live switching from V3.0.2 benchmarking.** The benchmark evidence does not establish state-transfer correctness or live-switch feasibility.

## 3. Recommended architectural boundary

Keep three categories distinct:

- **Authoritative model state:** entities, relationships, resources, model time, pending model actions and model-level random state. This belongs to the simulation/model layer, not to a scheduler-specific backend.
- **Execution state:** scheduler queue, process continuations, event handles, internal sequence counters and scheduler-specific execution structures. This belongs to an adapter and is transferable only through an explicit, versioned capability contract.
- **Operational state:** run identity, selected scheduler, lifecycle status, timestamps, diagnostics, errors and audit history. This belongs to the runtime/orchestrator.

The runtime should own lifecycle and coordination. Adapters should expose narrow capabilities; they should not become owners of authoritative model state.

## 4. Proposed public API surface for contract design

The following names are a proposal for the API-contract review, not an approved implementation:

- `start_run(config, initial_state)`
- `pause_run(run_id)`
- `resume_run(run_id)`
- `stop_run(run_id)`
- `restart_run(run_id, restart_spec)`
- `inspect_run(run_id)` — immutable, versioned snapshot; no backend or mutable state references
- `checkpoint_run(run_id)`
- `restore_run(checkpoint)`
- `apply_state_change(run_id, command)` — validated command at a defined safe point, with atomic rejection and audit record
- `switch_scheduler(run_id, target_scheduler_id)` — preflight, safe-point transfer, validation and rollback; reject without changing the original run when any required capability or invariant is unavailable

Lifecycle transitions need an explicit state machine. At minimum, define behaviour for created, running, paused, stopped, completed and failed runs, including repeated commands, invalid transitions, concurrent requests and backend exceptions. Do not conflate stopping with successful completion.

## 5. Live-switch contract requirements

A switch must not be described as supported merely because a target backend can be constructed. A source-to-target transition is supported only when the pair can preserve all required execution semantics.

The transfer design must address:

- authoritative model state and its schema/version;
- current model clock and exact safe-point semantics;
- pending events, cancellation and rescheduling;
- stable entity/event/process identifiers;
- deterministic same-time ordering and tie-break sequence;
- random-number generator state and stream identity;
- suspended process/continuation state;
- scheduler-specific metadata needed to resume without duplication or loss;
- validation before commit and rollback if target initialization or validation fails.

A failed switch must leave the original run operational and unchanged from the defined safe point. Unsupported pairs must return a typed, inspectable result explaining the missing capability. Do not force all five schedulers into universal compatibility.

The initial compatibility matrix should explicitly test all 20 directed non-self pairs across the five schedulers. Each cell must be classified as supported, unsupported with reason, or not yet assessed. This is capability mapping, not a scheduler ranking.

## 6. Checkpoint and restore requirements

A checkpoint must be a versioned data artifact, not a serialization of arbitrary live Python objects. Define:

- schema and compatibility version;
- model-state payload and model clock;
- random-state payload;
- scheduler identity and execution-state payload, when supported;
- provenance (model/build/config versions);
- integrity validation and explicit unsupported-state errors.

Checkpoint/restore and cross-scheduler transfer are related but distinct capabilities. A scheduler may support same-scheduler checkpoint/restore without supporting cross-scheduler import.

## 7. Test and acceptance plan

Contract-first tests should cover:

1. lifecycle transition matrix, including invalid and repeated operations;
2. run isolation and concurrent access boundaries;
3. snapshot schema, immutability and absence of mutable backend references;
4. deterministic checkpoint/restore and version incompatibility;
5. state-change validation, invariant preservation, atomic rejection and audit history;
6. all 20 directed scheduler-pair outcomes;
7. trace equivalence across a successful switch, including same-time ordering and random streams;
8. injected failures at each switch phase and proof that the source run remains intact;
9. API contract tests for every public runtime method;
10. unit, property-based, integration, regression and reproducibility coverage.

CI should run the pinned Ruff quality checks and the complete Python suite. Because the Linux execution environment may not have network access or development dependencies, CI is the authoritative place for Hypothesis/Ruff checks unless a reproducible offline dependency path is established.

## 8. Recommended implementation sequence

1. Approve the runtime API and lifecycle/state ownership contract.
2. Implement lifecycle and immutable inspection without promising live switching.
3. Define versioned model-state and checkpoint contracts.
4. Implement checkpoint/restore for adapters that can prove it.
5. Implement the directed compatibility matrix and safe-point transfer protocol.
6. Add live switching only for source-target pairs that pass deterministic equivalence and rollback tests.
7. Keep unsupported pairs explicitly unsupported until their process/event semantics can be preserved.

## 9. Review decision required

The next review should settle the public API names and lifecycle semantics, the definition of a safe point, the boundary between model and execution state, and whether checkpoint/restore is a prerequisite for switching or a separate capability. The proposed names and sequence above should be treated as a concrete starting point for that review, not as a claim that the functionality already exists.

No scheduler has been selected as the winner, no default has been changed, and no live-switch capability is claimed by this review.

## 10. Implementation reconciliation — 27 December 2026

This section supersedes the earlier statement that live switching is only a proposal. The implementation branch now has a runtime-owned `switch_scheduler` transaction with the following contract:

- The operation executes under the per-run mutation gate at a completed scheduler-advance safe point.
- A cross-scheduler request is considered only when its directed matrix entry is `SUPPORTED`, a matching directed `SchedulerTransferProfile` exists, profile identity/evidence match the matrix entry, the source advertises state export and the target advertises state import.
- The caller supplies a `StateCodecRegistry`, `model_state_exporter` and `model_state_factory`. The source model is encoded through explicit codecs; the factory reconstructs a detached target model. The source RNG snapshot is cloned into a separate target RNG object.
- The source scheduler state is exported and translated through the directed profile. The target backend is initialized with detached model/RNG state and imports the translated scheduler state. Before commit, the runtime validates target tick, failure/completion status, encoded model-state equality, unchanged RNG snapshot, transfer-envelope integrity, and continuous run history.
- The run-history transition is staged as a single logical run: record switch attempt, close source segment, start target segment. The staged full history is persisted before runtime ownership changes. Only then is the target backend committed and the source backend closed. A target preparation/validation failure closes the target and leaves the source backend/model/RNG active; the failed attempt is appended to the source history. Source cleanup failure after commit is surfaced as `switched_cleanup_failed` and terminates the run rather than silently claiming a clean switch.
- `RunManifest` v2 records both initial and active scheduler IDs. Checkpoint v2 embeds the full history so restore can continue the same logical run after a scheduler change.

The generic transaction has been exercised with a deterministic fake source/target pair, including success, model-mutation rollback and checkpoint/restore after switching. This does **not** constitute evidence for any of the five production scheduler pairs. All 20 directed production pairs remain `NOT_ASSESSED`; no pair is enabled and no default scheduler is changed. Each real pair still requires a production adapter-state translator and exact trace-equivalence/failure-injection evidence before assessment as supported.

Current verification: Python Code Quality passed at `638d90b2e7903598e7c6dfa711873194867b9fea`. Full Python CI passed at immediately preceding implementation head `3f467e3dc02dc0c37f22b9b81d3f0bf7b30bbba8` with 976 tests; CI for the latest formatting/test-only head `638d90b2...` is still in progress. No PR is open.

### Verification update (27 December 2026)

The full Python CI run `51999307575` passed at code head `638d90b2e7903598e7c6dfa711873194867b9fea`: **976 tests passed**, Python source/test compilation passed, and coverage reports uploaded. Python Code Quality run `51999307675` also passed at the same head (Ruff lint and changed-file formatting).

### Expanded switch verification (27 December 2026)

The transaction tests now cover the 20-pair production gate (no unassessed target factory is invoked), successful fake-adapter commit and persisted history, checkpoint/restore after a scheduler change, and failure injection for evidence mismatch, target factory/init/import, model mutation, RNG consumption, history mutation and source cleanup. This remains fake-adapter transaction evidence, not production pair compatibility evidence. Python CI `52000343432` passed with 983 tests and compilation/coverage upload; Python Code Quality `52000388696` passed. The Python CI run for the formatting-only head remains in progress.

### Final verification update (27 December 2026)

Python CI `52000388687` and Python Code Quality `52000388696` both passed at code head `e8dde90fcc607e99e14288240a49d02af0369156`. Python CI reports 983 passing tests, successful compilation and coverage upload.

## Scheduler-pair assessment continuation — Mesa/engine hybrid (27 December 2026)

A source-level comparison confirms that Mesa recurring processes are point activations (stage priority, step index and next activation), whereas engine time-advance processes execute over positive-duration half-open intervals and are invoked at event-induced interval splits and integration boundaries. Engine time-advance processes precede discrete callbacks at shared boundaries. The shared event-queue representation therefore does not establish process-level continuation equivalence, and matching step-size/integration-step values are insufficient.

Both directed Mesa/engine pairs remain NOT_ASSESSED. No transfer translator was added and no compatibility claim is made. A restricted dual-protocol profile would require independently specified model semantics and exact uninterrupted-versus-switched traces for event splitting, integration boundaries, same-time ties, priorities and non-unit steps. This assessment does not prove impossibility or justify UNSUPPORTED. H0 CI run 52000638015 passed after earlier documentation commits; this is not scheduler-pair semantic evidence.

## Mesa/engine switch semantic evidence update (27 December 2026)

A new test module, `implementations/python/tests/test_hybrid_scheduler_pair_semantics.py`, characterizes five dual-protocol scenarios: aligned no-event equivalence, non-aligned safe-point divergence, event-split observation divergence, integration-boundary observation divergence, and differing same-time process order. This establishes that process dual-protocol support alone is not enough to support a scheduler switch. The current public runtime allows arbitrary safe-point horizons and event schedules; the required restrictions are not represented in its API. Accordingly both Mesa/engine directed pairs remain `NOT_ASSESSED`, with no translator or capability exposure. CI is pending; no result is claimed here.

## Mesa/engine uninterrupted-versus-switched trace update (27 December 2026)

The semantic test module now exercises a test-only translation between actual portable Mesa and Engine scheduler state. In a one-process, event-free, aligned-tick fixture, uninterrupted Mesa and Mesa→Engine continuation agree at tick eight. The restricted translator rejects non-aligned tick two; an explicitly unsafe translation demonstrates divergence at tick four. The module now contains eight semantic tests. The test-only translator is not registered in the runtime profile registry and does not establish production support: multiple processes, callback/event sequence semantics, RNG and runtime transaction equivalence remain unproven. Both production directions remain NOT_ASSESSED. Python Code Quality run 52006420024 passed; Python CI run 52006420079 is pending/in progress.

### Verification correction — switched-trace test fixture

The previous Python CI run `52006420079` failed one non-aligned switched-trace test because the unsafe test path still encountered an activation-alignment guard. The fixture now bypasses that guard only for the explicit unsafe counterexample, while the restricted path has a separate rejection test. Latest code commit `646e515e5629d5dff6f64f67a4da91aacb05f723`; Python Code Quality `52006619738` and Python CI `52006619742` are pending/in progress. H0 CI `52006567420` passed. No final Python test result claimed.

### Final verification — Mesa/engine switched-trace tests

Python CI run `52006619742` passed: **991 tests**, compilation passed, and the existing V2.0.5 coverage gate reported 100.00% line and branch coverage. Python Code Quality run `52006619738` passed Ruff lint and formatting. The eight semantic tests are included. H0 run `52006730227` passed lint and H0 API/property tests; scale benchmark was in progress at this update. This validates the implementation test suite, not production cross-scheduler compatibility; both Mesa/Engine directions remain NOT_ASSESSED.

## Fixed-step/Mesa candidate pair API assessment (27 December 2026)

A test-only bidirectional state translation between fixed-step and Mesa hybrid has been added for a restricted event-free, unit-step fixture. Both use point activations ordered by stage then registration order. Six tests cover exact uninterrupted-versus-switched traces in both directions, stage ordering, and rejection of non-unit steps, pending events, and prior event scheduling (including cancelled events). The translator is not registered in the production runtime, and the current public process contract does not make the event-free restriction enforceable after a switch. Runtime transaction/RNG/model-history equivalence remains outstanding. Both production matrix entries remain NOT_ASSESSED; CI is pending.

## RunContext model-history binding API

Added `RunContext.bind_history_to(*producers)`. The method validates all producer binders before mutating any, then binds each producer to the same run-scoped `RunHistoryRecorder` that is rebound across scheduler segment commits. GroupRegistry and RelationshipEpisodeLedger now emit model events; SocialInteractionEvidence and ObservationEvidenceLedger emit observations. Binding is explicit in model/provider initialization; runtime does not introspect arbitrary model objects. Tests cover producer binding and failure behaviour; CI pending.

### Run-history continuity test across target initialization

Added a runtime-level test showing the intended provider contract: each backend initialization binds its model-owned GroupRegistry through that segment's `RunContext`; a model event before the switch and a second event after the switch are both present in the same run history. `GroupRegistry.add_individual` now requires an explicit tick when recording is bound and emits `INDIVIDUAL_ADDED`. CI for these latest additions is pending.

### Latest CI verification — run-history hand-off and pair probes

Added two Hypothesis property tests (30 examples each) for bidirectional fixed-step↔Mesa restricted trace equivalence across generated process counts, stages, same-stage ordering, switch ticks and horizons. Added a runtime integration test confirming explicitly bound GroupRegistry producers append model events to one continuous run history across generic two-phase backend replacement. Timed individual additions emit `INDIVIDUAL_ADDED` and require a tick when history-bound.

Python CI `52008348505`: **1,012 passed**, compilation passed, 100.00% line/branch coverage. Python Code Quality `52008348543`: passed. V3 Prototype CI `52008314146`: 49 focused tests passed, compile and deterministic probe passed, 100% coverage. No production pair is enabled; fixed-step↔Mesa remains NOT_ASSESSED.

### Restricted scheduler-pair translators

Added `scheduler_pair_translators.py` with strict data-only mappings for fixed-step↔Mesa unit-step/event-free recurring processes and MASON↔Mesa event-only queues. The translators validate schema, identity, activation/event ordering, state payloads, callback bindings and counters; they reject unsupported recurring events/processes and irregular-event histories. Bidirectional Hypothesis trace tests (30 examples each direction for each candidate pair) plus deterministic cancellation/reschedule and same-time ordering tests are included.

No production transfer profile is registered. Scheduler-specific event-handle types and the absence of a portable handle/reference rebinding contract prevent claiming full callback/model equivalence. All 20 production pairs remain NOT_ASSESSED. Python CI `52009462946`: 1,023 tests passed, compilation passed, 100.00% line/branch coverage. Python Code Quality `52009462958`: passed Ruff.

### Affiliation evidence recorder integration

`AffiliationExperiment` now accepts/binds a `RunHistoryRecorder` and records encounter opportunities and association observations as observation records before mutating its local ledgers. The RunContext binding integration test now includes this producer. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests with 100.00% line/branch coverage and compilation; overall Python CI for the integration changes remained in progress at this update.

### Final verification — affiliation evidence recorder integration

Python CI `52010303565` passed **1,027 tests**, compilation and 100.00% line/branch coverage. Python Code Quality `52010303551` passed Ruff. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests with 100.00% line/branch coverage and compilation. The RunContext binding test now includes GroupRegistry, SocialInteractionEvidence and AffiliationExperiment; all five dynamic V3 producer ledgers have recorder support.

## D13/D14 approved scheduler-neutral contracts — implementation update (27 December 2026)

The owner approved both D13 (portable event references) and D14 (shared recurring-process protocol) and authorised implementation.

The runtime now places the stable logical run ID on `RunContext`. `PortableEventRef` (`sds-portable-event-ref-v1`) contains run ID and stable event ID, with no adapter identity or native handle. Portable MASON/Mesa callbacks receive this reference; portable cancel/reschedule methods resolve it against the active segment. Legacy callback APIs remain compatible but are not accepted as cross-scheduler evidence.

Fixed-step and Mesa now share `SchedulerNeutralProcessContext` (`tick`, `step_index`) and `SchedulerNeutralRecurringProcess`. `StepContext`/`HybridContext` are aliases; the legacy Mesa `time` property and constructor keyword remain supported. Cross-scheduler process state records require `sds-recurring-process-v1`.

The fixed-step, MASON and Mesa portable state formats are v2, with same-scheduler v1 restore compatibility retained. API, property-based, runtime pair and rollback tests have been added. Latest full Python CI and Code Quality/format verification remain pending; therefore no production pair is yet marked supported.

## D13/D14 implementation closure — restricted opt-in support

Portable event references are now implemented in PortableMasonEventScheduler, PortableHybridABM and PortableEngineHybrid. Portable callback methods deliver PortableEventRef (logical run ID + event ID + reference schema) rather than native handles. MASON offers portable one-off and recurring scheduling; Mesa and EngineHybrid offer portable one-off scheduling; all three expose portable cancellation and rescheduling. The EngineHybrid portable state schema is v2 and retains v1 same-scheduler restore.

Fixed-step and Mesa share SchedulerNeutralProcessContext (canonical tick and step_index), SchedulerNeutralRecurringProcess and protocol marker sds-recurring-process-v1. The old HybridContext.time property and time keyword remain compatible. State schemas are v2 with legacy same-scheduler restore.

The production profile factory build_restricted_scheduler_switching() provides exactly four opt-in directed pairs: fixed-step↔Mesa recurring-process, and MASON↔Mesa event-only. SchedulerRuntime accepts an injected compatibility matrix; the default matrix remains fully NOT_ASSESSED. Runtime integration tests cover successful transfer and rollback for all four directions, including model/RNG/history mutations and target-import failures. Python CI 52034045805 passed 1,062 tests, compilation and 100% line/branch coverage; Code Quality 52034497509 passed; EngineHybrid focused CI 52034497498 passed 40 tests, lint and compilation. The additional EngineHybrid v1 legacy restore test awaits the latest rerun.

## Final verification — approved scheduler-neutral contracts

Python CI 52034651628 passed 1,063 tests, compilation and 100.00% line/branch coverage. Python Code Quality 52034651683 passed Ruff lint and formatting. EngineHybrid focused CI 52034651656 passed 40 tests, lint, formatting and compilation.

The D13 portable event-reference API is implemented in MASON, Mesa and EngineHybrid. The D14 shared process/context contract is implemented in fixed-step and Mesa. The opt-in factory provides four supported directed restricted profiles; 16 remain NOT_ASSESSED. The default SchedulerRuntime compatibility matrix remains entirely NOT_ASSESSED unless the caller explicitly opts in.

 
### Review handoff

Implementation submitted in PR #73 against v3.0.3. All required PR checks passed. Python CI 52036177243: 1,069 tests, compile passed, 100% line/branch coverage. Python Code Quality 52036177150 and EngineHybrid focused CI 52036177163 passed. PR remains open and unmerged pending owner review.
