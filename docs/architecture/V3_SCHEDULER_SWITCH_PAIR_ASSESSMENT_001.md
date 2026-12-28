# V3 Scheduler Switch Pair Assessment Register 001

**Status:** Eight restricted directed pairs supported by explicit opt-in profiles; default runtime matrix remains NOT_ASSESSED  
**Date:** 29 December 2026  
**Branch:** `v3.0.4-swd15-mason-fixed-step-assessment`

## Purpose and decision rule

This register enumerates the 20 directed, non-self scheduler pairs. It is an assessment worklist, not a ranking. The default runtime matrix remains NOT_ASSESSED for all 20 pairs. The explicit opt-in factory build_restricted_scheduler_switching() marks exactly eight directed pairs SUPPORTED under narrow feature profiles; the other 12 remain NOT_ASSESSED. This is not a ranking and does not change any scheduler default.

A pair may be marked `SUPPORTED` only after:
1. a versioned directed transfer profile translates the source adapter state into the target adapter state;
2. the source and target model/process/callback factories can reconstruct the same authoritative model state without side effects;
3. tick/time, pending-event lifecycle, cancellation/rescheduling, deterministic same-time ordering, process suspension/activation and RNG stream state are preserved;
4. exact continuation traces match an uninterrupted reference run over representative edge cases; and
5. failure injection at every preparation/validation/commit phase proves that the source remains usable before commit and the run history remains complete.

A pair may be marked `UNSUPPORTED` only with a specific, evidenced semantic incompatibility. No pair is currently marked unsupported.

## Adapter state contracts

| Scheduler ID | Portable state schema | Principal continuation data |
|---|---|---|
| `fixed_step` | `fixed-step-state-v2` | Tick, process identity, stage, registration order and versioned process-owned state |
| `mason_event` | `mason-event-queue-v2` | Current time, event IDs, time, priority, insertion sequence, generation, interval and callback bindings |
| `simpy_process` | `logical-process-environment-v1` | Stable logical-process IDs/types, factory payloads, process state, suspension reason, event/waiter state and queued resumptions |
| `mesa_hybrid_abm` | `mesa-hybrid-continuation-v2` | Model time, step size, process identity/stage/step index/state, next activation and irregular event queue |
| `engine_hybrid` | `engine-hybrid-continuation-v2` | Model time, integration step/boundary, time-advance process state and irregular event queue |

The schemas are deliberately scheduler-specific. Same-scheduler checkpoint import/export support does not imply cross-scheduler compatibility.

## Directed pair register

| Source → target | Status | Principal assessment gap |
|---|---|---|
| `fixed_step` → `mason_event` | SUPPORTED — opt-in SW-D15 event-pump profile | Only the single stage-0, registration-order-0 MASON event-pump process; no other fixed-step process; portable integer-time queue and callback bindings. |
| `fixed_step` → `simpy_process` | NOT_ASSESSED | Map stage-based step processes into logical-process continuations without inventing suspension or event-wait state. |
| `fixed_step` → `mesa_hybrid_abm` | SUPPORTED — opt-in D14 restricted profile | Only unit-step, event-free recurring processes declaring sds-recurring-process-v1; versioned process state and stage/registration order are preserved. |
| `fixed_step` → `engine_hybrid` | NOT_ASSESSED | Map discrete tick processes to integration-boundary execution without changing time semantics. |
| `mason_event` → `fixed_step` | SUPPORTED — opt-in SW-D15 event-pump profile | Portable event-only queue transferred into the sole fixed-step event pump; no arbitrary fixed-step process topology. |
| `mason_event` → `simpy_process` | NOT_ASSESSED | Convert callback event lifecycle into logical-process resumptions and event waiters while preserving cancellation and same-time ordering. |
| `mason_event` → `mesa_hybrid_abm` | SUPPORTED — opt-in D13 event-only profile | One-off events only; portable event references required; recurring MASON events and Mesa recurring processes are rejected. |
| `mason_event` → `engine_hybrid` | SUPPORTED — opt-in D13 event-only profile | One-off events only; portable references, callback bindings, event IDs, insertion sequence, priority and generation transfer; EngineHybrid must have no time-advance processes. |
| `simpy_process` → `fixed_step` | NOT_ASSESSED | Logical-process suspension, waiter ordering and resume payloads have no general fixed-step process representation. |
| `simpy_process` → `mason_event` | NOT_ASSESSED | Translate process continuation and event waits into callback/event records without losing process identity or wake-up causality. |
| `simpy_process` → `mesa_hybrid_abm` | NOT_ASSESSED | Map logical-process suspension/resumption into staged hybrid activations and irregular events. |
| `simpy_process` → `engine_hybrid` | NOT_ASSESSED | Map logical-process suspension/resumption onto integration-boundary execution and irregular event scheduling. |
| `mesa_hybrid_abm` → `fixed_step` | SUPPORTED — opt-in D14 restricted profile | Only unit-step, event-free recurring processes declaring sds-recurring-process-v1; versioned process state and stage/registration order are preserved. |
| `mesa_hybrid_abm` → `mason_event` | SUPPORTED — opt-in D13 event-only profile | One-off events only; portable event references required; Mesa recurring processes are rejected. |
| `mesa_hybrid_abm` → `simpy_process` | NOT_ASSESSED | Convert stage/step/next-activation state into logical-process suspension and event-wait state. |
| `mesa_hybrid_abm` → `engine_hybrid` | NOT_ASSESSED | Both are hybrid, but step-size, integration boundary, process activation and event queue semantics need an exact mapping. |
| `engine_hybrid` → `fixed_step` | NOT_ASSESSED | Continuous integration state and next integration boundary cannot be assumed equivalent to discrete fixed ticks. |
| `engine_hybrid` → `mason_event` | SUPPORTED — opt-in D13 event-only profile | One-off events only; portable references and callback bindings transfer; EngineHybrid must have no time-advance processes. |
| `engine_hybrid` → `simpy_process` | NOT_ASSESSED | Convert integration processes/boundaries into logical-process suspension and resume semantics. |
| `engine_hybrid` → `mesa_hybrid_abm` | NOT_ASSESSED | Reconcile integration step/boundary with Mesa step size and process activation timing; no equivalence is assumed. |

## Current implementation support

The runtime now provides:
- an explicit SchedulerTransferProfile registry for directed JSON-only state translators;
- build_restricted_scheduler_transfer_profiles() and build_restricted_scheduler_switching() for six evidence-backed restricted profiles and an opt-in matrix;
- optional compatibility-matrix injection into SchedulerRuntime; default runtimes remain fully NOT_ASSESSED;
- evidence matching between a profile and a `SUPPORTED` matrix entry;
- staged target construction with detached model state and RNG;
- target tick, model-state and RNG validation before commit;
- append-only history staging/persistence before backend replacement;
- source-preserving rollback on target preparation/validation failure; and
- run-manifest v2 plus checkpoint v2 for provenance/history continuity.

