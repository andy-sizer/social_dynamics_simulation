# V3 Checkpoint and Restore — Owner Decision Packet 001

**Document ID:** V3-ARCH-CHECKPOINT-RESTORE-001  
**Date:** 26 December 2026  
**Status:** CR-01 through CR-09 approved by the project owner; Phase 1 implementation in progress.  
**Baseline:** `v3.0.3`, including merged PR #70 (RNG-01) and PR #69 (runtime lifecycle).  
**Scope:** Exact continuation of a run using the same scheduler implementation. Cross-scheduler migration and live scheduler switching are explicitly separate.

## 1. Purpose

Define a reliable, versioned way to capture a running simulation at a safe point, persist a portable checkpoint, and restore it so that subsequent execution is observationally equivalent to uninterrupted execution.

A checkpoint is not the existing `RunSnapshot`. A `RunSnapshot` is a detached status view; it deliberately contains no mutable model, scheduler or configuration objects. A checkpoint must contain sufficient continuation state for the whole run.

The contract builds on RNG-01's immutable `RNGSnapshot`, but does not confuse RNG continuation with full simulation continuation.

## 2. Current baseline findings

The current runtime provides:
- a run-owned `RunContext` containing the authoritative model state and RNG;
- a `RunManifest` with run identity, scheduler, configuration fingerprints and RNG provenance;
- a mutation lock that serialises lifecycle mutations;
- a common scheduler backend lifecycle interface;
- scheduler registrations with `supports_state_export` and `supports_state_import` capability flags.

The five current scheduler registrations advertise state export/import as unsupported. No common checkpoint API currently exists.

The scheduler prototypes hold materially different internal continuation state:
- fixed-step: tick, registered process identity/order and each process's internal state;
- MASON-style event scheduler: current time, pending event queue, event IDs, sequence/tie-break counters, cancellation/rescheduling generations, and callback/process state;
- Mesa-style hybrid ABM: current time, recurring process activations and counters, pending irregular events and queue ordering/generation state, and process state;
- engine-level hybrid: current time, next integration boundary, pending event queue and ordering/generation state, and time-advance process state;
- SimPy-style process DES: environment time, event queue, event IDs, waiters and process continuations. Arbitrary live Python generator frames cannot be safely or portably serialised.

The current adapters construct fresh native scheduler objects and register application-supplied process/event providers. They do not yet export or import their native continuation state. Callback closures and arbitrary application objects cannot be made portable by serialising their Python representation.

## 3. Proposed owner decisions

### CR-01 — Exact continuation, not approximate restart

A successful restore must continue from the exact captured safe point. Given the same code/runtime versions and deterministic external inputs, split execution (run → checkpoint → restore → run) must match uninterrupted execution in model state, RNG outcomes, scheduler-visible trace and final result.

A restore must never silently reset a scheduler, regenerate pending work, reseed RNG, or rerun already-completed work.

### CR-02 — Safe-point capture

Checkpoint capture is permitted only when:
- no run mutation or scheduler advancement is in progress;
- the runtime has acquired the run's mutation lock;
- the scheduler is between callbacks/activations, not inside user model code;
- all model and scheduler state is internally consistent;
- any external event/input boundary is either fully committed or explicitly represented as pending.

The first implementation should capture only at completed `advance_run` boundaries. Mid-callback or asynchronous interruption is out of scope.

### CR-03 — Complete checkpoint contents

The checkpoint envelope must contain, at minimum:

1. checkpoint schema ID/version and canonical encoding ID;
2. stable logical `run_id`, checkpoint ID, checkpoint generation/revision and capture tick;
3. original immutable run manifest and exact run configuration needed to reconstruct the run;
4. model identity/version and a model-owned, detached serialisable state payload;
5. scheduler ID, scheduler implementation/version and a scheduler-owned continuation payload;
6. complete RNG descriptor and RNG stream snapshot, including every materialised stream position;
7. event/evidence producer identities, local sequence positions and acknowledged recording cursors where such producers are attached to the run;
8. required external-input cursor/offsets or a declaration that the run has no external input stream;
9. integrity digest over canonical checkpoint content.

The checkpoint must not contain live Python objects, locks, threads, file handles, callbacks, closures, generator frames or arbitrary pickle payloads.

### CR-04 — Explicit state codecs; no pickle

