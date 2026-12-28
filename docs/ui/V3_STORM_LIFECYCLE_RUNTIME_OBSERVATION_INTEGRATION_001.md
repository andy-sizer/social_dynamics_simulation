# V3 Storm Lifecycle Runtime Observation Integration

**Document ID:** V3-UI-EVT-001  
**Status:** Implemented and CI-verified  
**Branch:** `v3-runtime-observation-history-integration`  
**Related PR:** [#95](https://github.com/andy-sizer/social_dynamics_simulation/pull/95)

## Purpose

Connect discrete storm lifecycle transitions to the same runtime-owned fixed-step run and typed observation history as recurring rainfall/water processes. Preserve one authoritative scheduler clock and avoid implying that the separate portable MASON event scheduler has been integrated or proven compatible with the fixed-step scheduler.

## Implemented scenario

The deterministic demo valley uses a versioned lifecycle plan:

| Tick | Transition | Effect |
|---:|---|---|
| 0 | Storm starts | Storm becomes active before rainfall for interval [0,1). |
| 3 | Intensity changes | Active storm intensity multiplier becomes 1.5 before interval [3,4). |
| 7 | Storm ends | Storm becomes inactive; rainfall forcing is zero for interval [7,8). |

The fixed-step runtime remains the sole clock owner. At each process activation, the scenario wrapper dispatches lifecycle events due at that activation tick, appends an immutable `EventObservation`, applies the resulting active/intensity state to the existing `EnvironmentalStepProcess`, then appends the recurring `ProcessObservation`. Event and process records therefore share one authoritative run ID and tick sequence.

The storm's underlying intensity multiplier is retained separately from its effective rainfall multiplier. When inactive, the process receives an effective multiplier of zero; the lifecycle state retains the last configured intensity for subsequent transitions and diagnostics.

## Checkpoint/recovery

The process wrapper continuation schema is versioned as `terrain-observation-wrapper-v2`. Its continuation state includes:

- Delegated environmental process continuation.
- Observation history JSON, including discrete event and process observations.
- Lifecycle active flag, next event-plan index and configured intensity multiplier.
- Event trace.

Restore validates the saved lifecycle state and trace against the versioned deterministic event plan, verifies the delegated process's effective intensity is consistent with active/inactive status, and restores the lifecycle position/intensity. The model-state codec scenario identifier is `deterministic-valley-storm-lifecycle-v1`, so a checkpoint for the earlier pre-lifecycle demo scenario is not silently treated as the same scenario.

## Tests and CI evidence

Verified on PR code head `1caa44c5eb290509544070a01f7b36bf9343b3cf`:

- Python CI run `52342175032`: **1,229 tests passed** in 42.83 seconds; source/test compilation passed.
- Python Code Quality run `52342175030`: Ruff lint and formatting passed.
- V3 Collective Action H0 CI run `52342175040`: passed focused tests, non-gating scale benchmark and compilation. This is adjacent workflow evidence, not validation of terrain/environment science.

Focused scenario tests verify event ordering and labels, process diagnostics, per-run history isolation, and checkpoint/recovery equivalence across a run split at boundary 3. The uninterrupted and restored continuations produce equal environment/raster values and typed event/process histories after normalising distinct reference run IDs.

## Explicit limits

- The lifecycle plan is a deterministic demo-scenario fixture, not yet a general user-configurable event-plan API.
- Lifecycle dispatch occurs inside the existing fixed-step scenario activation path. The portable MASON event queue and its callback adapter remain a separate exercised path; no cross-scheduler transfer or compatibility claim is made.
- This does not change the `mason_event -> fixed_step` compatibility status, which remains `NOT_ASSESSED`.
- No storm-event UI controls or browser transport are added.
- Settlements and social exposure remain deferred. The GIS binary/licensing audit remains deferred until the end of V3.
