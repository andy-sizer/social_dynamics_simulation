# V3.0.3 Scheduler Adapter Lifecycle Conformance — Implementation Record 001

**Status:** Implemented and CI-verified; RUN-D1 through RUN-D8 owner-approved  
**Branch:** `v3.0.3-runtime-lifecycle-decision`  
**Date:** 26 December 2026

## 1. Purpose and authority

This record translates the approved runtime lifecycle contract into a common adapter implementation boundary. It does not create new owner decisions. Where implementation would require a new semantic choice beyond RUN-D1 through RUN-D8, the work must stop at that boundary and return the question to the owner.

All five scheduler implementations remain supported alternatives. This work does not rank them, select a winner, or change the configured default.

## 2. Audited baseline and implementation

All five adapter implementations now expose the common lifecycle surface: `initialize`, exclusive-horizon `advance_to` returning an integer action count, `current_time`, `failed`, `completion_status`, and idempotent `close`.

| Adapter | Native engine | Action count | Conservative completion/quiescence | Cleanup |
|---|---|---|---|---|
| `fixed_step` | `FixedStepABM` | Process activations (ticks × registered processes) | Active if any process is active (legacy processes default active); quiescent when no process is active; completed only when all processes explicitly report completed | Detach native scheduler |
| `mason_event` | `EventScheduler` | Executed event callbacks | Active while events remain; otherwise quiescent | Detach native scheduler |
| `simpy_process` | `Environment` | Process resumptions | Completed only when a non-empty process set has terminated; live waiters with an empty queue are quiescent | Close live generators, clear queue, detach environment |
| `mesa_hybrid_abm` | `HybridABM` | Recurring process activations and event callbacks | Active while recurring processes or events remain; otherwise quiescent | Detach native scheduler |
| `engine_hybrid` | `EngineHybrid` | Time-advance process invocations and event callbacks | Active while time-advance processes or events remain; otherwise quiescent | Detach native engine |

The process DES environment explicitly tracks registered and active processes. A process may remain alive while waiting on an event after the runnable queue becomes empty. That state is quiescent, not completed. Cross-thread event triggering and environment operations are rejected; the environment is confined to its creating thread.

The event-only and recurring schedulers do not claim scientific model completion from queue emptiness. They report quiescence when no work is currently scheduled. A future model-defined completion predicate may refine this, but is not invented by this lifecycle implementation.

## 3. Common adapter boundary implemented

The common runtime-facing adapter boundary is implemented across all five schedulers:

- `initialize(simulation_state)`: constructs/populates a fresh backend and does not advance model time.
- `advance_to(exclusive_horizon)`: validates a non-negative integer horizon, rejects backwards movement, executes strictly before the horizon, and returns a non-negative integer action count.
- `current_time`: exposes the authoritative adapter clock.
- `failed`: exposes native fail-stop state consistently.
- `completion_status`: returns `active`, `quiescent`, or `completed`; queue emptiness alone never yields `completed`.
- `close()`: idempotent cleanup, safe before or after partial initialization, and prevents backend reuse.

The runtime requires this protocol at factory registration time. An adapter that does not satisfy the protocol is rejected before run creation.

## 4. Native action counts and result semantics

The action count represents native scheduler work items executed, not social events, individuals, or model-domain transitions:

- fixed-step: one action per registered process activation per tick;
- MASON event: one action per executed event callback;
- SimPy-style process DES: one action per process resumption;
- Mesa hybrid: one action per recurring process activation or event callback;
- engine hybrid: one action per time-advance process invocation or event callback.

The immutable versioned `AdvanceResult` reports requested horizon, resulting tick, action count, and outcome `advanced`, `quiescent`, or `completed`. A failed native advancement is not converted into a zero-action success; the runtime records a terminal failure and attempts cleanup.

## 5. Cleanup semantics

The adapters own their native execution objects and are responsible for closing them. Cleanup must:
- be safe if provider construction or initialization fails part-way through;
- be idempotent;
- prevent further advancement after closure;
- release owned resources in reverse acquisition order where resources are acquired in stages;
- preserve the original initialization/advancement exception as primary if cleanup also fails.

For native in-memory schedulers with no external resources, cleanup may be implemented by detaching and clearing the adapter's native-engine reference. For generator-process DES, cleanup must also close live generator continuations where possible and must not claim successful cleanup if a generator refuses to close.

## 6. Implementation status

Completed in the current development branch:

