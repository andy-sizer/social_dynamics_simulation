# V3.0.3 Scheduler Runtime-Control API Review

**Status:** Initial architecture review; design baseline proposed, not yet approved  
**Review branch:** `v3.0.3-api-contract-review`  
**Integration branch:** `v3.0.3-scheduler-runtime-control`  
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