Generic fake-adapter tests validate transaction mechanics, and the restricted pair integration tests now exercise actual MASON/Mesa and fixed-step/Mesa backends. The eight SUPPORTED statuses apply only when an application explicitly uses the opt-in profile/matrix factory; a default SchedulerRuntime still has no supported pair. The other 12 directed pairs remain NOT_ASSESSED.

## Next assessment work

For each directed pair, implement the adapter-state translator only after reviewing the exact export/import invariants, then build pair-specific uninterrupted-vs-switched trace tests. Test same-time ties, recurring events, cancellation/rescheduling, process lifecycle, quiescence, clock boundaries, RNG streams, and rollback. Record evidence references in both the transfer profile and compatibility matrix. Do not infer support from matching field names or from passing same-scheduler checkpoint tests.

## Runtime gating and transaction test evidence — 27 December 2026

A runtime test now iterates across all 20 directed production pairs. For every pair, the runtime returns `not_assessed`, retains the source scheduler, and does not invoke the target scheduler factory. This proves that the current production matrix cannot accidentally switch an unassessed pair.

The generic two-phase transaction test suite uses deterministic fake adapters and covers successful commit with persisted continuous history, checkpoint/restore after the scheduler identity changes, target-factory failure, target-initialization failure, target-import failure, target model mutation, target RNG consumption, target history mutation, source cleanup failure after commit, and evidence mismatch. These tests validate transaction mechanics and rollback boundaries; they are not evidence for any real scheduler pair's semantic compatibility.

Python CI run `52000343432` passed at `48ba4e465393b9153aa4f37bb63cf17f62072b34`: **983 tests passed**, compile step passed and coverage reports uploaded. Python Code Quality run `52000388696` passed at `e8dde90fcc607e99e14288240a49d02af0369156`. The Python CI run for that formatting-only head was still in progress at the time of this update.

### Final verification update (27 December 2026)

Python CI run `52000388687` passed at code head `e8dde90fcc607e99e14288240a49d02af0369156`: **983 tests passed**, compile step passed and coverage reports uploaded. Python Code Quality run `52000388696` passed at the same code head.

## Focused production contract comparison — Mesa hybrid ↔ engine hybrid (27 December 2026)

A source-level comparison was completed for both directions of the Mesa/engine hybrid pair. This is a contract assessment, not a compatibility result.

**Mesa hybrid execution contract (mesa-hybrid-continuation-v1):**
- Each registered process exposes a point-in-time step(HybridContext(time, step_index)) operation.
- Each process has an integer stage; that stage is used as the priority for its recurring activation.
- A process is rescheduled at time + step_size after each activation. Its continuation includes process step index and the exact next activation (time, priority, sequence, generation).
- Irregular one-off callbacks and recurring process activations share one priority queue ordered by time, priority and insertion sequence.

**Engine hybrid execution contract (engine-hybrid-continuation-v1):**
- Each registered process exposes advance(AdvanceContext(start_time, end_time)) over a positive-duration half-open interval.
- The engine calls every time-advance process whenever time moves, including when an irregular event splits an integration interval; it also advances at integration-grid boundaries.
- At a shared boundary, time-advance processes run before discrete callbacks. The next integration boundary and integration step are explicit continuation state.
- Engine process records preserve registration order and process-owned state, but do not contain Mesa-style per-process activation time, stage, step index or recurring queue entry.

**Assessment for both directions:** the common irregular-event record shape is not enough to establish process equivalence. Mesa point activations and engine interval advancement are different execution semantics. In particular, an engine event can split an interval and cause every time-advance process to receive a partial interval; Mesa does not automatically invoke every recurring process at such an event time. Conversely, mapping Mesa stage/step-index/next-activation state into engine time-advance processes would require an explicit process adapter with a proven interpretation of each activation as interval evolution. Equal values of step_size and integration_step do not remove event-driven interval splitting, priority/order, or process-lifecycle differences.

A restricted profile might eventually be possible for dual-protocol model processes under declared constraints (including event-splitting behaviour, interval composability, activation phase, same-time ordering and callback semantics). No such dual-protocol contract or exact trace evidence currently exists. A generic field-copy translator would be unsafe and is not implemented.

**Disposition:** mesa_hybrid_abm → engine_hybrid and engine_hybrid → mesa_hybrid_abm remain NOT_ASSESSED. This comparison does not justify marking either pair UNSUPPORTED: it identifies concrete proof obligations rather than proving impossibility. No production transfer profile was registered and no compatibility gate was relaxed.

**Next bounded work:** define a small shared semantic scenario and dual-protocol process fixture only if its model semantics can be stated independently of either scheduler; compare uninterrupted and switched traces around (1) an event inside an integration interval, (2) an event exactly on an integration boundary, (3) same-time process/event ties, (4) differing process stages/priorities, and (5) non-unit step sizes. If a sound restricted profile cannot be specified without changing the model's meaning, retain NOT_ASSESSED and record the limitation rather than forcing a translator.

### CI status refresh — 27 December 2026

V3 Collective Action H0 CI run 52000638015 completed successfully after the preceding documentation commits. All job steps passed, including formatting/lint, H0 API and property tests, the non-gating scale benchmark and source/test compilation. This is repository integration evidence only; it is not scheduler-pair semantic evidence. The Python CI and Python Code Quality results recorded above remain the latest scheduler-implementation verification; no new Python test run was triggered by this documentation-only update.

## Executable Mesa/engine semantic probes — 27 December 2026

Added `implementations/python/tests/test_hybrid_scheduler_pair_semantics.py` with a dual-protocol process fixture and five executable probes:

1. **Aligned no-event baseline:** with step size and integration step both four ticks, the process state agrees at aligned safe points (the fixture reaches the same value at tick eight).
2. **Non-aligned safe point:** at tick five, Mesa has performed two point activations while the engine has advanced five units of interval time; process state differs (eight versus five).
3. **Event inside an integration interval:** an event at tick two observes different process state (four in Mesa, two in Engine), even though the final process state at tick four agrees.
4. **Event on an integration boundary:** when the Mesa process stage precedes the event priority, the Mesa callback observes the next point activation while the Engine callback observes only the interval just completed (eight versus four).
5. **Same-time process ordering:** Mesa orders activations by stage then registration order; Engine time-advance processes follow registration order.

These are deliberate counterexamples, not failed tests. They show that a dual-protocol process alone is insufficient to guarantee equivalence. A restricted profile would need at least aligned switch horizons, event placement/observability restrictions, compatible process ordering, and a model-level contract for whether events observe pre- or post-activation state. No such restrictions are currently part of the public runtime contract, so no translator or pair enablement has been added. Both Mesa/engine directions remain `NOT_ASSESSED`; the other 18 pairs are unchanged.

The tests are committed but CI has not yet been observed for this test commit. Results must be recorded only after the workflow completes.

## Uninterrupted-versus-switched trace probes — implementation update (27 December 2026)

