# V3 User-Authored Recurring Process Registration — Implementation Record 001

**Document ID:** V3-USER-PROCESS-REG-001  
**Version:** 0.2  
**Date:** 2 January 2027  
**Status:** PR #148 merged into `v3.0.8`; PR #149 adds application-level activation and checkpoint/restore regression coverage.  
**Scope:** Python terrain/environment runtime facade. Registration affects runs created after registration; it does not mutate an existing run.

## 1. Contract

A user registers a `ProcessFactoryRegistration` containing:

- a `ProcessComponentSpec` with stable component ID, version, execution stage, dependencies and optional half-open activation interval;
- a factory receiving the run's `RunContext` and returning a `StatefulRecurringProcess`.

The recurring process protocol requires a name, stage, protocol version, `step(context)`, `export_state()` and `import_state(state)`.

The facade rejects duplicate component IDs and IDs reserved by built-in runtime processes. The complete process composition is validated as a deterministic dependency DAG. Dependencies must exist, cycles are rejected, and topological ordering uses stage and component ID as stable tie-breakers.

## 2. Run isolation and activation

Factories are called once per newly created run. Their returned process objects are owned by that run. Later registrations do not alter earlier run plans or process instances.

Each component's activation interval is half-open: `active_from_tick <= tick < active_until_tick`; a missing end means unbounded activation. A process outside its interval is not stepped. If a process is active while a declared dependency is inactive, execution fails rather than silently running an invalid composition.

The process composition fingerprint includes component IDs, versions, stages, sorted dependency IDs and activation bounds. It is incorporated into the run source-configuration fingerprint, preserving a deterministic identity for the process plan.

## 3. Checkpoint and restore

Process wrappers persist their component identity/version, activation interval, plan fingerprint and delegate state. Restoring a run that contains user-authored processes requires the restoring `TerrainEnvironmentSimulation` facade to register matching versioned process factories before calling `restore_checkpoint`. The factory reconstructs each run-owned delegate; the runtime then restores the delegate state through the recurring-process checkpoint contract.

The registration factory itself is executable Python and is not serialized into the checkpoint. A checkpoint therefore does not make arbitrary user code portable. Reproducible restoration requires the same compatible implementation to be available and registered. A mismatched process plan is rejected by the wrapper checkpoint identity check.

## 4. Verification

The integration tests cover:
- registration on newly created runs and no retroactive mutation of existing plans;
- duplicate and reserved-ID rejection;
- execution only within a user process's half-open activation interval;
- checkpoint/restore of a user-authored process, including continuation of its delegate state after restoration.

Core process-composition tests separately cover deterministic topological ordering, missing dependencies, cycles, activation-window validity, inactive dependencies, canonical fingerprints and wrapper checkpoint validation.

## 5. Explicit boundary

Live mutation of an existing run's process graph is not supported. Adding/removing processes while a run is active or paused requires a distinct safe-point lifecycle contract, including dependency revalidation, ordering, checkpoint compatibility, provenance updates and deterministic replay. This record does not imply that arbitrary user code can be transported or executed safely across machines.
