# V3 Runtime Observation History Integration 001

**Document ID:** V3-RUNTIME-OBSERVATION-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Implemented prototype; validation pending  
**Project:** Social Dynamics Simulation V3

## Purpose

Connect the existing fixed-step scheduler runtime, recurring terrain/environment process, immutable UI observation DTOs and append-only observation history. This is the first runtime-backed read-model slice for the non-developer simulator interface.

## Implemented

- `TerrainEnvironmentSimulation` composes the existing `SchedulerRuntime` with the existing fixed-step scheduler registration and deterministic valley/storm fixture.
- Each run receives its own world, environmental process, run ID and observation-history recorder.
- A thin process decorator delegates all model work to `EnvironmentalStepProcess`; it does not implement rainfall, infiltration, runoff or storm equations.
- After each completed process activation, the decorator records one typed `ProcessObservation` at the activation's authoritative interval-start tick.
- The process diagnostic payload records water-balance error, process count, the explicitly named cumulative per-cell runoff-depth sum, routing mode and storm position before/after the activation.
- After an explicit runtime advance completes, the facade builds one immutable `EnvironmentSnapshot` at the runtime's resulting boundary tick and returns it with the runtime snapshot and a stable history page.
- Event observations can be appended at a completed safe point. The API requires exact run ID and current runtime tick; this is a recording seam for event-producing model components, not a claim that the separate storm lifecycle event scheduler is already wired into this fixed-step run.
- Observation history now has canonical JSON serialization and validated restoration. The recording process includes both delegated environmental continuation state and observation history in its own checkpoint payload.
- Facade-level locking serializes create/start/pause/resume/advance/observe/event-record/stop operations so the published environment snapshot is read after a completed runtime mutation, not concurrently with one.

## Time semantics

The fixed-step process activated at tick `t` represents interval `[t, t+1)`. Its process observation is therefore anchored at `t`. After advancing to exclusive boundary `T`, the environment snapshot and runtime snapshot are both anchored at `T`. A run advanced to boundary 3 has process activations at ticks 0, 1 and 2 and a current-state snapshot at tick 3.

## Explicit limits

- This is a single fixed-step runtime scenario composition, not a general UI server or transport.
- The UI remains a read-only client. This increment provides programmatic start/pause/resume/advance/stop and observation methods, not a browser command channel.
- Event recording is exposed at safe points; storm lifecycle events are not yet automatically translated into the same run's observation stream.
- The run's UI observation history is preserved in the wrapped process continuation payload. Full end-to-end checkpoint/restore through `SchedulerRuntime` still requires a scenario-specific model-state codec/factory and is not claimed by these tests.
- No cross-scheduler transfer is introduced or implied. The production scheduler compatibility status remains unchanged.
- No settlements, households, individuals or social exposure are introduced.

## Validation plan

CI must run Python CI, Python Code Quality, V3 Python Prototype CI and V3 Collective Action H0 CI on the exact branch head. The new tests cover aligned run/snapshot ticks, process observation interval ticks, event safe-point validation, pause/resume, independent run histories and history JSON round-trip/rejection.

## Next increment

1. Wire actual discrete storm lifecycle event production into the same runtime-owned run observation recorder, with clear event-time semantics.
2. Add a deterministic multi-step scenario runner/example that emits a sequence of UI observations without duplicating the simulation clock.
3. Extend the static explorer to consume a sequence of snapshots and timeline pages, still without model equations or independent time advancement.
4. Add end-to-end scenario checkpoint/restore tests before advertising the observation history as fully resumable.