The semantic test fixture now also exercises a test-only Mesa-to-Engine state translator over the actual portable scheduler state classes. It is intentionally restricted to one dual-protocol process, no active events, and aligned safe-point ticks. The tests show:

- An uninterrupted Mesa run and a Mesa→Engine continuation produce the same process state at tick eight when switching at aligned tick four in the event-free fixture.
- The restricted translator rejects a switch at non-aligned tick two.
- A deliberately unsafe translation that ignores this guard produces a different trace at tick four (uninterrupted Mesa state four; switched Engine state six).

Together with the prior probes, the module now contains eight tests: aligned baseline, aligned switch equivalence, alignment rejection, non-aligned switch divergence, non-aligned horizon divergence, event-split observation divergence, integration-boundary observation divergence, and same-time process-order divergence.

This is a test-only restricted translator, not a production `SchedulerTransferProfile`. It does not cover multiple processes, callback creation during process execution, event history/sequence semantics, event cancellation/rescheduling, RNG, or the runtime transaction. The aligned equivalence result is therefore only a bounded fixture result and is not sufficient to mark either production direction supported. Both Mesa/engine directions remain `NOT_ASSESSED`.

CI: Python Code Quality run `52006420024` passed (Ruff lint and formatting). Python CI run `52006420079` (run 1448) is still in progress/queued at this documentation update; no test result is claimed for the eight-test version yet. An earlier test run failed on the first draft of the non-aligned counterexample because the test called the restricted translator without bypassing its alignment guard; the fixture was corrected to separately assert rejection by the restricted path and demonstrate divergence only through an explicitly unsafe test path.

### Verification correction — latest test commit (27 December 2026)

The first switched-trace CI attempt (`52006420079`) failed one test because the deliberately unsafe non-aligned counterexample still encountered a second alignment guard in the test-only translator. The fixture now bypasses both alignment guards only for the explicitly unsafe comparison, while a separate test asserts that the restricted path rejects the same non-aligned state. The latest code commit is `646e515e5629d5dff6f64f67a4da91aacb05f723`; Python Code Quality and Python CI runs `52006619738` and `52006619742` are queued/in progress. H0 CI run `52006567420` passed. No final test result is claimed yet.

### Final verification — eight-test semantic suite (27 December 2026)

Latest code commit `646e515e5629d5dff6f64f67a4da91aacb05f723` passed Python CI run `52006619742`: **991 tests passed**, compile step passed, and the existing V2.0.5 coverage gate reported **100.00% line and 100.00% branch coverage**. Python Code Quality run `52006619738` passed Ruff lint and formatting. The new eight-test Mesa/Engine semantic suite is included in this successful run. V3 Collective Action H0 CI run `52006730227` has passed formatting/lint and H0 API/property tests; its non-gating scale benchmark was still in progress at this update. These results validate the test suite and existing workflows; they do not establish production pair compatibility. Both Mesa/engine directions remain `NOT_ASSESSED`.

## Focused production contract comparison — fixed-step ↔ Mesa hybrid (27 December 2026)

A second candidate pair has been examined: `fixed_step` and `mesa_hybrid_abm`. Their recurring process semantics are substantially closer than the Mesa/Engine pair: both invoke point-activation processes ordered by integer stage and registration order, and both use integer tick time. A restricted mapping is possible when Mesa `step_size == 1` and the run has no event scheduling history.

A test-only bidirectional translator and six tests were added in `implementations/python/tests/test_fixed_step_mesa_pair_semantics.py`:
- Fixed-step → Mesa and Mesa → fixed-step both reproduce the uninterrupted process trace in a two-process fixture whose registration order differs from stage execution order.
- The translators preserve per-process identity, registration order, stage, state schema and process-owned state; Mesa activation sequence values are reconstructed in stage/registration execution order.
- Mesa → fixed-step rejects non-unit step size, pending events, and event history even when a scheduled event was subsequently cancelled. The event-history guard checks that the Mesa next-sequence counter equals the exact recurring-process-only count `process_count * (tick + 1)`; extra sequence consumption means an event has been scheduled, completed or cancelled and the restricted mapping is refused.

This is bounded evidence for a possible restricted profile, not a production transfer profile. The test-only translator is not registered with `SchedulerTransferProfileRegistry`, and no compatibility matrix entry was changed. The fixture does not establish that production model processes cannot create event side effects after switching, nor does it cover full runtime transaction, RNG/model-history or all production provider semantics. Both directed production pairs remain `NOT_ASSESSED` pending a production-level contract that makes the event-free restriction enforceable, and exact runtime-level uninterrupted-versus-switched tests.

CI for this new test module is pending at the time of this update.

## Run-history producer integration — V3 model ledgers (27 December 2026)

Extended the run-history integration beyond the recorder API. `RunContext.bind_history_to(*producers)` now explicitly binds model producers exposing `bind_history_recorder()`, validates the complete producer set before binding any, and rejects contexts without a history recorder. The following V3 ledgers now support optional recorder binding and append to the logical run history:
- `GroupRegistry`: group/party lifecycle and membership changes as `model_event` records.
- `RelationshipEpisodeLedger`: relationship start/end as `model_event` records.
- `SocialInteractionEvidence`: observation windows and typed interaction observations as `observation` records.
- `ObservationEvidenceLedger`: dyadic observation reports as `observation` records, timestamped when the sampling window closes.

Recorder calls occur before local ledger mutation so a rejected history append does not leave that ledger partially changed. Wiring is explicit: the run's process/provider initialization should call `run_context.bind_history_to(...)` for the ledgers owned by the model. The runtime does not recursively inspect arbitrary model objects, and complete history still depends on all relevant producers being bound and all other event/observation producers using the recorder. Tests were added for binding, capture and failure behaviour; CI is pending.

### Run-history verification extension — timed individual registration and segment hand-off

The group registry now records `INDIVIDUAL_ADDED` when a tick is supplied. When a run-history recorder is bound, the tick is mandatory; this prevents dynamic individual additions from silently bypassing the logical-run event history. A runtime integration test now binds group registries in both source and target backend initialization, records an individual/group event before switching, performs a two-phase scheduler switch, then records another group event in the target segment. It asserts that both segments' model events remain in one ordered run history. This verifies the recorder hand-off for an explicitly bound producer, not automatic discovery of every model producer. CI for the new test changes is pending.

### Latest verification — property-based trace equivalence and history hand-off (27 December 2026)

Added two Hypothesis property tests (30 examples each) for the restricted fixed-step↔Mesa event-free, unit-step translator. They vary process counts, stage assignments (including equal-stage ties), switch ticks and final horizons, and compare the combined pre-/post-switch per-process traces with uninterrupted execution in both directions. Also added a runtime test showing an explicitly bound GroupRegistry records events before and after a generic two-phase switch into one continuous run history; timed individual additions now emit `INDIVIDUAL_ADDED` and require a tick while recorder-bound.

