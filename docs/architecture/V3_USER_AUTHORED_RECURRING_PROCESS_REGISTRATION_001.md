# V3 User-Authored Recurring Process Registration — Implementation Record 001

**Document ID:** V3-ENV-PROC-REG-001  
**Version:** 0.1  
**Date:** 2 January 2027  
**Status:** Implemented in PR review branch; live process-graph mutation remains deferred  
**Integration target:** `v3.0.8`

## Purpose

Expose the existing deterministic recurring-process composition contract to user-authored processes without introducing a second scheduler, clock, state owner or mutable graph inside an active run.

## Registration contract

A caller supplies a `ProcessFactoryRegistration` containing:

- a `ProcessComponentSpec` with stable component ID, version, stage, dependencies and optional half-open activation window;
- a factory accepting the runtime `RunContext` and returning a stateful recurring process implementing `step`, `export_state` and `import_state`.

The simulation validates the registration and rejects duplicate IDs and IDs reserved for built-in environmental processes. The factory is invoked once per new run. The process instance is owned by that run and is wrapped by the existing `WindowedRecurringProcess`, so dependency ordering, activation-window checks, component identity and checkpoint plan validation remain in the existing composition layer.

## Run isolation and reproducibility

Registration changes affect runs created after registration. Existing runs retain their original process composition and fingerprint. The complete process DAG, including user registrations, is incorporated into the existing process-composition fingerprint and therefore into the run manifest. Checkpoint restoration requires the restoring simulation to be configured with matching process registrations and factory versions; a changed or missing registration is not silently substituted.

Factories should be deterministic with respect to their supplied run context and stable registration version. They must not share mutable process instances between runs. Custom process continuation state must be JSON-compatible and validated by the process's own import/export contract.

## Deliberate boundary

This increment provides user-authored process registration at run creation. It does not mutate the process graph of a running or paused run. Live graph mutation requires a separate scheduler/runtime lifecycle contract covering safe-point registration/removal, dependency revalidation, checkpoint compatibility, history provenance and deterministic replay. Until that contract exists, active run graphs remain immutable.

## Verification

Tests cover registration, deterministic dependency order, run-manifest fingerprint inclusion, duplicate/reserved identity rejection and the guarantee that later registrations do not mutate earlier runs. The standard Python CI and Ruff checks are required on the PR head.
