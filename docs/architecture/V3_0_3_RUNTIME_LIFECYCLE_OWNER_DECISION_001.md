# V3.0.3 Runtime Lifecycle — Owner Decision Document 001

**Status:** Owner-approved contract; implementation authorised within the scope and exclusions recorded here  
**Decision branch:** `v3.0.3-runtime-lifecycle-decision`  
**Integration branch:** `v3.0.3`  
**Baseline:** `v3.0.3` at `9bca547ccdba175aa9cebc730b8e03b7108696cb`  
**Prepared:** 26 December 2026

## 1. Purpose

Settle the basic lifecycle and operational-control contract for an individual V3 simulation run before implementing runtime controls.

This document deliberately limits the decision scope to:
- lifecycle states and valid transitions;
- the distinction between creating a run and executing it;
- runtime-owned advancement and lifecycle commands;
- immutable inspection results;
- per-run concurrency and operation ordering;
- initialization, failure and cleanup behaviour;
- public API boundaries and acceptance tests.

It does **not** decide RNG algorithm or seed policy, checkpoint/restore, state editing, live scheduler switching, CLI/interchange, or cross-language conformance. Those remain separate contracts.

## 2. Existing baseline and constraints

The source-informed reviews on the prior development branch found:
- `SchedulerRuntime` has run creation and backend construction/initialization, but no runtime-owned public advancement operation.
- The current `SimulationRun` is mutable and exposes backend and authoritative-state references; `get_run()` and `active_runs()` expose live objects.
- The runtime registry lock does not serialize operations on an individual run.
- Backend initialization has no standard cleanup/abort contract if it partially acquires resources and fails.
- The process-DES prototype can retain live Python generator continuations. These are not a portable checkpoint or cross-scheduler transfer format.
- An empty event queue is not sufficient evidence that all processes completed; live waiters may remain.
- External event triggering and thread-affinity are not consistently specified.

The approved time contract is already binding: public model time is a validated non-negative integer tick; intervals are half-open `[start, end)`; advancing to target `T` executes scheduled work strictly before `T`, leaving work at `T` pending. This document does not reopen those decisions.

The following constraints remain mandatory:
1. V2 source and behaviour remain unchanged.
2. All five V3 schedulers remain supported alternatives; no winner or benchmark-selected default.
3. Scheduler choice remains a per-run operational setting.
4. The architecture must continue to support live scheduler switching as a future requirement, but this document does not claim any pair is transferable.
5. Checkpoint/restore and live switching are separate capabilities and separate approval gates.
6. No backend, mutable model state, RNG internals or other live mutable references may escape through public inspection APIs.

## 3. Ownership model

Keep three categories distinct:

| Category | Owner | Examples |
|---|---|---|
| Authoritative model state | Model layer | Individuals, groups, resources, model tick, model-level pending actions |
| Execution state | Scheduler adapter | Event queue, event handles, process continuations, scheduler counters |
| Operational state | Runtime/orchestrator | Run ID, lifecycle state, selected scheduler, operation revision, diagnostics |

The runtime controls when operations occur and publishes operational snapshots. The adapter owns its execution machinery. Neither the adapter nor the public runtime snapshot becomes an alternative authority for scientific model state.

## 4. Proposed lifecycle state machine

Proposed states:
- `created` — configuration accepted and backend initialized; no model advancement has occurred.
- `running` — execution is enabled; explicit advancement commands may be accepted.
- `paused` — execution is suspended at a completed operation boundary.
- `stopped` — explicitly stopped; terminal.
- `completed` — model-defined completion condition reached; terminal.
- `failed` — an unrecoverable runtime/adapter operation failed; terminal.

Proposed transitions:

| Current state | Command or condition | Result |
|---|---|---|
| — | Successful create and initialize | `created` |
| `created` | `start_run` | `running` |
| `created` | `stop_run` | `stopped` |
| `running` | `pause_run` | `paused` |
| `running` | Model-defined termination detected during advance | `completed` |
| `running` | `stop_run` | `stopped` |
| `paused` | `resume_run` | `running` |
| `paused` | `stop_run` | `stopped` |
| Any non-terminal state | Unrecoverable operation failure | `failed` |

All other transitions are rejected with a stable typed error and no state mutation. Repeated pause/resume/start/stop commands are not silently treated as success; they return the documented invalid-transition result. A repeated stop may be defined as idempotent only for resource cleanup, not as a second transition.