Verification: Python CI run `52008348505` passed **1,012 tests**, source/test compilation, and 100.00% line and branch coverage. Python Code Quality run `52008348543` passed Ruff lint and formatting. V3 Python Prototype CI run `52008314146` passed **49 focused group/schedule tests**, compilation and deterministic example probe, with its 100% coverage gate satisfied. The fixed-step↔Mesa translator remains test-only; both production directed pairs remain `NOT_ASSESSED`. These fixture tests are not production pair evidence.

## Restricted pair translators — fixed-step/Mesa and MASON/Mesa (27 December 2026)

Added `implementations/python/src/scheduler_pair_translators.py` with four explicit, schema-checked state translators:
- `fixed_step_to_mesa_hybrid` and `mesa_hybrid_to_fixed_step`: only unit-step Mesa state, no pending or prior irregular-event scheduling, and process activations exactly aligned to the next fixed tick. Process registration identities, state schemas, process-owned JSON state, stage/registration order, activation generations and canonical queue sequences are validated.
- `mason_event_to_mesa_event_only` and `mesa_event_only_to_mason`: only one-off event queues; MASON recurring events and Mesa recurring processes are rejected. Event IDs, time, priority, insertion sequence, generation, callback identity/schema/payload and next-ID counters are preserved and validated.

Tests now use these source translators rather than test-local mapping functions. The fixed-step/Mesa suite has bidirectional Hypothesis trace tests (30 generated examples per direction), including equal-stage ordering, varying process counts and switch boundaries. The MASON/Mesa event-only suite has bidirectional Hypothesis trace tests (30 examples per direction), deterministic same-time priority/insertion-order checks, cancellation/rescheduling state and trace checks, and explicit rejection of recurring mechanisms and non-portable nested callback payloads.

**These translators are not registered as runtime transfer profiles.** Production compatibility remains blocked by scheduler-specific event-handle types (`event_scheduler.EventHandle` versus `hybrid_abm.EventHandle`), the absence of a portable model-held handle/reference rebinding contract, and callback-factory semantics that may depend on the receiving scheduler's handle type. The event-only tests deliberately use callbacks that ignore handles; they therefore do not prove production callback equivalence. Fixed-step/Mesa tests likewise do not prove that production processes are scheduler-neutral. No compatibility-matrix entries changed; all 20 directed production pairs remain `NOT_ASSESSED`.

Verification: Python CI `52009462946` passed **1,023 tests**, compilation, and 100.00% line and branch coverage under the existing CI coverage gate. Python Code Quality `52009462958` passed Ruff lint and formatting. The earlier V3 Prototype CI `52008314146` passed 49 focused group/schedule tests, compilation, deterministic probe and its 100% coverage gate.

## Open owner decisions required for production pair enablement

The restricted translators expose two missing cross-adapter contracts. Owner Decision Packet `V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md` requests D13 (portable event references/callback handle semantics) and D14 (shared scheduler-neutral recurring-process/context protocol). Both are pending. The event-only MASON/Mesa tests intentionally ignore native handles, and the fixed-step/Mesa tests use a dual-context fixture; neither proves the production contracts. Do not register a production transfer profile or change any compatibility-matrix status until these decisions are resolved and the corresponding runtime/trace evidence passes.

## Additional candidate review — fixed-step ↔ MASON recurring events

A source-contract comparison identifies a possible restricted mapping between fixed-step recurring processes and MASON recurring events:

- Fixed-step invokes each process at every integer tick, ordered by stage then registration order.
- MASON supports fixed-rate recurring events, with recurring time advanced from the prior scheduled time, and queue ordering by time, priority then insertion sequence.
- A candidate mapping would require MASON events to have interval exactly 1, start at the next fixed tick, priority equal to process stage, and insertion sequence matching stage/registration order. The reverse direction would require no MASON one-off events and no event cancellation/rescheduling history.

This is only a candidate, not a proven mapping. Process callbacks would need the shared scheduler-neutral recurring-process contract proposed in D14; process-owned state and step index would need an authoritative portable representation; callback/event references and cancellation semantics would need the portable reference contract proposed in D13. No translator or semantic test was added for this pair, and neither directed matrix entry changes from NOT_ASSESSED. The D13/D14 owner decisions therefore gate this candidate as well.

### Run-history producer inventory extension — affiliation evidence (27 December 2026)

The dynamic V3 producer inventory now includes five recorder-bindable ledgers: GroupRegistry (including timed individual additions), RelationshipEpisodeLedger, SocialInteractionEvidence, ObservationEvidenceLedger, and AffiliationExperiment. AffiliationExperiment records encounter opportunities and association observations as run-history observations, appending to history before local mutation. A provider can bind it with the same `RunContext.bind_history_to(...)` call as the other ledgers.

The remaining reviewed modules have different roles: H0Ledger is an immutable scenario-input snapshot rather than a live event producer; its supplied coordination/outcome/distribution records belong in initial model state/config provenance when used. `registry_event_adapters.py` is a read-only projection of registry events already captured by their source ledgers. The V2 `social_dynamics.py` model was left untouched. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests with 100.00% line/branch coverage and compilation. Overall Python CI for the integration test additions was still running at this update.

### Final verification — complete dynamic producer set (27 December 2026)

Python CI `52010303565` passed **1,027 tests**, source/test compilation, and 100.00% line and branch coverage under the existing CI gate. Python Code Quality `52010303551` passed Ruff lint and formatting. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests with 100.00% line/branch coverage and compilation. The dynamic producer integration test now binds GroupRegistry, SocialInteractionEvidence and AffiliationExperiment through one RunContext; the separate producer suites cover RelationshipEpisodeLedger and ObservationEvidenceLedger. Five dynamic V3 evidence/state ledgers now support recorder binding. H0Ledger remains static input; registry_event_adapters remains read-only; V2 social_dynamics.py was not modified.


## Approved cross-scheduler API contracts — D13 and D14

The owner approved both recommendations on 27 December 2026. The implementation foundation is present:

- **D13:** `PortableEventRef` (`sds-portable-event-ref-v1`) identifies an event by logical run ID and stable event ID. Portable callback APIs in MASON and Mesa deliver this reference rather than native handles. Cancel/reschedule resolves the reference against the active segment. Portable event records carry an explicit reference-protocol version.
- **D14:** fixed-step and Mesa now share `SchedulerNeutralProcessContext` (`tick`, `step_index`) and the `SchedulerNeutralRecurringProcess` protocol. The legacy `time` property and `HybridContext(time=...)` constructor remain compatible. A process must declare `sds-recurring-process-v1` to be eligible for cross-scheduler transfer.
- Fixed-step and Mesa portable state schemas are v2. MASON portable event state is v2. v1 same-scheduler restore remains accepted where implemented; v1 state does not satisfy the new cross-scheduler protocol requirements.
- Directed translators now reject event records without D13 references and recurring processes without D14 protocol declarations.

