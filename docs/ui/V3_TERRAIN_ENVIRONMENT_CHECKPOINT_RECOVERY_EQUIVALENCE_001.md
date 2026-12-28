# V3 Terrain/Environment Checkpoint and Recovery Equivalence

**Document ID:** V3-UI-CHKPT-001  
**Status:** Implemented and CI-verified on code head `1caa44c5eb290509544070a01f7b36bf9343b3cf`  
**Branch:** `v3-runtime-observation-history-integration`  
**Related PR:** [#95](https://github.com/andy-sizer/social_dynamics_simulation/pull/95)

## Purpose

Prove that the deterministic terrain/environment scenario can be checkpointed at a completed scheduler safe point, restored into a fresh runtime facade, and continued without changing its authoritative result or observation history.

## Implementation

The scenario facade now exposes `checkpoint_run(run_id)` and `restore_checkpoint(checkpoint)`, using the existing `CheckpointEnvelope`, `StateCodecRegistry`, `SchedulerRuntime.checkpoint_run()`, and `SchedulerRuntime.restore_checkpoint()` APIs.

The scenario codec records deterministic construction inputs: the lifecycle-versioned demo scenario identifier and the two explicit runoff-routing options. The fixed-step scheduler checkpoint carries the recurring process continuation payload, including storm position/intensity, environmental water rasters, cumulative diagnostics, the storm lifecycle active flag/next-event index/configured intensity/event trace, and observation-history JSON containing discrete event and process records. The runtime envelope separately retains scheduler state, run identity/history, RNG snapshot, manifest and configuration fingerprint.

Restore reconstructs the same versioned demo world and process configuration, registers a fresh observation wrapper, imports scheduler/process state, restores typed observation history, and returns the run in `paused` state. The caller must explicitly resume it.

## Equivalence requirement

For the same initial scenario and seed, compare:

1. An uninterrupted run advanced to boundary `T`.
2. A run advanced to boundary `K`, checkpointed, restored into a fresh facade, explicitly resumed, and advanced to `T`.

At boundary `T`, the environment snapshot and complete typed event/process observation history must be exactly equal. The restored run must retain the original logical run ID. Checkpoint capture is only permitted at runtime safe points; no scheduler transfer is implied.

## Tests added

- Split-run versus uninterrupted equivalence, with runoff routing enabled and an explicit event recorded at the checkpoint boundary.
- Portable checkpoint envelope JSON round-trip before restore.
- Preservation of process and discrete-event observation history and original logical run identity.
- Preservation of routing configuration, including explicit boundary outlets.
- Rejection of an unsupported scenario identifier through the registered model-state codec.

## Scope limits

- This codec is intentionally specific to the deterministic demo valley/storm scenario; it is not a general arbitrary-world serialization format.
- It does not implement automatic storm lifecycle event production or event-scheduler integration.
- It does not establish cross-scheduler compatibility or alter any compatibility matrix entry/default.
- It does not add UI checkpoint controls, persistence service, or browser command transport.
- Settlements and social exposure remain deferred. The geospatial binary/licensing audit remains deferred until the end of V3.

## Verification

Verified on code head `1caa44c5eb290509544070a01f7b36bf9343b3cf`:

- Python CI run `52342175032`: **1,229 tests passed** in 42.83 seconds; source/test compilation passed.
- Python Code Quality run `52342175030`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI run `52342175040`: passed its focused tests, non-gating scale benchmark and compilation. This is adjacent workflow evidence, not terrain/environment model validation.

The configured repository coverage targets are not a dedicated coverage claim for the new V3 terrain/environment modules. The verified test compares an uninterrupted eight-step run with a run checkpointed at boundary 3, restored into a fresh facade, resumed and advanced to boundary 8. It includes runoff routing and automatically dispatched storm start, intensity-change and end events. Lifecycle plan position/state and complete typed event/process history are restored and compared. Environment/raster values and typed event/process history match after normalising the distinct reference run IDs. Restore returns paused and explicit resume is required.