Model and scheduler state must be exported through explicit versioned codecs/protocols. Payloads must use a language-neutral data representation (initially canonical JSON-compatible values). Any future binary payload must be separately typed, versioned, length-bounded and covered by the envelope integrity digest.

Do not use `pickle`, `cloudpickle`, `dill`, object reprs or executable deserialisation. Restore must validate types, bounds, required fields, duplicate keys and schema versions before constructing mutable runtime objects.

### CR-05 — Same-scheduler restore in this release

A checkpoint records the scheduler identity and implementation version. This contract authorises restore only into the same scheduler identity and compatible implementation version. It does not promise that a checkpoint made by one scheduler can be restored by another.

This is deliberate: scheduler switching remains an architectural requirement, but must have its own portability contract and must not be inferred from the checkpoint format. The five schedulers remain supported alternatives; no scheduler is ranked or selected as a winner.

### CR-06 — Process continuation must be explicit

Registered processes must implement a stable checkpoint-state protocol, or be reconstructed from a model-owned process descriptor plus explicit process-local state. A generic Python object or callback closure is not sufficient.

For the SimPy-style process DES, arbitrary generator continuations cannot be captured portably. The recommended path is to introduce an explicit serialisable process state-machine protocol for checkpoint-capable model processes. Until that exists, this scheduler must report checkpoint capability as unavailable for such runs rather than claim partial recovery.

### CR-07 — Fail closed and preserve provenance

Unknown schema versions, missing codecs, mismatched scheduler/model versions, corrupt digests, unsupported process state, missing external input, or incompatible RNG versions must cause a clear restore failure before the run becomes visible as active.

The restored execution retains the logical run ID and original manifest; it receives a distinct recovery-instance identifier and records the source checkpoint ID. It must not overwrite or mutate the source checkpoint.

### CR-08 — Durable-write boundary and atomicity

Checkpoint creation first produces a detached immutable checkpoint object. Storage is a separate boundary. The initial implementation should define a storage protocol and a local filesystem implementation that writes to a temporary file, flushes, verifies the completed content, and atomically renames it into place where the filesystem supports that operation.

A failed or interrupted write must not expose a partial checkpoint as valid. Storage backend selection, remote/cloud storage, encryption/key management and retention policy remain separate decisions.

### CR-09 — Schema evolution

Checkpoint schema, model payload schema, scheduler payload schema and RNG snapshot schema are independently versioned. Unknown versions are rejected. Any migration must be explicit, deterministic, tested with frozen fixtures, and must not change the original checkpoint. No automatic best-effort migration is allowed.

## 4. Proposed API boundary

The proposed logical API (names illustrative until owner approval):

- `SchedulerRuntime.create_checkpoint(run_id) -> CheckpointDescriptor`
- `SchedulerRuntime.restore_checkpoint(checkpoint_source, registry, providers) -> RunSnapshot`
- `SchedulerBackend.export_checkpoint_state() -> SchedulerStatePayload`
- `SchedulerBackend.import_checkpoint_state(payload) -> None`
- model-owned state codec: `export_state()` / `restore_state(payload)`
- storage protocol: `write_atomic(checkpoint_id, canonical_bytes)`, `read(checkpoint_id)`, `list()`

The runtime owns orchestration, locking, envelope validation, provenance and RNG capture. The model owns its domain-state schema. The scheduler backend owns its queue/time/continuation state. The RNG module owns its existing versioned RNG snapshot. Storage owns durable bytes and atomic publication.

No component may reach into another component's private internals to manufacture a checkpoint.

## 5. Restore sequence

1. Read the complete checkpoint bytes and verify the envelope digest.
2. Validate every schema/version, required codec, scheduler identity/version, model identity/version and external-input dependency.
3. Decode into detached validated payloads; do not register an active run yet.
4. Reconstruct model state using its approved codec.
5. Reconstruct the run-owned RNG from the exact RNG snapshot; do not draw during restore.
6. Construct the matching scheduler backend and import its state, including pending work and deterministic ordering counters.
7. Rebuild the run context and provenance record; retain logical run ID and add recovery-instance/checkpoint provenance.
8. Run consistency checks across model time, scheduler time, RNG descriptor, producer cursors and manifest.
9. Publish the restored run only after every step succeeds. On any failure, close temporary resources and publish no active run.

Restore preflight and reconstruction must consume no random draws and must not invoke model callbacks or advance simulation time.

## 6. Capability and scheduler support policy