1. Added immutable `RunSnapshot` and `AdvanceResult` records and a runtime-checkable lifecycle adapter protocol.
2. Extended all five adapters with action counts, failure reporting, conservative completion/quiescence, and idempotent cleanup.
3. Added process-DES process liveness, queue inspection, completion/quiescence and generator cleanup.
4. Added process-environment thread affinity and rejected cross-thread event triggers.
5. Replaced public live-run/backend access with runtime-owned create/start/pause/resume/advance/stop/inspect/list operations.
6. Added six-state transition enforcement, per-run non-blocking mutation locks (`RUN_BUSY`), immutable detached snapshots, failure summaries, configuration fingerprints, and terminal cleanup semantics.
7. Added runtime state-machine, failure-injection, concurrency, process-quiescence, thread-affinity and all-five-adapter conformance tests.

The implementation and applicable GitHub Actions verification are complete. Review-ready PR #69 was opened on 26 December 2026 from this branch into `v3.0.3`. It remains open and unmerged; final review and merge are reserved to the project owner.

## 7. Known semantic limits to preserve

- A fixed-step or recurring hybrid process is not complete merely because no one-off events remain.
- A process-DES environment with live suspended processes and no runnable event is quiescent, not complete.
- An event-only scheduler with no remaining events may be quiescent; it is completed only if an explicit model completion condition says so.
- The current adapters do not provide a universal scientific completion predicate. This implementation must not invent one.
- No checkpoint/restore, RNG policy, state editing, live scheduler switching, CLI/interchange, background runner, or cross-language conformance is added by this work.

## 8. Verification and progress record

The runtime lifecycle implementation and five-adapter conformance tests are committed on `v3.0.3-runtime-lifecycle-decision`.

Verified results:
- **Python CI** run `51936211306` passed on implementation/test commit `e62d6692777fda1086bc2f8c0af9f2cfb606acc0`: **776 tests passed**, Python compileall passed, and the workflow's configured V2 coverage targets reported 100.00% line and 100.00% branch coverage. These coverage percentages apply only to the configured V2 targets (`social_dynamics`, `input_validation`, `sensitivity_runner`, `targeted_interactions`, and `benchmarks.run_baseline`); they are not a claim of 100% coverage for the new runtime/adapters.
- **Python Code Quality** run `51936304837` passed on current head `9bd89dd5eafa89c1eaa1dacc3b072f819973b32e`: Ruff lint and formatting checks passed.
- **V3 Engine-Level Hybrid Prototype CI** run `51936211303` passed, including lint, formatting, engine contract tests and compile checks.
- **V3 Mesa-Style Hybrid ABM Prototype CI** run `51936304888` passed, including lint, formatting, hybrid contract tests and compile checks.

The current branch head `9bd89dd5eafa89c1eaa1dacc3b072f819973b32e` passed Python CI run `51936304846`: 776 tests passed, compileall passed, and the configured V2 coverage targets reported 100.00% line and branch coverage. Python Code Quality run `51936304837`, Engine Hybrid CI run `51936211303`, and Mesa Hybrid CI run `51936304888` also passed on the current head or its implementation-equivalent source commit.

PR #69 is open and review-ready at https://github.com/andy-sizer/social_dynamics_simulation/pull/69. GitHub currently reports the PR as mergeable with a clean merge state. No merge has been performed; merge remains subject to explicit project-owner approval.


## PR check remediation — 26 December 2026

The first PR #69 check set identified one formatting-only failure in `implementations/python/src/scheduler_runtime.py`: Ruff lint passed, but Ruff formatting requested standard line wrapping and blank-line placement. The source was reformatted without changing runtime behaviour. The final formatting correction is commit `42663fca116d07bf3a2518ce01b1e06752d62621`.

Verification on that commit (PR-triggered GitHub Actions):
- Python CI run `51938700253`: **776 tests passed**; compileall passed; coverage artifact uploaded. The workflow's configured 100% line/branch coverage remains scoped to its configured V2 targets, not the new runtime/adapters.
- Python Code Quality run `51938700252`: Ruff lint and changed-file formatting both passed.
- V3 Mesa Hybrid CI run `51938700266`: passed.
- V3 Engine Hybrid CI run `51938700289`: passed.
- V3 MASON Event Scheduler CI run `51938700299`: passed.

All five PR-triggered workflows passed on the corrected implementation commit. The PR remains open and unmerged for project-owner review.

## Current implementation reconciliation — 27 December 2026

