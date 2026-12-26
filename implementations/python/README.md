# Python Implementation

Python is the initial implementation language. Source, tests, benchmarks, and dependency metadata will be established here as implementation work is prepared.


## Checkpoint and restore foundation

V3 checkpoint envelope, strict canonical JSON validation, SHA-256 integrity verification, and atomic local-file storage are implemented in `src/checkpointing.py`. Runtime capture and restore orchestration is in `src/scheduler_runtime.py`. See `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md` for the approved contract and staged capability limits. Production scheduler adapters remain checkpoint-disabled until their native continuation state and process codecs are implemented and tested.


### Fixed-step scheduler checkpoint support — 26 December 2026

The fixed-step scheduler is now the first production prototype with an explicit checkpoint protocol:
- `FixedStepABM` exports/restores its tick, started state, registration order and process identities.
- Every registered process must provide a stable `checkpoint_process_id`, `checkpoint_state_schema_version`, `export_checkpoint_state()` and `restore_checkpoint_state(payload)`. Missing process codecs fail closed as unsupported.
- The fixed-step backend rebuilds process objects from the restored model state using its process provider, then imports scheduler/process continuation state without stepping or invoking model callbacks. The provider must be a pure reconstruction factory; runtime checks that it does not consume RNG state.
- A split-run equivalence test compares uninterrupted execution with checkpoint/restore/continue and reaches the same model count and tick.

Verification on implementation commit `cc387561c26b67298d732b79d005bdd6c8544c55`:
- Python CI: **864 passed in 33.56s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured targets (not a claim of 100% coverage for checkpoint modules).
- Python Code Quality/Ruff passed.
- V3 Fixed-Step ABM Prototype CI passed (lint, formatting, tests and compile).

The other four production schedulers (MASON event, Mesa hybrid, engine hybrid and SimPy process DES) remain checkpoint-disabled pending their own explicit event/process continuation codecs. Producer cursors and external-input cursors remain empty until those integrations are attached.