New tests exercise the API contracts, property-based trace equivalence, both directions of the two restricted candidate pairs, runtime model/RNG/history preservation, and target-initialization rollback. CI reruns are in progress after fixes to initial integration failures. **All 20 production compatibility-matrix entries remain NOT_ASSESSED until the latest complete Python CI and Code Quality/format checks pass and the evidence is reviewed.** No production profile is yet enabled.


### Restricted profile factory

`build_restricted_scheduler_transfer_profiles()` now returns four explicit directed profiles for the two bounded candidates: fixed-step↔Mesa recurring processes (D14) and MASON↔Mesa event-only queues (D13). Each profile binds a versioned source/target schema, translator and evidence references. The factory does not mutate the compatibility matrix or enable any pair. Runtime integration tests assess candidate entries only within isolated test runtimes to exercise actual transfer transactions; the default production matrix remains unchanged.

Python CI `52032910768` passed 1,039 tests, compilation and the 100% line/branch coverage gate; Code Quality `52032910766` passed Ruff and formatting. Follow-up tests now cover target-initialization rollback in all four directed candidates and verify the profile factory does not auto-enable pairs. Their reruns `52033369352` and `52033369363` were in progress at this update. Keep all 20 production matrix entries NOT_ASSESSED until these reruns complete successfully and evidence is reviewed.

## D13 extension — EngineHybrid portable event references (27 December 2026)

PortableEngineHybrid now implements the same PortableEventRef contract as MASON and Mesa for registered one-off callbacks. Its portable API provides schedule_portable_at, cancel_portable, and reschedule_portable; callback functions receive the data-only run-scoped reference rather than a native engine handle. Engine state is engine-hybrid-continuation-v2, and same-scheduler v1 restore is retained. EngineHybridSchedulerBackend binds the logical run ID before event providers execute. Tests cover reference delivery, wrong-run rejection, portable state restore/rescheduling, and legacy v1 restoration. EngineHybrid is not included in the four supported cross-scheduler profiles; no EngineHybrid pair is claimed compatible. SimPy logical-process state already records stable event IDs and waiter process IDs without serializing native scheduler handles.

## Restricted-pair runtime evidence and opt-in configuration

The opt-in factory returns four directed profiles only: fixed-step↔Mesa recurring-process transfer under D14, and MASON↔Mesa one-off event transfer under D13. It also returns a compatibility matrix marking those four profiles SUPPORTED; all remaining 16 entries stay NOT_ASSESSED. SchedulerRuntime accepts the matrix explicitly, while its default matrix remains fully NOT_ASSESSED.

Runtime tests exercise uninterrupted-versus-switched execution for all four directions and verify model state, RNG snapshot, run identity and continuous history. Failure injection covers target initialization, target import, target model mutation, target RNG consumption and target history mutation in all four directed candidates; in each case the source run remains active and can continue. The production profile factory is tested to expose exactly those four restricted pairs and no others.

Python CI run 52034045805 passed 1,062 tests, source/test compilation and 100.00% line/branch coverage. EngineHybrid-specific CI 52034497498 passed 40 focused tests, lint and compilation. The EngineHybrid test was then extended to cover v1 legacy restoration; the latest full CI and EngineHybrid/Code Quality reruns for that final test addition are pending. No EngineHybrid cross-scheduler pair is enabled.

 
## Final verification — D13/D14 and restricted pair status (27 December 2026)

Final verification on code commit e8e48cf0538e2a84c3403cd28a4955ad4d000ec4:

- Python CI 52034651628: 1,063 tests passed; source/test compilation passed; line and branch coverage both 100.00%.
- Python Code Quality 52034651683: Ruff lint and formatting passed.
- EngineHybrid focused CI 52034651656: 40 tests passed; lint, formatting and compilation passed.

The opt-in matrix factory supports exactly four directed profiles: fixed-step→Mesa and Mesa→fixed-step under D14, plus MASON→Mesa and Mesa→MASON under D13. All four pass actual runtime uninterrupted-versus-switched tests, model/RNG/history preservation, and failure injection for target initialization, target import, model mutation, RNG consumption and history mutation. The source remains usable and can continue after each rejected switch.

The other 16 directed pairs remain NOT_ASSESSED. The default SchedulerRuntime compatibility matrix remains entirely NOT_ASSESSED; the four supported entries are enabled only when an application explicitly opts into build_restricted_scheduler_switching(). EngineHybrid now supports D13 portable event references for its own one-off event callbacks, but no EngineHybrid cross-scheduler pair has been assessed or enabled. SimPy logical-process state continues to use stable event and waiter IDs in its portable state format.

## Post-implementation portable-reference ownership hardening

Review found that run-identity validation alone did not prove that a supplied PortableEventRef corresponded to an event created by the portable API. MASON, Mesa and EngineHybrid now also validate membership in the active portable-event ID set before cancellation or rescheduling. Regression tests attempt forged same-run references targeting native registered events and require rejection.

This is an API ownership/encapsulation fix. It does not expand the restricted pair set: four opt-in directed profiles remain supported under their documented restrictions, 16 directed pairs remain NOT_ASSESSED, and the default runtime matrix remains fully NOT_ASSESSED.

PR #73 commit 673f6005e33f94e38b3f14910a5ee04f647a523c has fresh Python CI, Code Quality, MASON, fixed-step and registry-event adapter checks queued/in progress. Final results are pending.

 
### Review handoff

The implementation and verification are submitted for owner review in PR #73 (base v3.0.3): https://github.com/andy-sizer/social_dynamics_simulation/pull/73. All required PR checks passed. Python CI 52036177243 passed 1,069 tests with compilation and 100.00% line/branch coverage; Code Quality 52036177150 and EngineHybrid focused CI 52036177163 passed. PR is open and mergeable; no merge has been performed.

### Current verification and review status — 27 December 2026

The current development-branch head is `4971f020cb7e85a200efec1f19e02c545fe1f5d8`. Pull request #73 is open against `v3.0.3`, reports mergeable, and remains unmerged pending owner review. All 14 pull-request workflow runs associated with this head completed successfully. Python CI run `52036822868` passed 1,069 tests, source/test compilation, 100.00% line coverage and 100.00% branch coverage; Python Code Quality run `52036823017` passed Ruff lint and formatting. The focused fixed-step, MASON, Mesa, EngineHybrid, registry-event, group, relationship, interaction, observation, affiliation, RNG and H0 workflows also completed successfully.

This confirmation supersedes earlier entries in this document that describe checks as queued, in progress, or pending. The default runtime compatibility matrix remains entirely `NOT_ASSESSED`; the four restricted directed profiles are available only through explicit application opt-in, and the other 16 directed pairs remain `NOT_ASSESSED`. No merge or change to scheduler defaults has occurred.

### Post-merge confirmation — 27 December 2026

