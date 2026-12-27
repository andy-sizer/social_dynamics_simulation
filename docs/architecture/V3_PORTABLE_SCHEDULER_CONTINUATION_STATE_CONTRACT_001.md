# Portable Scheduler Continuation State Contract

**Status:** Owner-approved design; portable continuation implemented and verified for all five scheduler prototypes, with adapter-specific capability conditions.  
**Applies to:** SimPy process, MASON event, Mesa hybrid ABM, and engine hybrid scheduler adapters  
**Baseline:** V3.0.3 checkpoint/restore foundation

## 1. Purpose and guarantees

Scheduler continuation state must support exact continuation from a completed safe point. A restored run must preserve the pending logical work and its deterministic ordering; it must not approximate or silently discard work.

The checkpoint boundary contains data, never executable Python objects. It must not serialise Python generators, closures, bound methods, arbitrary callables, heap objects, or pickle payloads.

## 2. Stable identity and callback registry

Every resumable process or scheduled callback has a stable, non-empty, application-defined identifier. Callback identity is resolved through a runtime-owned registry. A registration binds:
- stable callback ID;
- callback payload schema version;
- factory accepting JSON-compatible payload and returning a callable.

Checkpoint records contain only callback ID, schema version, and payload. Restore fails closed if an ID is unknown, a schema version differs, payload is not portable JSON, or a factory does not return a callable. Callback factories must be registered before restore begins.

## 3. Portable state and ordering

Every scheduler state document is explicitly versioned. It records scheduler identity, model tick, next identity counters, insertion sequence counters, and all pending logical work. Pending work records preserve:
- scheduled tick/time;
- priority where supported;
- original insertion sequence;
- process/event stable identity;
- generation/revision used to invalidate stale queue entries;
- recurring interval or next activation time;
- cancellation/rescheduling status;
- callback/process state payload and schema version.

Restore validates the complete record set, references, uniqueness, ordering metadata, tick constraints, and callback bindings before mutating a live scheduler. Heap arrays are reconstructed from validated logical records; internal heap representation is not persisted.

## 4. Scheduler-specific requirements

### SimPy process scheduler
Python generator frames cannot be serialised. Provider processes must use an explicit logical-process protocol with stable process ID, versioned state export/import, and a registered process factory. The process protocol must identify its suspension reason: timeout, event wait, or runnable. Event identities, triggered status/value, waiter ordering, and process resume payloads must be represented as data. Existing arbitrary generator providers remain unsupported until migrated to this explicit protocol; they must never be advertised as checkpoint-capable.

### MASON event scheduler
Each active one-off or recurring event must be registered with a stable callback ID and payload. Preserve time, priority, insertion sequence, recurring interval, generation, and cancellation/rescheduling semantics. Restore rebuilds queue entries deterministically and rebinds callbacks through the registry.

### Mesa hybrid ABM scheduler
Each recurring process requires stable process identity, stage, registration order, versioned process-owned state, and next activation tick. Irregular events use the same portable event record as MASON. Preserve the integration/step size and all next-activation timing.

### Engine hybrid scheduler
Each continuous/time-advance process requires stable process identity, registration order, versioned process-owned state, and the next integration boundary. Irregular events preserve callback identity, payload, time, priority, sequence, generation, and cancellation/rescheduling state. Preserve integration step and next integration tick.

## 5. Safe-point and failure rules

Capture is allowed only between completed runtime advances, while the backend is not executing. Export is rejected after scheduler failure. Restore is staged: validate all data and resolve all factories before publishing a run. Any failure closes the partially constructed backend and leaves no run published.

Exact-continuation tests compare uninterrupted execution against execution split at multiple safe points, checkpointed, restored, and continued. Compare model state, scheduler tick, event/process trace, RNG state, and run provenance.

## 6. Capability reporting and rollout

An adapter advertises export/import support only when both directions are implemented and tested against the complete contract. Capability declarations remain false during partial implementation. Scheduler support is enabled individually only after exact-continuation, malformed-state, failure-cleanup, and deterministic-order tests pass.

All five scheduler prototypes remain supported alternatives. This work does not select a winning scheduler, change the default scheduler, or implement live scheduler switching. Restore continues with the same scheduler used by the checkpoint.

## 7. Implementation sequence

1. Establish shared callback identity and payload validation primitives.
2. Implement portable event queue export/import for MASON.
3. Reuse event records for Mesa and engine hybrid, adding their recurring-process state.
4. Define and implement the explicit logical-process protocol for SimPy; retain generator compatibility without checkpoint claims.
5. Add runtime exact-continuation tests, malformed-input tests, and capability matrix updates.
6. Enable capability flags only for adapters that pass their full test suite.


## 8. Verified implementation progress — 27 December 2026

The shared callback registry and the first three scheduler-specific portable implementations are now in place. The implementations use explicit JSON-compatible state records and rebuild scheduler queues from logical records; they do not serialise Python callables, closures, heap arrays, or generator frames.

### Shared callback registry

`implementations/python/src/callback_registry.py` provides stable callback IDs, schema versions, JSON-compatible payload validation, factory resolution, and portable callback-binding records. Each portable adapter obtains a callback registry per run from a factory bound to that run's `RunContext`, so restored callbacks close over the restored model state rather than the source run's state.

### MASON event scheduler