A scheduler may advertise checkpoint export/import support only after its backend and every registered model process/provider required for the run support the protocol. A registration-level boolean alone is not sufficient evidence for an individual run.

Initial capability matrix from current code:

| Scheduler | Current export/import flags | Main continuation challenge |
|---|---:|---|
| fixed_step | false / false | Process-local state and registration identity |
| mason_event | false / false | Pending callbacks, queue counters and callback state |
| mesa_hybrid | false / false | Recurring processes plus irregular events and counters |
| engine_hybrid | false / false | Time-advance process state, integration boundary and events |
| simpy_process | false / false | Generator frames and suspended process continuations |

All five remain in the product architecture. Capability may be introduced in stages, but unsupported runs must be told clearly and must not emit misleading checkpoint files.

## 7. Consistency, determinism and integrity invariants

- Captured model time equals scheduler time and the published runtime tick.
- The checkpoint's RNG descriptor exactly matches the run manifest.
- Restored RNG continuation yields the same next values as the uninterrupted run.
- Every pending event/process has a stable identity and exactly one valid continuation record.
- Queue tie-break sequence, cancellation/reschedule generations, recurring activation counters and next-ID counters are preserved exactly.
- No event already committed before capture is replayed; no pending event is lost.
- External inputs are replayed neither twice nor skipped.
- Checkpoint export itself does not mutate model state, scheduler state, event history or RNG state.
- Repeated export at an unchanged safe point produces semantically identical payloads (excluding explicitly documented capture metadata).
- Digest verification detects corruption; schema validation rejects malformed or oversized payloads before expensive object construction.

## 8. Required verification programme

1. **Golden split-run equivalence:** uninterrupted execution versus run/checkpoint/restore/continue, comparing model state, trace, RNG continuation and final outputs.
2. **Scheduler-specific queue tests:** pending events, equal-time tie-breaks, cancellation, rescheduling, recurring work and integration boundaries.
3. **Process-state tests:** mutable process-local state, process identity/order and rejected unsupported closures/generators.
4. **RNG tests:** partially consumed blocks, multiple named streams, never-drawn streams, counter boundaries, seed provenance and exact next-word continuation.
5. **Failure injection:** interrupted writes, truncated bytes, digest mismatch, invalid JSON, duplicate keys, unknown schemas, missing codecs and backend-import failures.
6. **Lifecycle/concurrency:** capture while running/advancing is rejected or waits safely; lock contention; no partial active run after restore failure.
7. **External event/input continuity:** producer stream identity/sequence, acknowledged sink cursor and input offsets are preserved when those services are integrated.
8. **Property-based tests:** serialise/restore round trips, arbitrary valid stream positions and scheduler queue states.
9. **Cross-version fixtures:** frozen checkpoint fixtures and explicit migration tests; no silent fallback.
10. **Cross-scheduler boundary:** verify that a checkpoint from scheduler A is rejected by scheduler B under this contract. Future scheduler migration gets separate tests.

## 9. Implementation plan after approval

**Phase 1 — Contract and codec foundation**
- Add immutable checkpoint envelope, schema/version definitions, canonical encoder/decoder and integrity digest.
- Add model-state codec protocol and scheduler backend export/import protocol without claiming unsupported adapters work.
- Add safe-point orchestration and checkpoint capability reporting.
- Implement atomic local-file storage behind a protocol.
- Add validation, corruption, no-draw and no-side-effect tests.

**Phase 2 — Scheduler support**
- Implement and test state codecs for each scheduler's native time/queue/counter state.
- Implement explicit process-state codecs for the registered model processes.
- Convert checkpoint-capable SimPy-style model processes from opaque generator frames to explicit state machines; do not attempt generator-frame serialisation.
- Enable capability per run only after the complete registered process set is checkpointable.

**Phase 3 — Restore and equivalence**
- Implement staged restore and publish-after-validation.
- Add split-run golden equivalence and failure-injection suites for every supported scheduler.
- Verify no random draws during preflight/restore and preserve exact RNG state.
- Benchmark checkpoint size, capture/restore latency and overhead descriptively; no scheduler ranking.

**Phase 4 — Readiness**
- Complete all required CI, property-based, integration, regression and reproducibility tests.
- Update API contracts, user-facing capability documentation and project registers.
- Submit a review-ready PR; do not merge without owner approval.

## 10. Explicit exclusions

