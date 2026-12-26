# V3 Scheduler Switch Pair Assessment Register 001

**Status:** Initial assessment register — no production pair enabled  
**Date:** 27 December 2026  
**Branch:** `v3.0.3-live-scheduler-switch-implementation`

## Purpose and decision rule

This register enumerates the 20 directed, non-self scheduler pairs. It is an assessment worklist, not a ranking. Every pair currently remains `NOT_ASSESSED`. This means that no production compatibility claim has been made; it does not mean that the pair has been proven impossible.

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
| `fixed_step` | `fixed-step-state-v1` | Tick, process identity, stage, registration order and versioned process-owned state |
| `mason_event` | `mason-event-queue-v1` | Current time, event IDs, time, priority, insertion sequence, generation, interval and callback bindings |
| `simpy_process` | `logical-process-environment-v1` | Stable logical-process IDs/types, factory payloads, process state, suspension reason, event/waiter state and queued resumptions |
| `mesa_hybrid_abm` | `mesa-hybrid-continuation-v1` | Model time, step size, process identity/stage/step index/state, next activation and irregular event queue |
| `engine_hybrid` | `engine-hybrid-continuation-v1` | Model time, integration step/boundary, time-advance process state and irregular event queue |

The schemas are deliberately scheduler-specific. Same-scheduler checkpoint import/export support does not imply cross-scheduler compatibility.

## Directed pair register

| Source → target | Status | Principal assessment gap |
|---|---|---|
| `fixed_step` → `mason_event` | NOT_ASSESSED | Translate staged per-tick process activations into timed/priority callback events while preserving registration ordering and repeat/cancel semantics. |
| `fixed_step` → `simpy_process` | NOT_ASSESSED | Map stage-based step processes into logical-process continuations without inventing suspension or event-wait state. |
| `fixed_step` → `mesa_hybrid_abm` | NOT_ASSESSED | Reconcile fixed-step tick/stage order with hybrid process step index and next-activation queue. |
| `fixed_step` → `engine_hybrid` | NOT_ASSESSED | Map discrete tick processes to integration-boundary execution without changing time semantics. |
| `mason_event` → `fixed_step` | NOT_ASSESSED | Convert pending time/priority/sequence/callback records into process state and tick activations; event callbacks may not have a step-process equivalent. |
| `mason_event` → `simpy_process` | NOT_ASSESSED | Convert callback event lifecycle into logical-process resumptions and event waiters while preserving cancellation and same-time ordering. |
| `mason_event` → `mesa_hybrid_abm` | NOT_ASSESSED | Preserve event queue semantics while introducing hybrid process activation state and step-size constraints. |
| `mason_event` → `engine_hybrid` | NOT_ASSESSED | Reconcile discrete event time/priority with integration boundaries and time-advance process state. |
| `simpy_process` → `fixed_step` | NOT_ASSESSED | Logical-process suspension, waiter ordering and resume payloads have no general fixed-step process representation. |
| `simpy_process` → `mason_event` | NOT_ASSESSED | Translate process continuation and event waits into callback/event records without losing process identity or wake-up causality. |
| `simpy_process` → `mesa_hybrid_abm` | NOT_ASSESSED | Map logical-process suspension/resumption into staged hybrid activations and irregular events. |
| `simpy_process` → `engine_hybrid` | NOT_ASSESSED | Map logical-process suspension/resumption onto integration-boundary execution and irregular event scheduling. |
| `mesa_hybrid_abm` → `fixed_step` | NOT_ASSESSED | Preserve process step indices and irregular event timing when converting hybrid activations into fixed tick/stage order. |
| `mesa_hybrid_abm` → `mason_event` | NOT_ASSESSED | Target event queue alone does not represent the source's continuing hybrid process state without a process-to-callback encoding. |
| `mesa_hybrid_abm` → `simpy_process` | NOT_ASSESSED | Convert stage/step/next-activation state into logical-process suspension and event-wait state. |
| `mesa_hybrid_abm` → `engine_hybrid` | NOT_ASSESSED | Both are hybrid, but step-size, integration boundary, process activation and event queue semantics need an exact mapping. |
| `engine_hybrid` → `fixed_step` | NOT_ASSESSED | Continuous integration state and next integration boundary cannot be assumed equivalent to discrete fixed ticks. |
| `engine_hybrid` → `mason_event` | NOT_ASSESSED | Event queue conversion alone omits time-advance process state and integration continuation. |
| `engine_hybrid` → `simpy_process` | NOT_ASSESSED | Convert integration processes/boundaries into logical-process suspension and resume semantics. |
| `engine_hybrid` → `mesa_hybrid_abm` | NOT_ASSESSED | Reconcile integration step/boundary with Mesa step size and process activation timing; no equivalence is assumed. |

## Current implementation support

The runtime now provides:
- an explicit `SchedulerTransferProfile` registry for directed JSON-only state translators;
- evidence matching between a profile and a `SUPPORTED` matrix entry;
- staged target construction with detached model state and RNG;
- target tick, model-state and RNG validation before commit;
- append-only history staging/persistence before backend replacement;
- source-preserving rollback on target preparation/validation failure; and
- run-manifest v2 plus checkpoint v2 for provenance/history continuity.

A deterministic fake-adapter test validates the transaction mechanics. It is not production evidence for any pair in this register. All 20 production entries remain `NOT_ASSESSED`; no live switch between the five production adapters is currently enabled.

## Next assessment work

For each directed pair, implement the adapter-state translator only after reviewing the exact export/import invariants, then build pair-specific uninterrupted-vs-switched trace tests. Test same-time ties, recurring events, cancellation/rescheduling, process lifecycle, quiescence, clock boundaries, RNG streams, and rollback. Record evidence references in both the transfer profile and compatibility matrix. Do not infer support from matching field names or from passing same-scheduler checkpoint tests.

## Runtime gating and transaction test evidence — 27 December 2026

A runtime test now iterates across all 20 directed production pairs. For every pair, the runtime returns `not_assessed`, retains the source scheduler, and does not invoke the target scheduler factory. This proves that the current production matrix cannot accidentally switch an unassessed pair.

The generic two-phase transaction test suite uses deterministic fake adapters and covers successful commit with persisted continuous history, checkpoint/restore after the scheduler identity changes, target-factory failure, target-initialization failure, target-import failure, target model mutation, target RNG consumption, target history mutation, source cleanup failure after commit, and evidence mismatch. These tests validate transaction mechanics and rollback boundaries; they are not evidence for any real scheduler pair's semantic compatibility.

Python CI run `52000343432` passed at `48ba4e465393b9153aa4f37bb63cf17f62072b34`: **983 tests passed**, compile step passed and coverage reports uploaded. Python Code Quality run `52000388696` passed at `e8dde90fcc607e99e14288240a49d02af0369156`. The Python CI run for that formatting-only head was still in progress at the time of this update.

### Final verification update (27 December 2026)

Python CI run `52000388687` passed at code head `e8dde90fcc607e99e14288240a49d02af0369156`: **983 tests passed**, compile step passed and coverage reports uploaded. Python Code Quality run `52000388696` passed at the same code head.