The earlier status above is historical and is superseded for current live-switch work by branch `v3.0.3-live-scheduler-switch-implementation`. Since that milestone, runtime history is now owned by each run, `RunContext` exposes a model-facing `RunHistoryRecorder`, and checkpoint schema v2 embeds the complete canonical run history. Run manifest v2 distinguishes the initial scheduler from the active scheduler so a checkpoint after a switch can be restored without changing logical run identity.

The runtime now contains a staged two-phase `switch_scheduler` path. It requires an evidence-backed directed compatibility entry, matching transfer profile, source export/target import capability, explicit model codecs/exporter/factory, detached target model and RNG state, target import validation, exact model-state/RNG/tick checks, staged full-history persistence, then commit and source cleanup. A deterministic fake adapter pair tests successful commit, rollback when target initialization mutates model state, and checkpoint/restore continuity after a switch. Production scheduler pairs are not inferred from that fake test: all 20 real directed pairs remain `NOT_ASSESSED` until each has its own state translator and exact continuation/failure evidence.

Verification: Python Code Quality passed at `638d90b2e7903598e7c6dfa711873194867b9fea`; Python CI passed at preceding implementation head `3f467e3dc02dc0c37f22b9b81d3f0bf7b30bbba8` with 976 tests. Python CI for the latest formatting/test-only head remains in progress. This development branch has no PR and has not been merged into `v3.0.3`.

### Latest verification update (27 December 2026)

At code head `638d90b2e7903598e7c6dfa711873194867b9fea`, Python CI run `51999307575` completed successfully: **976 tests passed**, compile step passed and coverage reports uploaded. Python Code Quality run `51999307675` passed at the same head.

### Expanded switch transaction verification (27 December 2026)

The latest transaction tests cover all 20 production pair requests as safely disabled (`not_assessed`, no target factory creation), plus fake-adapter success, persisted history, checkpoint/restore continuity and failure injection at target factory, initialization, import, model state, RNG, history and source cleanup boundaries. These tests do not establish compatibility for real adapter pairs. Python CI `52000343432` passed at `48ba4e465393b9153aa4f37bb63cf17f62072b34` with 983 tests, compile step and coverage upload; Python Code Quality `52000388696` passed at `e8dde90fcc607e99e14288240a49d02af0369156`.

### Final verification update (27 December 2026)

Python CI `52000388687` passed at `e8dde90fcc607e99e14288240a49d02af0369156` with 983 tests, compilation and coverage upload. Python Code Quality `52000388696` passed at the same code head.

## Scheduler-pair assessment continuation — Mesa/engine hybrid (27 December 2026)

A source-level comparison confirms that Mesa recurring processes are point activations (stage priority, step index and next activation), whereas engine time-advance processes execute over positive-duration half-open intervals and are invoked at event-induced interval splits and integration boundaries. Engine time-advance processes precede discrete callbacks at shared boundaries. The shared event-queue representation therefore does not establish process-level continuation equivalence, and matching step-size/integration-step values are insufficient.

Both directed Mesa/engine pairs remain NOT_ASSESSED. No transfer translator was added and no compatibility claim is made. A restricted dual-protocol profile would require independently specified model semantics and exact uninterrupted-versus-switched traces for event splitting, integration boundaries, same-time ties, priorities and non-unit steps. This assessment does not prove impossibility or justify UNSUPPORTED. H0 CI run 52000638015 passed after earlier documentation commits; this is not scheduler-pair semantic evidence.

## Mesa/engine lifecycle and semantic evidence update (27 December 2026)

Added five executable dual-protocol semantic probes covering aligned no-event safe points, non-aligned safe points, events inside intervals, events on integration boundaries, and same-time process ordering. The probes demonstrate observable divergence despite a process implementing both `step` and `advance`. This reinforces that adapter lifecycle/checkpoint conformance is distinct from cross-scheduler semantic equivalence. No Mesa/engine transfer profile is registered and both directed pairs remain `NOT_ASSESSED`. CI is pending; no result is claimed.

## Mesa/engine portable-state translation probe (27 December 2026)

Added an eight-test semantic suite. It now includes an uninterrupted-versus-switched comparison using a test-only translator between the actual portable Mesa and Engine state formats. A single event-free dual-protocol process matches at an aligned switch tick; non-aligned switching is rejected by the restricted path and demonstrably diverges if that guard is bypassed. This does not establish adapter pair conformance: the fixture omits multiple processes, callback/event sequence lifecycle, RNG and runtime transaction integration. Both directed production pairs remain NOT_ASSESSED. Python Code Quality run 52006420024 passed; Python CI run 52006420079 is pending/in progress.