This packet does not approve:
- live scheduler switching or cross-scheduler checkpoint migration;
- automatic scheduler selection or scheduler ranking;
- arbitrary Python object/pickle serialisation;
- process termination/recovery from an unsafe mid-callback point;
- distributed execution, multi-host coordination or concurrent writers;
- remote storage, encryption/key management, retention or user interface;
- model mechanisms or scientific changes;
- any modification to frozen V1/V2.

## 11. Owner decision record

The project owner explicitly approved CR-01 through CR-09 on 26 December 2026, including:
- exact same-scheduler continuation as the initial acceptance target;
- safe-point-only capture at completed runtime advancement boundaries;
- explicit serialisable process-state protocols instead of Python object/generator serialisation;
- staged support for all five schedulers, with truthful per-run capability reporting;
- local atomic file storage as the first concrete persistence implementation;
- no cross-scheduler migration until a separate contract is approved.

**Implementation status:** authorised. Phase 1 foundation is implemented on branch `v3.0.3-checkpoint-phase1`; scheduler-specific continuation support remains outstanding. See the implementation update below for the verified scope and current limitations.


## Implementation update — Phase 1 foundation (26 December 2026)

CR-01 through CR-09 were explicitly approved by the project owner. Phase 1 implementation is underway on branch `v3.0.3-checkpoint-phase1`, based on the approved contract branch.

Implemented so far:
- `implementations/python/src/checkpointing.py`: immutable detached checkpoint envelope, schema `sds-v3-checkpoint-v1`, canonical JSON encoding, SHA-256 integrity verification, strict field/version/duplicate-key/non-finite-number/size validation, 128 MiB maximum envelope, and atomic local-file storage with temporary-file verification before publication. No pickle or executable deserialisation.
- `SchedulerRuntime.create_checkpoint`: safe-point capture under the per-run mutation lock; requires a live backend, explicit registration export/import capability, backend state export protocol and explicit model state codec. It checks that export did not consume RNG state.
- `SchedulerRuntime.restore_checkpoint`: strict model/scheduler/config/manifest/RNG provenance validation, staged model/RNG reconstruction, scheduler restore without calling normal initialisation, no-draw check, tick consistency check, and publish-after-success. Restored runs are paused and retain the logical run ID.
- `recovery_provenance`: records a distinct recovery-instance ID and source checkpoint ID.
- Tests cover canonical round trips, detached payloads, digest corruption, duplicate keys, non-finite values, schema validation, atomic storage, unsupported schedulers, mutation-lock safe points, RNG no-draw behaviour, restoration and recovery provenance.

Current limitation: fixed-step is the first production scheduler with checkpoint export/import enabled, conditional on every registered process implementing the explicit process codec. The other four production adapters remain disabled pending their scheduler-specific continuation codecs. Full all-scheduler split-run equivalence remains subsequent work. Producer cursors and external-input cursors currently have empty payloads because those integrations are not yet attached to the runtime.

CI on the branch has exposed test-fixture issues which are being corrected. The latest observed Python Code Quality run passed Ruff lint and formatting; Python CI is still running on the then-current head. This is not yet a review-ready implementation PR.


### Fixed-step scheduler checkpoint support — 26 December 2026

The fixed-step scheduler is now the first production prototype with an explicit checkpoint protocol:
- `FixedStepABM` exports/restores its tick, started state, registration order and process identities.
- Every registered process must provide a stable `checkpoint_process_id`, `checkpoint_state_schema_version`, `export_checkpoint_state()` and `restore_checkpoint_state(payload)`. Missing process codecs fail closed as unsupported.
- The fixed-step backend rebuilds process objects from the restored model state using its process provider, then imports scheduler/process continuation state without stepping or invoking model callbacks. The provider must be a pure reconstruction factory; runtime checks that it does not consume RNG state.
- A split-run equivalence test compares uninterrupted execution with checkpoint/restore/continue and reaches the same model count and tick.

Verification on implementation commit `cc387561c26b67298d732b79d005bdd6c8544c55`:
- Python CI: **864 passed in 33.56s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured targets (not a claim of 100% coverage for checkpoint modules).
- Python Code Quality/Ruff passed.
- V3 Fixed-Step ABM Prototype CI passed (lint, formatting, tests and compile).

The other four production schedulers (MASON event, Mesa hybrid, engine hybrid and SimPy process DES) remain checkpoint-disabled pending their own explicit event/process continuation codecs. Producer cursors and external-input cursors remain empty until those integrations are attached.
