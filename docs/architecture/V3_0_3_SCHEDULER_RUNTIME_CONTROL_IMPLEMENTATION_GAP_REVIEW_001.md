# V3.0.3 Scheduler Runtime-Control Implementation Gap Review

**Status:** Technical review findings; proposed contract amendments, not approved  
**Review branch:** `v3.0.3-api-contract-review`  
**Integration branch:** `v3.0.3`  
**Baseline reviewed:** `4203fe205a015481a2dbde89ed86df55aa3ba27f` plus the API-review commit on this branch  
**Date:** 25 December 2026

## 1. Purpose and scope

This review deepens the initial API review by checking the current runtime implementation, its tests, and the SimPy-style process environment against the intended V3.0.3 architecture. It identifies contract gaps that should be resolved before lifecycle, checkpoint, or live-switch implementation.

No source implementation was changed by this review. No runtime-control capability is claimed.

## 2. Findings requiring API-contract decisions

### R1 — Runtime does not own the execution command (high)

The backend protocol exposes `advance_to(horizon)`, but `SchedulerRuntime` has no corresponding public method. Callers can only advance by obtaining the live `SimulationRun` from `get_run()` and calling its exposed backend directly. This bypasses the runtime's intended ownership of lifecycle, synchronization, error handling, diagnostics, and audit history.

**Recommendation:** Add a runtime-owned operation such as `advance_run(run_id, horizon)` (or settle an equivalent name). It must validate the run state and horizon, serialize operations for that run, invoke the adapter, record the outcome, and define how backend exceptions affect lifecycle state. Do not expose the backend as part of the public inspection result.

### R2 — Mutable runtime internals are public (high)

`SimulationRun` is mutable and exposes its backend and authoritative state. `get_run()` returns the exact stored object; `active_runs()` returns a tuple containing the same live objects. A caller can replace the scheduler, change the scheduler ID, mutate state, or otherwise bypass runtime invariants. The existing test explicitly asserts object identity, so it currently codifies this exposure.

**Recommendation:** Treat the mutable run record as private runtime state. Return immutable, versioned `RunSnapshot` values from inspection/listing methods. Snapshot fields should be deliberately selected and should not contain backend objects or mutable authoritative-state references. Replace identity-based tests with snapshot-content and mutation-rejection tests.

### R3 — Configuration immutability is shallow (medium)

`RunConfig` copies its outer options mapping and wraps it in `MappingProxyType`, but nested dictionaries, lists, sets, and custom objects remain mutable. A factory or caller can therefore mutate configuration contents after run creation despite the frozen dataclass and read-only outer mapping.

**Recommendation:** Decide the supported configuration value model. Prefer validated, versioned, JSON-compatible values and a defensive deep copy/freeze (or immutable canonical representation). Reject unsupported values explicitly. Add nested-mutation and round-trip tests. Do not silently rely on a shallow mapping proxy as a durable checkpoint/configuration boundary.

### R4 — Per-run concurrency and operation ordering are undefined (high)

The runtime lock protects only the run dictionary. It does not serialize execution or future pause/resume/stop/inspect/checkpoint/switch commands for a single run. A global lock held across backend execution would unnecessarily block unrelated runs, while no per-run coordination would permit conflicting commands and unsafe inspection during mutation.

**Recommendation:** Specify a per-run operation gate/lock and a documented concurrency model. Define which operations are mutually exclusive, which read-only operations may run concurrently, how cancellation is handled, and how runtime-wide listing avoids exposing partially updated state. Keep independent runs able to progress concurrently where the execution environment permits it.

### R5 — Creation has no backend cleanup/abort contract (medium)

`create_run()` calls the backend factory and then `initialize()` before publishing the run. This avoids exposing a half-initialized run, but the protocol has no disposal/abort operation if initialization partially allocates resources and then fails.

**Recommendation:** Add an optional, well-defined adapter cleanup contract (for example, `close()`/ `dispose()`) or require initialization to be side-effect-free until it succeeds. Specify cleanup behaviour for factory, initialization, restore, and failed scheduler-switch operations. Cleanup failures must not hide the original failure.

### R6 — The run-creation and run-start vocabulary is ambiguous (medium)

The existing method is `create_run()`; the proposed public API says `start_run()`. Current creation constructs and initializes a backend but does not advance model time. “Start” could mean creation, transition to running, or first execution.

**Recommendation:** Keep distinct, unambiguous commands: create/initialize a run, then advance or start execution. Define initial lifecycle state and whether a created run is paused, ready, or running. Do not overload `start_run` without a precise semantic definition.

### R7 — Common horizon and time-boundary semantics need an explicit contract (high)