**Recommendation:** adopt the six states and transition table above. Treat `stopped`, `completed` and `failed` as terminal. Restart means creating a new run from explicit configuration (and, only after a separate checkpoint contract, an explicit checkpoint); it does not reset or reuse a terminal run.

### 4.1 Completion versus quiescence

Completion must be model-defined, not inferred merely from an empty scheduler queue. An adapter/runtime result must distinguish at least:
- work advanced to the requested horizon;
- model-defined completion;
- quiescence with no immediately runnable event but one or more live waiting processes;
- failure.

A scheduler with no pending events but live waiting processes must not be reported as successfully completed unless the model's explicit completion predicate says so.

### 4.2 Pause and stop safe points

Pause and stop take effect only at a documented operation boundary. They do not interrupt arbitrary Python instructions, a partially applied model event, or a suspended generator frame. A pause request arriving during an advance is either serialized behind that advance or rejected as busy according to the concurrency decision in Section 7.

## 5. Proposed public runtime operations

Recommended minimum API (names are proposals for approval):

| Operation | Proposed meaning |
|---|---|
| `create_run(config, initial_state)` | Validate, construct and initialize a run; return in `created`; do not advance time. |
| `start_run(run_id)` | Transition `created` to `running`; does not itself advance model time. |
| `pause_run(run_id)` | Transition `running` to `paused` at an operation boundary. |
| `resume_run(run_id)` | Transition `paused` to `running`. |
| `advance_run(run_id, target_tick)` | Runtime-owned synchronous advancement to the approved exclusive horizon; valid only in `running`. |
| `stop_run(run_id)` | Stop a non-terminal run and perform adapter cleanup. |
| `inspect_run(run_id)` | Return a detached immutable snapshot. |
| `list_runs()` | Return detached immutable summaries, never live run objects. |

`create_run` is intentionally distinct from `start_run`: backend initialization does not imply that the model has advanced or that execution is enabled. `start_run` only changes lifecycle state; callers use `advance_run` to progress a run. This is a synchronous, explicitly advanced runtime for the initial contract; background/continuous execution is not introduced by implication.

Do not include `restart_run`, checkpoint/restore, `apply_state_change` or `switch_scheduler` in this initial lifecycle API. They require separate semantics and owner decisions.

### 5.1 Advance result

The advance operation should return an immutable, versioned `AdvanceResult` containing at least:
- run ID and operation revision;
- requested target tick and resulting model tick;
- number of scheduler actions executed (not a count of social events);
- outcome classification: advanced, completed, or quiescent;
- structured diagnostics/provenance references.

It must not expose backend objects or mutable state. A backend exception is not a successful or empty result.

### 5.2 Inspection snapshot

The immutable, versioned `RunSnapshot` should contain only deliberately selected operational facts, such as:
- snapshot schema version;
- run ID and lifecycle state;
- model tick;
- selected scheduler ID;
- configuration/schema version and stable configuration fingerprint/reference;
- monotonically increasing operation revision;
- structured failure summary and safe diagnostic references, when present.

It must not contain the live backend, mutable authoritative model state, mutable config containers, RNG objects/internal state, process/generator frames, event handles or arbitrary exception objects. Snapshot nested values must also be immutable/detached. A snapshot already returned must not change when the run advances later.

## 6. Failure, cleanup and atomicity

### 6.1 Creation and initialization

Validate configuration before allocating a backend or registering a run. If factory construction or initialization fails:
1. do not publish/register an active run;
2. invoke adapter cleanup for any partially acquired resources, where an adapter instance exists;
3. release resources in reverse acquisition order;
4. retain cleanup failures as secondary diagnostics;
5. preserve the original construction/initialization failure as the primary error.

**Recommendation:** require an explicit adapter `close()`/cleanup contract that is safe to call after partial initialization and is idempotent. If an adapter has no resources, its implementation may provide a no-op. Do not assume initialization is side-effect-free unless it is proven and tested.

### 6.2 Advancement failure

If an adapter fails during advancement:
- record a structured failure with operation, scheduler, current known model tick and exception classification;
- transition the run to `failed`;
- reject further execution commands;
- attempt best-effort cleanup without masking the primary failure.

Do not promise rollback of already executed model actions. The current adapters do not establish transactional advancement. The failure record must distinguish a known clock from an indeterminate/partially advanced state.

### 6.3 Stop and cleanup failure