PR #73 was merged into `v3.0.3` at 2026-12-27 03:06:33 UTC. Merge commit: `308a9af148985eea91dcdd21f556acbdfad52174`. The associated development branch was deleted by the owner. The integration branch now points to the merge commit.

All 14 workflows triggered for the merge commit completed successfully. Python CI run `52048408875` passed 1,069 tests, source/test compilation and 100.00% line and branch coverage. Python Code Quality run `52048409082` passed. V3 Collective Action H0 CI run `52048408872` passed; the other focused V3 workflows (fixed-step, MASON, Mesa, EngineHybrid, registry event, relationship, interaction, observation and affiliation) also passed.

The merged implementation supports exactly four restricted directed scheduler-transfer profiles through explicit opt-in: fixed-step→Mesa, Mesa→fixed-step, MASON→Mesa and Mesa→MASON. The other 16 directed pairs remain `NOT_ASSESSED`. The default SchedulerRuntime compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changed. These restrictions remain in force after merge.


## EngineHybrid ↔ MASON event-only assessment and restricted profile — 27 December 2026

A bounded bidirectional candidate was identified from the actual portable state contracts. Both adapters use the same logical event ordering tuple (time, priority, insertion sequence), stable event IDs, generation counters, callback-registry bindings and D13 PortableEventRef identity. Both runtime adapters advance to an exclusive horizon. The semantic equivalence is therefore testable for event-only runs without time-advance processes.

The new translators preserve event identity, run-bound portable references, callback schema/payload, event time, priority, insertion sequence, generation, and next-ID/sequence counters. The MASON→EngineHybrid translator rejects recurring events. Both directions reject callbacks that do not use PortableEventRef. EngineHybrid→MASON rejects any time-advance process; the reverse target is likewise initialized with no processes. The EngineHybrid integration boundary is inert in this restricted profile because there are no time-advance processes.

Executable semantic tests cover bidirectional uninterrupted-versus-switched trace equivalence, same-time priority ordering, cancellation, rescheduling, recurring-event rejection, non-portable callback rejection, and rejection of EngineHybrid time-advance processes. Runtime tests add run identity, RNG and continuous history preservation, and target-side-effect/import-failure rollback checks.

**Scope boundary:** this is not general EngineHybrid/MASON compatibility. Any time-advance process, recurring MASON event, non-portable callback, or event state outside the validated one-off portable contract rejects the transfer. No default runtime compatibility entry is enabled; application opt-in is required.

At the time of this update, Python CI and Python Code Quality are running for the development branch. Their results must be recorded only after completion.


## Assessment of the remaining 14 directed pairs — 27 December 2026

The following assessment is based on the current five adapter contracts and portable state implementations. `NOT_ASSESSED` means no production transfer profile is justified yet; it does not mean the pair is impossible or formally unsupported.

| Directed pair | Semantic obstacle / required bounded contract | Current disposition |
|---|---|---|
| fixed_step → mason_event | Fixed-step processes are point activations ordered by stage and registration; MASON executes queued callbacks ordered by time/priority/sequence. A transfer would need a portable event-pump/process contract and explicit ordering between process activations and queued callbacks. | NOT_ASSESSED; event-pump contract not yet specified. |
| fixed_step → simpy_process | A recurring step process has no general equivalent for a SimPy logical process suspended on a timeout/event. A translator must not invent suspension or waiter state. | NOT_ASSESSED; requires a shared process lifecycle and wait-state contract. |
| fixed_step → engine_hybrid | Fixed-step executes one point activation per integer tick; EngineHybrid advances positive-duration intervals and splits them at event/integration boundaries. | NOT_ASSESSED; requires interval-composable dual-protocol processes and boundary/observation rules. |
| mason_event → fixed_step | A MASON callback queue could be represented by a fixed-step event-pump process only under integer-time, event-only restrictions. The fixed-step adapter currently has no native event queue or callback registry contract. | NOT_ASSESSED; plausible restricted candidate, but requires event-pump contract and bidirectional trace tests. |
| mason_event → simpy_process | Callback events must become logical-process resumptions while retaining callback identity, event cancellation/rescheduling, same-time ordering and wake-up causality. | NOT_ASSESSED; requires an event-to-logical-process lifecycle contract. |
| simpy_process → fixed_step | Suspended logical processes and waiter queues do not map to always-recurring tick processes without defining timeout alignment, wake-up order and process completion semantics. | NOT_ASSESSED; requires a discrete-time logical-process adapter contract. |
| simpy_process → mason_event | A logical process may wait on multiple events or another process; a callback queue alone does not represent the process state or waiter graph. Arbitrary Python generators remain non-portable; only explicit data-state LogicalProcess objects are eligible for any future profile. | NOT_ASSESSED; requires portable process/waiter state and event rebinding semantics. |
| simpy_process → mesa_hybrid_abm | SimPy suspension/resumption must map to Mesa process activation, step index, stage and irregular-event state. A logical process is not automatically a recurring Mesa process. | NOT_ASSESSED; requires a shared process-state and activation protocol. |
| simpy_process → engine_hybrid | Logical-process wakeups must map to callbacks while any EngineHybrid time-advance processes retain interval semantics; the current contracts do not define this combination. | NOT_ASSESSED; requires a logical-process/event bridge and interval interaction rules. |
| mesa_hybrid_abm → simpy_process | Mesa recurring activations and irregular callbacks must become logical-process continuations and waiters. Current Mesa process records do not encode a SimPy suspension reason or waiter graph. | NOT_ASSESSED; requires explicit process lifecycle conversion. |
| mesa_hybrid_abm → engine_hybrid | Mesa uses point activations; EngineHybrid advances intervals and invokes processes at event-induced splits. Executable probes demonstrate divergence at non-aligned horizons, event observations, integration boundaries and same-time process ordering. | NOT_ASSESSED; no public runtime restrictions currently make the two execution traces equivalent. |
| engine_hybrid → fixed_step | Engine integration and event-split interval state cannot be reduced to a fixed tick/process stage without a model-level rule for interval composition and event visibility. | NOT_ASSESSED; requires a dual-protocol discrete/interval process contract. |
| engine_hybrid → simpy_process | Time-advance process state and integration boundaries have no direct representation in SimPy logical-process suspension/waiter state. | NOT_ASSESSED; requires explicit interval-to-process semantics. |
| engine_hybrid → mesa_hybrid_abm | Reverse direction of the Mesa/Engine mismatch: interval evolution and event-split callbacks cannot be represented as Mesa point activations without restrictions on event placement, activation phase, ordering and process semantics. | NOT_ASSESSED; no public runtime restrictions currently make the two execution traces equivalent. |

### Work sequencing conclusion

The EngineHybrid↔MASON event-only profile is the latest pair for which the existing contracts provide a clean bounded mapping: both sides already have portable one-off callback bindings, stable event references and the same time/priority/sequence queue order, while EngineHybrid's time-advance process list can be required to be empty.

