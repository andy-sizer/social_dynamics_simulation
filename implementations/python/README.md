# Python Implementation

Python is the initial implementation language. Source, tests, benchmarks, and dependency metadata will be established here as implementation work is prepared.


## Checkpoint and restore foundation

V3 checkpoint envelope, strict canonical JSON validation, SHA-256 integrity verification, and atomic local-file storage are implemented in `src/checkpointing.py`. Runtime capture and restore orchestration is in `src/scheduler_runtime.py`. See `docs/architecture/V3_CHECKPOINT_RESTORE_OWNER_DECISION_PACKET_001.md` for the approved contract and staged capability limits. Production scheduler adapters remain checkpoint-disabled until their native continuation state and process codecs are implemented and tested.