Stopping is a lifecycle transition plus resource cleanup. If cleanup fails, retain the cleanup error and report that cleanup is incomplete. Do not silently report successful cleanup. The owner decision must settle whether the operational state remains `stopped` with a cleanup-failure diagnostic or becomes `failed`; recommendation is `failed` where resources may remain active or unsafe, and `stopped` with an explicit cleanup warning only where the adapter can prove execution has ceased.

## 7. Per-run concurrency and ordering

The global registry lock must not be held for the duration of backend execution. Independent runs should be able to progress independently where their adapters permit it.

Two candidate policies for concurrent mutating operations on the same run:

**Option A — reject while busy (recommended for initial API):**
- one mutating operation owns the run gate;
- a concurrent mutating request receives a stable `RUN_BUSY` conflict immediately;
- no hidden queue and no nondeterministic command backlog;
- callers may retry explicitly.

**Option B — FIFO serialization:**
- operations are queued and executed in arrival order;
- requires queue ownership, cancellation, timeout, shutdown and ordering guarantees;
- the order of truly concurrent arrivals still needs a defined arbitration rule.

**Recommendation:** Option A for the initial API. It is simpler to reason about, avoids hidden queued commands and makes caller control explicit. A future FIFO command queue can be added as a separately versioned runtime feature if a concrete use case requires it.

Read-only inspection may run concurrently only against the last fully published immutable snapshot. It must never inspect a backend while that backend is mutating. Each successful state-changing operation publishes a new snapshot/revision atomically.

External event triggering must not bypass this gate. Initially, adapters/environments should be single-run-thread-confined; external triggers must be routed through runtime-owned commands or rejected. No general thread-safety claim is made.

## 8. Stable errors and observability

Define stable machine-readable error codes at least for:
- unknown run;
- invalid lifecycle transition;
- run busy;
- invalid target tick / backward advancement;
- unsupported adapter operation;
- adapter initialization failure;
- adapter advancement failure;
- cleanup failure;
- model completion / quiescence outcome classification.

Error messages may improve without changing codes. Failure records should carry operation name, run ID, scheduler ID, model tick (or indeterminate marker), exception type/classification, primary/secondary distinction and operation revision. Do not serialize arbitrary exception objects or expose stack frames as part of the stable public API.

## 9. Owner decisions requested

Please decide each item independently. Approval is limited to this document's lifecycle scope.

| Decision | Question | Option(s) | Recommendation |
|---|---|---|---|
| RUN-D1 | Adopt the six lifecycle states and transitions in Section 4? | Approve / amend / defer | Approve |
| RUN-D2 | Keep create, start and advance semantically distinct as in Section 5? | Approve / amend / defer | Approve |
| RUN-D3 | Require immutable detached versioned snapshots and summaries, with no live mutable references? | Approve / amend / defer | Approve |
| RUN-D4 | Adopt per-run concurrency Option A (reject concurrent mutating calls as `RUN_BUSY`), with snapshot-only concurrent reads? | Option A / Option B / amend / defer | Option A |
| RUN-D5 | Adopt explicit adapter cleanup after partial initialization and best-effort cleanup on failure, preserving primary errors? | Approve / amend / defer | Approve |
| RUN-D6 | Adopt failure semantics: unrecoverable advance/unsafe cleanup failure becomes `failed`; no rollback promise absent adapter proof? | Approve / amend / defer | Approve |
| RUN-D7 | Adopt explicit completion-versus-quiescence distinction; empty event queue alone is not completion? | Approve / amend / defer | Approve |
| RUN-D8 | Restrict initial execution to synchronous explicit advancement; no implied background runner or thread-safe external triggers? | Approve / amend / defer | Approve |

## 10. Acceptance criteria after approval

Implementation must include:
1. a complete transition-table test, including invalid and repeated commands;
2. explicit tests that create/initialize does not advance model time and start does not advance it;
3. runtime-owned exclusive-horizon advancement tests across all five adapters;
4. immutable snapshot/summary tests, including nested mutation rejection and snapshot stability after later advancement;
5. tests proving no backend, mutable state, RNG object, generator frame or event handle escapes public APIs;
6. per-run busy conflict tests and proof that different runs do not share a global execution lock;
7. initialization failure at each acquisition stage, reverse cleanup order and secondary cleanup-error retention;
8. advancement failure injection, terminal failure transition and no false completion result;
9. quiescence-with-live-waiter versus model completion tests, including process DES;
10. external event trigger/thread-affinity tests;
11. invalid config rejection before backend construction, run registration or RNG consumption;
12. V2 regression suite unchanged and all five scheduler alternatives retained.

