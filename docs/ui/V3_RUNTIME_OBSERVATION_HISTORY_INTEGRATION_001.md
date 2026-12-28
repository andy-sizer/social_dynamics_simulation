# V3 Runtime Observation History Integration 001

**Document ID:** V3-RUNTIME-OBSERVATION-001  
**Version:** 0.2  
**Date:** 29 December 2026  
**Status:** Implemented and merged in PR #95  
**Project:** Social Dynamics Simulation V3

## Purpose

Connect the fixed-step scheduler runtime, recurring terrain/environment process, immutable UI observation DTOs and append-only observation history. The scheduler remains the sole owner of execution and time; this is a runtime-backed read model, not a second simulation engine.

## Implemented and merged

- `TerrainEnvironmentSimulation` composes the existing `SchedulerRuntime`, fixed-step scheduler registration and deterministic valley/storm fixture.
- Each run receives its own world, environmental process, run ID and observation-history recorder.
- A thin recurring-process decorator delegates all model work to `EnvironmentalStepProcess`; it does not implement rainfall, infiltration, runoff or storm equations.
- Each process activation records a typed `ProcessObservation` at its authoritative interval-start tick.
- Discrete storm lifecycle events are automatically dispatched in the fixed-step demo run and recorded in the same history before the process observation for that activation.
- The demo lifecycle is fixed: storm starts at tick 0, intensity multiplier changes to 1.5 at tick 3, and the storm ends at tick 7. Inactive periods use zero effective rainfall forcing while retaining the configured lifecycle intensity.
- After an explicit advance completes, the facade returns a coherent runtime snapshot, immutable environment snapshot at the resulting exclusive boundary tick, and a page of run-scoped event/process history.
- Histories are isolated per run and support canonical JSON serialization and validated restoration.
- Scenario-specific checkpoint capture/restore uses the existing `CheckpointEnvelope`, `StateCodecRegistry` and `SchedulerRuntime` APIs. The continuation includes delegated environmental state, storm lifecycle state and typed observation history. Restored runs are paused and require explicit resume.
- Facade-level locking serializes run mutations and observation retrieval so snapshots are taken after a completed runtime mutation.

## Time semantics

A process activation at tick `t` represents interval `[t, t+1)`. Its process observation is anchored at `t`. A lifecycle event due at `t` is dispatched and recorded before the process observation for that interval. After advancing to exclusive boundary `T`, runtime and environment snapshots are both anchored at `T`; there is no process activation observation at the boundary itself.

## Checkpoint and recovery scope

The continuation schema is `terrain-observation-wrapper-v2`; the scenario codec ID is `deterministic-valley-storm-lifecycle-v1`. Checkpoint state preserves the delegated process continuation, observation-history JSON, lifecycle active state, next event-plan index, configured intensity and event trace. Restore validates the saved lifecycle state and trace against the deterministic event plan and checks effective intensity consistency with the delegated process state.

This codec supports the versioned deterministic demo scenario only. It is not a general arbitrary-world serialization format.

## Explicit limits

- The lifecycle plan is a deterministic demo fixture, not a general user-configurable event-plan API.
- Lifecycle dispatch occurs inside the fixed-step activation path. The separate portable MASON event queue/callback adapter is not integrated into this run.
- No cross-scheduler transfer or production compatibility claim is made. The production scheduler pair `mason_event -> fixed_step` remains `NOT_ASSESSED`.
- The UI remains a read-only client at this stage; no HTTP transport, browser command channel or independent simulation clock is introduced.
- Settlements and social exposure remain deferred pending a substantially broader terrain/environment/event/process foundation.
- The GIS binary/licensing audit remains deferred until the end of V3.

## Verification

PR #95 merged into `main` at `ca41e067fc2179793f27b97ece6a283e12c9de15`. The latest recorded PR-head checks before merge included Python CI run `52342561783` (1,229 tests passed), Python Code Quality run `52342561992` (Ruff lint and changed-file formatting passed), and V3 Collective Action H0 run `52342561822` (adjacent H0 checks passed; not terrain/environment scientific validation). The implementation code had no source changes after its verified code head; subsequent changes were documentation-only.

## Next increment

Use the runtime's ordered immutable boundary snapshots and typed event/process history as the source for a deterministic multi-step scenario runner and, subsequently, the non-developer UI timeline and time controls. The runner must remain an orchestration client of the runtime, never a second simulation engine or clock.