### Verification correction — switched-trace test fixture

Python CI run `52006420079` failed one test because the unsafe non-aligned comparison still encountered the activation-alignment guard. The test-only fixture now bypasses that guard only for the explicit unsafe counterexample and separately tests rejection by the restricted translator. Latest code commit `646e515e5629d5dff6f64f67a4da91aacb05f723`; Python Code Quality `52006619738` and Python CI `52006619742` are pending/in progress. H0 CI `52006567420` passed.

### Final verification — portable hybrid semantic probes

Python CI run `52006619742` passed with **991 tests**, compilation passed and 100.00% line/branch coverage under the existing coverage gate. Python Code Quality run `52006619738` passed Ruff lint and formatting. The eight Mesa/Engine semantic tests are included. H0 run `52006730227` passed formatting/lint and H0 API/property tests; the scale benchmark was still in progress at this update. These results do not establish production pair conformance; both directed pairs remain NOT_ASSESSED.

## Fixed-step/Mesa continuation contract comparison (27 December 2026)

Added a test-only bidirectional translator and six semantic tests for fixed-step ↔ Mesa hybrid. The adapters share point activations, integer ticks and stage/registration ordering. A unit-step, event-free two-process fixture reproduces uninterrupted traces in both directions. Mesa→fixed rejects non-unit step size, pending events and event-history sequence counts that cannot be explained by recurring process activations alone, including a cancelled event. This does not prove production lifecycle conformance: no runtime transfer profile is registered, future event creation is not constrained by the public process contract, and runtime transaction/RNG/history tests are not yet present. Both production directions remain NOT_ASSESSED; CI pending.

## Model ledger history integration

Added explicit history-recorder binding to four V3 model ledgers and a `RunContext.bind_history_to()` helper. Group/party and relationship lifecycle changes are captured as model events; interaction windows, typed interaction observations and dyadic observation reports are captured as observations. Producers record to the run history before their local ledger mutation. Model providers must explicitly bind every relevant producer; this does not automatically capture unbound or future producers. New tests cover the binding path and failure handling; CI pending.

### Recorder continuity across backend replacement

Added a test that binds model-owned GroupRegistry producers in source and target backend initialization. It records events on both sides of a generic two-phase switch and asserts that the target context appends to the same continuous run history. Timed individual registration emits `INDIVIDUAL_ADDED`; when a recorder is bound, missing ticks are rejected. This proves the explicit binding mechanism for the test adapters only; production scheduler-pair compatibility is still unassessed. CI pending.

### Latest verification — generated trace comparisons and producer hand-off

Added 30-example Hypothesis property tests in each direction for the restricted fixed-step↔Mesa fixture, including same-stage process ordering, varying switch boundaries and final horizons. Added a runtime test confirming explicitly bound model producers append to the continuous history after target backend initialization and a generic successful switch. Recorder-bound GroupRegistry now records timed individual additions.

Python CI `52008348505` passed 1,012 tests, compilation and 100.00% line/branch coverage; Python Code Quality `52008348543` passed. V3 Prototype CI `52008314146` passed 49 focused tests, compilation, deterministic probe and 100% coverage. This does not establish production adapter conformance or enable a pair.

### Restricted pair translator conformance probes

Added source translators for fixed-step↔Mesa unit-step/event-free recurring processes and MASON↔Mesa one-off event-only queues. State schema, process identity/order, activation timing/generation/sequence, event ID/time/priority/sequence/generation, callback binding and counter invariants are validated. Recurring MASON events and Mesa recurring processes are explicitly rejected by the event-only profile. Hypothesis trace-equivalence tests run 30 generated examples per direction for each pair, with deterministic cancellation/reschedule and same-time ordering checks.

These translators are not registered in runtime profiles. Scheduler-specific event-handle classes and missing portable handle rebinding mean callbacks that hold or manipulate handles cannot yet be proven equivalent. All production pairs remain NOT_ASSESSED. Python CI `52009462946` passed 1,023 tests, compilation and 100% line/branch coverage; Python Code Quality `52009462958` passed.

### Fifth dynamic model-history producer

