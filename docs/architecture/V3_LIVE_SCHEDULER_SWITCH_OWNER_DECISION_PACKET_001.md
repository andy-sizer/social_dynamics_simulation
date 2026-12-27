# V3.0.3 Live Scheduler Switching — Owner Decision Packet 001

**Document ID:** V3-SWITCH-001  
**Status:** OWNER-APPROVED — implementation authorised within SW-D1–SW-D12 (27 December 2026)  
**Prepared:** 27 December 2026  
**Decision branch:** `v3.0.3-live-scheduler-switch-contract`  
**Implementation branch:** `v3.0.3-live-scheduler-switch-implementation`  
**Integration baseline:** `v3.0.3` at `59e29b78ef3a7957cebfa6e0a9812f78bf050aee`  
**Dependencies:** merged runtime lifecycle (PR #69), RNG-01 (PR #70), portable same-scheduler checkpoint/restore (PR #72)

## 1. Purpose and authority

This packet consolidates the existing scheduler runtime-control API review and implementation-gap review into a decision-ready contract for **live scheduler switching**.

The architectural requirement is already established: all five scheduler prototypes remain supported alternatives; users choose a scheduler when creating a run and must be able to switch schedulers during an active run. This packet proposes the public API, transfer semantics, capability model, failure behaviour, compatibility assessment and implementation tasks needed to deliver that requirement.

The owner approved SW-D1 through SW-D12 on 27 December 2026. This packet therefore authorises implementation within the approved scope. It does not authorise a default scheduler change, scheduler ranking, or declaration of any source/target pair as switchable without its own evidence and tests. The project owner retains PR review and merge authority.

## 2. Confirmed constraints and completed foundations

The following are binding project constraints or completed foundations:

1. All five scheduler IDs remain supported alternatives: `fixed_step`, `mason_event`, `simpy_process`, `mesa_hybrid_abm`, and `engine_hybrid`.
2. Scheduler selection is per run. The configured default is only a creation-time convenience; it is not a winning scheduler.
3. Users must be able to request a scheduler change during an active run.
4. Runtime lifecycle is implemented under the approved RUN-D1–RUN-D8 contract: six lifecycle states, runtime-owned synchronous advancement, immutable snapshots, per-run mutation exclusion (`RUN_BUSY`), and explicit cleanup/failure semantics.
5. RNG-01 is implemented: a run-owned context, deterministic named streams, immutable versioned RNG snapshots, and run provenance. Scheduler identity is not part of stream derivation.
6. Portable checkpoint/restore is implemented conditionally for all five scheduler paths. It guarantees same-scheduler continuation only; it does not establish cross-scheduler transfer.
7. Portable transfer must use explicit versioned data records. No Python pickle, generator-frame serialization, closures, arbitrary callable serialization, or native heap serialization.
8. V2 remains unchanged. No scheduler default, scheduler ranking, benchmark winner, or scientific model mechanism is selected by this work.

## 3. Terms and ownership boundaries

- **Authoritative model state:** scientific entities, relationships, resources, model clock, model-level pending actions and model-owned state. It is owned by the model layer.
- **Run context:** run-scoped RNG streams and immutable run manifest/provenance. It remains owned by the run/runtime and must not be reseeded or recreated during a switch.
- **Scheduler execution state:** pending scheduler events, process continuations, ordering counters, event lifecycle, integration boundaries and other scheduler-specific state. It is owned by the adapter.
- **Operational state:** run ID, lifecycle status, selected scheduler ID, operation revision, diagnostics and switch history. It is owned by the runtime.
- **Safe point:** a boundary after a complete runtime operation has returned and published its result, with no adapter advancement or mutation in progress. The runtime's per-run operation gate is available. A partially applied advance or in-flight native callback is never a safe point.

The target adapter may not become an alternative owner of authoritative model state or run RNG policy. Scheduler-specific execution state is transferred only through an explicit adapter contract.

## 4. Proposed public API

Add one runtime-owned operation:

```python
switch_scheduler(run_id: str, target_scheduler_id: str) -> SchedulerSwitchResult
```

The operation is synchronous, uses the existing per-run mutation gate, and returns a detached immutable, versioned result. It does not advance model time.

Proposed result fields:

- result schema version;
- run ID and operation revision;
- source and requested target scheduler IDs;
- outcome: `switched`, `unsupported`, or `rejected`;
- resulting selected scheduler ID;
- model tick at the safe point;
- compatibility/capability profile identifier;
- stable reason/error code and human-readable diagnostic;
- cleanup warning/diagnostic, if old-backend resource disposal was incomplete;
- run-history continuity identifier and the switch-history sequence/revision.

The result must not expose a backend, mutable model state, RNG object, event handle, generator frame, or arbitrary exception object.

The selected scheduler in `RunSnapshot` changes only after the switch commit point. The run's lifecycle state (created, running, or paused) is preserved. Terminal runs (stopped, completed, failed) cannot be switched.

A request to switch to the already selected scheduler should return a typed `already_selected` outcome without rebuilding the backend or changing the operation revision. This is a proposal for owner approval.

## 5. Safe-point and lifecycle semantics

1. A switch is accepted only when the run is not executing another mutating operation. A concurrent request receives the existing `RUN_BUSY` result; no hidden command queue is introduced.
2. Because the approved runtime uses synchronous explicit advancement, a completed `advance_run` call is a safe point. A run may be in lifecycle state `running` between explicit advances; that does not mean a backend is executing continuously.
3. Switching is permitted in `created`, `running`, or `paused` states, provided the safe-point and capability checks pass.
4. A successful switch preserves the lifecycle state and model tick. It changes only the selected scheduler and the scheduler-owned execution representation.
5. A switch never implicitly pauses, resumes, advances, restarts, or completes the model.
6. External event triggering must not bypass the runtime operation gate. Existing thread-affinity and runtime-owned ingress rules remain in force.
7. A terminal run cannot be switched. A failed or unsupported request must not silently reset or recreate a run.

## 6. Portable transfer record and fidelity requirements

Propose a distinct, versioned transfer envelope (initial schema identifier: `sds-scheduler-transfer-v1`). It is related to, but not interchangeable with, a persisted checkpoint. It must contain or securely reference:

- transfer schema and compatibility versions;
- run ID, source scheduler ID, target scheduler ID and operation revision;
- model-state codec records and model-state schema/version;
- exact integer model tick and approved time/horizon semantics;
- portable scheduler execution records, including pending events/processes and deterministic ordering metadata;
- RNG snapshot/reference and stream-derivation identity, without reseeding;
- immutable run manifest and configuration fingerprints;
- the complete append-only run-history envelope, including all prior scheduler segments, model events, observations, switch attempts and outcomes;
- capability profile and source/target adapter schema versions;
- integrity digest and validation metadata.

The transfer format must represent logical state, not implementation internals. It must not contain Python objects, callables, closures, generators, generator frames, heaps, native event handles, or arbitrary class instances.

### 6.1 Semantic fidelity

A pair is switchable only for a declared feature profile where the target can preserve all required semantics:

- authoritative model state and model clock;
- pending event/process identity and lifecycle (including triggered, waiting, cancelled, rescheduled and recurring states where relevant);
- same-time ordering and deterministic tie-breaking;
- process suspension/resumption state;
- integration step and next integration boundary where relevant;
- RNG state and semantic stream paths;
- run manifest, configuration and provenance;
- future model-visible event/observation trace.

Scheduler-internal action counts and implementation-specific trace details need not match. The comparison is against a normalised **model-semantic trace**: model-visible events, state transitions, timestamps, ordering guarantees, RNG draws/stream positions where observable, and final state.

A pair must not be declared supported if the only way to transfer is to drop, duplicate, reorder, approximate or silently reinterpret pending work.

### 6.2 SimPy generator boundary

The legacy generator-based SimPy path remains executable but is not portable. A run using arbitrary generator continuations is not switchable unless it has migrated to the explicit logical-process protocol. The portable logical-process path may be assessed pairwise; its existence does not automatically make every target pair compatible.

## 7. Capability model and directed compatibility matrix

Capability is pair-specific and feature-profile-specific, not a single global boolean.

The initial matrix covers all 20 directed, non-self pairs across the five schedulers. Each cell must be one of:

- **SUPPORTED** — exact semantic continuation demonstrated for a declared feature profile;
- **UNSUPPORTED** — a specific, documented missing or incompatible capability;
- **NOT ASSESSED** — evidence is not yet sufficient.

Self-pairs are covered by the existing same-scheduler checkpoint/restore tests and are not counted as cross-scheduler switches.

| Source → target | fixed_step | mason_event | simpy_process | mesa_hybrid_abm | engine_hybrid |
|---|---|---|---|---|---|
| fixed_step | Same-scheduler restore | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED |
| mason_event | NOT ASSESSED | Same-scheduler restore | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED |
| simpy_process | NOT ASSESSED | NOT ASSESSED | Same-scheduler restore | NOT ASSESSED | NOT ASSESSED |
| mesa_hybrid_abm | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED | Same-scheduler restore | NOT ASSESSED |
| engine_hybrid | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED | NOT ASSESSED | Same-scheduler restore |

No pair is marked supported by this proposal. Existing same-scheduler checkpoint capability is not evidence of cross-scheduler import. Capability declarations must include the applicable feature profile and schema versions; a pair may support a restricted profile while rejecting unsupported process/event constructs.

## 8. Atomic switch protocol and failure semantics

The proposed protocol is a two-phase transfer:

### Phase A — preflight and prepare (source remains authoritative)

1. Acquire the run's existing mutation gate; otherwise return `RUN_BUSY`.
2. Validate lifecycle state, target scheduler registration, target capability and source export capability.
3. Freeze external ingress at the safe point and obtain a detached, validated transfer record from the source adapter.
4. Validate model codecs, clock, event/process references, ordering, RNG identity, manifest and all target-required schemas.
5. Construct and initialise a target backend in an isolated, unpublished staging context using the same run context/RNG identity. The source backend remains retained and operational.
6. Import the portable execution records and run target-side consistency checks.
7. Verify target state and a scheduler-specific continuation probe without advancing the scientific model or consuming RNG draws.

Any failure before commit must dispose of the staged target and leave the source backend, model state, RNG streams, lifecycle state, selected scheduler and operation revision unchanged. The failure is returned as a typed rejection/unsupported result; cleanup failures are retained as secondary diagnostics.

### Phase B — commit, history continuity and backend resource disposal

1. Atomically publish the target backend and target scheduler ID in the existing run record; increment operation revision and publish a new immutable snapshot. **The logical run ID does not change and the run is not ended, replaced, or deleted.**
2. Close the source scheduler's execution segment in the run history and open a target-scheduler segment at the same model tick. Record the switch attempt, outcome, source/target scheduler IDs, transfer schema/profile, state-validation evidence, and operation revision.
3. Release external ingress to the new backend.
4. Dispose of the old source backend's live execution resources only after the target is authoritative. This means closing/releasing the old adapter instance, queues, handles and other resources; it does **not** mean deleting the logical run, its prior execution segment, checkpoints, event/observation history, diagnostics, or audit records.
5. If old-backend resource disposal fails after commit, retain the successful switch and the complete run history, and publish a cleanup warning/diagnostic. Do not roll back to a source backend that may already have been partially disposed.

The complete history of the logical run must remain available for inspection/export after the run terminates. It spans all scheduler segments and must not be reset, replaced, or silently truncated by a switch. At minimum, the run-history record must preserve the ordered segment boundaries and scheduler identity, every switch attempt and outcome, and the **complete model-visible history**: model events, state transitions, observations and outputs required to inspect the simulation from its beginning through termination. The run recorder must capture this complete history; it is not sufficient to retain only scheduler-switch audit records or whatever partial trace happens to be enabled by a default configuration. The history format, persistence, retention and export policy must be explicit. The initial persistence component uses atomic full-snapshot replacement only when the previous record sequence is an exact prefix of the new sequence; it exposes no delete operation. Runtime callers must serialize writes per run. No retention-based truncation is permitted. Storage optimisation or compaction may be considered only if it preserves the complete information required by the agreed history contract; no silent truncation or deletion is permitted.

The exact commit point must be a single runtime-owned publication operation. No observer may see a mixed state (new scheduler ID with old backend, or vice versa), and no observer may see a gap or reset in the run-history sequence.

No rollback promise is made after the commit point. Before commit, source execution state and run history remain authoritative and unchanged. This distinction must be tested explicitly.

## 9. Errors, diagnostics and audit

Proposed stable error/outcome codes include:

- `RUN_BUSY` — another mutating operation owns the run gate;
- `UNKNOWN_RUN`;
- `INVALID_LIFECYCLE_TRANSITION`;
- `TERMINAL_RUN`;
- `UNKNOWN_SCHEDULER`;
- `SCHEDULER_ALREADY_SELECTED`;
- `SWITCH_SOURCE_EXPORT_UNSUPPORTED`;
- `SWITCH_TARGET_IMPORT_UNSUPPORTED`;
- `SWITCH_PAIR_UNSUPPORTED`;
- `SWITCH_SCHEMA_INCOMPATIBLE`;
- `SWITCH_STATE_INVALID`;
- `SWITCH_PREPARE_FAILED`;
- `SWITCH_TARGET_VALIDATION_FAILED`;
- `SWITCH_SOURCE_CLEANUP_FAILED` (post-commit diagnostic; not a rollback);
- `SWITCH_INTEGRITY_FAILED`.

Every attempt should create an immutable switch record with timestamp/operation revision, source and target IDs, outcome, capability profile, model tick, stable reason code, transfer schema version and diagnostic reference. Do not store secrets or arbitrary live objects in audit records. Switch records are appended to the same logical run's history; they do not create a replacement run or sever earlier history.

## 10. Acceptance and verification plan

A switch implementation is not accepted merely because a target backend can be constructed. Required evidence includes:

1. Contract tests for API validation, immutable result shape, schema version and stable error codes.
2. Tests for each allowed lifecycle state and rejection of terminal states.
3. Tests proving switch does not advance time, alter model state, consume RNG, reseed, or change lifecycle state.
4. Safe-point tests: switch after completed advance; reject while a run mutation is active; reject external ingress that bypasses the runtime gate.
5. All 20 directed matrix cells explicitly assessed, including a documented reason for every unsupported cell.
6. Exact continuation tests for each supported pair, comparing normalised model-semantic trace, state, model tick, event/process lifecycle, RNG state/stream positions and provenance.
7. Pending event tests: same-time order, cancellation, rescheduling, recurring events, triggered events, waiters, timeouts, process stages and integration boundaries as applicable.
8. Failure injection at every pre-commit phase; verify source backend remains operational and all source-visible state, RNG and revision remain unchanged.
9. Commit-point concurrency tests proving no mixed backend/scheduler publication.
10. Post-commit source cleanup failure tests proving target remains authoritative and warning is visible.
11. Malformed, unknown, stale, duplicate and incompatible transfer record tests; no partial target publication.
12. Run-isolation tests across independent concurrent runs.
13. Full Python suite, Ruff lint/format, applicable five-adapter workflows, and new pairwise transfer workflows in GitHub Actions.
14. Regression checks proving V1/V2 sources and behaviour remain unchanged.
15. Multi-switch history tests (A→B→C→A where supported) proving one stable run ID, contiguous segment boundaries, append-only switch/audit records, no history reset/truncation, and complete post-termination inspection/export.
16. History persistence/reload tests covering event/observation records, checkpoints, switch records, retention policy and integrity across process restart.
17. Transfer-envelope tests proving the complete run-history envelope is carried unchanged and its run ID matches the transfer run ID.

Testing must preserve the six-layer project test model: unit, API contract, property-based, integration, regression, and statistical/reproducibility tests. Hypothesis and Ruff checks should run in GitHub Actions where the local Linux environment lacks network/dependencies.

## 11. Proposed implementation tasks and dependencies

The owner approved SW-D1 through SW-D12 on 27 December 2026. Implementation is authorised within their scope; material changes outside that scope require a new owner decision.

| Task ID | Deliverable | Depends on | Completion evidence |
|---|---|---|---|
| SW-T01 | Freeze the transfer-envelope schema, versioning and codec boundaries | SW-D1–D4 | Schema document, strict parser/validator, malformed-record tests |
| SW-T02 | Define adapter source-export and target-import capability contracts | SW-D3–D6 | Typed capability declarations and adapter contract tests |
| SW-T03 | Produce evidence-backed assessment of all 20 directed pairs | SW-T01, SW-T02 | Completed matrix with feature profiles and explicit unsupported reasons |
| SW-T04 | Implement two-phase target preparation, validation, atomic commit and pre-commit cleanup | SW-D7–D9 | Failure-injection tests prove source unchanged before commit |
| SW-T05 | Preserve run context, RNG streams, manifest and configuration across transfer | SW-T01, SW-T04 | Cross-scheduler RNG/manifest continuity tests |
| SW-T06 | Implement pair-specific import/export only for approved, supported profiles | SW-T03–SW-T05 | Exact model-semantic continuation tests for each enabled pair |
| SW-T07 | Add immutable switch result, diagnostics and append-only run/switch history across scheduler segments | SW-D1, SW-D8, SW-D10, SW-D12 | API contract, schema, multi-switch continuity, post-termination inspection/export and cleanup-warning tests |
| SW-T08 | Add common pairwise conformance/property-based/regression coverage | SW-T03–SW-T07 | All 20 cells assessed; all supported cells pass required test layers |
| SW-T09 | Update user/operator documentation and CI workflow coverage | SW-T01–SW-T08 | Read-back verified docs, passing relevant CI, capability matrix published |

### Suggested delivery phases

- **Phase A — contract and capability inventory:** SW-T01 to SW-T03. No runtime switching implementation.
- **Phase B — transfer transaction foundation:** SW-T04, SW-T05 and SW-T07. Keep every pair disabled until evidence exists.
- **Phase C — pairwise adapters:** SW-T06 and SW-T08, one directed pair/profile at a time.
- **Phase D — operational release:** SW-T09, after CI and owner review.

The phases do not imply that all 20 pairs must eventually be supported. A stable and explicit unsupported matrix is an acceptable outcome where semantics cannot be preserved.

## 12. Owner decisions required

Please approve, amend or defer each decision independently. The owner approved all twelve recommendations as written on 27 December 2026. The approval is limited to the scope and constraints stated in each decision.

| ID | Decision required | Recommendation | Owner response |
|---|---|---|---|
| SW-D1 | Add runtime-owned `switch_scheduler(run_id, target_scheduler_id)` returning a detached immutable, versioned result. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D2 | Permit switching only at safe points after completed runtime operations; use existing per-run gate and return `RUN_BUSY` for concurrent mutation. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D3 | Preserve model state, exact integer model clock, lifecycle state and run identity; keep run context/RNG streams and manifest continuous without reseeding. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D4 | Use a separate versioned portable transfer envelope; never serialize Python/native executable objects or internals. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D5 | Make compatibility directed, pair-specific and feature-profile-specific; assess all 20 non-self pairs; do not assume universal compatibility. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D6 | Require exact model-semantic continuation evidence before enabling any pair; compare normalized model-visible traces rather than scheduler-internal action counts. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D7 | Use two-phase prepare/validate/commit; before commit any failure leaves source unchanged; atomically publish target; post-commit source cleanup failure is a visible warning, not rollback. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D8 | Preserve lifecycle state; permit switching in created/running/paused at safe points; reject terminal runs; same-scheduler request returns already-selected. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D9 | Legacy arbitrary SimPy generator continuations remain non-switchable; only explicit portable logical-process mode may be assessed. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D10 | Record immutable audit/diagnostic evidence for every attempt and stable typed outcomes/errors. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D11 | Implement in gated phases; no pair capability is enabled until its own tests pass; no default change or scheduler ranking. | Approve | APPROVED BY OWNER — 27 DEC 2026 |
| SW-D12 | A scheduler switch changes the execution engine of the same logical run. Preserve the complete ordered run history across all scheduler segments and make it available after termination. Dispose only of obsolete live backend resources after commit; never dispose of the logical run or its history. Define explicit event-history recording and retention/storage semantics, and disclose any recorder gaps. | Approve | APPROVED BY OWNER — 27 DEC 2026 |

**Approval boundary:** approval of this packet authorises implementation only within the decisions explicitly approved. Any material API or semantic change outside the approved decisions requires a new owner proposal. The project owner retains PR review and merge authority; no PR may be merged by the assistant.

## 13. Explicit non-decisions

This packet does not decide:
- which scheduler should be the default or preferred;
- whether all 20 pairs can or should be supported;
- any new scientific model mechanism or event semantics;
- automatic migration of legacy generator processes;
- background/continuous execution or asynchronous command queues;
- cross-language transfer or Rust/Julia implementation;
- changes to V1 or V2.

## 14. Source documents and traceability

This packet consolidates and supersedes neither the source records nor their historical content. Read it with:

- `docs/architecture/V3_0_3_SCHEDULER_RUNTIME_CONTROL_API_REVIEW_001.md` — initial API and live-switch requirements review;
- `docs/architecture/V3_0_3_SCHEDULER_RUNTIME_CONTROL_IMPLEMENTATION_GAP_REVIEW_001.md` — runtime and process-environment gaps;
- `docs/architecture/V3_0_3_RUNTIME_LIFECYCLE_OWNER_DECISION_001.md` — approved lifecycle boundary and explicit exclusion of live switching;
- `docs/architecture/V3_PORTABLE_SCHEDULER_CONTINUATION_STATE_CONTRACT_001.md` — portable same-scheduler continuation implementation and limitations;
- `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md` — approved checkpoint/restore contract and separation from cross-scheduler transfer;
- `docs/architecture/V3_RNG_01_OWNER_DECISION_PACKET_001.md` — run-owned RNG and provenance contract.

## 15. Change history

| Date | Change |
|---|---|
| 27 Dec 2026 | Initial consolidated live scheduler switching owner decision packet and task/dependency plan. Proposed only; no implementation authority granted. |
| 27 Dec 2026 | Owner raised concern about disposing of the old run. Clarified same-logical-run semantics, append-only cross-scheduler history and backend-resource-only disposal; added SW-D12 and history acceptance tests. Owner approved SW-D1–SW-D12; implementation authorised within scope. |
| 27 Dec 2026 | Transfer-envelope implementation foundation now carries the integrity-checked complete run-history JSON alongside model/scheduler state, RNG snapshot and run manifest. Runtime integration and end-to-end transfer remain outstanding. |
| 27 Dec 2026 | Added `AtomicRunHistoryStore` with atomic persistence, prefix-only append progression, integrity-checked reload, and no delete operation. Runtime integration and end-of-run persistence invocation remain outstanding. |

## 16. Runtime history integration — implementation checkpoint (27 December 2026)

The implementation branch now wires the append-only RunHistory into newly created SchedulerRuntime runs:

- A logical run opens its first scheduler segment at creation and closes it on normal stop, successful completion, initialization failure or advancement failure.
- SchedulerRuntime accepts an optional AtomicRunHistoryStore; when configured, the complete snapshot is persisted at creation, model-event/observation append, and segment closure. Persistence uses the store's exact-prefix rule and the runtime's per-run mutation gate serializes runtime writes.
- New runtime operations record_model_event, record_observation and run_history_json provide explicit model-visible history append and full-history export. The records retain stable logical run identity and tick ordering.
- A focused runtime-history test covers event/observation ordering, stop closure, JSON round-trip and persisted read-back.

**Important coverage boundary:** this is an explicit recording API, not yet automatic instrumentation of every scientific model transition. Model and observation producers must call the recording operations at safe points. Checkpoint schema v1 does not embed run history. A run restored from an older checkpoint therefore has no fabricated or falsely complete history; run_history_json reports history unavailable for that restored run. Sidecar history hand-off into restore, checkpoint/history atomicity, automatic event-pipeline integration, and scheduler switching remain outstanding. No scheduler pair is enabled.

The runtime-history implementation was committed on the development branch and CI was triggered. The first Code Quality run exposed a syntax error in the new runtime constructor; that was corrected in a follow-up commit. The subsequent CI runs are queued/in progress at the time of this entry; no pass is claimed yet.

### 16.1 Checkpoint history sidecar continuation (27 December 2026)

`restore_checkpoint` now accepts an optional explicit `RunHistory` sidecar. The runtime validates the sidecar by canonical export/reload, matching logical run ID, active scheduler identity and history tick not later than the checkpoint tick; it then owns a detached copy and can continue appending to it. If no sidecar is supplied, history remains explicitly unavailable rather than being reconstructed incompletely. A focused test exercises history export, checkpoint restore with the sidecar, continued observation recording and final segment closure. This is a separate sidecar workflow: checkpoint schema v1 itself still does not embed the history or atomically commit checkpoint and history together.

### 16.2 Runtime switch-request API foundation (27 December 2026)

SchedulerRuntime now exposes a synchronous, per-run-gated switch_scheduler request returning a detached versioned SchedulerSwitchResult. Same-scheduler requests are reported as already_selected without rebuilding a backend or changing the snapshot revision. Unknown targets are rejected. For valid directed pairs, the runtime consults the compatibility matrix; all pairs remain NOT_ASSESSED, so requests are audit-recorded and returned as not_assessed without changing the selected scheduler, model, RNG, or backend. Switch attempts are appended to the same logical run history and optionally persisted. A focused test verifies that an unassessed request is auditable and does not initialise or close either backend.

This is deliberately not a live transfer implementation. No pair is enabled; two-phase target preparation, scheduler state export/import mapping, atomic commit/rollback, failure injection and exact semantic trace tests remain outstanding. The Code Quality check for the first switch API commit identified formatting-only differences, which have been corrected; latest CI is pending.

### 16.3 Verification checkpoint (27 December 2026)

Python Code Quality passed at branch head b0038575ebba24b9b6883e92f401a8a205fa8850. Python CI passed at immediately preceding implementation head 658bc83a530ecc7fc76fee19f6617ae3750055b6 with 968 tests passed. The subsequent b0038575 change only adds a conservative guard that rejects switching when a restored run has no history sidecar; Python CI for b0038575 is still in progress. The latest verified Code Quality result is green; latest full Python CI is pending. V3 Collective Action H0 CI passed on the documentation-update commits.

### 16.4 Checkpoint v2, model-facing history recorder and directed transfer profiles (27 December 2026)

Checkpoint schema `sds-checkpoint-v2` now embeds the complete canonical run-history envelope alongside model state, scheduler continuation state, RNG snapshot and run manifest. Construction validates the history digest/schema, canonical encoding, logical run ID, active scheduler identity and that the latest history tick is not later than the checkpoint. Restore uses embedded history automatically; a separately supplied sidecar remains accepted only when it is byte-for-byte equivalent to the embedded canonical history. Legacy `sds-checkpoint-v1` documents remain readable and explicitly have no embedded history.

`RunContext` now exposes a `RunHistoryRecorder` facade. Model and event producers can append typed events and observations during a scheduler advance using explicit simulation ticks. The runtime persists the accumulated records after each completed advance. This provides a common instrumentation seam for the five adapters; it does not silently infer every model transition, so producers must call the recorder where the scientific events/observations occur.

A directed `SchedulerTransferProfile` and registry now provide pair-specific, explicit scheduler-state translation. Profiles declare source/target IDs, profile identity, source/target state schema IDs, a JSON-only translator and evidence references. Translation receives a detached JSON copy and rejects non-mapping or non-finite/non-JSON output. The runtime binds any future SUPPORTED matrix entry to a matching profile identity and evidence set. This is a translation foundation, not yet the full live-switch transaction: model-state cloning/reconstruction, target staging, RNG preservation checks, commit/rollback and exact pair trace tests are still outstanding. No pair is enabled.

Verification: Python CI passed at commit `3faec5d31f1133beb36b411a4af2cf1c5e685979` (the checkpoint/history and transfer-profile implementation was included). Its Code Quality run failed only on formatting of the runtime-history test; that formatting was corrected in the later `f5fc6ec5b2717eba3c213d4e094de806d26b9518` commit. Latest Code Quality/CI for the corrected head are pending; no latest-head pass is claimed.

### 16.5 Staged two-phase scheduler switch implementation (27 December 2026)

The runtime now implements a generic staged two-phase `switch_scheduler` transaction for directed pairs only when the compatibility matrix says `SUPPORTED` and a matching `SchedulerTransferProfile` with matching evidence is registered. The caller supplies explicit model-state codecs, an exporter and a factory that reconstructs a detached target model. The source backend exports state; the profile translates that state into the target schema; the target backend initializes against detached model and RNG state and imports the translated continuation. The runtime validates target tick/status, exact encoded model-state equality, unchanged RNG snapshot, and the complete transfer envelope before committing.

The continuous run-history transition is staged before commit: a switch-attempt record, source segment closure, target segment opening. The staged complete history is persisted first; only then does the runtime replace the active backend/context/config/manifest and close the source backend. Target preparation/validation failures close the target and retain the source backend, model and RNG; the failed attempt is appended to source history. A source-backend cleanup failure after commit is explicitly surfaced as `switched_cleanup_failed` and ends the run.

Run manifest schema v2 now records `initial_scheduler_id` and current `scheduler_id`, preserving provenance through multiple segments. Checkpoint schema v2 embeds the complete run history; restore validates initial and active scheduler identities and can continue the same logical run after a switch.

Tests exercise the generic transaction with deterministic fake adapters: successful transfer, source preservation and rollback after target initialization mutates the detached model, plus checkpoint/restore after the scheduler identity changes. These tests validate transaction mechanics only. They do not establish production compatibility for any actual scheduler pair. All 20 production directed pairs remain `NOT_ASSESSED`; each requires a real source-to-target adapter-state profile, exact trace equivalence (including event ordering and RNG), and phase-by-phase failure injection before it can be marked supported. No scheduler default or ranking has changed.

Verification checkpoint: Python CI passed at `3f467e3dc02dc0c37f22b9b81d3f0bf7b30bbba8` (976 tests). Python Code Quality passed at `638d90b2e7903598e7c6dfa711873194867b9fea`. Python CI for `638d90b2...` remains in progress. No PR has been opened.

### 16.6 Latest verification and pair assessment register (27 December 2026)

Python CI run `51999307575` passed at code head `638d90b2e7903598e7c6dfa711873194867b9fea`: **976 tests passed**, source/test compilation passed and coverage reports uploaded. Python Code Quality run `51999307675` passed at the same head. The 20 directed production-pair assessment worklist is now captured in `V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md`; every pair remains `NOT_ASSESSED`, with its specific state/time/process/event mapping gap recorded. This register does not rank schedulers or imply support.

### 16.7 Expanded failure-injection and all-pairs gate verification (27 December 2026)

The runtime test suite now exercises all 20 directed production pair requests and confirms each returns `not_assessed` without invoking any target factory or changing the source scheduler. Generic fake-adapter transaction tests additionally cover successful commit with persisted history, checkpoint/restore after a scheduler change, transfer-evidence mismatch, target-factory failure, target-initialization failure, target-import failure, target model mutation, target RNG consumption, target history mutation, and source cleanup failure after commit. A successful switch test verifies that the full staged history is present in `AtomicRunHistoryStore` before the operation returns.

These tests establish transaction mechanics and guardrails only. They do not make any of the 20 real production pairs supported; each remains `NOT_ASSESSED` pending real adapter-state translation and exact semantic trace equivalence.

Verification: Python CI `52000343432` passed at `48ba4e465393b9153aa4f37bb63cf17f62072b34` with **983 tests**, compilation and coverage upload. Python Code Quality `52000388696` passed at `e8dde90fcc607e99e14288240a49d02af0369156`. Python CI for the formatting-only head `e8dde90...` was still in progress at this update.

### 16.8 Final code verification checkpoint (27 December 2026)

Python CI `52000388687` passed at `e8dde90fcc607e99e14288240a49d02af0369156`: **983 tests passed**, source/test compilation passed and coverage reports uploaded. Python Code Quality `52000388696` also passed at that code head. Subsequent branch commits only update project documentation; the integration branch remains unchanged.

## 16.9 Production pair assessment continuation — Mesa/engine hybrid comparison (27 December 2026)

A source-level comparison of the Mesa-style hybrid and engine-level hybrid adapter contracts has been recorded in V3_SCHEDULER_SWITCH_PAIR_ASSESSMENT_001.md.

The comparison found a material semantic distinction: Mesa recurring processes execute point activations with a stage priority, step index and explicit next activation; engine time-advance processes execute over positive-duration half-open intervals and are called at event-induced interval splits as well as integration boundaries. The engine executes time-advance processes before discrete events at a shared boundary. The state schemas therefore cannot be translated by copying similarly named event fields or by equating step-size and integration-step values.

Both directed pairs remain NOT_ASSESSED. This is not a finding of impossibility and does not authorise UNSUPPORTED; it means no safe general translation has been demonstrated. No transfer profile was added and no production switch was enabled. The next evidence task is a constrained dual-protocol semantic fixture, if its model meaning can be defined independently, with exact traces around event splitting, integration boundaries, same-time ordering, process priorities and non-unit steps.

V3 Collective Action H0 CI run 52000638015 passed after the previous documentation commits. This validates the H0 workflow only and does not provide scheduler compatibility evidence. The owner-approved SW-D1–SW-D12 scope remains unchanged; no additional owner decision is required for this assessment work.

## 16.10 Executable Mesa/engine semantic counterexamples (27 December 2026)

Added a dual-protocol process fixture and five tests in `implementations/python/tests/test_hybrid_scheduler_pair_semantics.py`. The aligned no-event baseline agrees at tick eight when both scheduler intervals are four ticks. Four additional probes deliberately demonstrate semantic divergence: non-aligned horizon five; event observation inside an integration interval; event observation at an integration boundary; and same-time process ordering when Mesa stage order differs from Engine registration order.

These tests narrow the possible restricted profile but do not justify enabling it. A dual-protocol process does not by itself solve horizon alignment, event visibility, activation phase, or ordering differences. The public runtime currently permits arbitrary safe-point horizons and event schedules, so the Mesa/engine pairs remain `NOT_ASSESSED`. No translator, matrix change or runtime gate change was made. CI for the new test commit is pending verification.

## 16.11 Uninterrupted-versus-switched trace probes — test-only restricted fixture (27 December 2026)

The Mesa/Engine semantic fixture now includes a test-only state translator using the actual portable Mesa and Engine scheduler state classes. The translator is deliberately limited to one dual-protocol process, no pending events, and aligned switch ticks. An uninterrupted Mesa reference and a Mesa→Engine continuation match at tick eight when switched at aligned tick four. The restricted translator rejects tick two; a deliberately unsafe test-only translation that ignores alignment diverges at tick four (reference value four, switched value six).

The semantic test module now has eight tests, covering aligned baseline, aligned switched trace, non-aligned rejection/divergence, non-aligned horizon, event splitting, integration-boundary event visibility and process ordering. This remains test evidence only: the translator is not registered in the production profile registry and does not cover multiple processes, callbacks, event sequence/cancel/reschedule, RNG or the runtime transaction. No production pair is enabled; both Mesa/Engine directions remain NOT_ASSESSED.

Python Code Quality run 52006420024 passed. Python CI run 52006420079 (run 1448) is still pending/in progress; no result is claimed yet. An earlier draft test failure was traced to calling the restricted translator for the deliberately unsafe counterexample; the fixture now separates the expected guard rejection from the unsafe divergence demonstration.

### 16.12 Verification correction — latest switched-trace fixture

Python CI run `52006420079` failed one test because the unsafe non-aligned comparison still hit the second activation-alignment guard. The test fixture was corrected so that only the explicitly unsafe path bypasses that guard; the restricted translator still rejects non-aligned switches in its own test. Latest code commit: `646e515e5629d5dff6f64f67a4da91aacb05f723`. Python Code Quality run `52006619738` and Python CI run `52006619742` are pending/in progress. H0 CI run `52006567420` passed. Do not treat the eight-test suite as passed until run 1449 completes.

### 16.13 Final verification — eight-test switched-trace suite

Python CI run `52006619742` passed at code commit `646e515e5629d5dff6f64f67a4da91aacb05f723`: **991 tests passed**, compilation passed, and the existing coverage gate reported 100.00% line and 100.00% branch coverage. Python Code Quality run `52006619738` passed Ruff lint and formatting. The eight Mesa/Engine semantic tests, including the test-only aligned switched continuation and non-aligned rejection/divergence, are included. H0 run `52006730227` passed lint and H0 API/property tests; its scale benchmark was still running at this update. This does not enable a production scheduler pair; both Mesa/Engine directions remain NOT_ASSESSED.

## 16.14 Second candidate pair — fixed-step ↔ Mesa hybrid

The fixed-step and Mesa hybrid adapters share point-activation semantics, integer ticks, and stage-then-registration execution order. A test-only bidirectional translator and six tests now exercise a restricted event-free, unit-step subset. Both directions match uninterrupted traces for two processes registered in an order different from their stage order. Mesa→fixed rejects non-unit step size, pending events, and event history including an event that was cancelled before the checkpoint; the event-history check uses the recurring-process-only sequence-count invariant.

This is not production enablement. The test-only translator is not registered, the compatibility matrix is unchanged, and the public model-process contract does not yet guarantee that an event-free run remains event-free after switching. Runtime transaction, RNG and complete model-history equivalence remain unproven for this pair. Both directed production entries remain NOT_ASSESSED. CI for the new tests is pending.

## 16.15 Run-history integration for model event and observation producers

Added `RunContext.bind_history_to(*producers)` as the explicit model-wiring API. It validates every producer before binding and requires a run history recorder. Four V3 ledgers now support recorder binding: group/party registry events and relationship episode lifecycle events are recorded as model events; interaction observation windows, typed interaction evidence and dyadic observation reports are recorded as observations. Each ledger records to run history before applying its local mutation, avoiding partial ledger changes when history rejects a record. The sampling-report history tick is the sample-window end tick.

This is explicit opt-in, not automatic discovery. A scheduler process provider/model initializer must bind all model-owned ledgers through its RunContext. Complete history remains dependent on every event/observation producer being wired. Tests for recorder binding, capture and failure behaviour were added; CI is pending.

## 16.16 History producer continuity across a scheduler segment boundary

Added timed individual-registration history. `GroupRegistry.add_individual(..., tick=...)` emits `INDIVIDUAL_ADDED`; if a run recorder is attached, omitting the tick is rejected. Added a runtime-level test in which both source and target backend initializers bind their group registries through their own `RunContext`. The test records a model event before switching and another after switching, then checks both events appear in the same logical-run history in order. This tests recorder hand-off across a successful two-phase switch with the generic test adapters; it does not establish a production scheduler pair's semantic compatibility. CI is pending.

## 16.17 Latest verification — property tests and model-history segment continuity

Two Hypothesis property tests now generate 30 examples each across process counts, stage assignments (including same-stage ordering), switch ticks and final horizons. For the restricted event-free, unit-step fixed-step↔Mesa fixture, both directions compare combined pre-/post-switch per-process traces with uninterrupted execution. A runtime integration test also proves that explicitly bound GroupRegistry producers can append model events on both sides of a generic successful two-phase switch into one continuous run history. Timed individual additions are recorded as `INDIVIDUAL_ADDED`; recorder-bound registries require a tick.

Python CI `52008348505` passed **1,012 tests**, compilation, 100.00% line and branch coverage. Python Code Quality `52008348543` passed Ruff. V3 Python Prototype CI `52008314146` passed **49 tests**, compilation, deterministic example probe and its 100% coverage gate. These tests validate bounded fixtures and recorder hand-off, not production cross-scheduler compatibility. All 20 production directed pairs remain NOT_ASSESSED.

## 16.18 Restricted source translators and latest verification

Added source-level, schema-checked translators in `scheduler_pair_translators.py` for two bounded candidate pairs. Fixed-step↔Mesa maps only unit-step, event-free, activation-aligned recurring processes and validates process state schemas, registration identity, stage ordering and queue sequence. MASON↔Mesa maps only one-off event queues; recurring MASON events and Mesa processes are rejected. Event identities, ordering fields, callback bindings and counters are preserved and validated.

Both pairs now have bidirectional Hypothesis trace tests (30 examples per direction), plus deterministic same-time ordering and cancellation/rescheduling checks. These are restricted translator tests, not production compatibility approval. Runtime profiles remain unregistered because event handles are scheduler-specific and there is no portable handle/reference rebinding contract; callback factories may also depend on scheduler-specific handle semantics. The MASON/Mesa test callbacks intentionally ignore handles. All 20 production directed pairs remain NOT_ASSESSED.

Python CI `52009462946` passed **1,023 tests**, compilation and 100.00% line/branch coverage; Python Code Quality `52009462958` passed Ruff. V3 Prototype CI `52008314146` passed 49 focused tests and its 100% coverage gate.

## 16.19 Additional run-history producer — affiliation evidence ledger

Added optional run-history recorder binding to `AffiliationExperiment`. Encounter opportunities and association observations are recorded as observations, with recorder append occurring before local ledger mutation. `RunContext.bind_history_to(...)` can bind this producer alongside GroupRegistry, RelationshipEpisodeLedger, SocialInteractionEvidence and ObservationEvidenceLedger. Dedicated CI `52010303597` passed 30 tests, 100.00% line/branch coverage and compilation. Overall Python CI remained in progress at this update.

Producer inventory boundary: H0Ledger is an immutable scenario-input snapshot, not a live producer; supplied H0 events/outcomes/distributions should be included in initial model state/config provenance where relevant. `registry_event_adapters.py` is read-only projection of already-recorded registry events. V2 `social_dynamics.py` remains unchanged.

### 16.20 Final verification — five recorder-bindable V3 ledgers

AffiliationExperiment is now the fifth dynamic V3 producer with recorder binding. It records encounter opportunities and association observations before local mutation. RunContext binding tests include GroupRegistry, SocialInteractionEvidence and AffiliationExperiment; RelationshipEpisodeLedger and ObservationEvidenceLedger have their own recorder tests.

Python CI `52010303565` passed **1,027 tests**, compilation and 100.00% line/branch coverage. Python Code Quality `52010303551` passed. Dedicated AffiliationExperiment CI `52010303597` passed 30 tests, compilation and 100% coverage. Static H0 input and read-only event adapters are distinguished from dynamic producers; V2 remains unchanged.

## 16.21 D13/D14 owner approval and implementation

On 27 December 2026 the owner approved both recommendations in `V3_SCHEDULER_PAIR_COMPATIBILITY_OWNER_DECISION_PACKET_001.md` and instructed implementation of all items.

- D13: `PortableEventRef` uses logical run ID + stable event ID + versioned reference schema. MASON and Mesa portable callbacks receive this reference, not a native handle. MASON supports portable one-off and recurring callbacks plus portable cancel/reschedule; Mesa supports portable one-off callbacks plus portable cancel/reschedule. The runtime supplies stable run identity to adapters. Legacy native-handle APIs remain available but do not qualify a pair for cross-scheduler transfer.
- D14: fixed-step and Mesa now use `SchedulerNeutralProcessContext` with canonical `tick` and `step_index`; `StepContext` and `HybridContext` alias the shared class. The `time` compatibility property and `HybridContext(time=...)` keyword are preserved. Cross-scheduler recurring processes must declare `sds-recurring-process-v1` and versioned process state.
- Portable fixed-step, MASON and Mesa state schemas have advanced to v2. Same-scheduler v1 restore compatibility is retained; v1 data is not eligible for the new cross-scheduler profiles.
- Deterministic/property-based pair tests and new runtime tests now cover both directions of MASON↔Mesa event-only and fixed-step↔Mesa recurring-process transfer, model-state/RNG/history continuity, and injected target-initialization rollback.

The latest complete CI and Code Quality/format verification is still pending. All 20 production matrix entries remain NOT_ASSESSED until the current test runs pass and evidence is reviewed. No default or scheduler ranking changes.

## 16.22 D13/D14 implementation closure and restricted pair support

D13 portable event references now cover MASON, Mesa and EngineHybrid callback schedulers. MASON supports portable one-off and recurring callback events; Mesa and EngineHybrid support portable one-off callback events. Each callback receives a data-only PortableEventRef bound to the logical run ID and stable event ID. Cancel/reschedule operations resolve the reference in the active segment. EngineHybrid state is v2 with v1 same-scheduler restore retained. SimPy logical-process state already persists event IDs and waiter process IDs as data rather than serializing native scheduler handles.

The four restricted directed profiles are now available through build_restricted_scheduler_switching(): fixed-step↔Mesa under D14, and MASON↔Mesa event-only under D13. The returned opt-in compatibility matrix marks exactly these four directions SUPPORTED; the other 16 remain NOT_ASSESSED. SchedulerRuntime accepts the matrix explicitly. A default runtime still has every pair NOT_ASSESSED, and no scheduler default or ranking changes.

Production runtime tests exercise all four directions, continuous run history, model state, RNG preservation, and rollback on target initialization, target import, target model mutation, target RNG consumption and target history mutation. Python CI 52034045805 passed 1,062 tests with 100% line/branch coverage and compilation. EngineHybrid focused CI 52034497498 passed 40 tests, lint and compilation. A further EngineHybrid legacy-v1 restore test was added afterwards; its final full CI and focused workflow reruns are pending. No EngineHybrid cross-scheduler profile is claimed supported.

## 16.23 Final D13/D14 verification and status

Final code verification (commit e8e48cf0538e2a84c3403cd28a4955ad4d000ec4) passed:
- Python CI 52034651628: 1,063 tests; compile passed; 100.00% line and branch coverage.
- Python Code Quality 52034651683: Ruff lint and formatting passed.
- EngineHybrid focused CI 52034651656: 40 tests; lint, format and compilation passed.

D13 is implemented across MASON, Mesa and EngineHybrid portable event callback APIs. SimPy logical-process continuation already stores event IDs and waiter process IDs as data. D14 is implemented as the shared fixed-step/Mesa recurring-process context and state protocol.

The explicit opt-in profile/matrix factory enables exactly four restricted directed pairs: fixed-step↔Mesa recurring-process and MASON↔Mesa one-off event-only. Sixteen directed pairs remain NOT_ASSESSED. The default runtime matrix remains entirely NOT_ASSESSED. No scheduler default or ranking has changed, and no EngineHybrid cross-scheduler pair is enabled.

## 16.24 Review handoff

PR #73 is open against v3.0.3 and is reported mergeable. All required pull-request checks passed. Python CI 52036177243 passed 1,069 tests, compilation and 100.00% line/branch coverage; Python Code Quality 52036177150 passed; EngineHybrid focused CI 52036177163 passed 40 tests, lint, formatting and compilation. PR URL: https://github.com/andy-sizer/social_dynamics_simulation/pull/73. No merge has been performed; owner review/approval is pending.

### Post-merge confirmation — 27 December 2026

PR #73 was merged into `v3.0.3` at 2026-12-27 03:06:33 UTC. Merge commit: `308a9af148985eea91dcdd21f556acbdfad52174`. The associated development branch was deleted by the owner. The integration branch now points to the merge commit.

All 14 workflows triggered for the merge commit completed successfully. Python CI run `52048408875` passed 1,069 tests, source/test compilation and 100.00% line and branch coverage. Python Code Quality run `52048409082` passed. V3 Collective Action H0 CI run `52048408872` passed; the other focused V3 workflows (fixed-step, MASON, Mesa, EngineHybrid, registry event, relationship, interaction, observation and affiliation) also passed.

The merged implementation supports exactly four restricted directed scheduler-transfer profiles through explicit opt-in: fixed-step→Mesa, Mesa→fixed-step, MASON→Mesa and Mesa→MASON. The other 16 directed pairs remain `NOT_ASSESSED`. The default SchedulerRuntime compatibility matrix remains entirely `NOT_ASSESSED`; no scheduler default or ranking changed. These restrictions remain in force after merge.