The next plausible candidate for investigation is MASON↔fixed-step under a process-free/event-only profile. It is not ready for implementation yet: a fixed-step event-pump process must be specified so that it preserves event IDs, callback references, event ordering, cancellation/rescheduling, exclusive-horizon behaviour and the rule for callbacks that schedule further events. The pair must remain NOT_ASSESSED until that contract and bidirectional exact-trace tests exist.

SimPy-related pairs should be deferred as a group until a scheduler-neutral logical-process lifecycle contract defines portable suspension reasons, waiter identity, wake-up causality, completion and event rebinding. EngineHybrid pairs involving time-advance processes should be assessed only with explicit interval-composability and event-observability contracts. The existing Mesa↔Engine counterexamples are evidence against a generic translator, not proof that every restricted profile is impossible.

No pair is marked UNSUPPORTED by this assessment. No scheduler default or ranking is changed.


### PR #74 verification and owner-review handoff — 27 December 2026

The implementation is submitted in PR #74 against `v3.0.3`. PR head `baea297fef86f866d3105681edf2bb71359eea12` passed Python CI (1,083 tests, compilation, selected 100.00% line/branch coverage), Python Code Quality (Ruff lint and formatting), and V3 Collective Action H0 CI. The PR is open, mergeable and unmerged; owner review/approval remains outstanding. No production pair enablement beyond the six documented opt-in profiles is proposed.


### Final PR-head verification — 27 December 2026

PR #74 head `c75fd74cc7dd4411e31fda40cfa590d63aa5ccd8` passed Python CI `52050089736` (1,083 tests, compilation, selected 100.00% line/branch coverage), Python Code Quality `52050089757`, and V3 Collective Action H0 CI `52050089754`. PR #74 is open, mergeable and unmerged. The compatibility matrix and all six restricted profiles remain as recorded above; no scheduler defaults or rankings have changed.


## MASON ↔ fixed-step event-only transfer contract assessment — 27 December 2026

This is a source-level design assessment and proposed bounded contract. It is not an implementation, compatibility decision, or production transfer profile. Both directed pairs remain `NOT_ASSESSED`; the default `SchedulerRuntime` matrix remains entirely `NOT_ASSESSED`.

### Verified source semantics

- MASON's `EventScheduler` orders pending callbacks by `(time, priority, insertion sequence)`. Its `run_before(H)` operation executes events strictly before the exclusive horizon, processes newly queued events that also fall before that horizon, and then advances its clock to `H`.
- Event records retain event ID, integer time, priority, insertion sequence, generation, optional positive recurrence interval, and portable callback binding. The portable MASON layer also preserves next-event and next-sequence counters and D13 run-scoped `PortableEventRef` identity.
- Fixed-step executes each registered process once per integer tick, representing the half-open interval `[t, t+1)`. Processes are ordered by stage and then registration order. Its state export/import is process-owned and versioned; its adapter currently has no native event queue.
- Fixed-step's D14 process protocol supplies canonical integer tick/step-index context and versioned process state. It does not by itself define how MASON callbacks interleave with arbitrary fixed-step model processes.

### Proposed bounded event-pump contract

A plausible restricted profile in both directions is an **event-only fixed-step topology** in which the fixed-step scheduler contains exactly one scheduler-neutral recurring process: a portable MASON event-pump process. No other fixed-step processes may be registered during a transferable segment.

The event-pump process would:

1. Implement the approved D14 scheduler-neutral recurring-process protocol, with an explicit process protocol version and versioned state.
2. Own a portable MASON-compatible event queue and D13 callback registry; its exported process state contains the complete portable event-queue state, including callback bindings, event IDs, generations, recurrence intervals, priorities, insertion sequence and allocation counters.
3. At fixed-step tick `t`, dispatch the queue with the equivalent of `run_before(t + 1)`. This executes all events at integer time `t`, including same-tick events scheduled by callbacks, while leaving events at `t + 1` pending. At the end of the step, the queue clock and fixed-step clock both equal `t + 1`.
4. Expose only run-scoped `PortableEventRef` operations for callback scheduling, cancellation and rescheduling. Native scheduler handles must not escape the adapter.
5. Preserve MASON callback ordering and recurrence semantics exactly. One-off and recurring registered callbacks are candidate-eligible only where their full portable state is represented; non-portable callbacks are rejected.
6. Bind callbacks to the same authoritative model/run context and append-only run-history recorder. History continuity remains one logical run across scheduler segments; producer binding is explicit and is not inferred from the existence of the event pump.

### Directional mapping

- **MASON → fixed-step:** initialize one event-pump process at the MASON queue's current integer time; import the full queue state into it; require the fixed-step process set to contain only that pump.
- **fixed-step → MASON:** require the fixed-step process set to contain only the event pump; export its full queue state and import it into the MASON adapter at the identical tick.
- In both directions, the switch is allowed only at a completed safe point where the queue clock equals the fixed-step next-tick boundary. The exclusive-horizon rule is essential: events at the boundary remain pending for the next segment.

### Explicit restrictions and unresolved proof obligations

This proposal deliberately excludes mixed fixed-step model processes. MASON callback priorities cannot generally be interleaved with fixed-step stage/registration order by a single pump process; allowing arbitrary co-running processes would therefore make event observation order ambiguous.

Before either directed pair can be enabled, executable evidence must establish:

- exact uninterrupted-versus-switched traces in both directions, including repeated switches;
- event ties at equal time with different/equal priorities and insertion sequences;
- callbacks that schedule another callback at the current tick, at a future tick, and at the exclusive boundary;
- cancellation and rescheduling before and after a switch, including stable PortableEventRef use;
- recurring callbacks, generation progression and positive interval preservation;
- empty queues, quiescence, safe-point alignment and checkpoint/restore;
- callback exceptions and failed-target preparation/import rollback, with source continuation preserved before commit;
- RNG snapshot and continuous run-history preservation; and
- termination behaviour for callbacks that continually enqueue same-tick work. Any dispatch guard must fail explicitly and must not silently skip or reorder events.

The event pump must not silently round fractional or non-integer times. The current MASON adapter is integer-tick based, so the candidate contract is limited to integer model time.

### Assessment disposition

The pair is **plausible but not yet proven**. The design reuses the existing D13 portable callback/event representation and D14 recurring-process context, avoiding an unbounded generic mapping between MASON events and arbitrary fixed-step processes. However, it requires a new fixed-step event-pump implementation and real runtime transaction tests. No code was changed for this assessment; no pair status, scheduler default, or ranking changed.

**Owner decision required before implementation:** approve or reject the proposed event-only topology and its hard restriction to exactly one event-pump process with no other fixed-step processes. Until then, both MASON → fixed-step and fixed-step → MASON remain `NOT_ASSESSED`.


## SW-D15 owner approval and implementation record — 27 December 2026

**Owner decision: APPROVED.** The owner approved the event-only MASON/fixed-step topology on 27 December 2026. This authorises implementation of the bounded contract above; it does not authorise mixed fixed-step processes or generic scheduler compatibility.

