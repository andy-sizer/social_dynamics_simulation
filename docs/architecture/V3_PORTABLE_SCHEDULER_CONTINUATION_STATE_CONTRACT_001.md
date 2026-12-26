# Portable Scheduler Continuation State Contract

**Status:** Owner-approved design; implementation in progress  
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