`PortableMasonEventScheduler` records pending one-off and recurring events, event IDs, model time, priority, insertion sequence, generation, recurring interval, and callback binding. It preserves reschedule/cancel semantics and rebuilds the event heap deterministically. Portable mode rejects arbitrary callable scheduling; providers must use the registered callback API.

The runtime adapter advertises export/import support only when a callback-registry factory is supplied. Legacy arbitrary-callable mode remains non-checkpointable. Runtime exact-continuation tests exercise split points at ticks 1, 2, and 3.

### Mesa hybrid ABM scheduler

`PortableHybridABM` records process identity, name, stage, registration order, process step index, versioned process-owned state, and next activation time/priority/sequence/generation. It also records registered irregular events and the scheduler's current tick and step size. Restore validates the entire process set and all callback factories before applying process state and rebuilding the combined queue.

Portable mode requires every process to implement `state_schema_version`, `export_state()`, and `import_state()`; arbitrary event callbacks are rejected. Runtime exact-continuation tests exercise split points at ticks 1, 2, and 3.

### Engine hybrid scheduler

`PortableEngineHybrid` records stable time-advance process identity and registration order, versioned process-owned state, current model time, integration step, next integration boundary, and all pending registered event records. Restore validates the configured integration step and next integration boundary, resolves callback factories, restores process-owned state, and rebuilds the event queue.

Portable mode requires each time-advance process to implement the versioned process-state protocol and requires registered event callbacks. Runtime exact-continuation tests exercise split points at ticks 1, 2, 3, and 4, including event-time splitting between integration boundaries.

### Verification

- MASON-specific workflow `51987430008`: success; 60 focused tests passed.
- Mesa-specific workflow `51987827701`: success; 25 focused tests passed.
- Engine-specific workflow `51988669944`: success; 40 focused tests passed.
- Python CI `51988639522`: success; 934 tests passed, source/test compilation and coverage upload completed.
- Python Code Quality `51988639529`: success; Ruff lint and formatting passed.

The adapter capability flags are conditional: each adapter advertises export/import only in its portable callback-registry mode. The legacy provider modes continue to report both capabilities as unsupported. The adapters validate required process-state protocols during initialization, before a run is published.

### Remaining work at this milestone

At this earlier milestone, SimPy remained non-checkpointable. Its explicit logical-process protocol was the outstanding adapter task; that work is completed in section 9 below.

Same-scheduler restore remains required. No scheduler ranking, default selection, or live scheduler switching has been changed.


## 9. SimPy logical-process continuation — implemented and verified 27 December 2026

The SimPy-style adapter now has a separate explicit logical-process execution mode in `implementations/python/src/logical_process_des.py`. The existing generator-based `Environment` remains available for ordinary execution; generator frames are never serialised, and the legacy generator mode continues to advertise checkpoint export/import as unsupported.

### Logical-process contract

A logical process is a state machine, not a Python generator. It provides:
- a non-empty `state_schema_version`;
- `resume(value, now)`, returning a `Timeout`, an `Event`, or `ProcessComplete`;
- `export_state()` and `import_state(state)` using JSON-compatible process-owned state.

`LogicalProcessFactoryRegistry` registers stable process-type IDs and factory schema versions. A run-scoped registry creates processes bound to that run's `RunContext`, environment, stable process ID and JSON-compatible factory payload. Restore validates the checkpoint's process set, registration order, factory identity/version, factory payload and process-state schema against the provider registration before constructing replacement logical processes.

### Portable environment state

`LogicalProcessEnvironment` records:
- stable process IDs, process type IDs, factory schema versions and factory payloads;
- registration order, process-owned state schema and payload, lifecycle status and completion result;
- suspension reason: runnable, timeout, event wait, or completed;
- for queued resumptions, wake time, deterministic queue sequence and resume payload;
- stable event IDs, triggered status/value and ordered waiter process IDs;
- current model time and next event/queue identity counters.

Restore cross-validates each event wait against the event's ordered waiter list, validates queued resume times/sequences and event values, and verifies the provider's process definitions. It stages checkpoint events for factory rebinding, creates and imports replacement process objects, and only then publishes the restored process/event/queue state. No generator frame, closure, arbitrary callable, or executable object is included in the portable record.

### Adapter capability and compatibility

The SimPy registration advertises export/import only when configured with a `LogicalProcessFactoryRegistry` factory. In that mode, providers register processes by stable ID, process type, factory version and payload. The legacy generator-provider path remains unchanged for execution and continues to report checkpoint export/import as unsupported.

### Verification

- SimPy-specific workflow `51990338347`: success; 42 focused tests passed, including timeout continuation, untriggered event waiters, triggered event values, resume payloads and deterministic waiter order.
- Python Code Quality `51990338361`: success; Ruff lint and formatting passed.
- Python CI `51990338362`: success; **941 tests passed**, source/test compilation and coverage upload completed.

### Complete scheduler capability position

The fixed-step adapter has portable process-state export/import. MASON, Mesa hybrid, engine hybrid and SimPy now each provide a portable mode using registered callback/process factories and versioned JSON-compatible state. Each adapter's capability flags are conditional on selecting that portable mode; legacy arbitrary-callback or generator modes remain non-checkpointable. Capability declarations must continue to reflect the configured mode and the process protocols actually enforced by that adapter.

Same-scheduler restore remains required. All five schedulers remain supported alternatives. No scheduler ranking, default selection or live scheduler switching has been introduced.