Added explicit recorder support to `AffiliationExperiment`: encounter opportunities and association observations enter run history before the evidence ledger is mutated. RunContext binding tests now include this producer. Dedicated CI `52010303597` passed 30 tests, 100% line/branch coverage and compilation; full Python CI was still running at this update. H0Ledger remains a static scenario-input snapshot, and registry_event_adapters is a read-only projection rather than a producer.

### Final verification — complete V3 evidence producer recorder support

Python CI `52010303565` passed 1,027 tests, compilation and 100.00% line/branch coverage; Python Code Quality `52010303551` passed. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests with 100.00% coverage and compilation. Five dynamic V3 producer ledgers now support recorder binding. Static H0 input is treated as model/configuration state, not a live producer; V2 social dynamics remains unchanged.

## D13/D14 adapter contract implementation update (27 December 2026)

Owner approval received for D13 and D14. The adapter integration now binds each portable event API to the stable logical run identity from `RunContext`. Portable event callbacks receive a `PortableEventRef`, never the native adapter handle; event identity remains stable across supported translation. MASON supports portable one-off/recurring events; Mesa supports portable one-off events. Both resolve portable cancellation/rescheduling requests in the active scheduler segment.

Fixed-step and Mesa recurring activations now receive the same `SchedulerNeutralProcessContext`. The `tick` field is canonical, `step_index` is explicit, and the old Mesa `time` property/keyword remains a compatibility alias. Cross-scheduler transfer requires a versioned process protocol marker and process-owned state.

Portable fixed-step, MASON and Mesa state schemas are v2; legacy v1 same-scheduler restore remains supported. Runtime pair integration and rollback tests have been added. Latest complete CI and formatting verification remain pending; all production pair statuses remain NOT_ASSESSED.

## D13/D14 implementation closure and restricted profiles

PortableEventRef is implemented in MASON, Mesa and EngineHybrid event adapters. It is a run-scoped stable event identity, not a native handle. Portable callbacks receive it, and active adapters resolve portable cancel/reschedule operations. MASON supports portable one-off and recurring callbacks; Mesa and EngineHybrid support portable one-off callbacks. EngineHybrid state v2 preserves v1 same-scheduler restore. SimPy logical-process event/waiter state already uses stable IDs and data records.

Fixed-step and Mesa use the same SchedulerNeutralProcessContext and SchedulerNeutralRecurringProcess contract. Cross-scheduler transfer requires the explicit process protocol marker and versioned process state.

The opt-in factory now returns four supported directed profiles (fixed-step↔Mesa and MASON↔Mesa, each under its restricted feature profile); 16 directed pairs remain NOT_ASSESSED. The default runtime matrix remains entirely NOT_ASSESSED. End-to-end tests cover all four directions and inject target initialization, import, model-state, RNG and history failures to prove source preservation. Python CI 52034045805 passed 1,062 tests with compilation and 100% line/branch coverage; EngineHybrid focused CI 52034497498 passed 40 tests, lint and compilation. Final reruns for the additional EngineHybrid legacy-v1 test are pending.

## Final verification — D13/D14 adapter contracts

Python CI 52034651628 passed 1,063 tests, compilation and 100% line/branch coverage. Python Code Quality 52034651683 passed. EngineHybrid focused CI 52034651656 passed 40 tests, lint, formatting and compilation.

MASON, Mesa and EngineHybrid implement PortableEventRef for portable callbacks. Fixed-step and Mesa share the versioned recurring-process/context protocol. Four directed restricted profiles are supported through explicit opt-in; 16 remain NOT_ASSESSED, and the default runtime matrix remains entirely NOT_ASSESSED.

 
### Review handoff

PR #73 contains the approved D13/D14 adapter contract implementation. All required PR checks passed; Python CI passed 1,069 tests with compilation and 100% line/branch coverage, Code Quality passed, and EngineHybrid focused CI passed 40 tests. The PR is open and unmerged pending owner review.


## Fixed-step process lifecycle aggregation — 29 December 2026

The fixed-step process contract now permits an optional `completion_status` declaration. A process that does not expose this property is conservatively treated as `active`, preserving existing process behaviour. The scheduler reports:

- `active` if any registered process reports active or an invalid status;
- `completed` only if every registered process explicitly reports completed;
- otherwise `quiescent`.

The SW-D15 `MasonEventPumpProcess` reports active while its portable MASON queue contains pending events and quiescent when the queue is empty. Queue emptiness does not imply model completion. This makes the fixed-step event-only profile's lifecycle status consistent with the MASON adapter without changing the lifecycle semantics of ordinary fixed-step processes.