Implementation is underway on branch `v3.0.3-mason-fixed-step-event-pump` and currently includes:

- `implementations/python/src/fixed_step_mason_event_pump.py`: a D14 recurring process, stage 0, that is the sole fixed-step process in this profile; it owns a D13 portable MASON event queue and dispatches `run_before(t + 1)` at each tick;
- bidirectional translators in `scheduler_pair_translators.py` that preserve complete queue records and reject any fixed-step state that does not contain exactly the event-pump process;
- a fail-stop per-tick event dispatch limit; the event that exceeds the limit remains queued, and the scheduler enters a failed state rather than silently skipping work;
- in-place portable queue state import so callback-held queue references remain valid across scheduler transfer and checkpoint restoration; and
- semantic/runtime tests for both directions, same-tick callback enqueue, equal-time priority order, recurring callbacks, portable reference cancellation/rescheduling, uninterrupted-versus-switched trace equivalence, run-history continuity, checkpoint/restore, and target-side-effect rollback.

The two SW-D15 candidate translators are excluded from the production transfer-profile and opt-in switching factories. They are activated only by a test-only candidate harness for semantic/runtime verification. The six previously reviewed directed pairs remain the only production opt-in supported pairs. Both MASON/fixed-step directions remain `NOT_ASSESSED` in production pending complete proof, CI and owner review. The default `SchedulerRuntime` compatibility matrix remains entirely `NOT_ASSESSED`; no default scheduler or ranking is changed.



## SW-D15 implementation review correction — 27 December 2026

The initial candidate implementation exposed both MASON/fixed-step directions as `SUPPORTED` in the production opt-in factory before the SW-D15 proof/review gate. This has been corrected: production factories retain six previously reviewed pairs only; candidate translators are exercised in a test-only harness. The new integrated dispatch-limit test verifies fail-stop behaviour and preservation of the over-limit queued event. Neither SW-D15 direction is production-supported at this stage.


## SW-D15 candidate verification — 27 December 2026

Final Python CI run `52068317046` passed 1,111 tests, compilation, 100.00% line coverage and 100.00% branch coverage at code/test commit `c1cefb3ad44498f0b8df9838ca3360bb1af33606`. Python Code Quality run `52068317015` passed Ruff lint and formatting. The production profile factory remains limited to the six previously reviewed directed pairs; both MASON/fixed-step candidates remain `NOT_ASSESSED` in production and are activated only by test-only harness wiring. The final documentation update's H0 CI remains pending before PR creation.


## SW-D15 final H0 verification — 27 December 2026

V3 Collective Action H0 CI run `52068485571` passed on documentation commit `87e1f06b60e7a726c9b49bc976e5cdb97c1d60f4`; H0 run `52068480934` also passed on the preceding decision-register commit. Python CI `52068317046` and Code Quality `52068317015` passed on code/test commit `c1cefb3ad44498f0b8df9838ca3360bb1af33606`. Candidate pair status remains NOT_ASSESSED in production pending owner review; six previously reviewed production pairs are unchanged.


## PR #77 owner review handoff — 27 December 2026

The bounded SW-D15 candidate implementation is submitted in [PR #77](https://github.com/andy-sizer/social_dynamics_simulation/pull/77). All PR-head checks passed: Python CI `52068734022` (1,111 tests, 100.00% line/branch coverage, compilation); Python Code Quality `52068734046`; V3 Collective Action H0 CI `52068734032`; and MASON-style event scheduler contract CI `52068734028` (61 tests). Both MASON/fixed-step directions remain NOT_ASSESSED in production. The PR is open and awaits owner review; no merge has occurred.


## SW-D15 production compatibility assessment and restricted promotion — 29 December 2026

**Disposition: both directed SW-D15 pairs are now SUPPORTED only through the explicit opt-in restricted factory.** This promotion follows review of the merged PR #77 candidate implementation, its runtime test harness, the additional lifecycle-parity correction, and successful verification on the current development branch.

The two versioned profiles are:

- `mason_event → fixed_step`: `mason-fixed-step-event-pump-v1`
- `fixed_step → mason_event`: `fixed-step-mason-event-pump-v1`

Both profiles use the existing `mason-event-queue-v2` and `fixed-step-state-v2` portable schemas. The fixed-step side must contain exactly one `mason_event_pump` process at stage 0 and registration order 0. Any additional fixed-step process, malformed pump state, fractional/non-integer event time, non-portable callback reference, or unsupported event state is rejected. This is not a general mapping between arbitrary fixed-step processes and MASON callbacks.

### Proof obligations and evidence

- **Clock and exclusive boundary:** the pump dispatches `run_before(t + 1)` for each fixed-step interval `[t, t+1)`. Events exactly at the exclusive horizon remain pending. The runtime regression test inspects the queue at the boundary before switching.
- **Ordering and callback lifecycle:** event time, priority, insertion sequence, event ID, generation, recurring interval and queue counters are preserved. Tests cover equal-time priority/sequence ordering, same-tick callback enqueue, recurrence, cancellation and rescheduling.
- **Repeated transfer:** both directed paths are exercised through repeated switching and compared with uninterrupted reference traces.
- **Checkpoint and history:** checkpoint/restore after switching preserves the logical run ID, continued event trace and active scheduler history.
- **RNG and rollback:** transfer preserves the RNG snapshot. Target model/RNG/history side effects and target import/callback restoration failures are injected; the source scheduler remains usable and can continue.
- **Failure bound:** the per-tick dispatch guard is fail-stop and retains the event that exceeds the limit rather than silently dropping work.
- **Quiescence parity:** the fixed-step event-pump process now reports `active` while its queue has pending work and `quiescent` when empty. FixedStepABM aggregates optional process lifecycle declarations; ordinary processes without such a declaration remain conservatively active. Queue emptiness never implies model completion.

### Verification

- Python CI run `52366347189` at `e2aadd1f73b03deab2fe6329aed8d7bee0b654ce`: **1,250 tests passed**, source/test compilation passed, line coverage 100.00%, branch coverage 100.00%.
- Python Code Quality run `52366347139` at the same head: Ruff lint and changed-file formatting passed.
- V3 Fixed-Step ABM Prototype CI run `52366173339`: passed at `d3c6206b0e86452626e93cce7c15baa88b6543e5`; the fixed-step lifecycle source was unchanged after this tested head.
- MASON-style event scheduler contract CI from PR #77, run `52068734028`: 61 contract tests passed; MASON scheduler implementation itself was unchanged in this assessment.
- Earlier candidate-only test wiring has been replaced with the production opt-in factory in the pair runtime tests.

The opt-in factory now exposes eight restricted directed profiles; the remaining 12 directed pairs stay `NOT_ASSESSED`. The default `SchedulerRuntime` matrix remains entirely `NOT_ASSESSED`. No scheduler default, ranking, or automatic selection changed.