The five prototypes have different execution models. Existing scenario notes already distinguish fixed-step interval boundaries from event schedulers' inclusive `run_until` horizons. The minimal backend method `advance_to(horizon)` does not state whether the horizon is inclusive, what clock value is reported afterward, how same-time events are drained, or how floating-point and invalid horizons are handled.

**Recommendation:** Define a scheduler-neutral advance contract (absolute model-time horizon, monotonicity, finite numeric domain, boundary inclusion, same-time draining, and resulting clock). Where a prototype cannot implement the common contract without changing its semantics, declare the limitation/capability explicitly rather than silently normalizing traces. Preserve scheduler-specific documented behaviour where no common guarantee is claimed.

## 3. Process-environment findings relevant to checkpoint and lifecycle

### P1 — Suspended generator continuations are not a portable checkpoint payload (blocking for generic cross-scheduler transfer)

The process environment stores live Python generator objects in `Process._generator`. A suspended generator contains interpreter-managed continuation state and cannot be treated as a portable, versioned data payload.

**Recommendation:** Do not promise generic checkpoint/restore or cross-scheduler transfer for active generator processes. A future process adapter may support only explicitly declared checkpoint points with model-authored continuation tokens/state, or report the capability as unsupported.

### P2 — Failure leaves a partially advanced process record (medium)

If a process raises while being resumed, the environment marks itself failed and re-raises. The queue entry has already been popped, the process remains marked alive, and its generator may be unusable. The environment refuses future execution, but there is no structured failure snapshot or cleanup contract.

**Recommendation:** Define terminal failure semantics and diagnostics. Record the failing process ID, model time, exception classification, and whether the failed process is considered terminated/indeterminate. Do not imply that the environment can resume after failure. Add failure-injection tests.

### P3 — Empty event queue does not necessarily mean successful completion (medium)

A process can be alive while waiting on an event whose trigger is never scheduled. In that case the queue can become empty while live processes remain. `run(until=None)` currently returns an execution count without distinguishing completed, quiescent, or deadlocked/waiting states.

**Recommendation:** Define environment/run outcomes that distinguish completion from quiescence with live waiters. Expose waiting-process diagnostics and avoid treating an empty queue alone as successful completion.

### P4 — External event triggering and thread ownership are unspecified (medium)

`Event.succeed()` can schedule waiting processes through the environment. The environment has no synchronization or documented thread-affinity contract. Runtime-level per-run serialization will not by itself make direct external event calls safe.

**Recommendation:** State whether each environment is single-thread confined. If external event triggering is allowed, route it through a runtime-owned command or add an explicit thread-safe ingress queue. Do not imply thread safety from the runtime registry's lock.

## 4. Contract and test amendments

Before implementation, add these public contract requirements:

1. Runtime-owned `advance_run` (or equivalent) and no public backend access.
2. Immutable/versioned run snapshots; no live mutable references.
3. Defined configuration value schema and deep immutability.
4. Per-run operation serialization and explicit concurrency guarantees.
5. Backend abort/disposal behaviour for partial initialization and failed transitions.
6. Separate create/initialize and execute/start semantics.
7. Exact common horizon, clock, and same-time event-boundary semantics.
8. Explicit distinction between completed, quiescent/waiting, stopped, and failed process environments.
9. Typed failure/unsupported results and diagnostic provenance.
10. Contract tests for all of the above, including nested configuration mutation, attempted snapshot mutation, concurrent command races, initialization cleanup, horizon boundaries, and process failure/quiescence.

The existing test asserting `runtime.get_run(run.run_id) is run` should be replaced when the public snapshot boundary is implemented. Until then, it is evidence of the current exposure, not a desired future contract.

## 5. Recommended implementation order

1. Resolve API vocabulary and the runtime-owned advance operation.
2. Define immutable snapshots, configuration representation, and per-run concurrency.
3. Define lifecycle transitions and failure/cleanup semantics.
4. Define scheduler-neutral time/horizon semantics and adapter conformance tests.
5. Define checkpoint payload/versioning independently from cross-scheduler transfer.
6. Build capability declarations and the directed scheduler-pair compatibility matrix.
7. Implement only transitions that pass deterministic trace, state, and rollback tests.

## 6. Explicit non-decisions

- No scheduler is preferred or ranked.
- No scheduler default is changed by this review.
- All five scheduler prototypes remain supported alternatives.
- Live switching remains an architectural requirement, but no universal pair compatibility is assumed.
- Checkpoint/restore and cross-scheduler transfer remain separate capabilities.
- No source code, runtime behaviour, PR, merge, or release was changed by this review.
