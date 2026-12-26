# V3.0.3 Scheduler Adapter Lifecycle Conformance — Implementation Record 001

**Status:** In progress; RUN-D1 through RUN-D8 owner-approved  
**Branch:** `v3.0.3-runtime-lifecycle-decision`  
**Date:** 26 December 2026

## 1. Purpose and authority

This record translates the approved runtime lifecycle contract into a common adapter implementation boundary. It does not create new owner decisions. Where implementation would require a new semantic choice beyond RUN-D1 through RUN-D8, the work must stop at that boundary and return the question to the owner.

All five scheduler implementations remain supported alternatives. This work does not rank them, select a winner, or change the configured default.

## 2. Audited baseline

The five adapter implementations currently provide `initialize(state)`, `advance_to(horizon)`, and `current_time`. Their native advancement methods already preserve the approved exclusive-horizon convention. The current common protocol does not require cleanup, and `advance_to` returns no common action count or outcome.

| Adapter | Native engine | Existing failure signal | Existing pending-work signal | Cleanup contract |
|---|---|---|---|---|
| `fixed_step` | `FixedStepABM` | No common public signal | Recurring registered processes | None |
| `mason_event` | `EventScheduler` | Native `failed` | Active event count | None |
| `simpy_process` | `Environment` | Native `failed` | Queue plus process liveness/waiters | None |
| `mesa_hybrid_abm` | `HybridABM` | Native `failed` | Recurring process queue plus event count | None |
| `engine_hybrid` | `EngineHybrid` | Native `failed` | Active discrete event count plus time-advance processes | None |

The process DES environment explicitly tracks process objects and their `alive` state. A process may remain alive while waiting on an event after the runnable queue becomes empty. Therefore an empty queue is not a completion test. The native MASON, Mesa and engine schedulers also cannot establish scientific model completion merely from their event counts.

## 3. Common adapter boundary required by the approved contract

The runtime-facing adapter boundary must make the following operations and facts consistent:

- `initialize(simulation_state)`: one-time construction/population; must not advance model time.
- `advance_to(exclusive_horizon)`: validate a non-negative integer horizon, reject backwards movement, execute strictly before the horizon, and report the number of native scheduler actions executed.
- `current_time`: expose the authoritative adapter clock as a non-negative integer.
- `failed`: expose native fail-stop state consistently.
- `completion_status`: distinguish model-defined completion from quiescence and ordinary advancement. Absence of runnable work alone must never mean completed.
- `close()`: idempotent cleanup, safe after partial initialization, and safe when called after an earlier failure.

The runtime must treat completion as explicit model/adapter knowledge. For adapters without an explicit completion predicate, the safe result is not-completed; if no work is currently runnable, report quiescence rather than completion. The process adapter must additionally account for live waiting processes.

## 4. Native action counts and result semantics

The adapter action count is a count of native scheduler actions, not social events, individuals, or model-domain transitions. Each native engine already returns an integer count from its exclusive-horizon operation; adapters should preserve that value.

A common runtime advance result is immutable and versioned and reports:
- requested horizon and resulting model tick;
- action count;
- outcome `advanced`, `quiescent`, or `completed`;
- structured diagnostics references.

A failed native advancement raises through the adapter and is recorded by the runtime as a terminal run failure. It must not be converted to a zero-action success.

## 5. Cleanup semantics

The adapters own their native execution objects and are responsible for closing them. Cleanup must:
- be safe if provider construction or initialization fails part-way through;
- be idempotent;
- prevent further advancement after closure;
- release owned resources in reverse acquisition order where resources are acquired in stages;
- preserve the original initialization/advancement exception as primary if cleanup also fails.

For native in-memory schedulers with no external resources, cleanup may be implemented by detaching and clearing the adapter's native-engine reference. For generator-process DES, cleanup must also close live generator continuations where possible and must not claim successful cleanup if a generator refuses to close.

## 6. Implementation sequence

1. Add shared immutable outcome/result types and a runtime-checkable adapter lifecycle protocol.
2. Extend each of the five adapters with action-count reporting, explicit conservative completion/quiescence reporting, failure reporting, and idempotent cleanup.
3. Add native process-DES liveness inspection needed to distinguish live waiters from completed processes.
4. Replace the current live-run public API with runtime-owned lifecycle operations and detached immutable snapshots.
5. Add transition, concurrency, failure-injection, cleanup, quiescence and five-adapter exclusive-horizon tests.
6. Run the full GitHub Actions test, lint, formatting, and scheduler workflow matrix. Do not open a PR until the scoped implementation and CI are review-ready.

## 7. Known semantic limits to preserve

- A fixed-step or recurring hybrid process is not complete merely because no one-off events remain.
- A process-DES environment with live suspended processes and no runnable event is quiescent, not complete.
- An event-only scheduler with no remaining events may be quiescent; it is completed only if an explicit model completion condition says so.
- The current adapters do not provide a universal scientific completion predicate. This implementation must not invent one.
- No checkpoint/restore, RNG policy, state editing, live scheduler switching, CLI/interchange, background runner, or cross-language conformance is added by this work.

## 8. Verification and progress record

The source audit confirms the baseline facts in Sections 2 and 7.

Initial implementation progress:
- Added process-DES inspection for active process count, queued resumptions, quiescence and process completion.
- Added idempotent process-DES cleanup that closes live generator continuations and rejects further execution after closure.
- Updated the SimPy adapter to return native action counts, expose conservative active/quiescent/completed status, and delegate cleanup.
- Added tests for live waiting-process quiescence, eventual process completion, generator cleanup, adapter action counts, and adapter lifecycle behaviour.

The changes are committed on this development branch. They have **not yet been executed locally or by GitHub Actions**. A workflow-run lookup for the latest commit found no push-triggered runs, so there is currently no test or lint result to report. The other four adapters and the runtime-owned state machine remain to be implemented. This is a partial implementation, not a completed lifecycle release.
