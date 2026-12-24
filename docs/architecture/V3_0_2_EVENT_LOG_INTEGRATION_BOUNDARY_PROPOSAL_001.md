# V3.0.2 Event Log Integration Boundary Proposal

**Document ID:** V3-ARCH-EVENT-LOG-INTEGRATION-001  
**Date:** 24 December 2026  
**Status:** Proposed integration boundary; no storage, UI, scheduler or default recording policy selected.

## 1. Purpose and boundary

This proposal defines how the approved initial registry-event adapters could connect to a future configurable event-recording service. It is deliberately narrower than a complete logging implementation.

The first event-history scope remains the ten explicit registry state transitions: eight group/party lifecycle or membership transitions and two relationship-episode transitions. They are not endogenous social-behaviour events. Interaction evidence, observation reports, scenario inputs, derived assessments and scheduler diagnostics remain separate record channels.

## 2. Proposed component responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Simulation run context | Supply stable `run_id`, time unit and run lifecycle | Invent event chronology |
| Producer registration | Assign a unique `producer_stream_id` to each registry instance within a run | Reuse an ID for a distinct producer instance |
| Registry | Continue recording its existing explicit state transitions | Depend on a selected storage or UI technology |
| Pure adapter | Convert source records to versioned, typed event records | Mutate source state, generate events, consume RNG or order other streams |
| Recording policy gate | Decide whether a catalogue type is enabled before expensive record construction | Change whether the underlying model operation occurs |
| Event sink boundary | Accept structured records and expose write/flush/error outcomes | Reinterpret presentation order as chronology |
| Reader/presentation layer | Filter and display stored records with explicit temporal-relation labels | Claim total order where none is established |

This is a logical boundary, not an approved class/module layout.

## 3. Identity and producer lifecycle

The proposed event identity remains `(run_id, producer_stream_id, producer_sequence)`.

- The run coordinator supplies `run_id`; adapters do not fabricate it.
- Each registry instance receives its own `producer_stream_id`, including multiple instances of the same registry class in one run.
- A producer's local sequence is retained exactly as supplied. Filtering must not renumber it.
- A restarted/restored producer must either restore the same stream identity and sequence state, or begin a deliberately new stream with a new stream ID. This choice must be coordinated with checkpoint/recovery semantics.
- The coordinator must reject accidental duplicate active stream IDs within one run.
- Entity IDs and episode/membership IDs remain scoped to their source domains unless a later identity contract says otherwise.

No global sequence is proposed.

## 4. Incremental extraction, retry and duplication

The present adapter functions transform the full event collection passed to them. They do not maintain cursors and do not write to a sink.

A future coordinator must therefore define one of these equivalent safe ingestion patterns before connecting a sink:

1. supply only records after the last acknowledged producer-local sequence; or
2. permit replay of records but require the sink to treat the composite event identity as an idempotency key.

A repeated read of the same registry snapshot must not silently create duplicate visible events. Failed writes must not advance a durable cursor beyond the last acknowledged record. Sequence gaps are valid and must not be filled or renumbered.

This proposal does not select a database, file format, queue or delivery guarantee.

## 5. Time and ordering

- Preserve the source simulation tick and its declared time unit.
- Preserve producer-local sequence as a within-stream order only.
- Same-tick records from different streams remain unordered relative to one another unless the model supplies a defensible relation.
- Different ticks may be ordered at the declared tick resolution; this does not establish causality.
- Any storage-row or rendering sort is presentation/serialization metadata, not execution order or model chronology.
- Do not infer a universal order for simultaneous or reciprocal social processes.

These rules implement the user's confirmed no-arbitrary-order decision.

## 6. Recording selection and disabled-path requirements

The user requirement is that significant events be loggable, recording be configurable between all significant events and selected subsets, and disabled logging have minimal performance impact.

The eventual policy gate should check selection before constructing payloads, converting records, formatting or serialising them. When a registry event is not selected, the model's state transition and producer sequence remain unchanged; only the recording work is skipped. A fully disabled path should avoid payload allocation, serialization, queue/lock activity and I/O.

The exact configuration API, whether selection can change during a run, default policy and numeric overhead target remain open. The adapter currently has no policy gate and should not be described as satisfying the disabled-path requirement.

## 7. Record-channel separation

The integration should retain distinct classifications at least for:
- explicit registry state changes (initial approved user-facing event history);
- externally supplied interaction/relationship evidence;
- scenario inputs such as H0 coordination-event records;
- observations and uncertain reports about events;
- derived summaries/assessments;
- scheduler/execution traces and software diagnostics.

These channels may later be made jointly inspectable, but they must not be merged into a single undifferentiated event chronology.

## 8. Failure, buffering and shutdown

Before a persistent sink is selected, the design must specify:
- whether recording failure stops the simulation, disables recording, or marks the run's log incomplete;
- how partial writes and retries are represented;
- acknowledgement and cursor advancement;
- buffering limits and back-pressure;
- flush and shutdown behaviour;
- whether a run can complete with an incomplete event log and how that is disclosed.

No policy is selected here.

## 9. Required integration tests

In addition to the adapter tests and LOG-T/ORD/ID verification plan, integration should test:
- two instances of the same producer class receive distinct stream identities;
- same stream identity and sequence reproduce the same event identity after a supported restart;
- a restored stream does not reuse already committed sequence values;
- repeated full-snapshot ingestion does not duplicate records;
- sequence gaps survive filtering and export;
- a failed sink write does not silently advance the acknowledged cursor;
- disabled recording avoids adapter/payload/sink work while leaving model state and RNG outcomes unchanged;
- selective recording changes only the recorded subset, not simulation outcomes;
- same-tick cross-stream events remain explicitly unordered through persistence, export and display.

## 10. Decisions still open

No decision is made here about storage, serialization format, UI, sink technology, default recording policy, dynamic reconfiguration, buffering implementation, failure policy, event-log completeness protocol, scheduler integration or numeric performance threshold. These require separate evidence and review.

**Conclusion:** the existing adapters are a suitable narrow conversion boundary to investigate further. They are not yet a complete event logger. Integration should proceed only after current-head execution verification and explicit decisions on producer lifecycle, incremental ingestion and recording/sink failure semantics.