Run the complete Python test suite, Ruff quality checks, relevant adapter-specific workflows and common scheduler conformance workflows in GitHub Actions. Coverage claims must state exactly which targets are measured.

## 11. Dependencies and explicit exclusions

- **Approved dependency:** integer tick validation, half-open intervals and exclusive horizon semantics (TIME-D1 through TIME-D4).
- **Approved dependency:** V3 config/validation boundary and side-effect-free parser/preflight (CFG-D1 through CFG-D4, VAL-D1 and VAL-D2).
- **Adapter contract implemented:** initialization, exclusive advancement, action counts, failure reporting, conservative completion/quiescence, cleanup and process-DES thread affinity are now reconciled across all five adapters. Final Python CI, Code Quality and applicable scheduler-specific workflow verification have passed; the lifecycle implementation is complete within this approved scope.
- **RNG-01 remains pending:** this document does not choose algorithm, root-seed/entropy policy or stream derivation.
- **Checkpoint/restore remains separate:** no checkpoint payload, fidelity level or process continuation portability is approved here.
- **Live scheduler switching remains separate:** no directed pair is declared supported; the future 20-pair matrix remains required.
- **State editing, CLI/interchange and cross-language conformance remain separate.**

## 12. Decision record

| Decision | Status | Owner decision / amendment |
|---|---|---|
| RUN-D1 | **Approved — 26 December 2026** | Six lifecycle states and transition table accepted as recommended. |
| RUN-D2 | **Approved — 26 December 2026** | Creation, start and advancement remain distinct operations as recommended. |
| RUN-D3 | **Approved — 26 December 2026** | Immutable detached versioned snapshots/summaries; no live mutable references. |
| RUN-D4 | **Approved — 26 December 2026** | Option A: reject concurrent mutating calls with `RUN_BUSY`; concurrent reads use published snapshots only. |
| RUN-D5 | **Approved — 26 December 2026** | Explicit cleanup after partial initialization and best-effort cleanup, preserving primary failures. |
| RUN-D6 | **Approved — 26 December 2026** | Unrecoverable advancement/unsafe cleanup failure becomes `failed`; no rollback promise without adapter proof. |
| RUN-D7 | **Approved — 26 December 2026** | Completion is distinct from quiescence; an empty event queue alone is not completion. |
| RUN-D8 | **Approved — 26 December 2026** | Initial runtime uses synchronous explicit advancement; no implied background runner or thread-safe external triggers. |

**Approval record:** On 26 December 2026, the project owner explicitly stated: “Accept recommendation for all owner approvals”. This approves all eight recommendations exactly as written, without amendments, within the scope and exclusions of this document. Implementation is authorised for the approved lifecycle contract only.

## 13. Preparation record

Prepared on branch `v3.0.3-runtime-lifecycle-decision` from integration branch `v3.0.3` at baseline `9bca547ccdba175aa9cebc730b8e03b7108696cb`.

The owner has approved RUN-D1 through RUN-D8. The runtime-owned lifecycle, detached snapshots, per-run mutation guard, and common lifecycle surface across all five scheduler adapters have been implemented and verified on this development branch. Process-DES thread affinity, reverse-order cleanup and live-waiter quiescence are included. Python CI, Code Quality, and the applicable engine/Mesa scheduler workflows passed. No PR has been opened and no merge has been performed; PR creation remains subject to explicit project-owner approval.


## Pull request status — 26 December 2026

The implementation branch `v3.0.3-runtime-lifecycle-decision` has been submitted for review in [PR #69](https://github.com/andy-sizer/social_dynamics_simulation/pull/69), targeting `v3.0.3`. The PR is open and unmerged. The review description records the approved RUN-D1..RUN-D8 scope, CI evidence, coverage qualification, and deferred work. Merge remains reserved to the project owner.


## PR #69 check remediation — 26 December 2026

A Ruff formatting-only failure in `scheduler_runtime.py` was corrected on the PR branch; no runtime logic changed. Corrected commit: `42663fca116d07bf3a2518ce01b1e06752d62621`. The subsequent PR checks all passed: Python CI (776 tests and compileall), Python Code Quality (lint and formatting), Engine Hybrid, Mesa Hybrid, and MASON Event Scheduler. PR #69 remains open and unmerged for owner review.
